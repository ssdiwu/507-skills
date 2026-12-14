"""Run the installed counter against a bounded, synthetic task directory."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "checks/workspace_inventory.py"


class InventoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.root = self.base / "task"
        self.root.mkdir()
        self.outside = self.base / "elsewhere"
        self.outside.mkdir()
        (self.outside / "outside").write_text("not in scope")

    def run_inventory(self, *args, root="task", code=0):
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), "--root", root, *args],
                                cwd=self.base, text=True, capture_output=True, timeout=8)
        self.assertEqual(result.returncode, code, result.stderr)
        return json.loads(result.stderr if code == 2 else result.stdout)

    def grouped(self, groups, *args, code=0):
        payload = groups if isinstance(groups, str) else json.dumps(groups)
        reply = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), "--root", "task", "--groups-stdin", *args],
            cwd=self.base, input=payload, capture_output=True, text=True, timeout=8,
        )
        self.assertEqual(reply.returncode, code, reply.stdout + reply.stderr)
        self.assertFalse(reply.stdout if code == 2 else reply.stderr)
        return json.loads(reply.stderr if code == 2 else reply.stdout)

    def test_group_counts_are_path_counts_not_report_rows(self):
        for name in ("p1", "p2", "receipt", "source", "schedule", "flag", "stub", "x", "y"):
            (self.root / name).touch()
        groups = [["p1", "p2"], ["receipt", "source", "schedule", "flag", "stub"], ["x", "y"]]
        result = self.grouped(groups)
        self.assertEqual(result["matchedByGroup"], [2, 5, 2])
        self.assertEqual(result["unassigned"], 0)
        self.assertEqual(result["missing"], 0)
        self.assertEqual(result["files"], sum(result["matchedByGroup"]))
        self.assertNotIn("source", json.dumps(result))
        self.assertNotIn("matchedByGroup", self.run_inventory())

    def test_equal_totals_do_not_mask_a_missing_and_an_extra_path(self):
        (self.root / "private-name").write_bytes(b"still here")
        result = self.grouped([["other-name"], []], code=1)
        self.assertEqual(result["matchedByGroup"], [0, 0])
        self.assertEqual((result["files"], result["unassigned"], result["missing"]), (1, 1, 1))
        self.assertNotIn("name", json.dumps(result))
        self.assertEqual((self.root / "private-name").read_bytes(), b"still here")

    def test_group_labels_are_never_opened_or_traversed(self):
        (self.root / ".sub").mkdir()
        (self.root / ".sub" / "白 纸").touch()
        (self.root / "alias").symlink_to(self.outside)
        os.mkfifo(self.root / "pipe")
        groups = [["alias", "pipe", ".sub"], [".sub/白 纸"]]
        self.assertEqual(self.grouped(groups, code=1)["missing"], 1)
        nested = self.grouped(groups, "--recursive")
        self.assertEqual(nested["matchedByGroup"], [3, 1])
        self.assertEqual((nested["links"], nested["other"], nested["directories"]), (1, 1, 1))
        result = self.grouped([*groups, ["alias/outside"]], "--recursive", code=1)
        self.assertEqual(result["missing"], 1)
        self.assertEqual(result["matchedByGroup"], [3, 1, 0])
        self.assertEqual((self.outside / "outside").read_text(), "not in scope")

    def test_invalid_or_duplicate_groups_are_rejected_without_echo(self):
        for payload in ("{", "null", {}, [1], [""], [[False]], [[""]], [["a//x"]],
                        [["../private-name"]], [["a/../a"]], [["./x"]], [["/x"]],
                        [["bad\x00name"]], [["private-name", "private-name"]],
                        [["private-name"], ["private-name"]]):
            with self.subTest(payload=payload):
                result = self.grouped(payload, code=2)
                self.assertIn("error", result)
                self.assertNotIn("private-name", json.dumps(result))
        self.assertEqual(self.grouped([[], []])["matchedByGroup"], [0, 0])

    def test_types_hidden_entries_and_aliases_are_separate(self):
        hidden = self.root / ".render"
        hidden.mkdir()
        (hidden / "原件").write_text("keep")
        (self.root / ".empty").touch()
        (self.root / "blank").mkdir()
        (self.root / "file").write_bytes(b"abc")
        os.link(self.root / "file", hidden / "hardlink")
        (self.root / "link").symlink_to(self.outside)
        (self.root / "loop").symlink_to(self.root)
        (self.root / "missing").symlink_to(self.base / "absent")
        os.mkfifo(self.root / "pipe")
        self.assertEqual(self.run_inventory(),
                         dict(files=2, directories=2, links=3, other=1, zeroByteFiles=1,
                              skipped=0, recursive=False))
        self.assertEqual(self.run_inventory("--recursive"),
                         dict(files=4, directories=2, links=3, other=1, zeroByteFiles=1,
                              skipped=0, recursive=True))
        self.assertEqual((hidden / "原件").read_text(), "keep")
        self.assertEqual((self.outside / "outside").read_text(), "not in scope")

    def test_refuses_symlinked_root_or_parent_and_ambiguous_paths(self):
        (self.base / "alias").symlink_to(self.base)
        (self.base / "file").touch()
        for root in ("alias", "alias/task", "task/..", "unknown", "file", "", "alias/"):
            with self.subTest(root=root):
                self.assertIn("error", self.run_inventory("--recursive", root=root, code=2))

    @unittest.skipIf(os.getuid() == 0, "root can traverse permission-restricted directories")
    def test_partial_is_not_a_clean_pass(self):
        private = self.root / "private"
        private.mkdir()
        (private / "not-seen").touch()
        private.chmod(0)
        self.addCleanup(private.chmod, 0o700)
        partial = self.grouped([["private"]], "--recursive", code=1)
        self.assertEqual(partial["skipped"], 1)
        self.assertEqual(partial["matchedByGroup"], [1])
        nested = self.grouped([["private", "private/not-seen"]], "--recursive", code=1)
        self.assertEqual(nested["matchedByGroup"], [1])
        self.assertEqual((nested["missing"], nested["skipped"]), (1, 1))
        self.assertEqual(self.run_inventory("--recursive", code=1),
                         dict(files=0, directories=1, links=0, other=0, zeroByteFiles=0,
                              skipped=1, recursive=True))


if __name__ == "__main__":
    unittest.main()
