#!/usr/bin/env python3

import json
import subprocess
import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'checks'))

from check_prose import analyze, mask_non_prose


class CheckProseTests(unittest.TestCase):
    def test_masks_non_prose_without_changing_positions(self) -> None:
        text = """---
title: 不是事实，而是标题
---
# 不是标题，而是标题
> 不是引语，而是引语
正文从这里开始。
`不是代码，而是代码`
```text
不是代码块，而是代码块
```
[链接](https://example.com/a:b)
"""
        masked = mask_non_prose(text)
        self.assertEqual(len(masked), len(text))
        self.assertNotIn("不是事实", masked)
        self.assertNotIn("不是标题", masked)
        self.assertNotIn("不是引语", masked)
        self.assertNotIn("不是代码", masked)
        self.assertIn("正文从这里开始", masked)

    def test_single_comparison_does_not_trigger_density_warning(self) -> None:
        report = analyze("这不是排版问题，而是材料还不够。后面直接补上真实动作和结果。")
        self.assertNotIn("pivot-density", {finding.code for finding in report.findings})
        self.assertEqual(report.metrics["pivots"], 1)

    def test_clustered_comparisons_trigger_review(self) -> None:
        text = (
            "这不是排版问题，而是材料还不够。"
            "它并非不能工作，而是缺少真实输入。"
            "问题不在于字数，而在于每一段没有新东西。"
        )
        report = analyze(text)
        self.assertIn("pivot-density", {finding.code for finding in report.findings})

    def test_nominalization_is_reported_as_review(self) -> None:
        report = analyze("团队进行了流程优化，随后完成了对材料的整理。")
        self.assertIn("nominalization", {finding.code for finding in report.findings})

    def test_neutral_prose_has_no_findings(self) -> None:
        report = analyze("老周把药分进七个小格。走到门口，他又回来，把星期三那格打开看了一遍。")
        self.assertEqual(report.findings, [])

    def test_masks_markdown_tables_without_changing_positions(self) -> None:
        text = "正文开始。\n\n| 字段 | 说明 |\n| --- | --- |\n| a | 不是事实，而是表格 |\n\n正文结束。"
        masked = mask_non_prose(text)
        self.assertEqual(len(masked), len(text))
        self.assertNotIn("不是事实", masked)
        self.assertIn("正文开始", masked)
        self.assertIn("正文结束", masked)

    def test_dash_density_counts_pairs_and_excludes_ranges(self) -> None:
        unit = "老周每天早上八点开门，先擦柜台再对账，遇到急单就加紧处理，傍晚六点按时盘点库存并核对发货单。" * 14
        text = unit + "2024–2026 年的账目已经结清——这里只看实付金额——其余暂存。此外还有三笔零星退款——也已核销。"
        report = analyze(text)
        self.assertEqual(report.metrics["dashes"], 3)
        self.assertNotIn("dash-density", {f.code for f in report.findings})

    def test_colon_density_excludes_timestamps_labels_and_list_intros(self) -> None:
        unit = "老周每天早上八点开门，先擦柜台再对账，遇到急单就加紧处理，傍晚六点按时盘点库存并核对发货单。" * 14
        text = (
            unit
            + "每天 14:30 定时同步，状态码 status:ok。具体如下：\n"
            + "- **第一步**：核对主表。\n"
            + "- **第二步**：核对明细。\n"
        )
        report = analyze(text)
        self.assertEqual(report.metrics["colons"], 0)
        self.assertNotIn("colon-density", {f.code for f in report.findings})

    def test_nominalization_ignores_concrete_action_and_single_hit(self) -> None:
        report_concrete = analyze("值班同事昨天完成了对账单的核对，确认差异归零。")
        self.assertEqual(report_concrete.metrics["nominalizations"], 0)
        self.assertNotIn("nominalization", {f.code for f in report_concrete.findings})

        report_single = analyze("团队昨天进行了一次流程调整，今天恢复正常。")
        self.assertEqual(report_single.metrics["nominalizations"], 1)
        self.assertNotIn("nominalization", {f.code for f in report_single.findings})

    def test_strong_signals_allows_proposal_terms_and_requires_threshold(self) -> None:
        report_allowed = analyze("先说结论：本次不改全链路，先做局部降本增效。")
        self.assertEqual(report_allowed.metrics["strong_signals"], 0)
        self.assertNotIn("strong-signals", {f.code for f in report_allowed.findings})

        report_flagged = analyze("说白了这就是底层逻辑，值得注意的是不能只靠一套组合拳。")
        findings = {f.code: f for f in report_flagged.findings}
        self.assertIn("strong-signals", findings)
        self.assertEqual(findings["strong-signals"].risk_tier, "A")

    def test_dense_dunhao_enumeration_positive_and_negative(self) -> None:
        neg = analyze("我们核对了时间、地点与人数。随后记录了结果。")
        self.assertNotIn("dense-dunhao-enumeration", {f.code for f in neg.findings})

        pos = analyze(
            "团队需要兼顾效率、速度、规模、成本、体验。"
            "执行时还要平衡安全、稳定、弹性、合规、开放。"
        )
        findings = {f.code: f for f in pos.findings}
        self.assertIn("dense-dunhao-enumeration", findings)
        self.assertEqual(findings["dense-dunhao-enumeration"].risk_tier, "B")

    def test_translationese_shell_positive_and_negative(self) -> None:
        neg = analyze("当水位上升时，水泵会自动启动。")
        self.assertNotIn("translationese-shell", {f.code for f in neg.findings})

        pos = analyze(
            "当面对复杂需求时，我们先拆解边界。"
            "通过引入自动化测试，使得回归周期明显缩短。"
        )
        findings = {f.code: f for f in pos.findings}
        self.assertIn("translationese-shell", findings)
        self.assertEqual(findings["translationese-shell"].risk_tier, "B")

    def test_synonym_rotation_hint_positive_and_negative(self) -> None:
        neg = analyze(
            "第一段只讲一件事。我们今天推进了接口联调。明天继续推进数据核对。"
            "\n\n第二段也很直接。昨晚完成了测试。今天准备上线。没有其他变动。"
        )
        self.assertNotIn("synonym-rotation-hint", {f.code for f in neg.findings})

        pos = analyze(
            "小组先推进了基础模块。随后他们加快了联调节奏。最后领导层继续深化并确保目标落实。"
            "\n\n另一组先调整了脚本参数。接着又优化了查询路径。晚上还重构并梳理了旧表。"
        )
        findings = {f.code: f for f in pos.findings}
        self.assertIn("synonym-rotation-hint", findings)
        self.assertEqual(findings["synonym-rotation-hint"].risk_tier, "C")

    def test_do_not_flag_regressions(self) -> None:
        text = (
            "## 01 一期复盘\n\n"
            "首先，我们在 2025年3月14日 用了 42 分钟完成切换。这意味着旧队列可以下线。\n\n"
            "其次，这表明单机承载已经足够。总之，这次改动为什么有效？因为少了一次跨网段转发。"
        )
        report = analyze(text)
        self.assertEqual(report.findings, [])

    def test_cli_json_backward_compatibility_and_exit_zero(self) -> None:
        script = Path(__file__).resolve().parents[1] / "checks" / "check_prose.py"
        sample = "说白了这就是底层逻辑，值得注意的是要推进全盘改革。"
        proc = subprocess.run(
            [sys.executable, "-B", str(script), "--json", "-"],
            input=sample,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        data = json.loads(proc.stdout)
        for key in ("han", "paragraphs", "dunhao_clusters", "translationese_shells", "synonym_rotation_paragraphs"):
            self.assertIn(key, data["metrics"])
        self.assertTrue(data["findings"])
        first = data["findings"][0]
        for key in ("severity", "code", "message", "line", "risk_tier"):
            self.assertIn(key, first)


if __name__ == "__main__":
    unittest.main()
