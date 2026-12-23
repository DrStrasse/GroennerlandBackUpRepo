#!/usr/bin/env python3
"""Tests for fast_agent compact outputs. Run: python3 scripts/test_fast_agent.py
Asserts outputs stay small and counts-only modes really are counts-only."""
import subprocess, sys, tempfile, os, unittest

FA = [sys.executable, 'scripts/fast_agent.py']

def run(*args):
    return subprocess.run([*FA, *args], capture_output=True, text=True, timeout=120)

class FastAgentTest(unittest.TestCase):
    def test_headings_small(self):
        r = run('headings', '--limit', '50', 'AGENTS.md')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('## 0.', r.stdout)
        self.assertLess(len(r.stdout), 20000)

    def test_count_only_number(self):
        r = run('count', 'HEAD:scripts', '--ext', '.py')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(r.stdout.strip().startswith('count='))
        self.assertLess(len(r.stdout.splitlines()), 3)

    def test_grep_count_mode(self):
        r = run('grep', 'def cmd_', '--ref', 'HEAD', '--path', 'scripts/fast_agent.py', '--count')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('matches=', r.stdout)
        self.assertLess(len(r.stdout.splitlines()), 3)

    def test_budget_ranks_big_first(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, 'big.md'), 'w').write('x' * 30000)
            open(os.path.join(d, 'small.md'), 'w').write('# hi\n')
            r = run('budget', d)
            self.assertEqual(r.returncode, 0, r.stderr)
            lines = r.stdout.splitlines()
            self.assertIn('big.md', lines[1])
            self.assertLessEqual(len(lines), 17)

    def test_show_capped(self):
        r = run('show', 'HEAD:AGENTS.md', '--lines', '5')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLessEqual(len(r.stdout.splitlines()), 6)

    def test_ls_top_level_only(self):
        r = run('ls', 'HEAD:scripts')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('total_files_under=', r.stdout)
        self.assertLess(len(r.stdout), 8000)

if __name__ == '__main__':
    unittest.main(verbosity=0)
