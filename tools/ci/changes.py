#!/usr/bin/env python3
"""Decide which CI jobs a push needs.

Used by the `changes` job in .github/workflows/ci.yml; runs locally too:

    python3 tools/ci/changes.py <base-sha> [<head-sha>]

Prints code, sim, pixel, rust and viewer booleans, and appends the same lines
to $GITHUB_OUTPUT when that is set.

  code   a changed file needs the fast Python tier. Paper code and artifacts
         use the always-on paper job. Rust and viewer builds have their own
         input gates below.
  sim    some changed file is sim, runner or controller code. Gates the sim
         Python tier (the heavy sim-backed suites, the validation suite and
         the determinism witness).
  pixel  the optional official LeRobot writer/loader check is needed.
  rust   the root Cargo workspace check is needed.
  viewer the thaw-viewer workspace check is needed.

An empty or unknown base means there is nothing trustworthy to compare
against, so every output is true. The workflow picks the base.

Patterns use shell `case` semantics: `*` also matches `/`. Each rule list is
checked in order and the first match decides.
"""
from __future__ import annotations

import argparse
from fnmatch import fnmatchcase
import os
import subprocess
import sys
from typing import Sequence

Rules = Sequence[tuple[tuple[str, ...], bool]]
FLAGS = ('code', 'sim', 'pixel', 'rust', 'viewer')

# Documentation: Markdown anywhere, docs/, run records under rebuttal/runs/.
# Files under docs/ that tests or the witness read are not documentation.
DOCS: Rules = (
    (('docs/reboot/community_registry_v1.json', 'docs/reboot/certification/*'), False),
    (('docs/reboot/witness/*',), False),  # witness references
    (('docs/rulebook.md',), False),       # tools/test_processing_yield_docs.py
    (('docs/api.md',), False),            # tools/test_message_cost_mirror.py
    (('*.md', 'docs/*', 'rebuttal/runs/*', 'paper/*', 'tools/paper/*', 'output/pdf/*'), True),
)

# Code the heavy sim-backed suites exercise, plus the build and CI inputs
# every tier depends on.
SIM: Rules = (
    (('thaw-sim/*', 'thaw-protocol/*', 'thaw-bridge/*'), True),
    (('.cargo/*', 'rust-toolchain*', 'pytest.ini', 'docs/reboot/witness/*'), True),
    (('tools/baselines/*', 'tools/seat/*', 'tools/worlds/*', 'tools/engine/*', 'openreward/*'), True),
    (('tools/g3_verify_supply.py', 'tools/g3_sample_supply.py', 'tools/test_g3_sample_supply.py'), True),
    (('tools/g3_full_supply_episode.py', 'tools/test_g3_full_supply_episode.py'), True),
    (('tools/experiments/run_level_matrix.py', 'episodes/*', 'thaw-rules.json'), True),
    (('tools/generate_tech_graph.py', 'tools/test_generate_tech_graph.py',
      'tools/generated_research_policy.py', 'tools/test_generated_research_policy.py',
      'tools/verify_generated_research.py', 'tools/test_verify_generated_research.py'), True),
    (('tools/validation_suite.py', 'tools/smoke_test.py'), True),
    (('requirements-pixel.txt', 'requirements-rlds.txt'), False),  # offline exporters only
    (('Cargo.toml', 'Cargo.lock', 'requirements*.txt'), True),
    (('.github/workflows/ci.yml', 'tools/ci/*'), True),
)

# Compile only the Rust component whose inputs changed. Workflow edits are
# checked through the selected behavioral suites, without rebuilding unrelated
# native rendering dependencies.
RUST: Rules = (
    (('thaw-sim/*', 'thaw-protocol/*', 'thaw-bridge/*', 'episodes/*', 'thaw-rules.json'), True),
    (('Cargo.toml', 'Cargo.lock', '.cargo/*', 'rust-toolchain*'), True),
)

VIEWER: Rules = (
    (('thaw-viewer/*', 'thaw-protocol/*', 'tools/viewer/*'), True),
    (('Cargo.toml', 'Cargo.lock', '.cargo/*', 'rust-toolchain*'), True),
)

PIXEL: Rules = (
    (('tools/pixel/*', 'requirements-pixel.txt', 'requirements-rlds.txt'), True),
    (('tools/seat/offline_capture.py', 'tools/seat/null_frame_gate.py'), True),
    (('.github/workflows/ci.yml', 'tools/ci/*'), True),
)


def matches(path: str, rules: Rules) -> bool:
    """Return the result of the first rule whose pattern matches path."""
    for patterns, result in rules:
        if any(fnmatchcase(path, pattern) for pattern in patterns):
            return result
    return False


def classify(paths: Sequence[str]) -> tuple[dict[str, bool], list[str]]:
    """Return the selected flags and one log line per non-docs path."""
    selected = dict.fromkeys(FLAGS, False)
    log = []
    for path in paths:
        if not path or matches(path, DOCS):
            continue
        selected['code'] = True
        selected['rust'] |= matches(path, RUST)
        selected['viewer'] |= matches(path, VIEWER)
        selected['pixel'] |= matches(path, PIXEL)
        is_sim = matches(path, SIM)
        selected['sim'] |= is_sim
        log.append(f"{'sim' if is_sim else 'code'}: {path}")
    return selected, log


def is_commit(rev: str) -> bool:
    return bool(rev) and subprocess.run(
        ['git', 'cat-file', '-e', f'{rev}^{{commit}}'],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0


def changed_paths(base: str, head: str) -> list[str]:
    # --no-renames: a move lists both paths.
    out = subprocess.run(['git', 'diff', '--name-only', '--no-renames', base, head],
                         check=True, capture_output=True, text=True).stdout
    return out.splitlines()


def emit(selected: dict[str, bool]) -> None:
    lines = [f'{flag}={str(selected[flag]).lower()}' for flag in FLAGS]
    print('\n'.join(lines), flush=True)
    github_output = os.environ.get('GITHUB_OUTPUT')
    if github_output:
        with open(github_output, 'a', encoding='utf-8') as stream:
            stream.write('\n'.join(lines) + '\n')


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('base', nargs='?', default='',
                        help='green ancestor to compare with; empty runs everything')
    parser.add_argument('head', nargs='?', default='HEAD', help='commit under test (default HEAD)')
    args = parser.parse_args(argv)
    if not is_commit(args.base):
        print('No usable base commit; running everything.')
        emit(dict.fromkeys(FLAGS, True))
        return 0
    selected, log = classify(changed_paths(args.base, args.head))
    for line in log:
        print(line)
    emit(selected)
    return 0


if __name__ == '__main__':
    sys.exit(main())
