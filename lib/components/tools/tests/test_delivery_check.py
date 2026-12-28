import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "checks/delivery_check.py"


class DeliveryCheckTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "任务"
        self.root.mkdir()
        self.record = self.root / "进度.md"
        self.product = self.root / "实际交付.md"
        self.check = {"type": "nonempty_file", "path": self.product.name}
        self.item = {"id": "稿件", "title": "交付稿件", "scope": "authorized", "checks": [self.check]}
        self.data = {"schema": 1, "decisions": {"确认": True}, "items": [self.item]}

    def write_record(self):
        self.record.write_text("原进度\n\n```delivery-json\n" + json.dumps(self.data, ensure_ascii=False) + "\n```\n")

    def invoke(self, code, record=None):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), "--task-root", str(self.root),
                                 "--record", record or self.record.name], cwd=self.root.parent,
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        if code == 2:
            self.assertEqual(result.stdout, "")
            self.assertIn("error", json.loads(result.stderr))
        else:
            self.assertEqual(result.stderr, "")
            return json.loads(result.stdout)["items"]

    def test_brief_locates_gap_but_does_not_echo_private_values(self):
        self.check.update(type="text_absent", value="旧保密内容")
        self.product.write_text("旧保密内容")
        self.write_record()
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        self.assertIn("value", self.invoke(1)[0]["checks"][0])
        brief = self.staged(1, "--brief")
        self.assertNotIn("旧保密内容", json.dumps(brief, ensure_ascii=False))
        problem = brief["items"][0]["issues"][0]
        self.assertEqual((problem["path"], problem["index"], problem["type"]),
                         (self.product.name, 1, "text_absent"))
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})
        self.product.write_text("新正文")
        result = self.staged(0, "--brief", "--expect-contract", brief["contract"])
        self.assertEqual(result["items"][0]["status"], "satisfied")
        self.assertNotIn("issues", result["items"][0])
        self.assertNotIn("contract", self.staged(0))

    def test_brief_keeps_non_actionable_status_and_never_calls_it_done(self):
        self.item["when"] = "确认"
        self.data["decisions"]["确认"] = False
        for scope, status in (("authorized", "waiting"), ("deferred", "deferred"),
                              ("needs_decision", "needs_decision"), ("cancelled", "cancelled")):
            self.item["scope"] = scope
            self.write_record()
            self.assertEqual(self.staged(0, "--brief")["items"], [{"id": "稿件", "status": status}])

    def test_original_contract_survives_reformat_but_detects_changed_obligations(self):
        self.product.write_text("正文")
        self.write_record()
        key = self.staged(0, "--brief")["contract"]
        text = json.dumps(self.data, sort_keys=True, indent=2)
        self.record.write_text(f"进度已更新\n\n```delivery-json\n{text}\n```\n")
        self.assertEqual(self.staged(0, "--expect-contract", key),
                         {"schema": 1, "items": self.invoke(0)})
        self.staged(2, "--expect-contract", "bad")
        for replacement in ({"scope": "deferred"}, {"title": "另一项"},
                            {"checks": [{"type": "text_contains", "value": "正文", "path": self.product.name}]}):
            saved = dict(self.item)
            self.item.update(replacement)
            self.write_record()
            self.assertEqual(self.staged(1, "--brief", "--expect-contract", key)["reason"], "contract_changed")
            self.item.update(saved)
        self.data["decisions"]["确认"] = False
        self.write_record()
        self.assertEqual(self.staged(1, "--expect-contract", key)["reason"], "contract_changed")

    def test_brief_stage_does_not_replace_receipt_or_hide_dropped_unrelated_check(self):
        guide, _ = self.stages()
        self.product.write_text("confirmed reason")
        self.data["items"].append({"id": "extra", "title": "独立保护项", "scope": "authorized",
                                  "checks": [{"type": "nonempty_file", "path": self.product.name}]})
        self.write_record()
        stage = self.staged(0, "--brief", "--prepare", "guide")
        key, ticket = stage["contract"], stage["receipt"]
        self.assertEqual(self.staged(0, "--prepare", "guide")["receipt"], ticket)
        guide.write_text("new example")
        self.assertEqual(self.staged(1, "--brief", "--expect-contract", key)["items"][1]["status"], "blocked")
        self.assertNotIn("receipt", self.staged(1, "--prepare", "guide", "--brief"))
        self.staged(0, "--receipt", ticket, "--expect-contract", key, "--brief")
        self.data["items"].pop()
        self.write_record()
        self.staged(0, "--receipt", ticket)
        for args in (("--receipt", ticket),("--prepare", "guide")):
            result = self.staged(1, "--brief", "--expect-contract", key,*args)
            self.assertEqual(result["reason"], "contract_changed")
            self.assertNotIn("receipt", result)

    def test_brief_does_not_hide_unmatched_receipts_or_invalid_inputs(self):
        self.product.write_text("ok")
        self.write_record()
        self.assertEqual(self.staged(1, "--brief", "--receipt", "f"*64)["unmatchedReceipts"], 1)
        self.record.write_text("bad format")
        self.assertIn("error", self.staged(2, "--brief"))

    def test_brief_mixed_status_and_original_record_location(self):
        self.product.write_text("已更新")
        self.data["decisions"]["另议"] = False
        self.data["items"].append({**self.item, "id": "另一件", "when": "另议"})
        self.write_record()
        brief = self.staged(0, "--brief")
        self.assertEqual(brief["items"], [
            {"id": "稿件", "status": "satisfied"},
            {"id": "另一件", "status": "waiting"},
        ])
        original = self.record
        self.record = self.root / "副本.md"
        self.record.write_bytes(original.read_bytes())
        self.assertEqual(self.staged(1, "--expect-contract", brief["contract"])["reason"],
                         "contract_changed")

    def test_brief_is_valid_json_with_ascii_stdout(self):
        self.item["id"] = "café 😀"
        self.product.write_text("正文")
        self.write_record()
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--task-root", str(self.root),
             "--record", self.record.name, "--brief"],
            cwd=self.root.parent, env={**os.environ, "PYTHONIOENCODING": "ascii"},
            capture_output=True, timeout=5, check=True,
        )
        self.assertEqual(json.loads(result.stdout)["items"][0]["id"], self.item["id"])

    def test_brief_retains_original_index_and_does_not_infer_meaning(self):
        self.check.update(type="text_absent", value="旧地址")
        self.item["checks"].append({"type": "text_contains", "path": self.product.name, "value": "北门"})
        self.write_record()
        self.product.write_text("暂未决定")
        report = self.staged(1, "--brief")
        self.assertEqual([it["index"] for it in report["items"][0]["issues"]], [2])
        # Literal matches have no authority to interpret the decision.
        self.product.write_text("北门已取消，改去南门")
        self.staged(0, "--brief", "--expect-contract", report["contract"])

    def test_real_artifact_and_decision_transitions(self):
        self.item["when"] = "确认"
        self.item["checks"].extend([{"type": "heading", "path": self.product.name, "level": 2, "equals": "结论"},
                                    {"type": "text_contains", "path": self.product.name, "value": "已核对"}])
        self.write_record()
        self.assertEqual(self.invoke(1)[0]["status"], "missing")
        self.product.write_text("   ## 结论 ### \n还有一项\n")
        self.assertEqual([row["status"] for row in self.invoke(1)[0]["checks"]],
                         ["satisfied", "satisfied", "missing"])
        self.product.write_text("## 结论\n已核对\n")
        before = {path: path.read_bytes() for path in self.root.iterdir()}
        self.assertEqual(self.invoke(0)[0]["status"], "satisfied")
        self.assertEqual({path: path.read_bytes() for path in self.root.iterdir()}, before)
        self.product.unlink()
        self.data["decisions"]["确认"] = False
        for scope in ("deferred", "cancelled", "needs_decision"):
            self.data["items"].append({**self.item, "id": scope, "scope": scope})
        self.write_record()
        rows = self.invoke(0)
        self.assertEqual([row["status"] for row in rows], ["waiting", "deferred", "cancelled", "needs_decision"])
        self.assertTrue(all(row["checks"] == [] for row in rows))

    def test_existing_file_cannot_count_as_an_update(self):
        old = b"old draft\r\n"
        self.product.write_bytes(old)
        digest = hashlib.sha256(old).hexdigest()
        self.item["checks"].append({"type": "file_changed", "path": self.product.name, "sha256": digest})
        self.write_record()
        result = self.invoke(1)[0]["checks"]
        self.assertEqual([r["status"] for r in result], ["satisfied", "missing"])
        self.product.write_bytes(b"")
        self.invoke(1)
        new = b"\xff" * (1024 * 1024 + 1)
        self.product.write_bytes(new)
        self.invoke(0)
        self.item["checks"] = [{"type": "file_sha256", "path": self.product.name,
                                "sha256": hashlib.sha256(new).hexdigest()}]
        self.write_record()
        self.invoke(0)
        self.product.write_bytes(new[:-1] + b"x")
        self.invoke(1)
        self.product.unlink()
        self.invoke(1)

    def test_fingerprint_must_be_valid_and_cannot_certify_its_own_record(self):
        self.check.update(type="file_changed", sha256="0" * 64, path="别名")
        self.write_record()
        os.link(self.record, self.root / "别名")
        self.invoke(1)
        for kind in ("file_sha256", "file_changed"):
            for digest in (None, "0" * 63, "0" * 65, "Z" * 64, "A" * 64, "0" * 64 + "\n"):
                with self.subTest(kind=kind, digest=digest):
                    self.check.update(type=kind, sha256=digest)
                    self.write_record()
                    self.invoke(2)
            self.check.update(type=kind, path="link", sha256="0" * 64)
            link = self.root / "link"
            link.symlink_to(self.record)
            self.write_record()
            self.invoke(2)
            link.unlink()

    def test_candidate_and_final_receipts_protect_the_correct_version(self):
        original, result = b"keep\nTBD\n", b"keep\nconfirmed\n"
        before = hashlib.sha256(original).hexdigest()
        candidate = self.root / "candidate.md"
        completed = self.root / "published.md"
        protected = {"type": "file_sha256", "path": self.product.name, "sha256": before}
        updated = {"type": "file_changed", "path": self.product.name, "sha256": before}

        def content(path):
            return [{"type": "text_contains", "path": path.name, "value": "keep"},
                    {"type": "text_contains", "path": path.name, "value": "confirmed"},
                    {"type": "text_absent", "path": path.name, "value": "TBD"}]

        for replace in (True, False):
            with self.subTest(replace=replace):
                self.product.write_bytes(original)
                candidate.write_bytes(result)
                self.item.update(id="candidate", checks=[protected, *content(candidate)])
                self.write_record()
                self.assertEqual(self.invoke(0)[0]["status"], "satisfied")
                self.product.write_bytes(b"unrelated revision")
                self.invoke(1)
                self.product.write_bytes(original)
                destination = self.product if replace else completed
                self.item.update(id="final", checks=[updated if replace else protected,
                                                    *content(destination)])
                self.write_record()
                self.invoke(1)
                destination.write_bytes(candidate.read_bytes())
                self.invoke(0)
                candidate.unlink()
                self.assertEqual(self.invoke(0)[0]["status"], "satisfied")
                self.assertEqual(self.product.read_bytes(), result if replace else original)

    def test_resolved_placeholder_is_not_just_a_second_copy(self):
        self.check.update(type="text_absent", value="（待补）")
        self.write_record()
        self.invoke(1)
        for text in ("  \n", "（待补）\n实际内容"):
            self.product.write_text(text)
            self.invoke(1)
        self.product.write_text("实际内容")
        self.invoke(0)
        self.check.update(path=self.record.name)
        self.write_record()
        self.invoke(0)
        self.record.write_text(self.record.read_text() + "（待补）")
        self.invoke(1)

    def test_heading_ignores_examples_markup_and_wrong_level(self):
        self.item["checks"] = [{"type": "heading", "level": 2, "equals": "结论", "path": self.product.name}]
        self.write_record()
        self.product.write_text("---\n## 结论\n---\n正文 ## 结论\n### 结论\n## 结论二\n    ## 结论\n"
                                "> ## 结论\n````md\n```\n## 结论\n````\n~~~\n## 结论\n~~~\n"
                                "<!--\n## 结论\n-->\n<pre>\n## 结论\n</pre>\n<div>说明\n## 结论\n</div>\n")
        self.assertEqual(self.invoke(1)[0]["status"], "missing")

    def test_record_block_is_unique_complete_and_outside_examples(self):
        self.write_record()
        valid = self.record.read_text()
        example = "````md\n" + valid + "````\n"
        for raw in ("普通记录", example, valid + valid, valid[:-4], valid + "```delivery-json\n"):
            with self.subTest(raw=raw):
                self.record.write_text(raw)
                self.invoke(2)
        self.record.write_text(example + valid)
        self.assertEqual(self.invoke(1)[0]["status"], "missing")
        self.record.write_text("- 示例\n" + "".join("  " + line for line in valid.splitlines(keepends=True)) + "\n" + valid)
        self.assertEqual(self.invoke(1)[0]["status"], "missing")

    def test_record_text_cannot_satisfy_itself_from_declaration(self):
        self.item["checks"] = [{"type": "text_contains", "path": "./进度.md", "value": "最终交付"}]
        self.write_record()
        self.invoke(1)
        self.record.write_text(self.record.read_text() + "最终交付\n")
        self.invoke(0)

    def test_record_and_its_hard_link_cannot_prove_a_separate_nonempty_delivery(self):
        self.item["checks"] = [{"type": "nonempty_file", "path": "./进度.md"},
                               {"type": "nonempty_file", "path": "别名"},
                               {"type": "text_contains", "path": "别名", "value": "仅在声明内"}]
        self.write_record()
        os.link(self.record, self.root / "别名")
        self.assertEqual([row["status"] for row in self.invoke(1)[0]["checks"]], ["missing"] * 3)

    def test_invalid_records_and_checks(self):
        for update in ({"schema": True}, {"schema": 2}, {"decisions": {"是否": 1}}, {"items": {}},
                       {"items": []}, {"items": [self.item, self.item]}, {"items": [None]}):
            self.record.write_text("```delivery-json\n" + json.dumps({**self.data, **update}) + "\n```")
            self.invoke(2)
        for update in ({"id": ""}, {"scope": "done"}, {"when": "未知"}, {"checks": []},
                       {"checks": [{"type": "unknown"}]}, {"checks": [{**self.check, "value": "多余"}]},
                       {"checks": [{"type": "heading", "level": True, "equals": "标题", "path": "x"}]},
                       {"checks": [{"type": "text_contains", "path": "x", "value": " "}]}):
            self.data["items"] = [{**self.item, **update}]
            self.write_record()
            self.invoke(2)
        for raw in ("{", '{"schema": 1,"decisions":{},"items":[],"items":[]}'):
            self.record.write_text("```delivery-json\n" + raw + "\n```")
            self.invoke(2)

    def test_paths_and_symlinks_cannot_escape(self):
        outside = self.root.parent / "outside"
        outside.write_text("private")
        (self.root / "file-link").symlink_to(outside)
        (self.root / "dir-link").symlink_to(self.root.parent)
        (self.root / "dangling").symlink_to(self.root.parent / "absent")
        for path in ("../outside", str(outside), "dir-link/outside", "file-link", "dangling",
                     r"C:\outside", "C:outside", "sub/../inside"):
            with self.subTest(path=path):
                self.check["path"] = path
                self.write_record()
                self.invoke(2)
                self.invoke(2, path)
        self.assertEqual(outside.read_text(), "private")

    def staged(self, code, *args):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), "--task-root", str(self.root),
                                 "--record", self.record.name, *args], cwd=self.root.parent,
                                capture_output=True, text=True, timeout=5)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return json.loads(result.stderr if code == 2 else result.stdout)

    def stages(self, existing=False):
        self.product.write_text("confirmed reason")
        self.check.update(type="text_contains", value="confirmed")
        guide = self.root / "example.md"
        guard = {"type": "file_created", "path": guide.name}
        if existing:
            guide.write_bytes(b"prior")
            guard.update(type="file_changed", sha256=hashlib.sha256(b"prior").hexdigest())
        downstream = {"id": "guide", "title": "示例", "scope": "authorized",
                      "after": [self.item["id"]], "checks": [
                          guard, {"type": "text_contains", "path": guide.name, "value": "example"}]}
        self.data["items"].append(downstream)
        self.write_record()
        return guide, downstream

    def test_order_requires_an_intermediate_observation_and_real_delivery(self):
        guide, _ = self.stages()
        self.product.write_text("pending")
        self.assertNotIn("receipt", self.staged(1, "--prepare", "guide"))
        self.product.write_text("confirmed reason")
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        stage = self.staged(0, "--prepare", "guide")
        self.assertEqual(stage["status"], "ready")
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})
        proof = ("--receipt", stage["receipt"])
        self.assertEqual(self.staged(1, *proof)["items"][1]["status"], "missing")
        guide.write_text("anything")
        self.staged(1, *proof)
        guide.write_text("new example")
        self.assertNotIn("receipt", self.staged(1, "--prepare", "guide"))
        self.assertEqual(self.invoke(1)[1]["status"], "blocked")
        self.assertEqual(self.staged(0, *proof)["items"][1]["status"], "satisfied")
        self.product.write_text("confirmed but different reason")
        self.assertEqual(self.staged(1, *proof)["items"][1]["status"], "blocked")

    def test_changed_baseline_cannot_be_moved_after_the_fact(self):
        guide, row = self.stages(existing=True)
        first = self.staged(0, "--prepare", "guide")["receipt"]
        self.staged(1, "--receipt", first)
        guide.write_text("new example")
        self.staged(1, "--prepare", "guide")
        self.staged(0, "--receipt", first)
        row["checks"][1]["value"] = "new"
        self.write_record()
        self.assertEqual(self.staged(1, "--receipt", first)["items"][1]["status"], "blocked")
        row["checks"][0]["sha256"] = hashlib.sha256(b"wrong").hexdigest()
        self.write_record()
        self.staged(1, "--prepare", "guide")

    def test_outstanding_prerequisite_does_not_hold_up_unrelated_work(self):
        guide, row = self.stages()
        self.item["when"] = "确认"
        self.data["decisions"]["确认"] = False
        self.data["items"].append({"id": "independent", "title": "独立", "scope": "authorized",
                                   "checks": [dict(self.check)]})
        self.write_record()
        self.assertEqual([r["status"] for r in self.invoke(1)], ["waiting", "blocked", "satisfied"])
        self.staged(1, "--prepare", "guide")
        for scope in ["deferred", "needs_decision", "cancelled"]:
            self.item["scope"] = scope
            self.write_record()
            self.staged(1, "--prepare", "guide")
        self.item["scope"] = "authorized"
        self.data["decisions"]["确认"] = True
        row["scope"] = "deferred"
        self.write_record()
        self.staged(1, "--prepare", "guide")
        self.assertEqual(self.invoke(0)[1]["status"], "deferred")

    def test_silently_dropped_obligation_or_stage_cannot_consume_an_old_receipt(self):
        guide, row = self.stages(existing=True)
        proof = ("--receipt", self.staged(0, "--prepare", "guide")["receipt"])
        guide.write_text("new example")
        self.staged(0, *proof)
        self.assertEqual(self.staged(1, *proof, "--receipt", "a" * 64)["unmatchedReceipts"], 1)
        del row["after"]
        self.write_record()
        self.assertEqual(self.staged(1, *proof)["unmatchedReceipts"], 1)
        self.data["items"].pop()
        self.write_record()
        self.assertEqual(self.staged(1, *proof)["unmatchedReceipts"], 1)
        self.assertEqual(self.invoke(0)[0]["status"], "satisfied")

    def test_chain_and_multiple_prerequisites(self):
        guide, _ = self.stages()
        self.data["items"].append({"id":"sign", "title":"标牌", "scope":"authorized",
                                   "after":["稿件", "guide"],
                                   "checks":[{"type":"file_created", "path":"sign.md"}]})
        self.write_record()
        a = ("--receipt", self.staged(0, "--prepare", "guide")["receipt"])
        guide.write_text("example")
        self.staged(1, "--prepare", "sign")
        b = ("--receipt", self.staged(0, "--prepare", "sign", *a)["receipt"])
        (self.root / "sign.md").write_text("actual")
        self.staged(0, *a, *b)
        self.staged(1, *b)
        guide.write_text("example 2")
        self.assertEqual([i["status"] for i in self.staged(1, *a, *b)["items"]],
                         ["satisfied", "satisfied", "blocked"])

    def test_bad_phase_declarations_are_rejected(self):
        guide, row = self.stages()
        for invalid in ([], ["missing"], ["guide"], "稿件", [False], ["稿件", "稿件"]):
            row["after"] = invalid
            self.write_record()
            self.invoke(2)
        del row["after"]
        self.write_record()
        self.invoke(2)
        row["after"] = ["稿件"]
        row["checks"].pop(0)
        self.write_record()
        self.invoke(2)
        row["checks"].append({"type":"file_created", "path":"elsewhere"})
        self.write_record()
        self.invoke(2)

    def test_no_proof_for_changed_target_alias_or_wrong_task(self):
        guide, row = self.stages()
        self.staged(2, "--receipt", "invalid")
        self.staged(2, "--prepare", "absent")
        self.staged(2, "--prepare", self.item["id"])
        token = self.staged(0, "--prepare", "guide")["receipt"]
        guide.symlink_to(self.root / "nonexistent")
        self.staged(1, "--prepare", "guide")
        guide.unlink()
        os.link(self.record, guide)
        self.staged(1, "--receipt", token)
        guide.unlink()
        other = self.root.parent / "another"
        other.mkdir()
        for p in self.root.iterdir():
            (other / p.name).write_bytes(p.read_bytes())
        self.root = other
        self.assertNotEqual(self.staged(0, "--prepare", "guide")["receipt"], token)
        (other / guide.name).write_text("new example")
        self.staged(1, "--receipt", token)

    def test_cleanup_absence_counts_links_empty_directories_and_special_files(self):
        self.check.update(type="path_absent")
        self.write_record()
        self.invoke(0)
        self.product.mkdir()
        self.invoke(1)
        self.product.rmdir()
        self.product.touch()
        self.invoke(1)
        self.product.unlink()
        os.mkfifo(self.product)
        self.invoke(1)
        self.product.unlink()
        self.product.symlink_to(self.root.parent / "outside")
        self.invoke(1)
        self.check["path"] += "/extra"
        self.write_record()
        self.invoke(2)
        self.product.unlink()
        self.product.touch()
        self.invoke(2)
        self.product.unlink()
        self.invoke(0)

    def test_binary_empty_absent_and_special_inputs(self):
        self.write_record()
        self.invoke(2, "absent")
        self.product.touch()
        self.invoke(1)
        self.product.write_bytes(b"\xff")
        self.invoke(0)
        self.item["checks"] = [{"type": "text_contains", "path": self.product.name, "value": "x"}]
        self.write_record()
        self.invoke(2)
        self.product.unlink()
        os.mkfifo(self.product)
        self.invoke(2)


if __name__ == "__main__":
    unittest.main()
