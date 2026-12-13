#!/usr/bin/env python3
"""A/B one candidate branch against the integration tip for the look review.

Usage: tools/viewer/ab_merge.py BRANCH LABEL
  e.g. tools/viewer/ab_merge.py wip/look-terrain terrain_snow2
BRANCH is measured as pushed (origin/BRANCH): commit and push first, and
pass it without the origin/ prefix. Use a new LABEL for every run.

It pins A (the integration tip) and B (A merged with BRANCH) at the start,
builds both release binaries fresh in a worktree and target dir of their
own, stops with BUILD FAILED (exit 4) or MERGE CONFLICT (exit 3) instead of
measuring a stale binary, captures both sides with that side's own shotset
(world-only frames, no clips, no HUD states), prints the art-bible pass-band
hits per camera, and runs the framing guard (scientists moved over 20 px).

Accept rule: no camera may lose a check in B against A. Quote the == A and
== B lines from this output when reporting, and confirm both binaries are
newer than the run start.

Environment:
  THAW_LOOK_BASE    integration ref (default origin/main)
  THAW_LOOK_SHARED  shared output folder (binaries, ab/LABEL/{A,B}, logs)
  THAW_AB_ROOT      where the A/B worktrees go (default: .worktrees
                    in the main checkout, even when run from a worktree)
  THAW_AB_TARGETS   where their cargo target dirs go (default: each A/B
                    worktree's own thaw-viewer/target)
  AB_BEFORE, AB_TARGET  optional --compare directories for shotset
  PKG_CONFIG_PATH   passed through (needed on machines without wayland-devel)

Everything printed also goes to $THAW_LOOK_SHARED/ab/LABEL.summary, the file
to quote from. Each side runs its own tree's tools/viewer/shotset.py, or
shotset.sh in a tree from before the port. tools/viewer/test_shotset_ports.py
runs it against a scratch repository with offline fakes.
"""
from __future__ import annotations

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import IO, Sequence

CAMERAS = ('full', 'follow_s0', 'seat_3244', 'seat_1040')


class Tee:
    """Write to stdout and the summary file."""

    def __init__(self, path: Path) -> None:
        self.file: IO[str] = open(path, 'w')

    def write(self, text: str) -> None:
        for stream in (sys.stdout, self.file):
            stream.write(text)
            stream.flush()


