"""Exercise the installed CLI against disposable local Git repositories only."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "checks" / "branch_inventory.py"


@unittest.skipUnless(shutil.which("git"), "Git required")
class BranchInventoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.repo = self.home / "repo"
        self.repo.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(HOME=str(self.home), XDG_CONFIG_HOME=str(self.home), GIT_CONFIG_NOSYSTEM="1")
        if os.name == "posix":
            # The CLI drops inherited GIT_* variables before invoking Git. Apply
            # isolation at the Git process boundary, including on hosts with LFS.
            tools = self.home / "bin"
            tools.mkdir()
            launcher = tools / "git"
            launcher.write_text('#!/bin/sh\nexport GIT_CONFIG_NOSYSTEM=1\nexec "$TEST_REAL_GIT" "$@"\n')
            launcher.chmod(0o700)
            self.env["TEST_REAL_GIT"] = str(Path(shutil.which("git")).absolute())
            self.env["PATH"] = os.pathsep.join((str(tools), self.env["PATH"]))
        self.git("init", "-q", "-b", "goal")
        self.commit("base")
        self.git("branch", "old")

    def git(self, *args, root=None):
        return subprocess.check_output(
            ["git", "-c", "user.name=Tester", "-c", "user.email=test@example.invalid",
             "-c", "core.hooksPath=" + os.devnull, *args],
            cwd=root or self.repo, env=self.env, timeout=15, stderr=subprocess.PIPE,
        ).strip()

    def commit(self, name):
        (self.repo / "note").write_text(name)
        self.git("add", "note")
        self.git("commit", "-qm", name)

    def run_cli(self, *names, target="goal", status=False, error=False, root=None):
        cmd = [sys.executable, "-B", str(SCRIPT), "--target", target]
        for name in names:
            cmd.extend(["--candidate", name])
        if status:
            cmd.append("--status")
        proc = subprocess.run(
            cmd, cwd=root or self.repo, capture_output=True, timeout=20,
            env={**self.env, "GIT_DIR": str(self.home / "wrong"), "GIT_WORK_TREE": str(self.home)},
        )
        self.assertEqual(proc.returncode, 2 if error else 0, proc.stderr)
        if error:
            self.assertEqual(proc.stdout, b"")
            self.assertFalse(json.loads(proc.stderr)["verified"])
        else:
            self.assertEqual(proc.stderr, b"")
            return json.loads(proc.stdout)

    def test_target_is_not_another_retiring_branch_and_archive_must_restore(self):
        self.git("switch", "-qc", "solo")
        self.commit("only here")
        self.git("branch", "experiment")
        self.git("switch", "-q", "goal")
        self.commit("later")
        self.git("branch", "occupied")
        other = self.home / "other tree"
        self.git("worktree", "add", "-q", str(other), "occupied")
        self.git("worktree", "lock", str(other))
        (other / "note").write_text("unrelated work")
        before = self.git("show-ref")
        report = self.run_cli("old", "solo", "occupied", status=True)
        a, b, c = report["candidates"]
        self.assertEqual(report["targetTip"], self.git("rev-parse", "goal").decode())
        self.assertIs(a["contained"], True)
        self.assertIs(b["contained"], False)
        self.assertIs(self.run_cli("solo", target="experiment")["candidates"][0]["contained"], True)
        self.assertIs(c["contained"], True)
        self.assertEqual(c["worktrees"], [dict(path=str(other), locked=True, prunable=False)])
        self.assertIs(report["currentWorktree"]["changes"], False)
        self.assertEqual((other / "note").read_text(), "unrelated work")
        self.assertEqual(before, self.git("show-ref"))
        self.assertNotIn("currentWorktree", self.run_cli("old"))
        bundle = self.home / "archive.bundle"
        self.git("bundle", "create", str(bundle), "refs/heads/solo")
        restored = self.home / "restore"
        self.git("clone", "-q", "-b", "solo", str(bundle), str(restored))
        self.assertEqual(self.git("rev-parse", "HEAD", root=restored).decode(), b["tip"])
        self.assertEqual((restored / "note").read_text(), "only here")

    def test_exact_names_and_explicit_root(self):
        self.git("symbolic-ref", "refs/heads/alias", "refs/heads/goal")
        for name in ("alias", "Old", "refs/heads/old", "old~1", "missing", "goal"):
            with self.subTest(name=name):
                self.run_cli(name, error=True)
        self.run_cli("old", "old", error=True)
        child = self.repo / "child"
        child.mkdir()
        self.run_cli("old", root=child, error=True)

    def test_unknown_history_and_partial_status(self):
        self.commit("tip")
        (self.repo / ".git/shallow").write_bytes(self.git("rev-parse", "goal") + b"\n")
        (self.repo / "local").write_text("untracked")
        report = self.run_cli("old", status=True)
        self.assertIsNone(report["candidates"][0]["contained"])
        self.assertIs(report["currentWorktree"]["changes"], True)
        self.git("config", "filter.external.clean", "false")
        self.assertIsNone(self.run_cli("old", status=True)["currentWorktree"]["changes"])

    def test_external_process_filter_keeps_status_unknown(self):
        self.assertIs(self.run_cli("old", status=True)["currentWorktree"]["changes"], False)
        self.git("config", "--global", "filter.example.process", "false")
        state = self.run_cli("old", status=True)["currentWorktree"]
        self.assertIsNone(state["changes"])
        self.assertTrue(state["reason"])

    def test_ref_changed_while_inspecting(self):
        spec = importlib.util.spec_from_file_location("branch_inventory", SCRIPT)
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)
        self.commit("tip")
        def move_ref(root):
            self.git("branch", "-f", "old", "goal")
            return {}
        with patch.dict(os.environ, self.env, clear=True), patch.object(tool, "worktrees", move_ref):
            with self.assertRaisesRegex(ValueError, "已变化"):
                tool.inspect(self.repo, "goal", ["old"])
