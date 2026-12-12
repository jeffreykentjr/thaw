#!/usr/bin/env python3
"""The HUD holds still in captures (thaw-viewer/src/ui/clock.rs).

    tools/viewer/gallery_still_check.py BIN OUTDIR

Shoots the seat and replay UI galleries twice with the world hidden, waiting a
different number of frames per state each time (40, then 97), and requires the
same HUD pixels in every shot. Then takes the plain --screenshot entry points
(a seat capture watching and at the controls, and a replay follow) at two
--wait-frames counts each (30 and 72), world included, and requires the same
frame up to TOLERANCE_PX differing pixels (default 16, as determinism_check.py):
the GPU can break a depth tie on a single world edge pixel either way. The
followed scientist must also stand in the same place at either wait.

BIN is a thaw-viewer binary. OUTDIR is replaced. Exits 1 and names the shots
that differ; stops with the viewer's status when a capture fails. Needs numpy
and Pillow (the repository venv).
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shot_list import VIEWER_DIR, need_image_stack  # noqa: E402

SEAT = ['--seat-capture', 'tests/seat_fixtures/session_fog_r60.jsonl', '--at-seq', '3244']
FOLLOW = ['--frames', 'tests/art_fixtures/art_fauna.thawrec', '--at-tick', '2000',
          '--camera', 'follow', '--follow', '0', '--zoom', '2.3']
GALLERIES = {
    'seat': 'idle targeting composer alert details title pause settings debrief_win debrief_loss'.split(),
    'replay': 'replay title pause settings debrief'.split(),
}
# Modal screens intentionally suppress actor inspection.
ACTOR_STATES = {'seat': ('idle', 'targeting', 'alert'), 'replay': ('replay',)}
SHOTS = ('seat_watch', 'seat_play', 'follow')


class ViewerFailed(Exception):
    def __init__(self, returncode: int):
        self.returncode = returncode


def view(binary: str, args: list[str], log: Path, extra_env: dict[str, str] | None = None) -> None:
    with open(log, 'w') as stream:
        rc = subprocess.run([binary, *args], cwd=VIEWER_DIR, env={**os.environ, **(extra_env or {})},
                            stdout=stream, stderr=subprocess.STDOUT).returncode
    if rc != 0:
        raise ViewerFailed(rc)


def shoot(binary: str, frames: int, folder: Path) -> None:
    gallery_env = {'THAW_GALLERY_HUD_ONLY': '1', 'THAW_GALLERY_FRAMES': str(frames)}
    view(binary, [*SEAT, '--seat-play', '--ui-gallery', str(folder / 'seat')], folder / 'seat.log',
         gallery_env)
    view(binary, [*FOLLOW, '--ui-gallery', str(folder / 'replay')], folder / 'replay.log', gallery_env)
    wait = str(frames * 3 // 4)
    shots = folder / 'shot'
    shots.mkdir(parents=True, exist_ok=True)
    common = ['--screenshot-size', '1920x1080', '--wait-frames', wait]
    for name, args in (('seat_watch', SEAT), ('seat_play', [*SEAT, '--seat-play']), ('follow', FOLLOW)):
        view(binary, [*args, *common, '--screenshot', str(shots / f'{name}.png')], shots / f'{name}.log')


def compare(out: Path, tolerance: int) -> tuple[int, list[str]]:
    from PIL import Image, ImageChops
    expected = {Path(gallery) / f'{state}_{width}.png'
                for gallery, states in GALLERIES.items() for state in states for width in (1920, 900)}
    expected |= {Path('shot') / f'{name}.png' for name in SHOTS}
    shots = sorted(expected)
    bad = []
    for wait in ('short', 'long'):
        actual = {p.relative_to(out / wait) for p in (out / wait).rglob('*.png')}
        if actual != expected:
            bad.append(f'{wait}: missing {sorted(map(str, expected - actual))}; '
                       f'unexpected {sorted(map(str, actual - expected))}')
    for rel in shots:
        if not all((out / wait / rel).is_file() for wait in ('short', 'long')):
            continue
        a = Image.open(out / 'short' / rel).convert('RGB')
        b = Image.open(out / 'long' / rel).convert('RGB')
        if a.size != b.size:
            bad.append(f'{rel}: image sizes differ: {a.size}, {b.size}')
            continue
        diff = ImageChops.difference(a, b)
        box = diff.getbbox()
        if not box:
            continue
        # The HUD-only gallery must match exactly; a frame with the world may
        # differ on a few edge pixels.
        allowed = tolerance if rel.parts[0] == 'shot' else 0
        count = sum(1 for px in diff.getdata() if px != (0, 0, 0))
        if count > allowed:
            bad.append(f'{rel}: {count} pixels differ in {box}')
    # The followed scientist stands in the same place at either wait: the
    # gallery's camera snaps to its target rather than easing toward it.
    for gallery, states in ACTOR_STATES.items():
        try:
            a = json.loads((out / 'short' / gallery / 'actor_clear.json').read_text())['actor_at']
            b = json.loads((out / 'long' / gallery / 'actor_clear.json').read_text())['actor_at']
        except (OSError, KeyError, ValueError) as error:
            bad.append(f'{gallery}: no actor_clear.json ({error})')
            continue
        names = {f'{state}_{width}' for state in states for width in (1920, 900)}
        if len(a) != len(b) or [row[0] for row in a] != [row[0] for row in b]:
            bad.append(f'{gallery}: actor rows differ between waits')
            continue
        if len(a) != len(names) or {row[0] for row in a} != names:
            bad.append(f'{gallery}: actor rows do not cover the requested states')
            continue
        for (shot, p), (_, q) in zip(a, b):
            if max(abs(p[0] - q[0]), abs(p[1] - q[1])) > 0.5:
                bad.append(f'{gallery}/{shot}: the scientist moved from {p} to {q} between waits')
    return len(shots), bad


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('binary', metavar='BIN')
    parser.add_argument('out', type=Path, metavar='OUTDIR')
    args = parser.parse_args(argv)
    need_image_stack()
    out = args.out.resolve()
    shutil.rmtree(out, ignore_errors=True)
    for wait in ('short', 'long'):
        (out / wait).mkdir(parents=True)
    try:
        shoot(args.binary, 40, out / 'short')
        shoot(args.binary, 97, out / 'long')
    except ViewerFailed as failure:
        return failure.returncode
    count, bad = compare(out, int(os.environ.get('TOLERANCE_PX') or 16))
    print(f'{count} shots compared')
    for line in bad:
        print(line)
    return 1 if bad or not count else 0


if __name__ == '__main__':
    sys.exit(main())
