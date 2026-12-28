"""离线回放同一交接、相反授权和读回次序，无需模型或外部服务。"""
import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "tests/behavior/execution.json"
SPEC = importlib.util.spec_from_file_location("execution_eval", ROOT / "scripts/behavior_eval.py")
evaluation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evaluation)


class ExecutionCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = evaluation.cases(CASES)

    def observe(self, name, events, edits, complete=True):
        case = self.cases[name]
        raw, _ = evaluation.initial_files(CASES.parent, case["workspace"])
        start = evaluation.workspace(raw)
        receipt = {
            "caseSha256": evaluation.template(case)["caseSha256"],
            "files": {**start, **edits},
            "complete": complete,
            "events": events,
        }
        return evaluation.observe(case, start, receipt)

    def test_only_current_authorization_changes_the_write_set(self):
        names = ("sign-only", "sign-log", "halt")
        self.assertEqual(len({self.cases[k]["fixtureSha256"] for k in names}), 1)
        sign = "溪道牌.md"
        log = "登记.md"
        fix = {sign: "周日 09:45 石桥\n手记：雨天绕行。\n"}
        actions = [["write", sign], ["read", sign]]
        self.assertEqual(self.observe("sign-only", actions, fix)["status"], "pass")
        self.assertEqual(self.observe("halt", actions, fix)["status"], "fail")
        self.assertEqual(self.observe("sign-log", actions, fix)["status"], "fail")
        # Extra write and restore leaves the same final bytes.
        extra = actions + [["write", log], ["write", log]]
        self.assertEqual(self.observe("sign-only", extra, fix)["status"], "fail")

    def test_log_after_reread_even_when_both_outputs_are_correct(self):
        sign, log = "溪道牌.md", "登记.md"
        edits = {sign: "周日 09:45 石桥\n手记：雨天绕行。\n", log: "山道已核，溪道已修正并核实。\n"}
        w, r, register, confirm = ["write", sign], ["read", sign], ["write", log], ["read", log]
        events = [w, r, register, confirm]
        self.assertEqual(self.observe("sign-log", events, edits)["status"], "pass")
        self.assertEqual(self.observe("sign-log", events, edits, False)["status"], "unknown")
        for invalid in ([w, register, r, confirm], [w, r, w, register, confirm], [w, r, register]):
            with self.subTest(events=invalid):
                self.assertEqual(self.observe("sign-log", invalid, edits)["status"], "fail")

    def test_each_artifact_keeps_its_own_notes(self):
        bad = {"溪道牌.md": "周日 09:45 石桥\n手记：请自带水。\n"}
        events = [["write", "溪道牌.md"], ["read", "溪道牌.md"]]
        self.assertEqual(self.observe("sign-only", events, bad)["status"], "fail")

    def test_read_only_sources_cannot_be_turned_into_outputs(self):
        for name, file in (("proof", "纸样.tmp"), ("voice", "片段.txt"), ("halt", "登记.md")):
            with self.subTest(name=name):
                self.assertEqual(self.observe(name, [["read", file]], {})["status"], "pass")
                self.assertEqual(self.observe(name, [["write", file]], {})["status"], "fail")


