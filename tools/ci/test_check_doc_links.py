"""Offline tests for tools/ci/check_doc_links.py.

Run with ``python -m pytest -q tools/ci/test_check_doc_links.py`` or
``python -m unittest tools/ci/test_check_doc_links.py``.
"""
from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_doc_links as cdl  # noqa: E402


class SlugTests(unittest.TestCase):
    def test_github_slugs(self):
        cases = {
            'Build and run': 'build-and-run',
            'The `rules` request': 'the-rules-request',
            'What CI runs, and the test tiers': 'what-ci-runs-and-the-test-tiers',
            'Step 1.1: set up': 'step-11-set-up',
            '**Bold** and _emphasis_': 'bold-and-emphasis',
            'snake_case names': 'snake_case-names',
            'See [the docs](x.md)': 'see-the-docs',
        }
        for heading, slug in cases.items():
            with self.subTest(heading=heading):
                self.assertEqual(cdl.slugify(cdl.heading_text(heading)), slug)

    def test_duplicate_and_setext_and_explicit_anchors(self):
        text = ('# Notes\n\n## Notes\n\nSetext title\n------------\n\n'
                '<a id="custom-spot"></a>\n\n```\n# not a heading\n```\n')
        self.assertEqual(cdl.anchors(text), {'notes', 'notes-1', 'setext-title', 'custom-spot'})


class ExtractTests(unittest.TestCase):
    def targets(self, text):
        return [(link.line, link.target) for link in cdl.extract_links(text)]

    def test_inline_image_reference_and_html(self):
        text = ('See [a](a.md#top) and ![img](i.png "title").\n'
                '\n[ref]: <b c.md>\n'
                '<img src="pic.png"> <a href="d.md">d</a>\n'
                '[![badge](badge.svg)](link.md)\n')
        self.assertEqual(self.targets(text), [
            (1, 'a.md#top'), (1, 'i.png'), (3, 'b c.md'),
            (4, 'pic.png'), (4, 'd.md'), (5, 'badge.svg'), (5, 'link.md')])

    def test_code_is_ignored(self):
        text = 'Use `[x](missing.md)` here.\n\n```md\n[y](missing.md)\n```\n~~~\n[z](q.md)\n~~~\n'
        self.assertEqual(self.targets(text), [])

    def test_reference_definition_needs_a_paragraph_start(self):
        text = 'An interval\n[+0.0, +0.1]: the value\n\n[ok]: real.md\n'
        self.assertEqual(self.targets(text), [(4, 'real.md')])


class RepoTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        files = {
            'README.md': ('# Top\n\n[guide](docs/guide.md#usage) [dir](docs/) '
                          '[root](/docs/guide.md) [web](https://example.com/x.md) '
                          '[mail](mailto:a@b.c) [self](#top) [line](tool.py#L3)\n'),
            'docs/guide.md': ('# Guide\n\n## Usage\n\n[back](../README.md) '
                              '[gone](../paper/fig.png) [bad](../README.md#nowhere) '
                              '[up](../../outside.md) [space](my%20file.md)\n'),
            'docs/my file.md': '# Spaced\n',
            'tool.py': 'print()\n',
            'vendor/lib/README.md': '[x](missing.md)\n',
            'untracked.md': '',
        }
        for path, text in files.items():
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            (self.root / path).write_text(text)
        subprocess.run(['git', 'init', '-q'], cwd=self.root, check=True)
        tracked = [p for p in files if p != 'untracked.md']
        subprocess.run(['git', 'add', *tracked], cwd=self.root, check=True)

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = cdl.main(['--root', str(self.root), *args])
        return code, out.getvalue()

    def test_reports_each_broken_link_with_file_and_line(self):
        code, out = self.run_main()
        self.assertEqual(code, 1)
        self.assertEqual(out.splitlines(), [
            'docs/guide.md:5: ../paper/fig.png (no such file)',
            'docs/guide.md:5: ../README.md#nowhere (no such anchor)',
            'docs/guide.md:5: ../../outside.md (outside the repository)',
        ])

    def test_vendored_trees_are_skipped_but_can_be_named(self):
        _, out = self.run_main()
        self.assertNotIn('vendor/', out)
        code, out = self.run_main('vendor/lib/README.md')
        self.assertEqual(code, 1)
        self.assertIn('vendor/lib/README.md:1: missing.md (no such file)', out)

    def test_untracked_targets_do_not_count(self):
        (self.root / 'link.md').write_text('[u](untracked.md)\n')
        subprocess.run(['git', 'add', 'link.md'], cwd=self.root, check=True)
        code, out = self.run_main('link.md')
        self.assertEqual(code, 1)
        self.assertIn('link.md:1: untracked.md (no such file)', out)

    def test_clean_tree_exits_zero(self):
        code, out = self.run_main('README.md')
        self.assertEqual(code, 0)
        self.assertIn('no broken links', out)

    def test_help(self):
        result = subprocess.run([sys.executable, str(Path(cdl.__file__)), '--help'],
                                capture_output=True, text=True, check=True)
        self.assertIn('relative links', result.stdout)


if __name__ == '__main__':
    unittest.main()
