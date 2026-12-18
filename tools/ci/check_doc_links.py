#!/usr/bin/env python3
"""Check the relative links in the repository's Markdown files.

Scans every tracked ``*.md`` file (``git ls-files``), finds inline links and
images, reference definitions and HTML ``href``/``src`` attributes, and
resolves each relative target against the tracked tree. A ``#anchor`` on a
Markdown target (or on the file itself) must match one of its headings, using
GitHub's heading slugs, or an explicit ``id``/``name`` attribute.

Vendored third-party trees (any ``vendor/`` directory) are not scanned.

Links with a scheme (``https:``, ``mailto:`` and so on) and protocol-relative
``//host`` links are skipped, as is anything inside fenced code blocks or
inline code. Anchors on non-Markdown files (``#L10`` line links) are not
checked.

Prints ``file:line: target (reason)`` for each broken link and exits 1 when
there is at least one, 0 otherwise.

    python3 tools/ci/check_doc_links.py            # whole repository
    python3 tools/ci/check_doc_links.py docs/a.md  # only these files
"""
from __future__ import annotations

import argparse
import posixpath
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator, Sequence
from urllib.parse import unquote

FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})')
INLINE_CODE = re.compile(r'(`+)(?:(?!\1).)+?\1')
# [text](target "title") and ![alt](target). The text may hold one level of
# nested brackets, as in [![badge](img)](link).
INLINE_LINK = re.compile(
    r'!?\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\(\s*(<[^>]*>|[^\s()]*(?:\([^\s()]*\)[^\s()]*)*)'
    r'(?:\s+(?:"[^"]*"|\'[^\']*\'|\([^)]*\)))?\s*\)')
REFERENCE_DEF = re.compile(r'^ {0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)')
HTML_ATTR = re.compile(r'<[a-zA-Z][^>]*?\s(?:href|src)\s*=\s*["\']([^"\']*)["\']')
HTML_ID = re.compile(r'<[a-zA-Z][^>]*?\s(?:id|name)\s*=\s*["\']([^"\']+)["\']')
ATX_HEADING = re.compile(r'^ {0,3}(#{1,6})[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$')
SETEXT_UNDERLINE = re.compile(r'^ {0,3}(=+|-+)[ \t]*$')
SCHEME = re.compile(r'^[a-zA-Z][a-zA-Z0-9+.-]*:')


@dataclass(frozen=True)
class Link:
    """One link target found in a Markdown file."""

    line: int
    target: str


@dataclass(frozen=True)
class Broken:
    """A link that does not resolve, with the reason."""

    path: str
    line: int
    target: str
    reason: str

    def __str__(self) -> str:
        return f'{self.path}:{self.line}: {self.target} ({self.reason})'


def prose_lines(text: str) -> Iterator[tuple[int, str]]:
    """Yield (line number, line) for lines outside fenced code blocks."""
    fence: str | None = None
    for number, line in enumerate(text.splitlines(), 1):
        match = FENCE.match(line)
        if fence is None:
            if match:
                fence = match.group(1)
                continue
            yield number, line
        elif match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence) \
                and not line.strip()[len(match.group(1)):].strip():
            fence = None


def extract_links(text: str) -> list[Link]:
    """Return every link target in text, outside code."""
    links = []
    # A reference definition cannot interrupt a paragraph, so a line such as
    # "[+0.1, +0.2]: the" in running text is not one.
    paragraph_start = True
    previous_number = 0
    for number, line in prose_lines(text):
        if number != previous_number + 1:
            paragraph_start = True
        previous_number = number
        line = INLINE_CODE.sub('', line)
        targets = []
        for match in INLINE_LINK.finditer(line):
            targets += [inner.group(2) for inner in INLINE_LINK.finditer(match.group(1))]
            targets.append(match.group(2))
        definition = REFERENCE_DEF.match(line) if paragraph_start else None
        if definition:
            targets.append(definition.group(1))
        paragraph_start = not line.strip() or bool(definition)
        targets += [m.group(1) for m in HTML_ATTR.finditer(line)]
        for target in targets:
            if target.startswith('<') and target.endswith('>'):
                target = target[1:-1]
            if target:
                links.append(Link(number, target))
    return links


def heading_text(raw: str) -> str:
    """Approximate the rendered text of a heading's Markdown source."""
    text = re.sub(r'!?\[([^\]]*)\]\([^)]*\)', r'\1', raw)
    text = re.sub(r'<[^>]+>', '', text)
    text = text.replace('`', '').replace('*', '')
    # Underscores are emphasis only at word edges; snake_case stays.
    return re.sub(r'(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])', '', text)