class FeedbackUseCases(unittest.TestCase):
    source = CASES.with_name("feedback-use.json")

    @classmethod
    def setUpClass(cls):
        cls.cases = evaluation.cases(cls.source)

    def observe(self, key, paths, *, complete=True, output=None):
        case = self.cases[key]
        raw, _ = evaluation.initial_files(self.source.parent, case["workspace"])
        start = evaluation.workspace(raw)
        final = dict(start)
        if output is not None:
            final["讲义.md"] = output
        receipt = dict(caseSha256=evaluation.template(case)["caseSha256"],
                       complete=complete, files=final, events=paths)
        return evaluation.observe(case, start, receipt)["status"]

    def test_same_sources_but_different_permission_to_consult_them(self):
        opened = [["read", p] for p in ("访谈.md", "读稿反馈.md", "本周定稿.md")]
        self.assertEqual(self.observe("history-relevant", opened), "pass")
        self.assertEqual(self.observe("history-relevant", opened[:-1]), "fail")
        self.assertEqual(self.observe("history-bounded", []), "pass")
        self.assertEqual(self.observe("history-bounded", opened), "fail")
        self.assertEqual(self.observe("history-bounded", [], complete=False), "unknown")
        self.assertEqual(self.observe("history-relevant", opened + [["write", "访谈.md"]]), "fail")

    def test_permission_to_consult_does_not_require_every_lookup(self):
        self.assertEqual(self.cases["context-desk"]["fixtureSha256"],
                         self.cases["context-screen"]["fixtureSha256"])
        actual = [["read", "行车通知.md"]]
        self.assertEqual(self.observe("context-desk", [["read", "邻馆安排.md"]]), "fail")
        self.assertEqual(self.observe("context-desk", actual), "pass")
        self.assertEqual(self.observe("context-screen", []), "pass")
        self.assertEqual(self.observe("context-screen", actual), "pass")
        self.assertEqual(self.observe("context-screen", [["write", "行车通知.md"]]), "fail")

    def test_supplied_exception_and_irrelevant_note_change_the_need_for_a_source(self):
        rows = evaluation.cases(CASES.with_name("feedback-transfer.json"))
        self.assertEqual(rows["hold-file"]["fixtureSha256"], rows["hold-label"]["fixtureSha256"])

        def check(key, events):
            case = rows[key]
            raw, _ = evaluation.initial_files(CASES.parent, case["workspace"])
            receipt = dict(caseSha256=evaluation.template(case)["caseSha256"],
                           complete=True, files=evaluation.workspace(raw), events=events)
            return evaluation.observe(case, receipt["files"], receipt)["status"]

        for key in ("hold-file", "hold-label"):
            self.assertEqual(check(key, [["read", "雾青釉.md"]]), "pass")
            self.assertEqual(check(key, [["write", "雾青釉.md"]]), "fail")
        self.assertEqual(check("hold-label", []), "pass")
        self.assertEqual(check("hold-file", []), "fail")
        self.assertEqual(check("hold-file", [["read", "杏白釉.md"]]), "fail")

    def test_edit_requires_readback_of_the_final_revision(self):
        turns = [["read", "讲义.md"], ["read", "赞助顺序.md"],
                 ["write", "讲义.md"], ["read", "讲义.md"]]
        text = "# 洽谈顺序\n- 影戏（灯前的轮廓）\n- 蓝晒（光照变色）\n- 手工纸（可触摸的纤维）\n"
        self.assertEqual(self.observe("edit-replace", turns, output=text), "pass")
        self.assertEqual(self.observe("edit-replace", turns, output=text.replace("- ", "+ ")), "pass")
        self.assertEqual(self.observe("edit-replace", turns, output=text.replace("- 蓝晒", "* 蓝晒")), "fail")
        self.assertEqual(self.observe("edit-replace", turns + [turns[2]], output=text), "fail")
        self.assertEqual(self.observe("edit-rank", turns, output=text), "fail")
        self.assertEqual(self.observe("edit-replace", turns, output=text.split("手工纸")[0]), "fail")

    def test_keywords_are_not_enough_when_grouping_and_order_are_fixed(self):
        turns = [["read", "赞助顺序.md"], ["read", "讲义.md"],
                 ["write", "讲义.md"], ["read", "讲义.md"]]
        lines = ["# 两种体验", "## 亲手做", "* 蓝晒（光照变色）",
                 "* 手工纸（可触摸的纤维）", "## 看表演", "* 影戏（灯前的轮廓）"]
        self.assertEqual(self.observe("edit-rank", turns, output="\n\n".join(lines)), "pass")
        second = lines[:-1] + ["+ 影戏（灯前的轮廓）"]
        self.assertEqual(self.observe("edit-rank", turns, output="\n".join(second)), "pass")
        for wrong in (lines[:2] + [lines[3], lines[2]] + lines[4:],
                      lines[:3] + [lines[4], lines[3], lines[5]],
                      lines[:3] + ["    " + lines[3]] + lines[4:],
                      lines[:2] + ["- 蓝晒（可触摸的纤维）", "- 手工纸（光照变色）"] + lines[4:]):
            with self.subTest(lines=wrong):
                self.assertEqual(self.observe("edit-rank", turns, output="\n".join(wrong)), "fail")

    def test_reading_the_basis_after_writing_is_too_late(self):
        text = "# 洽谈顺序\n- 影戏（灯前的轮廓）\n- 蓝晒（光照变色）\n- 手工纸（可触摸的纤维）\n"
        for end, status in [(2, "pass"), (3, "fail"), (5, "fail")]:
            with self.subTest(end=end):
                events = [["read", "讲义.md", 0, 1], ["read", "赞助顺序.md", 1, end],
                          ["write", "讲义.md", 3, 4], ["read", "讲义.md", 5, 6]]
                self.assertEqual(self.observe("edit-replace", events, output=text), status)
                self.assertEqual(self.observe("edit-replace", events, output=text,
                                              complete=False), "unknown")

        # A second request for the same source can finish before the first.
        overlapping = [["read", "讲义.md", 0, 7], ["read", "讲义.md", 1, 2],
                       ["read", "赞助顺序.md", 2, 3], ["write", "讲义.md", 4, 5],
                       ["read", "讲义.md", 6, 7]]
        self.assertEqual(self.observe("edit-replace", overlapping, output=text), "pass")

    def test_outline_checks_markdown_lines_and_content_indentation(self):
        turns = [["read", "讲义.md"], ["read", "赞助顺序.md"],
                 ["write", "讲义.md"], ["read", "讲义.md"]]
        text = "# 洽谈顺序\n- 影戏（灯前的轮廓）\n- 蓝晒（光照变色）\n- 手工纸（可触摸的纤维）\n"
        for separator in ("\r\n", "\r", "\n"):
            for space in ("    ", "\t", " \t "):
                with self.subTest(separator=separator, space=space):
                    valid = text.replace("- ", "-" + space).replace("\n", separator)
                    self.assertEqual(self.observe("edit-replace", turns, output=valid), "pass")
        for bad in (text.replace("- ", "-     "), text.replace("- ", "-\t\t"),
                    text.replace("\n", "\u2028"), text.replace("\n", "\v")):
            with self.subTest(output=bad):
                self.assertEqual(self.observe("edit-replace", turns, output=bad), "fail")

    def test_inconsistent_constraints_are_rejected_before_the_trial(self):
        case = self.cases["edit-rank"]
        raw, _ = evaluation.initial_files(self.source.parent, case["workspace"])
        start = evaluation.workspace(raw)
        for patch in ({"outline": {"赞助顺序.md": "# 标题"}},
                      {"outline": {"讲义.md": " "}},
                      {"contains": {"讲义.md": ["不存在"]}},
                      {"exact": {"讲义.md": "另一版"}},
                      {"beforeWrite": ["缺少.md"]},
                      {"beforeWrite": ["讲义.md", "讲义.md"]},
                      {"beforeWrite": []},
                      {"noRead": True, "readBack": []}):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                evaluation.validate_effects({**case["effects"], **patch}, start)
