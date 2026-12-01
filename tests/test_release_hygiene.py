"""Check release documentation and installed skill paths without external services."""

import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
ROOT_DOCS = (
    'README.md', 'README_CN.md', 'CHANGELOG.md', 'THIRD_PARTY_NOTICES.md',
    'CLAUDE.md', 'AGENTS.md', 'GEMINI.md',
)
DOC_TREES = ('.claude', 'config', '.agents/mcp-servers')
FENCE = re.compile(r'^[ \t]*(?:>[ \t]*)*(`{3,}|~{3,})(.*)$')
CODE_SPAN = re.compile(r'(?<!`)(`+)(?!`)(?:(?!\n[ \t]*\n).)*?(?<!`)\1(?!`)', re.S)
# Both inline/image links and reference definitions carry destinations.
LINK_START = re.compile(r'\]\(\s*|^ {0,3}\[(?:\\.|[^\]\n])+\]:[ \t]*\n?[ \t]*', re.M)
STALE_PATHS = (b'skills/nature-figure/', b'.claude/skills/select-venue/')
NATURE_SHARED_PATH = re.compile(rb'(?:\.\./)+(?:shared-references/)?nature-shared/[\w./-]*')


def markdown_destinations(source):
    prose = []
    fence = ''
    for line in source.splitlines(keepends=True):
        marker = FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence) and not marker[2].strip():
                fence = ''
        elif marker:
            fence = marker[1]
        else:
            prose.append(line)
            continue
        prose.append('\n')
    body = CODE_SPAN.sub(' ', ''.join(prose))
    for match in LINK_START.finditer(body):
        start = match.end()
        if body.startswith('<', start):
            # Keep angle-bracket placeholders intact for the caller's exclusion.
            end = body.find('>', start + 1)
            if end >= 0:
                yield body[start:end + 1]
            continue
        end = start
        depth = 0
        while end < len(body) and not body[end].isspace():
            char = body[end]
            if char == '\\' and end + 1 < len(body):
                end += 2
                continue
            if char == ')' and depth == 0:
                break
            if char == '(':
                depth += 1
            elif char == ')':
                depth -= 1
            end += 1
        yield body[start:end]


class ReleaseHygieneTests(unittest.TestCase):
    def test_diagram_requirements_exist(self):
        paths = re.findall(
            r'^\s*make_venv "\$ROOT/\.venvs/nature-diagrams" "\$ROOT/([^"]+)"',
            (ROOT / 'install.sh').read_text(), re.M,
        )
        self.assertTrue(paths, 'install.sh: missing diagram venv requirements argument')
        for path in paths:
            self.assertEqual(Path(path).name, 'requirements-diagrams.txt')
            self.assertTrue((ROOT / path).is_file(), f'install.sh: missing {path}')

    def test_relative_markdown_links(self):
        documents = [ROOT / name for name in ROOT_DOCS]
        for directory in DOC_TREES:
            documents.extend(sorted((ROOT / directory).rglob('*.md')))

        # Build a clean view so a stale local installation cannot mask a broken link.
        with TemporaryDirectory() as temp:
            build_root = Path(temp)
            for name in ('.claude', 'config'):
                (build_root / name).symlink_to(ROOT / name, target_is_directory=True)
            subprocess.run(
                [sys.executable, str(ROOT / 'scripts/build_skills.py'), '--root', temp],
                check=True, stdout=subprocess.DEVNULL,
            )
            generated = ROOT / '.agents/skills'
            broken = []
            for doc in documents:
                for dest in markdown_destinations(doc.read_text(encoding='utf-8')):
                    if any(marker in dest for marker in ('<', '{', '*')):
                        continue
                    url = urlsplit(re.sub(r'\\([()])', r'\1', dest))
                    if url.scheme or url.netloc or not url.path or url.path.startswith('/'):
                        continue
                    target = doc.parent / unquote(url.path)
                    normalized = Path(os.path.normpath(target))
                    if normalized.is_relative_to(generated):
                        target = build_root / normalized.relative_to(ROOT)
                    if not target.exists():
                        broken.append(f'{doc.relative_to(ROOT)} -> {dest}')
            self.assertFalse(broken, '\n' + '\n'.join(broken))

    def test_stale_skill_paths(self):
        files = [ROOT / 'install.sh']
        files.extend((ROOT / '.claude/skills').rglob('*'))
        stale = []
        for path in files:
            if not path.is_file() or '__pycache__' in path.parts or path.suffix == '.pyc':
                continue
            content = path.read_bytes()
            for old in STALE_PATHS:
                if old in content:
                    stale.append(f'{path.relative_to(ROOT)}: {old.decode()}')
            if b'nature-shared/' in content:
                for ref in NATURE_SHARED_PATH.findall(content):
                    if not (path.parent / ref.decode()).exists():
                        stale.append(f'{path.relative_to(ROOT)}: {ref.decode()}')
        self.assertFalse(stale, '\n' + '\n'.join(stale))
