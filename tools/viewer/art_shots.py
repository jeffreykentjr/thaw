#!/usr/bin/env python3
"""The art screenshot set (docs/reboot/art_design.md section 5).

    tools/viewer/art_shots.py BIN OUTDIR [classic|art|both]
    tools/viewer/art_shots.py --compare DIR_A DIR_B

Fixed ticks on the committed art fixtures and the bundled sample, in one theme
or both (default both). BIN is a thaw-viewer binary. Shots are named
<shot>_<theme>.png. With --compare, every PNG present in both directories is
compared byte for byte; each difference prints DIFFERS: NAME and the exit
status is 1. The flag-off identity check runs the old and the new build into
two directories and compares their classic shots.

Every shot is deterministic: the viewer holds still at --at-tick, and pulses
run on replay time, so two runs of one build on one machine give identical
files.
"""
from __future__ import annotations

import argparse
import filecmp
from pathlib import Path
import subprocess
import sys
from typing import Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shot_list import ART_FIXTURES as FIX, capture, list_dir  # noqa: E402

SHOTS = [
    ('sample_1800', ['--at-tick', '1800']),
    ('fauna_2000', ['--frames', f'{FIX}/art_fauna.thawrec', '--at-tick', '2000']),
    ('fauna_markers_2000', ['--frames', f'{FIX}/art_fauna.thawrec', '--at-tick', '2000',
                            '--markers', 'world,fauna']),
    ('thaw_6400', ['--frames', f'{FIX}/art_thaw.thawrec', '--at-tick', '6400']),
    ('thaw_9000', ['--frames', f'{FIX}/art_thaw.thawrec', '--at-tick', '9000']),
    ('thaw_11800', ['--frames', f'{FIX}/art_thaw.thawrec', '--at-tick', '11800']),
    ('fog_team_3308', ['--frames', f'{FIX}/art_fog.thawrec', '--at-tick', '3308', '--layers', 'fog']),
    ('fog_messages_focus0_3308', ['--frames', f'{FIX}/art_fog.thawrec', '--at-tick', '3308',
                                  '--layers', 'fog,messages', '--focus', '0']),
    ('fog_focus1_3600', ['--frames', f'{FIX}/art_fog.thawrec', '--at-tick', '3600',
                         '--layers', 'fog', '--focus', '1']),
    ('repel_110', ['--frames', f'{FIX}/art_repel.thawrec', '--at-tick', '110']),
    ('repel_140', ['--frames', f'{FIX}/art_repel.thawrec', '--at-tick', '140']),
    ('repel_500', ['--frames', f'{FIX}/art_repel.thawrec', '--at-tick', '500']),
    ('repel_1310', ['--frames', f'{FIX}/art_repel.thawrec', '--at-tick', '1310']),
]
THEMES = {'classic': ['classic'], 'art': ['art'], 'both': ['classic', 'art']}


def compare(a: Path, b: Path) -> int:
    count, failed = 0, False
    for left in sorted(a.glob('*.png')):
        right = b / left.name
        if not right.is_file():
            continue
        count += 1
        if not filecmp.cmp(left, right, shallow=False):
            print(f'DIFFERS: {left.name}')
            failed = True
    print(f'compared {count} shots')
    return 1 if failed else 0


def classic_flag(binary: str) -> list[str]:
    """--classic for builds that list it; a build before the art default has neither."""
    try:
        help_text = subprocess.run([binary, '--help'], capture_output=True, text=True,
                                   errors='replace').stdout
    except OSError:
        return []
    return ['--classic'] if '--classic' in help_text else []


def main(argv: Sequence[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ['--compare']:
        if len(argv) != 3:
            print('usage: art_shots.py --compare DIR_A DIR_B', file=sys.stderr)
            return 2
        return compare(Path(argv[1]), Path(argv[2]))
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('binary', metavar='BIN')
    parser.add_argument('out', type=Path, metavar='OUTDIR')
    parser.add_argument('themes', nargs='?', default='both')
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.themes not in THEMES:
        print('themes: classic, art or both', file=sys.stderr)
        return 2
    classic = classic_flag(args.binary)
    for theme in THEMES[args.themes]:
        flag = ['--art'] if theme == 'art' else classic
        for name, view in SHOTS:
            if capture(args.binary, [*view, *flag, '--screenshot',
                                     str(args.out / f'{name}_{theme}.png')]) != 0:
                print(f'FAILED: {name} ({theme})', flush=True)
    list_dir(args.out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
