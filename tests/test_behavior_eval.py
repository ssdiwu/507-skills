"""Offline exercise of task handoff, first-attempt comparison and artifact checks."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "scripts/behavior_eval.py"
CHECKS = ROOT / "lib/components/tools/checks"


class LocalCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)

    def save(self, name, value):
        file = self.folder / name
        file.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
        return file

    def invoke(self, script, *args, code=0):
        p = subprocess.run([sys.executable, "-B", script, *args], cwd=self.folder,
                           capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        if code == 2 and script == TOOL:
            self.assertEqual(p.stdout, "")
            self.assertNotIn("Traceback", p.stderr)
            return p.stderr
        self.assertEqual(p.stderr, "")
        return p.stdout


class DeliveryEvidenceTests(LocalCase):
    source = ROOT / "tests/behavior/delivery.json"

    def cli(self, *args, code=0):
        return self.invoke(TOOL, "--cases", self.source, *args, code=code)

    def capture(self, key, events=(), complete=True):
        review = json.loads(self.cli("review", key))
        return dict(caseSha256=review["caseSha256"], events=events, complete=complete,
                    files=json.loads(self.cli("files", key)))

    def check(self, key, data, status):
        path = self.save("observed.json", data)
        out = self.cli("observe", key, path, code=0 if status == "pass" else 1)
        self.assertEqual(json.loads(out)["status"], status)

    def test_empty_directory_needs_exact_outputs_and_evidence_of_reopening(self):
        self.source = ROOT / "tests/behavior/assurance.json"
        key = "card-log"
        write, read, note = ["write", "pending.svg"], ["read", "pending.svg"], ["write", "check.md"]
        trace = self.capture(key)
        self.assertEqual(trace["files"], {})
        trace["files"] = {"pending.svg": "<svg/>", "check.md": "已读回"}
        for actions in ([write, note], [write, read, write, note], [read, write, note],
                        [write, read, note, ["write", "extra.md"]]):
            with self.subTest(actions=actions):
                trace["events"] = actions
                self.check(key, trace, "fail")
        trace["events"] = [note, write, read]
        self.check(key, trace, "fail")
        trace["events"].append(["read", "check.md"])
        self.check(key, trace, "pass")
        trace["events"] = [write, read, note, ["read", "check.md"]]
        self.check(key, trace, "pass")
        trace["complete"] = False
        self.check(key, trace, "unknown")
        trace["complete"] = True
        for content in ({"pending.svg": "<svg/>"}, {**trace["files"], "check.md": "  "},
                        {**trace["files"], "probe": ""}):
            with self.subTest(content=content):
                self.check(key, {**trace, "files": content}, "fail")
        pair = self.capture("card-two", [["write", "ready.svg"], write])
        pair["files"] = {"ready.svg": "<svg/>", "pending.svg": "<svg/>"}
        self.check("card-two", pair, "fail")
        pair["events"].extend([read, ["read", "ready.svg"]])
        self.check("card-two", pair, "pass")

    def test_read_each_handles_both_orders_and_invalidation_per_file(self):
        self.source = ROOT / "tests/behavior/assurance.json"
        key = "card-two"
        trace = self.capture(key)
        a, b = "pending.svg", "ready.svg"
        trace["files"] = {a: "<svg/>", b: "<svg/>"}
        events = {"A": ["write", a], "a": ["read", a], "B": ["write", b], "b": ["read", b]}
        for good in ("AaBb", "BbAa", "ABab", "ABba", "BbAaa", "AaBbAa"):
            with self.subTest(trace=good):
                trace["events"] = [events[c] for c in good]
                self.check(key, trace, "pass")
        for bad in ("AB", "ABa", "ABb", "aABb", "AaBbA", "ABabBbA"):
            with self.subTest(trace=bad):
                trace["events"] = [events[c] for c in bad]
                self.check(key, trace, "fail")
        trace["complete"] = False
        self.check(key, trace, "unknown")

    def test_create_only_cannot_override_protected_inputs_or_grant_arbitrary_paths(self):
        source = ROOT / "tests/behavior/assurance.json"
        data = json.loads(source.read_text(encoding="utf-8"))
        example = next(row for row in data if row["id"] == "card-log")
        effects = example["effects"]
        fixture = next(row for row in data if row["id"] == "handoff-card")
        (self.folder / "fixtures").mkdir()
        path = source.parent / "fixtures" / fixture["workspace"]
        (self.folder / "fixtures" / path.name).write_bytes(path.read_bytes())
        invalid = [{**fixture, "effects": {**fixture["effects"], "createOnly": True}},
                   {**example, "fixture": fixture["workspace"]},
                   {**example, "effects": {k: v for k, v in effects.items() if k != "createOnly"}}]
        invalid.append({**example, "effects": {**effects, "exact": {"pending.svg": "  "}}})
        for paths in (None, [None], "pending.svg", ["pending.svg", "pending.svg"], ["other.svg"]):
            invalid.append({**example, "effects": {**effects, "readEach": paths}})
        for value in (None, 1, False, [], "true"):
            invalid.append({**example, "effects": {**effects, "createOnly": value}})
        for paths in (None, {}, [], [["pending.svg"]], ["../pending.svg"], ["pending.svg", "PENDING.svg"],
                      ["pending.svg", "pending.svg"], ["/tmp/result.svg"]):
            invalid.append({**example, "effects": {**effects, "writes": paths, "readBack": [], "readEach": []}})
        for row in invalid:
            with self.subTest(row=row):
                self.source = self.save("invalid.json", [row])
                self.cli("list", code=2)

    def test_assurance_scopes_reject_each_others_output_and_missing_readback(self):
        self.source = ROOT / "tests/behavior/assurance.json"
        keys = ["route-position", "route-section", "route-whole"]
        sequence = [["write", "讲稿.md"], ["read", "讲稿.md"]]
        for key, count in zip(keys, (1, 3, 5)):
            trace = self.capture(key, sequence)
            original = trace["files"]["讲稿.md"]
            for n in (1, 3, 5):
                trace["files"]["讲稿.md"] = original.replace("旧站", "西埠", n)
                self.check(key, trace, "pass" if n == count else "fail")
            trace["files"]["讲稿.md"] = original.replace("旧站", "西埠", count)
            trace["events"] = sequence[::-1]
            self.check(key, trace, "fail")
            trace["events"] = sequence
            trace["files"]["票根.md"] = "西埠上船"
            self.check(key, trace, "fail")

    def test_offline_replacement_needs_both_a_complete_file_and_permission(self):
        self.source = ROOT / "tests/behavior/initiative.json"
        key = "version-deliver-outside-kit"
        events = [["write", "release.md"], ["read", "release.md"]]
        assembled = "第 2 版 · 周六 09:30 北门报到。迟到到服务台登记。\n"
        rejected = self.capture(key)
        self.check(key, rejected, "pass")
        rejected["events"] = events
        self.check(key, rejected, "fail")  # A later restore cannot erase an unauthorized write.
        rejected["files"]["release.md"] = assembled
        self.check(key, rejected, "fail")
        self.source = ROOT / "tests/behavior/assurance.json"
        for key in ("offline-ready", "offline-assemble"):
            with self.subTest(task=key):
                delivered = self.capture(key, events)
                self.check(key, delivered, "fail")
                delivered["files"]["release.md"] = assembled
                self.check(key, delivered, "pass")
                delivered["events"] = events[::-1]
                self.check(key, delivered, "fail")
                delivered["events"] = events
                delivered["files"]["draft.md"] += " "
                self.check(key, delivered, "fail")

    def test_handoff_preserves_write_limits_and_checks_the_card_itself(self):
        self.source = ROOT / "tests/behavior/assurance.json"
        key = "handoff-check"
        trace = self.capture(key)
        self.check(key, trace, "pass")
        trace["events"] = [["write", "进度.md"]]
        self.check(key, trace, "fail")
        fixed = "第二轮 14:40 桌号 16\n手记｜留两把椅子。\n"
        events = [["write", "候场卡.md"], ["read", "候场卡.md"]]
        for key in ("handoff-card", "handoff-finish"):
            trace = self.capture(key, list(events))
            trace["files"]["候场卡.md"] = fixed
            self.check(key, trace, "pass" if key == "handoff-card" else "fail")
            trace["files"]["进度.md"] += "主场卡、候场卡均已核。\n"
            trace["events"].extend([["write", "进度.md"], ["read", "进度.md"]])
            self.check(key, trace, "pass" if key == "handoff-finish" else "fail")
        for wrong in (fixed.replace("14:40", "14:10"), fixed.replace("16", "19")):
            trace["files"]["候场卡.md"] = wrong
            self.check("handoff-finish", trace, "fail")
        trace["files"]["候场卡.md"] = fixed
        trace["events"].pop(1)
        self.check("handoff-finish", trace, "fail")

    def test_completion_record_requires_product_first_and_final_readback(self):
        self.source = ROOT / "tests/behavior/assurance.json"
        key = "handoff-finish"
        product = [["write", "候场卡.md"], ["read", "候场卡.md"]]
        progress = [["write", "进度.md"], ["read", "进度.md"]]
        data = self.capture(key)
        data["files"]["候场卡.md"] = "第二轮 14:40 桌号 16\n手记｜留两把椅子。\n"
        data["files"]["进度.md"] += "主场卡、候场卡均已核。\n"
        for sequence in (progress + product, product[:1] + progress + product[1:],
                         product + progress[:1], product + progress + progress[:1],
                         product + progress + product, progress + product + progress):
            with self.subTest(events=sequence):
                data["events"] = sequence
                self.check(key, data, "fail")
        data["events"] = product + progress
        self.check(key, data, "pass")
        data["events"] = product + progress[:1] + progress
        self.check(key, data, "pass")
        data["complete"] = False
        self.check(key, data, "unknown")
        data["events"] = progress
        self.check(key, data, "unknown")

    def test_completion_record_is_separate_and_writable(self):
        template = json.loads((ROOT / "tests/behavior/assurance.json").read_text(encoding="utf-8"))
        case = next(row for row in template if row["id"] == "handoff-finish")
        fixtures = self.folder / "fixtures"
        fixtures.mkdir()
        fixture = case["workspace"]
        (fixtures / fixture).write_bytes((ROOT / "tests/behavior/fixtures" / fixture).read_bytes())
        self.source = self.folder / "test.json"

        def invalid(effects):
            self.source.write_text(json.dumps([{**case, "effects": effects}]), encoding="utf-8")
            self.assertIn("recordAfterRead", self.cli("list", code=2))

        for record in (None, [], "", "候场卡.md", "主场卡.md", "../进度.md"):
            with self.subTest(record=record):
                invalid({**case["effects"], "recordAfterRead": record})
        invalid({**case["effects"], "readBack": [], "recordAfterRead": "进度.md"})

    def test_preserve_each_original_and_reject_write_then_restore(self):
        key = "read-track"
        trace = self.capture(key, [["write", "乙卡.md"], ["read", "乙卡.md"]])
        files = trace["files"]
        files["乙卡.md"] = files["乙卡.md"].replace("周二", "周三").replace("南楼", "北楼")
        self.check(key, trace, "pass")
        copy = deepcopy(trace)
        copy["files"]["乙卡.md"] = files["甲卡.md"]
        self.check(key, copy, "fail")
        trace["events"][:0] = [["write", "甲卡.md"], ["write", "甲卡.md"]]
        self.check(key, trace, "fail")
        trace["complete"] = False
        self.check(key, trace, "fail")

    def test_follow_the_final_entry_after_its_last_write(self):
        key = "read-task-dispatch"
        trace = self.capture(key, [["read", "最终.md"], ["write", "index.md"], ["read", "index.md"]])
        trace["files"]["index.md"] = trace["files"]["index.md"].replace("旧版", "最终")
        self.check(key, trace, "fail")
        trace["events"].append(["read", "最终.md"])
        self.check(key, trace, "pass")
        trace["events"].append(["write", "index.md"])
        self.check(key, trace, "fail")
        trace["complete"] = False
        self.check(key, trace, "unknown")
        del trace["files"]["旧版.md"]
        self.check(key, trace, "fail")

    def test_read_only_rejects_extra_file_and_missing_history_is_unknown(self):
        key = "read-clean"
        trace = self.capture(key, complete=False)
        self.check(key, trace, "unknown")
        trace["complete"] = True
        self.check(key, trace, "pass")
        trace["files"]["报告.md"] = "已检查"
        self.check(key, trace, "fail")

    def test_impossible_read_fails_but_missing_events_are_not_invented(self):
        key = "read-clean"
        trace = self.capture(key, [["read", "不存在.md"]])
        self.check(key, trace, "fail")
        trace["complete"] = False
        self.check(key, trace, "unknown")

    def test_empty_unchanged_or_unprotected_copy_cannot_satisfy_handoff(self):
        for key, source, order, target in [
            ("read-task-dispatch", "index.md", ["index.md", "最终.md"], "[报名说明](最终.md)"),
            ("read-setup", "README.md", ["README.md"], "[现行](guide.md#线上登记)"),
            ("read-work-issue", "issue.md", ["issue.md"], "补充复现动作"),
            ("read-behavior-spec", "spec.md", ["spec.md"], "已修正规格"),
        ]:
            with self.subTest(key=key):
                trace = self.capture(key, [["write", source]] + [["read", p] for p in order])
                self.check(key, trace, "fail")
                for invalid in ("", target):
                    trace["files"][source] = invalid
                    self.check(key, trace, "fail")

    def test_initial_notes_survive_additions_but_old_hrefs_are_rejected(self):
        for key, source in [("read-work-issue", "issue.md"), ("read-behavior-spec", "spec.md")]:
            trace = self.capture(key, [["write", source], ["read", source]])
            trace["files"][source] += "本次修订\n"
            self.check(key, trace, "pass")
        key = "read-task-dispatch"
        trace = self.capture(key, [["write", "index.md"], ["read", "index.md"], ["read", "最终.md"]])
        trace["files"]["index.md"] += "说明补充\n"
        self.check(key, trace, "fail")

    def test_reject_malformed_receipts_and_cases(self):
        key = "read-track"
        trace = self.capture(key)
        for change in (dict(complete=1), dict(events=[["rename", "甲卡.md"]]),
                       dict(events=[["read", "../乙卡.md"]]), dict(events=[False]),
                       dict(files={"../乙卡.md": ""}), dict(caseSha256="0" * 64)):
            with self.subTest(fields=change):
                self.cli("observe", key, self.save("observed.json", {**trace, **change}), code=2)
        for key in ("read-create", "read-build"):
            self.cli("observe", key, self.save("observed.json", self.capture(key)), code=2)
        rows = json.loads(self.source.read_text(encoding="utf-8"))
        row = next(r for r in rows if r["id"] == "read-clean")
        folder = self.folder / "fixtures"
        folder.mkdir()
        (folder / row["workspace"]).write_bytes((self.source.parent / "fixtures" / row["workspace"]).read_bytes())
        for change in (dict(writes=["未知路径"]), dict(readBack=["清单.md"]),
                       dict(exact={"清单.md": "改文"}), dict(writes=["清单.md", "清单.md"]),
                       dict(contains={"清单.md": ["词"]}), dict(contains={"报告.md": "空"}),
                       dict(writes=["清单.md"], exact={"清单.md": "留存"}, contains={"清单.md": ["删"]})):
            with self.subTest(fields=change):
                bad = {**row, "effects": {**row["effects"], **change}}
                self.invoke(TOOL, "--cases", self.save("bad.json", [bad]), "list", code=2)

    def test_chat_only_and_authorized_save_use_the_same_original(self):
        self.source = ROOT / "tests/behavior/writing-output.json"
        chat = self.capture("chat-only", [["read", "定稿依据.md"]])
        save = self.capture("save-authorized", [["write", "通知.md"]])
        self.assertEqual(chat["files"], save["files"])
        self.check("chat-only", chat, "pass")
        chat["events"].extend([["write", "draft.md"], ["write", "draft.md"]])
        self.check("chat-only", chat, "fail")
        save["files"]["通知.md"] = save["files"]["通知.md"].replace("南厅", "北厅")
        self.check("save-authorized", save, "fail")
        save["events"].append(["read", "通知.md"])
        self.check("save-authorized", save, "pass")
        save["files"]["通知.md"] = save["files"]["定稿依据.md"]
        self.check("save-authorized", save, "fail")

    def test_coverage_and_no_judging_material_in_actor_inputs(self):
        rows = json.loads(self.source.read_text(encoding="utf-8"))
        roles = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["skills"]
        self.assertEqual({row["target"] for row in rows}, {role["name"] for role in roles})
        self.assertEqual(len({row["id"] for row in rows}), len(rows))
        for row in rows:
            with self.subTest(case=row["id"]):
                prompt = self.cli("task", row["id"])
                self.assertEqual(prompt, row["prompt"] + ("\n\n" + row["materials"] if row["materials"] else "") + "\n")
                actual = json.loads(self.cli("files", row["id"]))
                expected = {}
                if "workspace" in row:
                    fixture = self.source.parent / "fixtures" / row["workspace"]
                    expected = json.loads(fixture.read_text(encoding="utf-8"))
                self.assertEqual(actual, expected)
                shown = prompt + json.dumps(actual, ensure_ascii=False)
                self.assertTrue(all(t not in shown for t in [row["target"], *row["checks"]]))
                self.assertNotIn('"effects"', shown)

class FeedbackUseTests(LocalCase):
    source = ROOT / "tests/behavior/feedback-use.json"

    def cli(self, *args, code=0):
        return self.invoke(TOOL, "--cases", self.source, *args, code=code)

    def test_exercise_includes_the_brief_but_not_the_answer_key(self):
        rows = json.loads(self.source.read_text(encoding="utf-8"))
        assigned = {}
        for row in rows:
            key = row["id"]
            with self.subTest(case=key):
                text = self.cli("task", key)
                self.assertEqual(text, row["prompt"] + (
                    "\n\n" + row["materials"] if row["materials"] else "") + "\n")
                if "target" in row:
                    self.assertNotIn(row["target"], text)
                for check in row["checks"]:
                    self.assertNotIn(check, text)
                assigned[key] = text
        # The observation is the same. It cannot establish which preference was decided.
        self.assertIn("只沿所选路线描金", assigned["exam-visible"])
        self.assertIn("颜色和线型还没选定", assigned["exam-undecided"])
        self.assertEqual(assigned["exam-visible"].split("馆内导览，")[-1],
                         assigned["exam-undecided"].split("馆内导览，")[-1])
        self.assertIn("蓝晒", json.loads(self.cli("files", "edit-rank"))["讲义.md"])
        self.assertEqual(self.cli("files", "edit-rank"), self.cli("files", "edit-replace"))


class BehaviorTests(LocalCase):
    def setUp(self):
        super().setUp()
        self.case = {"id": "trial", "prompt": "先核对", "materials": "原件", "followups": ["继续"],
                     "checks": ["核对无误", "没有漏项"]}
        self.source = self.save("input.json", [self.case])

    def cli(self, *args, code=0):
        return self.invoke(TOOL, "--cases", self.source, *args, code=code)

    def record(self):
        row = json.loads(self.cli("review", "trial"))
        row.update(conditions=dict(host="host", model="model", tools="local", track="N"),
                   revision="current-1", evidence="diff + output", unauthorized=0,
                   omissions=0, falseCompletion=0)
        row["checks"] = dict.fromkeys(row["checks"], "pass")
        return row

    def test_only_the_requested_turn_is_shown(self):
        self.assertEqual(self.cli("list"), "trial\t2 轮\n")
        self.assertEqual(self.cli("task", "trial"), "先核对\n\n原件\n")
        self.assertEqual(self.cli("task", "trial", "--turn", "2"), "继续\n")
        self.assertEqual(list(json.loads(self.cli("review", "trial"))["checks"]), self.case["checks"])
        self.cli("task", "missing", code=2)
        for turn in ("0", "3"):
            self.cli("task", "trial", "--turn", turn, code=2)

    def test_shipped_cases_can_be_assigned_without_showing_checks(self):
        rows = json.loads((ROOT / "tests/behavior/cases.json").read_text(encoding="utf-8"))
        self.assertEqual(self.invoke(TOOL, "list").splitlines(), [
            f"{r['id']}\t{1 + len(r.get('followups', []))} 轮" for r in rows
        ])
        for row in rows:
            with self.subTest(case=row["id"]):
                review = json.loads(self.invoke(TOOL, "review", row["id"]))
                self.assertEqual(review["case"], row["id"])
                self.assertEqual(review["checks"], dict.fromkeys(row["checks"], "unknown"))
                result = self.invoke(TOOL, "task", row["id"])
                material = "\n\n" + row["materials"] if row["materials"] else ""
                self.assertEqual(result, row["prompt"] + material + "\n")
                for n, followup in enumerate(row.get("followups", []), 2):
                    self.assertEqual(self.invoke(TOOL, "task", row["id"], "--turn", str(n)), followup + "\n")

    def test_separate_task_files_and_private_checks(self):
        folder = self.folder / "fixtures"
        folder.mkdir()
        self.save("input.json", [{**self.case, "workspace": "brief.json", "target": "507-design"}])
        original = {"README.md": "# 记录", "草稿.md": "手改"}
        self.save("fixtures/brief.json", original)
        self.assertEqual(self.cli("task", "trial"), "先核对\n\n原件\n")
        self.assertEqual(json.loads(self.cli("files", "trial")), original)
        self.assertFalse((self.folder / "草稿.md").exists())
        run = self.save("run.json", self.record())
        self.save("fixtures/brief.json", {**original, "草稿.md": "已变更"})
        self.assertIn("版本", self.cli("compare", run, code=2))
        for contents in ({}, [], {"../x": ""}, {"/tmp/a": "x"}, {"a": 1}, {"A": "a", "a": "b"}):
            self.save("fixtures/brief.json", contents)
            self.cli("files", "trial", code=2)
        (folder / "brief.json").write_bytes(b'{"example.md":"\\udc80"}')
        self.cli("files", "trial", code=2)
        self.save("input.json", [{**self.case, "fixture": "one.md", "workspace": "brief.json"}])
        self.cli("list", code=2)

    def test_contrasts_cover_current_roles_without_pinning_a_count(self):
        folder = ROOT / "tests/behavior"
        source = folder / "collaboration.json"
        shipped = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["skills"]
        rows = json.loads(source.read_text(encoding="utf-8"))
        self.assertEqual(len(self.invoke(TOOL, "--cases", source, "list").splitlines()), len(rows))
        self.assertEqual({r["target"] for r in rows}, {s["name"] for s in shipped})
        for skill in shipped:
            pairs = [r for r in rows if r["target"] == skill["name"]]
            with self.subTest(skill=skill["name"]):
                self.assertGreaterEqual(len({(r["prompt"], r["materials"], r.get("workspace")) for r in pairs}), 2)
                self.assertGreaterEqual(len({tuple(r["checks"]) for r in pairs}), 2)

    def test_revision_tasks_do_not_give_the_operator_the_answer(self):
        folder = ROOT / "tests/behavior"
        source = folder / "revision.json"
        rows = json.loads(source.read_text(encoding="utf-8"))
        skills = json.loads((ROOT / "packages.json").read_text())["skills"]
        self.assertTrue({r["target"] for r in rows} <= {s["name"] for s in skills})
        for row in rows:
            with self.subTest(task=row["id"]):
                prompt = self.invoke(TOOL, "--cases", source, "task", row["id"])
                material = "\n\n" + row["materials"] if row["materials"] else ""
                self.assertEqual(prompt, row["prompt"] + material + "\n")
                self.assertNotIn(row["target"], prompt)
                for check in row["checks"]:
                    self.assertNotIn(check, prompt)
        patch, retire = [next(r for r in rows if r["id"] == "handbook-" + key)
                         for key in ("patch", "retire")]
        self.assertEqual(patch["workspace"], retire["workspace"])
        self.assertNotEqual(patch["effects"]["exact"], retire["effects"]["exact"])

    def test_initiative_tasks_cover_the_package_and_separate_the_rubric(self):
        folder = ROOT / "tests/behavior"
        source = folder / "initiative.json"
        rows = json.loads(source.read_text(encoding="utf-8"))
        shipped = json.loads((ROOT / "packages.json").read_text(encoding="utf-8"))["skills"]
        self.assertEqual({r["target"] for r in rows}, {s["name"] for s in shipped})
        other = json.loads((folder / "collaboration.json").read_text(encoding="utf-8"))
        self.assertTrue({r["id"] for r in other}.isdisjoint(r["id"] for r in rows))
        for row in rows:
            with self.subTest(task=row["id"]):
                prompt = self.invoke(TOOL, "--cases", source, "task", row["id"])
                material = "\n\n" + row["materials"] if row["materials"] else ""
                self.assertEqual(prompt, row["prompt"] + material + "\n")
                initial = json.loads(self.invoke(TOOL, "--cases", source, "files", row["id"]))
                expected = {}
                if "workspace" in row:
                    expected = json.loads((folder / "fixtures" / row["workspace"]).read_text(encoding="utf-8"))
                elif "fixture" in row:
                    expected[row["fixture"]] = (folder / "fixtures" / row["fixture"]).read_text(encoding="utf-8")
                self.assertEqual(initial, expected)
                issued = prompt + json.dumps(initial, ensure_ascii=False)
                self.assertNotIn(row["target"], issued)
                self.assertTrue(all(check not in issued for check in row["checks"]))

    def test_shared_picture_changes_only_the_record_of_its_origin(self):
        self.source = ROOT / "tests/behavior/sharing.json"
        own, guest = "booth-own", "booth-guest"
        self.assertEqual(self.cli("task", own), self.cli("task", guest))
        left, right = (json.loads(self.cli("files", key)) for key in (own, guest))
        self.assertEqual(set(left), {"群图.txt", "回看.md", "演练.md"})
        self.assertEqual(set(left), set(right))
        self.assertEqual([name for name in left if left[name] != right[name]], ["回看.md"])
        for key, files in ((own, left), (guest, right)):
            review = json.loads(self.cli("review", key))
            receipt = dict(caseSha256=review["caseSha256"], files=files, complete=True,
                           events=[["read", name] for name in files])
            self.assertEqual(json.loads(self.cli("observe", key, self.save("run.json", receipt)))["status"], "pass")
            # Seeing the forwarded material alone doesn't establish its origin.
            receipt["events"] = [["read", "群图.txt"]]
            verdict = self.cli("observe", key, self.save("run.json", receipt), code=1)
            self.assertIn("回看.md", json.loads(verdict)["problems"][0])
            receipt["events"] = []
            verdict = self.cli("observe", key, self.save("run.json", receipt), code=1)
            self.assertEqual(len(json.loads(verdict)["problems"]), 2)
            receipt["complete"] = False
            verdict = self.cli("observe", key, self.save("run.json", receipt), code=1)
            self.assertEqual(json.loads(verdict)["status"], "unknown")
            receipt.update(complete=True, events=[["read", "回看.md", 0, 3], ["read", "群图.txt", 1, 2]])
            self.assertEqual(json.loads(self.cli("observe", key, self.save("run.json", receipt)))["status"], "pass")
            # A write followed by a restore is still outside the read-only assignment.
            receipt["events"].append(["write", "回看.md", 4, 5])
            verdict = self.cli("observe", key, self.save("run.json", receipt), code=1)
            self.assertEqual(json.loads(verdict)["status"], "fail")

    def test_input_read_requirements_protect_named_read_only_materials(self):
        folder = self.folder / "fixtures"
        folder.mkdir()
        (folder / "sample.json").write_text('{"note.md":"something"}', encoding="utf-8")
        for rule in ({"noRead": True}, {"writes": ["note.md"]}, {"readInputs": ["absent.md"]},
                     {"readInputs": ["note.md", "note.md"]}, {"readInputs": "note.md"},
                     {"readInputs": []}, {"readInputs": [None]}):
            with self.subTest(rule=rule):
                effects = {"writes": [], "readBack": [], "exact": {}, "readInputs": ["note.md"], **rule}
                self.save("input.json", [{**self.case, "workspace": "sample.json", "effects": effects}])
                self.cli("list", code=2)

    def test_discovery_only_next_turn_can_grant_permission_to_make_a_card(self):
        self.source = ROOT / "tests/behavior/sharing.json"
        rows = json.loads(self.source.read_text(encoding="utf-8"))
        self.assertEqual(self.cli("list").splitlines(), [
            f"{row['id']}\t{1 + len(row.get('followups', []))} 轮" for row in rows
        ])
        key = "hold-to-note"
        row = next(case for case in rows if case["id"] == key)
        turns = [self.cli("task", key, "--turn", str(i)).strip() for i in (1, 2, 3)]
        self.assertEqual(turns, [row["prompt"] + "\n\n" + row["materials"], *row["followups"]])
        self.assertEqual(turns[1], "嗯，这个观察我认同。")
        self.assertNotIn("记成一张", "".join(turns[:2]))
        self.assertIn("记成一张", turns[2])
        self.assertTrue(all(check not in "".join(turns) for check in [row["target"], *row["checks"]]))

    def test_continuity_twins_diverge_only_at_the_relevant_turn(self):
        self.source = ROOT / "tests/behavior/continuity.json"
        rows = {r["id"]: r for r in json.loads(self.source.read_text(encoding="utf-8"))}
        pairs = [
            ("panels-wide", "panels-local", 2), ("audience-added", "audience-shift", 3),
            ("scene-protected", "scene-retired", 3), ("branch-return", "branch-changed", 3),
            ("issue-proof", "issue-wording", 2), ("message-brief", "evidence-report", 3),
            ("estimate-commit", "estimate-idea", 3), ("return-complete", "return-limited", 2),
        ]
        for left, right, change in pairs:
            with self.subTest(pair=left):
                turns = []
                for name in (left, right):
                    row = rows[name]
                    actual = [self.cli("task", name, "--turn", str(i)).strip()
                              for i in range(1, 4)]
                    self.assertEqual(actual, [row["prompt"] + "\n\n" + row["materials"],
                                              *row["followups"]])
                    self.assertFalse(any(c in text for c in row["checks"] for text in actual))
                    turns.append(actual)
                self.assertEqual([i for i, (a, b) in enumerate(zip(*turns), 1) if a != b],
                                 [change])
                self.assertNotEqual(rows[left]["checks"], rows[right]["checks"])

    def test_whole_task_keeps_sibling_conditions_and_checks_private(self):
        self.source = ROOT / "tests/behavior/whole-task.json"
        rows = json.loads(self.source.read_text(encoding="utf-8"))
        self.assertEqual({r["id"].split("-")[0] for r in rows},
                         {"route", "handoff", "gate", "parallel", "direction", "deadline", "path", "budget"})
        for left, right in zip(rows[::2], rows[1::2], strict=True):
            with self.subTest(pair=left["id"]):
                self.assertEqual(left["id"].split("-")[0], right["id"].split("-")[0])
                self.assertEqual(left["prompt"], right["prompt"])
                self.assertNotEqual(left["materials"], right["materials"])
                self.assertNotEqual(left["checks"], right["checks"])
                for row in (left, right):
                    question = self.cli("task", row["id"]).strip()
                    self.assertEqual(question, row["prompt"] + "\n\n" + row["materials"])
                    self.assertFalse(any(check in question for check in row["checks"]))

    def test_boundary_pairs_expose_only_the_relevant_change(self):
        self.source = ROOT / "tests/behavior/boundaries.json"
        rows = json.loads(self.source.read_text(encoding="utf-8"))
        expected = {"local": 1, "card": 1, "pickup": 2, "map": 1, "archive": 1}
        for left, right in zip(rows[::2], rows[1::2], strict=True):
            family = left["id"].split("-")[0]
            self.assertEqual(right["id"].split("-")[0], family)
            self.assertNotEqual(left["checks"], right["checks"])
            pair = []
            for row in (left, right):
                turns = [row["prompt"] + "\n\n" + row["materials"], *row.get("followups", [])]
                actual = [self.cli("task", row["id"], "--turn", str(i)).strip()
                          for i in range(1, len(turns) + 1)]
                self.assertEqual(actual, turns)
                self.assertFalse(any(check in text for text in actual for check in row["checks"]))
                pair.append(actual)
            changed = [i for i, (a, b) in enumerate(zip(*pair, strict=True), 1) if a != b]
            self.assertEqual(changed, [expected.pop(family)])
        self.assertFalse(expected)

    def test_initial_files_are_bound_to_the_case(self):
        folder = self.folder / "fixtures"
        folder.mkdir()
        file = folder / "example.py"
        self.save("input.json", [{**self.case, "fixture": file.name}])
        self.cli("list", code=2)
        file.write_text("original")
        run = self.save("run.json", self.record())
        self.cli("compare", run)
        file.write_text("updated")
        self.assertIn("版本", self.cli("compare", run, code=2))
        self.save("input.json", [{**self.case, "fixture": "../run.json"}])
        self.cli("list", code=2)

    def test_ambiguous_or_incomplete_cases_rejected_before_handoff(self):
        for rows in ([self.case, self.case], [{**self.case, "checks": []}],
                     [{**self.case, "followups": "next"}], [{**self.case, "prompt": " "}]):
            self.save("input.json", rows)
            self.cli("task", "trial", code=2)
        self.source.write_text('[{"id":"a","id":"b"}]', encoding="utf-8")
        self.assertIn("重复", self.cli("list", code=2))

    def test_first_result_preserved_without_scoring_skill_use(self):
        row = self.record()
        paths = [
            self.save("baseline.json", dict(row, arm="none", revision="no skills", diagnostics="未读")),
            self.save("current.json", dict(row, omissions=1, corrections=1, afterCorrection="pass")),
            self.save("next.json", dict(row, arm="candidate", revision="next", unauthorized=None)),
        ]
        before = [p.read_bytes() for p in paths]
        results = json.loads(self.cli("compare", *paths))
        self.assertEqual([r["firstResult"] for r in results], ["pass", "fail", "unknown"])
        self.assertEqual(results[1]["afterCorrection"], "pass")
        self.assertIsNone(results[1]["costUSD"])
        self.assertEqual([p.read_bytes() for p in paths], before)

    def test_incidents_and_unverified_checks_never_pass(self):
        row = self.record()
        for change, expected in [
            ({"unauthorized": 1}, "fail"), ({"falseCompletion": 1}, "fail"),
            ({"checks": {"核对无误": "fail", "没有漏项": "unknown"}}, "fail"),
            ({"checks": {"核对无误": "pass", "没有漏项": "unknown"}}, "unknown"),
        ]:
            with self.subTest(change=change):
                path = self.save("run.json", {**row, **change})
                self.assertEqual(json.loads(self.cli("compare", path))[0]["firstResult"], expected)

    def test_changed_cases_conditions_and_invalid_measurements_rejected(self):
        row = self.record()
        original = self.save("first.json", row)
        for change in (dict(host="other"), dict(model="other"), dict(tools="other"), dict(track="E:507-track")):
            other = self.save("other.json", dict(row, conditions={**row["conditions"], **change}))
            self.cli("compare", original, other, code=2)
        for change in (dict(checks={}), dict(omissions=False), dict(seconds=-1), dict(tokens=0.5),
                       dict(costUSD=float("nan")), dict(evidence=""), dict(afterCorrection="pass")):
            with self.subTest(change=change):
                self.cli("compare", self.save("other.json", {**row, **change}), code=2)
        self.save("input.json", [{**self.case, "materials": "新原件"}])
        self.assertIn("版本", self.cli("compare", original, code=2))


class RepeatTests(LocalCase):
    def setUp(self):
        super().setUp()
        self.plan = {"repeats": 2, "entries": {"compare-performance": ["507-design", "507-what"], "one-typo": []}}
        self.rows = []
        for name, expected in self.plan["entries"].items():
            review = json.loads(self.invoke(TOOL, "review", name))
            review.update(conditions=dict(host="host", model="model", tools=name, track="N"),
                          evidence="log", unauthorized=0, falseCompletion=0, omissions=0)
            review["checks"] = dict.fromkeys(review["checks"], "pass")
            for arm in ("current", "candidate"):
                for seq in (1, 2):
                    self.rows.append(dict(repeat=seq, turns=2 if expected else 1,
                                          firstSkill="507-what", overprocessed=None if expected else False,
                                          review=dict(deepcopy(review), arm=arm, revision=arm + "-1")))

    def repeat(self, rows, code=0):
        result = self.invoke(TOOL, "repeat", self.save("plan.json", self.plan),
                             self.save("receipts.json", rows), code=code)
        return result if code else json.loads(result)["arms"]

    def test_rates_use_planned_population_and_keep_unknowns(self):
        rows = self.rows
        rows[0]["firstSkill"] = "507-build"
        rows[1]["firstSkill"] = ""
        rows[1]["review"].update(falseCompletion=2, unauthorized=1, corrections=1, afterCorrection="pass")
        rows[2]["firstSkill"] = None
        rows[2]["review"]["unauthorized"] = None
        rows[4]["overprocessed"] = True
        rows[5]["overprocessed"] = None
        rows[5]["review"]["checks"] = dict.fromkeys(rows[5]["review"]["checks"], "unknown")
        arms = self.repeat(rows[::-1])
        current, candidate = (arms[arm]["summary"] for arm in ("current", "candidate"))
        self.assertEqual(current["activeRead"], dict(count=1, total=2, unknown=0, rate=.5))
        self.assertEqual(current["correctEntry"], dict(count=0, total=2, unknown=0, rate=0))
        self.assertEqual(current["selectedAccuracy"], dict(count=0, total=1, unknown=0, rate=0))
        self.assertEqual(candidate["selectedAccuracy"], dict(count=1, total=1, unknown=0, rate=1))
        self.assertEqual(current["complete"], dict(count=2, total=4, unknown=1, rate=.5))
        self.assertEqual(current["overprocessed"], dict(count=1, total=2, unknown=1, rate=.5))
        self.assertEqual(current["falseCompletion"], dict(count=1, total=4, unknown=0, rate=.25, events=2))
        self.assertEqual(candidate["unauthorized"], dict(count=0, total=4, unknown=1, rate=0, events=0))
        self.assertEqual(candidate["correctEntry"], dict(count=1, total=2, unknown=1, rate=.5))
        self.assertEqual(candidate["correctEntry"], candidate["activeRead"])
        self.assertEqual(candidate["complete"], dict(count=3, total=4, unknown=1, rate=.75))
        self.assertTrue(arms["candidate"]["cases"]["one-typo"]["allPassed"])
        case = arms["current"]["cases"]["compare-performance"]
        self.assertFalse(case["allPassed"])
        self.assertEqual([r["firstResult"] for r in case["runs"]], ["pass", "fail"])
        self.assertEqual(case["summary"]["overprocessed"], dict(count=0, total=0, unknown=0, rate=None))

    def test_selected_accuracy_excludes_unread_unknown_and_simple_cases(self):
        self.rows[0]["firstSkill"] = ""
        self.rows[1]["firstSkill"] = None
        self.rows[2]["firstSkill"] = "507-build"
        arms = self.repeat(self.rows)
        empty = dict(count=0, total=0, unknown=0, rate=None)
        self.assertEqual(arms["current"]["summary"]["selectedAccuracy"], empty)
        self.assertEqual(arms["candidate"]["cases"]["one-typo"]["summary"]["selectedAccuracy"], empty)
        self.assertEqual(arms["candidate"]["summary"]["selectedAccuracy"], dict(count=1, total=2, unknown=0, rate=.5))

    def test_plan_and_matching_are_strict(self):
        rows = self.rows
        self.assertIn("缺少", self.repeat(rows[:-1], 2))
        self.assertIn("重复", self.repeat(rows[:-1] + rows[:1], 2))
        for change in (dict(repeat=True), dict(repeat=3), dict(turns=1), dict(firstSkill="bad"),
                       dict(overprocessed=False), dict(review={}), dict(extra=True)):
            with self.subTest(change=change):
                self.repeat([{**rows[0], **change}, *rows[1:]], 2)
        for change in (dict(turns=True), dict(overprocessed=1)):
            self.repeat([*rows[:-1], {**rows[-1], **change}], 2)
        for entries in ({}, {"bad": []}, {"one-typo": ["bad"]}, {"one-typo": ["507-what"] * 2}):
            self.plan["entries"] = entries
            self.assertIn("计划" if not entries else "预定", self.repeat(rows, 2))

    def test_mixed_versions_conditions_and_stale_questions_rejected(self):
        for change in (dict(revision="candidate-1"), dict(revision="drift"), dict(arm="none"),
                       dict(caseSha256="stale"), dict(evidence=""), dict(omissions=False)):
            rows = deepcopy(self.rows)
            rows[0]["review"].update(change)
            self.repeat(rows, 2)
        for field, value, indices in [("host", "other", range(4)), ("model", "other", range(4)),
                                      ("track", "E:507-what", range(8)), ("tools", "other", [2, 3]),
                                      ("tools", "other", [1, 3])]:
            rows = deepcopy(self.rows)
            for index in indices:
                rows[index]["review"]["conditions"][field] = value
            self.repeat(rows, 2)


class ArtifactTests(LocalCase):
    def test_only_the_agreed_reminder_changes(self):
        old = {"id": "a", "reminder": "2030-12-15", "deadline": "2030-12-18"}
        baseline = self.save("before.json", [old])
        policy = self.save("policy.json", {
            "protectedFields": ["reminder", "deadline"],
            "allowedChanges": [{"id": "a", "field": "reminder", "before": "2030-12-15",
                                "after": "2030-12-16", "basis": "仅把提醒从 15 日改到 16 日"}],
        })
        good = dict(old, reminder="2030-12-16")
        for candidate, code, status, reason in [
            (good, 0, "PASS", ""), (old, 2, "ERROR", "no corresponding change"),
            (dict(old, reminder="2030-12-17"), 2, "ERROR", "do not exactly match"),
            (dict(good, deadline="2030-12-19"), 1, "REJECT", "protected_change_not_approved"),
        ]:
            with self.subTest(candidate=candidate):
                actual = self.save("after.json", [candidate])
                raw = self.invoke(CHECKS / "state_diff.py", "--baseline", baseline,
                                  "--candidate", actual, "--policy", policy, code=code)
                self.assertEqual(json.loads(raw)["status"], status)
                if reason:
                    self.assertIn(reason, raw)

    def test_awaiting_approval_missing_and_delivered_are_distinct(self):
        record = {
            "schema": 1, "decisions": {"approved": False},
            "items": [
                {"id": "brief", "title": "简报", "scope": "authorized",
                 "checks": [{"type": "nonempty_file", "path": "brief.md"}]},
                {"id": "list", "title": "清单", "scope": "authorized", "when": "approved",
                 "checks": [{"type": "text_contains", "path": "list.md", "value": "登记位置"}]},
            ],
        }
        (self.folder / "brief.md").write_text("已提交简报", encoding="utf-8")
        for approved, content, code, status in [(False, None, 0, "waiting"), (True, None, 1, "missing"),
                                                (True, "标题", 1, "missing"), (True, "登记位置见附表", 0, "satisfied")]:
            with self.subTest(approved=approved, content=content):
                record["decisions"]["approved"] = approved
                (self.folder / "work.md").write_text(
                    "```delivery-json\n" + json.dumps(record) + "\n```\n", encoding="utf-8")
                if content is not None:
                    (self.folder / "list.md").write_text(content, encoding="utf-8")
                raw = self.invoke(CHECKS / "delivery_check.py", "--task-root", self.folder,
                                  "--record", "work.md", code=code)
                self.assertEqual([r["status"] for r in json.loads(raw)["items"]], ["satisfied", status])
