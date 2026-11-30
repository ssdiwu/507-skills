"""Unit, counterexample, and boundary-biased property tests for check_run.py."""
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'checks/check_run.py'


def run_check(argv, cwd, log_dir, timeout=10, sources=()):
    cmd = [
        sys.executable, '-B', str(SCRIPT),
        '--argv-json', json.dumps(argv),
        '--cwd', str(cwd),
        '--log-dir', str(log_dir),
        '--timeout', str(timeout),
    ]
    for src in sources:
        cmd.append(f'--source={src}')
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


class CheckRunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='check-run-test-')
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.cwd = self.root / 'repo'
        self.cwd.mkdir()

    def test_pass_fail_timeout_and_source_mutation(self):
        src = self.cwd / 'target.py'
        src.write_text('x = 1\n')
        res = run_check([sys.executable, '-c', 'print("ok")'], self.cwd, self.root / 'logs/pass', sources=['target.py'])
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data['status'], 'COMMAND_PASS')
        self.assertTrue(data['sourceUnchanged'])
        self.assertEqual(data['sourceBefore']['target.py'], hashlib.sha256(b'x = 1\n').hexdigest())

        res_fail = run_check([sys.executable, '-c', 'import sys; sys.exit(3)'], self.cwd, self.root / 'logs/fail')
        self.assertEqual(res_fail.returncode, 1)
        self.assertEqual(json.loads(res_fail.stdout)['status'], 'COMMAND_FAIL')

        res_to = run_check([sys.executable, '-c', 'import time; time.sleep(5)'], self.cwd, self.root / 'logs/to', timeout=0.2)
        self.assertEqual(res_to.returncode, 1)
        to_data = json.loads(res_to.stdout)
        self.assertTrue(to_data['timedOut'])

        res_mut = run_check(
            [sys.executable, '-c', 'from pathlib import Path; Path("target.py").write_text("x = 2\\n")'],
            self.cwd,
            self.root / 'logs/mut',
            sources=['target.py'],
        )
        self.assertEqual(res_mut.returncode, 0)
        self.assertFalse(json.loads(res_mut.stdout)['sourceUnchanged'])

    def test_invalid_source_creates_no_parent_directory(self):
        outside = self.root / 'outside.txt'
        outside.write_text('secret\n')
        link = self.cwd / 'sym.py'
        link.symlink_to(outside)

        for idx, bad_src in enumerate(['../outside.txt', 'missing.py', 'sym.py', str(outside)]):
            nested_parent = self.root / f'nonexistent_{idx}/nested'
            log_dir = nested_parent / 'run1'
            res = run_check([sys.executable, '-c', 'pass'], self.cwd, log_dir, sources=[bad_src])
            self.assertEqual(res.returncode, 2, res.stdout + res.stderr)
            self.assertEqual(json.loads(res.stdout)['status'], 'INPUT_OR_RUNTIME_ERROR')
            self.assertFalse((self.root / f'nonexistent_{idx}').exists(), f'Residual directory created for {bad_src}')

    def test_existing_empty_and_nonempty_log_dir_refused_including_race(self):
        empty_dir = self.root / 'existing_empty'
        empty_dir.mkdir()
        res1 = run_check([sys.executable, '-c', 'pass'], self.cwd, empty_dir)
        self.assertEqual(res1.returncode, 2)
        self.assertTrue(empty_dir.is_dir())
        self.assertEqual(list(empty_dir.iterdir()), [])

        nonempty_dir = self.root / 'existing_nonempty'
        nonempty_dir.mkdir()
        (nonempty_dir / 'keep.txt').write_text('keep')
        res2 = run_check([sys.executable, '-c', 'pass'], self.cwd, nonempty_dir)
        self.assertEqual(res2.returncode, 2)
        self.assertEqual((nonempty_dir / 'keep.txt').read_text(), 'keep')

        # Simulate race: target log-dir is created as an empty dir while child command executes.
        race_dir = self.root / 'race_empty'
        script = f'from pathlib import Path; Path({str(race_dir)!r}).mkdir()'
        res3 = run_check([sys.executable, '-c', script], self.cwd, race_dir)
        self.assertEqual(res3.returncode, 2, res3.stdout + res3.stderr)
        self.assertEqual(json.loads(res3.stdout)['status'], 'INPUT_OR_RUNTIME_ERROR')
        self.assertTrue(race_dir.is_dir())
        self.assertEqual(list(self.root.glob('.check-*')), [])

    def test_boundary_biased_property_inputs(self):
        rng = random.Random(20261130)
        valid_names = [
            'plain.py',
            'with space.py',
            '中文文件.py',
            'constructor',
            '__proto__',
            '-leading-dash.py',
            'sub/nested file.txt',
        ]
        for i, name in enumerate(valid_names):
            p = self.cwd / name
            p.parent.mkdir(parents=True, exist_ok=True)
            payload = f'v={i}\n'.encode('utf-8')
            p.write_bytes(payload)
            log_dir = self.root / f'prop_valid/run_{i}'
            res = run_check([sys.executable, '-c', 'pass'], self.cwd, log_dir, sources=[name])
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            rec = json.loads(res.stdout)
            self.assertEqual(rec['sourceBefore'][name], hashlib.sha256(payload).hexdigest())
            self.assertTrue(rec['sourceUnchanged'])

        bad_argvs = [
            [],
            [''],
            ['ok\x00bad'],
            'not-a-list',
            [123],
        ]
        for i, bad_argv in enumerate(bad_argvs):
            log_parent = self.root / f'prop_bad_argv_{i}'
            cmd = [
                sys.executable, '-B', str(SCRIPT),
                '--argv-json', json.dumps(bad_argv),
                '--cwd', str(self.cwd),
                '--log-dir', str(log_parent / 'log'),
            ]
            res = subprocess.run(cmd, cwd=self.cwd, capture_output=True, text=True)
            self.assertEqual(res.returncode, 2)
            self.assertFalse(log_parent.exists())

        bad_paths = [
            '../escape',
            'sub/../../escape',
            '/abs/path',
            'constructor/../../bad',
            ''.join(rng.choices('ab/', k=6)) + '/../../x',
        ]
        for i, bad_path in enumerate(bad_paths):
            log_parent = self.root / f'prop_bad_path_{i}'
            res = run_check([sys.executable, '-c', 'pass'], self.cwd, log_parent / 'log', sources=[bad_path])
            self.assertEqual(res.returncode, 2)
            self.assertFalse(log_parent.exists())


if __name__ == '__main__':
    unittest.main()
