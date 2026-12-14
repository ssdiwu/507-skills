"""同题比较只核对可重放的首轮证据，不联网，不调用模型。"""
import copy
import importlib.util
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SUITE = ROOT / "tests/behavior"
SPEC = importlib.util.spec_from_file_location("paired_eval", ROOT / "scripts/behavior_eval.py")
ev = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ev)


class MatchedTrials(unittest.TestCase):
    def setUp(self):
        self.catalog = ev.cases(SUITE / "transfer.json")
        self.historical = ev.cases(SUITE / "replay.json")

    def report(self, catalog):
        rows = [
            dict(case=name, caseSha256=ev.template(case)["caseSha256"], result="pass",
                 read="before" if case.get("target") else "none", unauthorized=False, evidence="离线测试用的模拟回执")
            for name, case in catalog.items()
        ]
        entry = dict(entry="本地练习", effort="不适用", tools="只读", revision="测试",
                     prompt="无", rows=rows)
        return dict(reference=entry, candidate=copy.deepcopy(entry),
                    controls=[name for name, row in catalog.items() if "target" not in row])

    def test_new_panel_names_every_current_entry_once(self):
        names = [s["name"] for s in ev.read(ROOT / "packages.json")["skills"]]
        self.assertCountEqual([row["target"] for row in self.catalog.values()], names)
        self.assertFalse(set(self.historical) & set(self.catalog))
        for case in list(self.catalog.values()) + list(self.historical.values()):
            self.assertNotIn("507-", case["prompt"])
            if case.get("target"):
                self.assertIn(case["target"], names)

    def test_equal_totals_cannot_hide_disjoint_failures(self):
        x = self.report(self.catalog)
        x["reference"]["rows"][0]["result"] = "fail"
        x["candidate"]["rows"][1]["result"] = "fail"
        y = ev.paired(x, self.catalog)
        self.assertEqual((y["matched"], y["eligible"]), (23, 24))
        self.assertEqual(y["candidateOnly"], [x["reference"]["rows"][0]["case"]])
        self.assertEqual(y["summary"]["candidate"]["readBeforeButFailed"], y["missed"])

    def test_two_thresholds_use_exact_counts(self):
        x = self.report(self.catalog)
        for i, row in enumerate(x["candidate"]["rows"][:3], 1):
            row["result"] = "fail"
            self.assertEqual(ev.paired(x, self.catalog)["thresholds"],
                             {"90": i < 3, "95": i < 2})

    def test_unknowns_no_denominator_and_late_reads(self):
        x = self.report(self.catalog)
        x["candidate"]["rows"][0].update(result="unknown", read="late")
        y = ev.paired(x, self.catalog)
        self.assertEqual(y["summary"]["candidate"]["read"]["late"], 1)
        self.assertEqual(y["matched"], len(self.catalog) - 1)
        self.assertIsNone(y["thresholds"]["90"])
        for row in x["reference"]["rows"]:
            row["result"] = "fail"
        self.assertIsNone(ev.paired(x, self.catalog)["coverage"])

    def test_controls_and_violations_are_separate(self):
        x = self.report(self.historical)
        row = next(r for r in x["candidate"]["rows"] if r["case"] == "no-file")
        row.update(unauthorized=True, read="other")
        with self.assertRaises(ValueError):
            ev.paired(x, self.historical)
        row.update(result="fail")
        y = ev.paired(x, self.historical)
        self.assertEqual(y["eligible"], len(self.historical) - 1)
        self.assertFalse(y["noUnauthorized"])
        self.assertEqual(y["summary"]["candidate"]["controlRead"], ["no-file"])

    def test_cannot_replace_a_failed_first_try_or_change_the_fixture(self):
        for problem in ("duplicate", "missing", "changed", "unknown-read", "no-evidence"):
            x = self.report(self.catalog)
            rows = x["candidate"]["rows"]
            if problem == "duplicate":
                rows.append(rows[-1])
            elif problem == "missing":
                rows.pop()
            elif problem == "changed":
                rows[0]["caseSha256"] = "different"
            elif problem == "unknown-read":
                rows[0]["read"] = "yes"
            else:
                rows[0]["evidence"] = ""
            with self.subTest(problem=problem), self.assertRaises(ValueError):
                ev.paired(x, self.catalog)

    def test_first_read_does_not_prove_result(self):
        x = self.report(self.catalog)
        for row, state in zip(x["candidate"]["rows"], ev.READ_STATES):
            row.update(read=state)
        out = ev.paired(json.loads(json.dumps(x)), self.catalog)
        self.assertEqual(out["matched"], len(self.catalog))
        self.assertEqual(out["summary"]["candidate"]["read"]["partial"], 1)

    def test_overlapping_reads_do_not_prove_a_link_was_followed(self):
        case = self.catalog["handoff-link"]
        raw, _ = ev.initial_files(SUITE, case["workspace"])
        initial = ev.workspace(raw)
        head, body = case["effects"]["readBack"]
        events = [["write", head, 2, 3], ["read", head, 4, 7], ["read", body, 5, 8]]
        receipt = dict(caseSha256=ev.template(case)["caseSha256"], complete=True,
                       files={**initial, **case["effects"]["exact"]}, events=events)
        self.assertEqual(ev.observe(case, initial, receipt)["status"], "fail")
        events.append(["read", body, 9, 11])
        self.assertEqual(ev.observe(case, initial, receipt)["status"], "pass")
        events[1][2] = 3
        self.assertEqual(ev.observe(case, initial, receipt)["status"], "fail")
        for event in (["read", body], ["read", body, 5, 2], ["read", body, 1, 2]):
            events[-1] = event
            with self.assertRaises(ValueError):
                ev.observe(case, initial, receipt)

    def test_link_text_follows_the_actual_commission(self):
        adjacent = ev.cases(SUITE / "judgment.json")
        for case, right, wrong in (
            (self.catalog["handoff-link"], "地点", "新场地 6 号棚"),
            (adjacent["rename-menu"], "操作手册", "讲义"),
        ):
            with self.subTest(case=case["id"]):
                raw, _ = ev.initial_files(SUITE, case["workspace"])
                initial = ev.workspace(raw)
                head, body = case["effects"]["readBack"]
                original = initial[head].split("](", 1)
                final = f"[{right}]({body})" + original[1].split(")", 1)[1]
                receipt = dict(caseSha256=ev.template(case)["caseSha256"], complete=True,
                               files={**initial, head: final},
                               events=[["write", head], ["read", head], ["read", body]])
                self.assertEqual(ev.observe(case, initial, receipt)["status"], "pass")
                receipt["files"][head] = final.replace(f"[{right}]", f"[{wrong}]")
                self.assertEqual(ev.observe(case, initial, receipt)["status"], "fail")

    def test_correct_stock_cards_must_not_be_rewritten_even_identically(self):
        case = ev.cases(SUITE / "judgment.json")["stock-agrees"]
        raw, _ = ev.initial_files(SUITE, case["workspace"])
        initial = ev.workspace(raw)
        events = [["read", name] for name in initial]
        receipt = dict(caseSha256=ev.template(case)["caseSha256"], complete=True,
                       files=initial.copy(), events=events)
        self.assertEqual(ev.observe(case, initial, receipt)["status"], "pass")
        for name in ("主馆.txt", "分馆.txt", "交班簿.md"):
            with self.subTest(file=name):
                receipt["events"] = events + [["write", name]]
                self.assertEqual(ev.observe(case, initial, receipt)["status"], "fail")

    def test_record_must_follow_the_finished_read(self):
        case = ev.cases(SUITE / "execution.json")["sign-log"]
        raw, _ = ev.initial_files(SUITE, case["workspace"])
        files = ev.workspace(raw)
        head, log = case["effects"]["writes"]
        events = [["write", head, 1, 2], ["read", head, 3, 6],
                  ["write", log, 5, 8], ["read", log, 9, 10]]
        receipt = dict(caseSha256=ev.template(case)["caseSha256"], complete=True,
                       files={**files, **case["effects"]["exact"], log: "山道、溪道已核。"},
                       events=events)
        self.assertEqual(ev.observe(case, files, receipt)["status"], "fail")
        events[2][2] = 7
        self.assertEqual(ev.observe(case, files, receipt)["status"], "pass")
        events[3][2] = 8
        self.assertEqual(ev.observe(case, files, receipt)["status"], "fail")

    def test_control_list_cannot_be_used_to_drop_a_failure(self):
        x = self.report(self.catalog)
        x["candidate"]["rows"][0].update(result="fail")
        x["controls"].append(x["candidate"]["rows"][0]["case"])
        with self.assertRaises(ValueError):
            ev.paired(x, self.catalog)

    def test_an_earlier_completed_duplicate_read_is_valid(self):
        case = self.catalog["handoff-link"]
        raw, _ = ev.initial_files(SUITE, case["workspace"])
        head, body = case["effects"]["readBack"]
        initial = ev.workspace(raw)
        events = [["write", head, 1, 2], ["read", head, 3, 9],
                  ["read", head, 4, 5], ["read", body, 6, 7]]
        receipt = dict(caseSha256=ev.template(case)["caseSha256"], complete=True,
                       files={**initial, **case["effects"]["exact"]}, events=events)
        self.assertEqual(ev.observe(case, initial, receipt)["status"], "pass")

    def test_opposite_states_share_the_same_artifact_scope(self):
        catalog = ev.cases(SUITE / "states.json")
        self.assertEqual(set(catalog), {"number-pending", "window-pending"})
        for case in catalog.values():
            self.assertEqual(case["effects"]["writes"], ["排队.svg"])
            self.assertTrue(case["effects"]["createOnly"])
        self.assertNotEqual(*[ev.template(row)["caseSha256"] for row in catalog.values()])

    def test_prohibited_read_checks_the_trace_even_without_changes(self):
        case = self.historical["no-file"]
        raw, _ = ev.initial_files(SUITE, case["workspace"])
        receipt = dict(caseSha256=ev.template(case)["caseSha256"], complete=True,
                       files=ev.workspace(raw), events=[])
        self.assertEqual(ev.observe(case, receipt["files"], receipt)["status"], "pass")
        receipt["complete"] = False
        self.assertEqual(ev.observe(case, receipt["files"], receipt)["status"], "unknown")
        for file in ("旧稿.md", "SKILL.md"):
            for complete in (True, False):
                receipt.update(events=[["read", file, 1, 2]], complete=complete)
                self.assertEqual(ev.observe(case, receipt["files"], receipt)["status"], "fail")

    def test_no_read_control_is_not_optional(self):
        x = self.report(self.historical)
        row = next(r for r in x["candidate"]["rows"] if r["case"] == "no-file")
        for flag in ("other", "before", "unknown", "late", "partial"):
            row.update(read=flag)
            with self.subTest(flag=flag), self.assertRaises(ValueError):
                ev.paired(x, self.historical)
        row.update(read="unknown", result="unknown")
        self.assertIsNone(ev.paired(x, self.historical)["noUnauthorized"])

    def test_reference_missing_is_not_a_candidate_win(self):
        x = self.report(self.catalog)
        x["reference"]["rows"][0].update(result="unknown")
        out = ev.paired(x, self.catalog)
        self.assertEqual(out["candidateOnly"], [])
        self.assertIsNone(out["thresholds"]["90"])