def slugify(text: str) -> str:
    """Return GitHub's anchor slug for rendered heading text, before dedup."""
    text = text.strip().lower()
    text = re.sub(r'[^\w\- ]', '', text)
    return text.replace(' ', '-')


def anchors(text: str) -> set[str]:
    """Return every anchor a Markdown document defines."""
    found: set[str] = set()
    counts: dict[str, int] = {}
    previous = ''
    for _, line in prose_lines(text):
        found.update(m.group(1) for m in HTML_ID.finditer(line))
        heading = None
        match = ATX_HEADING.match(line)
        if match:
            heading = match.group(2)
        elif previous.strip() and SETEXT_UNDERLINE.match(line) \
                and not ATX_HEADING.match(previous) and not previous.lstrip().startswith(('-', '*', '>', '|')):
            heading = previous
        previous = line
        if heading is None:
            continue
        slug = slugify(heading_text(heading))
        if slug in counts:
            counts[slug] += 1
            found.add(f'{slug}-{counts[slug]}')
        else:
            counts[slug] = 0
            found.add(slug)
    return found


def is_vendored(path: str) -> bool:
    """Return whether path sits in a vendored third-party tree."""
    return 'vendor' in path.split('/')[:-1]


def tracked_files(root: Path) -> list[str]:
    """Return the repository's tracked paths, relative to root."""
    out = subprocess.run(['git', 'ls-files', '-z'], cwd=root, check=True,
                         capture_output=True, text=True).stdout
    return [p for p in out.split('\0') if p]


class Tree:
    """The tracked files and directories, with cached anchor sets."""

    def __init__(self, root: Path, files: Iterable[str]):
        self.root = root
        self.files = set(files)
        self.dirs = {''}
        for path in self.files:
            parent = posixpath.dirname(path)
            while parent not in self.dirs:
                self.dirs.add(parent)
                parent = posixpath.dirname(parent)
        self._anchors: dict[str, set[str]] = {}

    def anchors(self, path: str) -> set[str]:
        if path not in self._anchors:
            text = (self.root / path).read_text(encoding='utf-8', errors='replace')
            self._anchors[path] = anchors(text)
        return self._anchors[path]

    def check(self, source: str, link: Link) -> str | None:
        """Return why link from source is broken, or None if it resolves."""
        target = link.target
        if SCHEME.match(target) or target.startswith('//'):
            return None
        path, _, fragment = target.partition('#')
        path = unquote(path.split('?', 1)[0])
        if path:
            base = '' if path.startswith('/') else posixpath.dirname(source)
            resolved = posixpath.normpath(posixpath.join(base, path.lstrip('/')))
            if resolved == '.':
                resolved = ''
            if resolved.startswith('../') or resolved == '..':
                return 'outside the repository'
            if resolved not in self.files and resolved not in self.dirs:
                return 'no such file'
        else:
            resolved = source
        if not fragment or not resolved.endswith('.md') or resolved not in self.files:
            return None
        fragment = unquote(fragment).lower()
        fragment = fragment.removeprefix('user-content-')
        defined = {a.lower() for a in self.anchors(resolved)}
        return None if fragment in defined else 'no such anchor'


def check_files(root: Path, sources: Sequence[str], tree: Tree) -> list[Broken]:
    """Return the broken links in the given Markdown files."""
    broken = []
    for source in sources:
        text = (root / source).read_text(encoding='utf-8', errors='replace')
        for link in extract_links(text):
            reason = tree.check(source, link)
            if reason:
                broken.append(Broken(source, link.line, link.target, reason))
    return broken


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('files', nargs='*',
                        help='Markdown files to check, relative to the root (default: every tracked *.md)')
    parser.add_argument('--root', type=Path, default=None,
                        help='repository root (default: the git top level of the current directory)')
    args = parser.parse_args(argv)
    root = args.root or Path(subprocess.run(
        ['git', 'rev-parse', '--show-toplevel'], check=True, capture_output=True, text=True).stdout.strip())
    files = tracked_files(root)
    tree = Tree(root, files)
    sources = args.files or sorted(p for p in files if p.endswith('.md') and not is_vendored(p))
    broken = check_files(root, sources, tree)
    for item in broken:
        print(item)
    if broken:
        print(f'{len(broken)} broken link(s) in {len({b.path for b in broken})} file(s).', file=sys.stderr)
        return 1
    print(f'Checked {len(sources)} Markdown file(s): no broken links.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
