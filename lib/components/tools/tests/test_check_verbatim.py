"""Exercise the same CLI that receives a copy of the final card bodies."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "checks" / "check_verbatim.py"


class VerbatimTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "原稿.txt"
        self.original = "第一段。\r\n我主张试试。\n"
        self.source.write_bytes(self.original.encode())

    def invoke(self, parts, status, count=None):
        argv = [sys.executable, "-B", str(SCRIPT), str(self.source)]
        if count is not None:
            argv.extend(["--count", str(count)])
        data = parts if isinstance(parts, bytes) else json.dumps(parts).encode()
        result = subprocess.run(argv, input=data, capture_output=True, timeout=5, cwd=self.root)
        self.assertEqual(result.returncode, status, result)
        self.assertNotIn("第一段".encode(), result.stdout + result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)
        self.assertEqual(set(self.root.iterdir()), {self.source})
        if status == 2:
            self.assertFalse(result.stdout)
            self.assertIn("error", json.loads(result.stderr))
        else:
            self.assertFalse(result.stderr)
            value = json.loads(result.stdout)
            self.assertEqual(value["match"], status == 0)
            return value

    def test_strict_copy_and_part_count(self):
        parts = ["第一段。\r\n", "我主张试试。\n"]
        self.assertIsNone(self.invoke(parts, 0, 2)["firstDifference"])
        self.assertIsNone(self.invoke(parts, 1, 3)["firstDifference"])
        self.assertEqual(self.invoke([parts[0], "我" + parts[1], parts[1]], 1, 2)["firstDifference"], 8)
        self.assertEqual(self.invoke(parts[::-1], 1)["firstDifference"], 1)
        self.assertEqual(self.invoke([self.original.rstrip()], 1)["firstDifference"], len(self.original))
        self.assertEqual(self.invoke([self.original + "字"], 1)["firstDifference"], len(self.original) + 1)
        self.assertEqual(self.invoke([self.original.replace("\r\n", "\n")], 1)["firstDifference"], 5)
        self.assertEqual(self.source.read_bytes(), self.original.encode())

    def test_rejects_invalid_inputs(self):
        for parts in ([], [""], [" "], [None], "正文", {}, b"[", b"\xff", ["\ud800"]):
            with self.subTest(parts=parts):
                self.invoke(parts, 2)
        self.invoke([self.original], 2, 0)
        self.source.write_bytes(b"\xff")
        self.invoke(["稿件"], 2)
        self.source.write_text("")
        self.invoke(["稿件"], 2)


class ApprovedEditTests(unittest.TestCase):
    """Compare the actual candidate, including surrounding text and all newlines."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.source = root / "原稿.txt"
        self.edited = root / "交付.txt"
        self.original = "第1章\r\n标题｜南站\n旁注｜南站\n第2章\n标题｜南站\n"
        self.source.write_bytes(self.original.encode())
        self.allowed = [["第1章\r\n标题｜南站", "第1章\r\n标题｜南门"]]
        self.good = self.original.replace("南站", "南门", 1)

    def check(self, rules, status, *extra):
        before = {p.name: p.read_bytes() for p in self.source.parent.iterdir()}
        data = rules if isinstance(rules, bytes) else json.dumps(rules).encode()
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), str(self.source),
                                 "--edited", str(self.edited), *extra],
                                input=data, capture_output=True, timeout=5, cwd=self.source.parent)
        self.assertEqual(result.returncode, status, result)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.source.parent.iterdir()})
        self.assertNotIn("南站", (result.stdout + result.stderr).decode())
        self.assertNotIn(b"Traceback", result.stderr)
        if status == 2:
            self.assertFalse(result.stdout)
            self.assertTrue(result.stderr)
            return
        self.assertFalse(result.stderr)
        value = json.loads(result.stdout)
        self.assertEqual(value["match"], status == 0)
        self.assertEqual(value["edits"], len(rules))
        return value["firstDifference"]

    def test_only_the_specified_position(self):
        self.edited.write_bytes(self.good.encode())
        self.assertIsNone(self.check(self.allowed, 0))
        for wrong in (self.original, self.original.replace("南站", "南门"),
                      self.original.replace("旁注｜南站", "旁注｜南门"),
                      self.good[:-1], self.good.replace("\r\n", "\n"), self.good + " "):
            with self.subTest(wrong=wrong):
                self.edited.write_bytes(wrong.encode())
                first = next((i for i, (x, y) in enumerate(zip(self.good, wrong), 1) if x != y),
                             min(len(self.good), len(wrong)) + 1)
                self.assertEqual(self.check(self.allowed, 1), first)

    def test_replacements_use_original_offsets_in_either_order(self):
        self.source.write_bytes("甲甲乙丙丁".encode())
        self.edited.write_bytes("丁乙丙甲甲".encode())
        rules = [["丁", "甲甲"], ["甲甲", "丁"]]
        self.assertIsNone(self.check(rules, 0))
        self.assertIsNone(self.check(rules[::-1], 0))
        self.check([["甲甲乙", "丁"], ["乙丙", "乙丙甲"]], 2)
        self.check([["甲甲", "丁"], ["甲甲", "乙"]], 2)
        self.check([["甲甲", "甲"], ["乙", "甲乙"]], 2)
        self.source.write_bytes("甲甲甲".encode())
        self.check([["甲甲", "甲"]], 2)

    def test_invalid_or_ambiguous_agreements(self):
        self.edited.write_bytes(self.good.encode())
        for rules in ([], {}, True, [42], ["标题"], [["无", "有"]], [["南站", "南门"]],
                      [["标题｜南站", "新"]], [["第1章", "第1章"]], [["", "新"]], [["第1章", " "]],
                      [["第1章", "\ud800"]], [["第1章", 1]], [["第1章", "乙", "丙"]], b"[", b"\xff"):
            with self.subTest(rules=rules):
                self.check(rules, 2)
        self.check(self.allowed, 2, "--count", "1")

    def test_candidate_must_be_a_separate_readable_file(self):
        self.check(self.allowed, 2)
        self.edited.write_bytes(b"\xff")
        self.check(self.allowed, 2)
        self.edited.unlink()
        self.edited.symlink_to(self.source)
        self.check(self.allowed, 2)
        self.edited.unlink()
        self.edited.hardlink_to(self.source)
        self.check(self.allowed, 2)
        self.edited = self.source
        self.check(self.allowed, 2)
