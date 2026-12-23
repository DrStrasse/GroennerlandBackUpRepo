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

    def test_images_summary_only(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, 'img.md')
            r = run('images', 'HEAD:previews', '--out', out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('images=', r.stdout)
            self.assertLess(len(r.stdout.splitlines()), 3)
            self.assertTrue(os.path.getsize(out) > 0)

    def test_previewindex_no_render(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, 'idx.html')
            r = run('previewindex', 'HEAD', '--out', out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('previews=', r.stdout)
            self.assertIn('github.com', open(out).read())

    def test_contactsheet_dummy_images(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, 'a.png'), 'wb').write(b'not-a-png')
            out = os.path.join(d, 'sheet.html')
            r = run('contactsheet', d, '--out', out, '--limit', '5')
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('sheet=1', r.stdout)

    def test_publishprep_file(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, 'prep.md')
            r = run('publishprep', '--out', out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('prep=', r.stdout)
            self.assertIn('Publication prep', open(out).read())

    def test_catalog_single_ref(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, 'cat.md')
            r = run('catalog', '--refs', 'HEAD', '--out', out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn('projects=1', r.stdout)
            self.assertIn('total_preview_html', open(out).read())

if __name__ == '__main__':
    unittest.main(verbosity=0)
