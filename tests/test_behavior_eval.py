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
                result = self.invoke(TOOL, "task", row["id"])
                material = "\n\n" + row["materials"] if row["materials"] else ""
                self.assertEqual(result, row["prompt"] + material + "\n")
                for n, followup in enumerate(row.get("followups", []), 2):
                    self.assertEqual(self.invoke(TOOL, "task", row["id"], "--turn", str(n)), followup + "\n")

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
