#!/usr/bin/env python3
"""Render the same captures more than once and require identical pixels.

    tools/viewer/determinism_check.py BIN [OUTDIR]

Two runs of a 15 s follow clip, and three runs each of four stills: a full-map
still, a seat still, and the paper's Figure 5 captures (5a: the repel fauna
frame, art_repel.thawrec paused at tick 900 following scientist 1 at zoom 1.7;
5b: the active human seat, seat 3244 with --seat-play), both at 1920x1080 with
--wait-frames 120 as the paper captures them. tools/viewer/capture_pixels.py
compares each set; exits 1 when any differs, and stops with the viewer's
status when a capture fails.

A frame counts as different when more than TOLERANCE_PX RGB pixels differ in a
clip, or channel bytes in a still (default 16): the GPU can break a depth tie
on a single edge pixel either way. In the clip a pixel differs only when a
channel moves by more than LEVEL_TOLERANCE levels (default 8). Bevy's bloom
settles into one of two states per process, about 1 run in 15, and in the
other state the brightest pixels (lit windows, glowing particles) come out 1
to 4 levels apart on some frames. The world and effect state was hashed
identical frame by frame in both states (2026-10-01, captures under
thaw-look-shared/captures/vfx/determinism), and with bloom off 40 runs matched,
so the clip tolerates that and still catches a real change. Stills keep the
decoded channel-byte comparison.

CAMERA=ego runs the first-person set instead (--camera ego): a 10 s walking
clip (art_thaw from tick 6180, scientist 1), a 10 s clip of scientist 0 of
art_pacing walking out, gathering and working at the station (the hand and a
teammate's cargo first come into view mid-clip), and four stills (the repel
frame at tick 900, where a leviathan holds the eye's zone; the fauna fixture at
tick 2000; the seat at seq 3244; a world-only seat still at tick 400, the
dataset frame), and a still with a message arc and its caption up (art_fog at
tick 3250 from a fixed eye looking at the recipient, intent.rs). CAMERA=all
runs both sets. PYTHON names the repository Python (default .venv/bin/python;
a name on PATH works) and is passed to the viewer. OUTDIR defaults to a new
temporary directory.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Sequence

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[1]
sys.path.insert(0, str(TOOLS))
from shot_list import VIEWER_DIR  # noqa: E402

SEAT = 'tests/seat_fixtures/session_fog_r60.jsonl'
CLIP_SIZE = ['--screenshot-size', '1280x720', '--wait-frames', '20', '--clip-fps', '30']
ISO_CLIPS = [('clip', '--frames tests/art_fixtures/art_fauna.thawrec --at-tick 1870 --camera follow '
                      '--follow 0 --zoom 2.3 --clip-seconds 15')]
ISO_STILLS = [
    ('full', '--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --camera full --paused '
             '--wait-frames 30'),
    ('seat', f'--seat-capture {SEAT} --at-seq 3244 --wait-frames 30'),
    ('fig5a', '--frames tests/art_fixtures/art_repel.thawrec --at-tick 900 --camera follow --follow 1 '
              '--zoom 1.7 --paused --wait-frames 120'),
    ('fig5b', f'--seat-capture {SEAT} --at-seq 3244 --seat-play --wait-frames 120'),
]
EGO_CLIPS = [
    ('ego_clip', '--frames tests/art_fixtures/art_thaw.thawrec --at-tick 6180 --camera ego --follow 1 '
                 '--clip-seconds 10'),
    ('ego_work_clip', '--frames tests/art_fixtures/art_pacing.thawrec --at-tick 0 --camera ego '
                      '--follow 0 --clip-seconds 10'),
]
EGO_STILLS = [
    ('ego_repel', '--frames tests/art_fixtures/art_repel.thawrec --at-tick 900 --camera ego --follow 1 '
                  '--paused --wait-frames 120'),
    ('ego_fauna', '--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --camera ego --follow 0 '
                  '--paused --wait-frames 60'),
    ('ego_seat', f'--seat-capture {SEAT} --at-seq 3244 --camera ego --wait-frames 60'),
    ('ego_dataset', f'--seat-capture {SEAT} --at-tick 400 --camera ego --world-only --wait-frames 60'),
    ('ego_arc', '--frames tests/art_fixtures/art_fog.thawrec --at-tick 3250 --camera ego --follow 1 '
                '--ego-at 0.2564,0.6397,-5.7,6 --paused --wait-frames 60'),
]


class ViewerFailed(Exception):
    def __init__(self, returncode: int):
        self.returncode = returncode


def view(binary: str, args: list[str], log: Path, env: dict[str, str]) -> None:
    with open(log, 'w') as stream:
        rc = subprocess.run([binary, *args], cwd=VIEWER_DIR, env=env, stdout=stream,
                            stderr=subprocess.STDOUT).returncode
    if rc != 0:
        raise ViewerFailed(rc)


def clip_seconds(args: list[str]) -> int:
    return int(args[args.index('--clip-seconds') + 1]) if '--clip-seconds' in args else 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('binary', type=Path, metavar='BIN')
    parser.add_argument('out', type=Path, nargs='?', metavar='OUTDIR')
    args = parser.parse_args(argv)
    binary = str(args.binary.resolve())
    out = (args.out or Path(tempfile.mkdtemp())).resolve()
    out.mkdir(parents=True, exist_ok=True)
    requested = os.environ.get('PYTHON') or str(ROOT / '.venv/bin/python')
    found = shutil.which(requested)
    if not found:
        print(f'Python not found: {requested} (set PYTHON to the repository virtual environment)',
              file=sys.stderr)
        return 2
    python = os.path.abspath(found)
    env = dict(os.environ, PYTHON=python)
    camera = os.environ.get('CAMERA') or 'iso'
    if camera not in ('iso', 'ego', 'all'):
        print('CAMERA must be iso, ego or all', file=sys.stderr)
        return 2
    clips = (ISO_CLIPS if camera != 'ego' else []) + (EGO_CLIPS if camera != 'iso' else [])
    stills = (ISO_STILLS if camera != 'ego' else []) + (EGO_STILLS if camera != 'iso' else [])

    try:
        for name, spec in clips:
            for side in 'ab':
                target = out / f'{name}_{side}.rgba'
                target.unlink(missing_ok=True)
                view(binary, [*spec.split(), *CLIP_SIZE, '--clip', str(target)],
                     out / f'{name}_{side}.log', env)
        for name, spec in stills:
            for take in '123':
                target = out / f'{name}_{take}.png'
                target.unlink(missing_ok=True)
                view(binary, [*spec.split(), '--screenshot-size', '1920x1080', '--screenshot', str(target)],
                     out / f'{name}_{take}.log', env)
    except ViewerFailed as failure:
        return failure.returncode

    tolerance = os.environ.get('TOLERANCE_PX') or '16'
    levels = os.environ.get('LEVEL_TOLERANCE') or '8'
    pixels = [python, str(TOOLS / 'capture_pixels.py')]
    failed = False
    for name, spec in clips:
        failed |= subprocess.run([*pixels, 'clip', '--width', '1280', '--height', '720', '--frames',
                                  str(clip_seconds(spec.split()) * 30), '--tolerance-px', tolerance,
                                  '--level-tolerance', levels, str(out / f'{name}_a.rgba'),
                                  str(out / f'{name}_b.rgba')], cwd=VIEWER_DIR, env=env).returncode != 0
    for name, _ in stills:
        failed |= subprocess.run([*pixels, 'still', '--width', '1920', '--height', '1080',
                                  '--tolerance-bytes', tolerance,
                                  *(str(out / f'{name}_{take}.png') for take in '123')],
                                 cwd=VIEWER_DIR, env=env).returncode != 0
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