class Failed(Exception):
    def __init__(self, returncode: int) -> None:
        self.returncode = returncode


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 2:
        print(__doc__.split('\n\n', 1)[1].split('\nEverything printed', 1)[0])
        return 2
    branch, label = args
    repo = Path(__file__).resolve().parents[2]
    common = subprocess.run(['git', '-C', str(repo), 'rev-parse', '--path-format=absolute',
                             '--git-common-dir'], capture_output=True, text=True, check=True).stdout.strip()
    main_checkout = os.path.dirname(common)
    base = os.environ.get('THAW_LOOK_BASE') or 'origin/main'
    shared = Path(os.environ.get('THAW_LOOK_SHARED') or f'{main_checkout}/../thaw-look-shared')
    track = branch.rsplit('/', 1)[-1]
    worktree = Path(os.environ.get('THAW_AB_ROOT') or f'{main_checkout}/.worktrees') / f'thaw-ab-{track}'
    # Never inherit the caller's target: A and B must build in this worktree's own.
    targets = os.environ.get('THAW_AB_TARGETS')
    target_dir = f'{targets}/{track}' if targets else f'{worktree}/thaw-viewer/target'
    env = dict(os.environ, CARGO_TARGET_DIR=target_dir)
    (shared / 'ab').mkdir(parents=True, exist_ok=True)
    worktree.parent.mkdir(parents=True, exist_ok=True)
    out = Tee(shared / 'ab' / f'{label}.summary')

    def run(command: list[str], cwd: Path = worktree, check: bool = True) -> str:
        """Run with output to the summary; a failure stops the run (as set -e did)."""
        result = subprocess.run(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True)
        if check and result.returncode != 0:
            out.write(result.stdout)
            raise Failed(result.returncode)
        return result.stdout

    def say(text: str) -> None:
        out.write(text + '\n')

    def build(side: str) -> bool:
        result = subprocess.run(['cargo', 'build', '--release', '-q'], cwd=worktree / 'thaw-viewer', env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        out.write(result.stdout)
        if result.returncode != 0:
            return False
        shutil.copy(Path(target_dir) / 'release/thaw-viewer', shared / f'ab_{label}_{side}.bin')
        return True

    def shotset(*shot_args: str) -> subprocess.CompletedProcess[str]:
        tool = worktree / 'tools/viewer/shotset.py'
        command = [sys.executable, str(tool)] if tool.exists() else [str(worktree / 'tools/viewer/shotset.sh')]
        return subprocess.run([*command, *shot_args], cwd=worktree, env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True)

    try:
        if not worktree.is_dir():
            run(['git', '-C', str(repo), 'worktree', 'add', '-q', '--detach', str(worktree), base], cwd=repo)
        run(['git', 'fetch', '-q', 'origin'])
        # Pin both sides now, so a tip or branch that moves mid-run cannot mix trees.
        a_rev = run(['git', 'rev-parse', base]).strip()
        b_rev = run(['git', 'rev-parse', f'origin/{branch}']).strip()
        a_short = run(['git', 'rev-parse', '--short', a_rev]).strip()
        b_short = run(['git', 'rev-parse', '--short', b_rev]).strip()
        say(f'A = {base} {a_short}; B = {a_rev} + {branch} {b_short}')
        run(['git', 'checkout', '-q', '--detach', a_rev])
        for stale in (shared / f'ab_{label}_A.bin', shared / f'ab_{label}_B.bin',
                      shared / 'ab' / f'{label}.A.log', shared / 'ab' / f'{label}.B.log'):
            stale.unlink(missing_ok=True)
        shutil.rmtree(shared / 'ab' / label, ignore_errors=True)
        if not build('A'):
            say('BUILD FAILED (A)')
            return 4
        merge = subprocess.run(['git', 'merge', '-q', '--no-edit', b_rev], cwd=worktree, env=env,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        out.write(merge.stdout)
        if merge.returncode != 0:
            say('MERGE CONFLICT')
            run(['git', 'merge', '--abort'])
            return 3
        m_rev = run(['git', 'rev-parse', 'HEAD']).strip()
        if not build('B'):
            say('BUILD FAILED (B)')
            return 4
        compare = ['--no-compare']
        if os.environ.get('AB_BEFORE'):
            compare = ['--compare', os.environ['AB_BEFORE'],
                       *([os.environ['AB_TARGET']] if os.environ.get('AB_TARGET') else [])]
        # Each side is captured with its own tree's shotset, so capture flags match the binary.
        for side, rev in (('A', a_rev), ('B', m_rev)):
            run(['git', 'checkout', '-q', '--detach', rev])
            result = shotset(str(shared / f'ab_{label}_{side}.bin'), str(shared / 'ab' / label / side),
                             '--no-clip', '--no-hud', *compare)
            (shared / 'ab' / f'{label}.{side}.log').write_text(result.stdout)
        for side in 'AB':
            say(f'== {side}')
            for camera in CAMERAS:
                measure = shared / 'ab' / label / side / f'measure_{camera}.txt'
                hits = re.findall(r'[0-9]*/12', measure.read_text(errors='replace')) if measure.is_file() else []
                say(f'{camera} {hits[0] if hits else "?"}')
        # Framing guard: B's scientists against A's, same cameras and ticks.
        guard = shotset('-', str(shared / 'ab' / label / 'B'), '--no-compare', '--framing-ref',
                        str(shared / 'ab' / label / 'A'))
        for line in guard.stdout.splitlines():
            if line.startswith(('WARNING: framing', 'framing ')):
                say(line)
    except Failed as failure:
        return failure.returncode
    return 0


if __name__ == '__main__':
    sys.exit(main())
