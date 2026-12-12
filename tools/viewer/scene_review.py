#!/usr/bin/env python3
"""Fixed native 1080p art-review captures from one viewer binary.

    tools/viewer/scene_review.py BIN OUTDIR [ASSET_OVERRIDE_DIR]

Captures full.png and follow_s0.png (art_fauna.thawrec at tick 2000) and
seat_1040.png and seat_3244.png (the seat session fixture), each with its
viewer log beside it, then prints the SHA-256 of every PNG in OUTDIR. Stops
with the viewer's exit status when a capture fails, and exits 1 when a replay
log names a tick other than 2000.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import re
import sys
from typing import Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shot_list import capture  # noqa: E402

REC = 'tests/art_fixtures/art_fauna.thawrec'
SEAT = 'tests/seat_fixtures/session_fog_r60.jsonl'
COMMON = ['--screenshot-size', '1920x1080', '--wait-frames', '120']


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('binary', type=Path, metavar='BIN')
    parser.add_argument('out', type=Path, metavar='OUTDIR')
    parser.add_argument('override', type=Path, nargs='?', metavar='ASSET_OVERRIDE_DIR')
    args = parser.parse_args(argv)
    binary = str(args.binary.resolve())
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    override = ['--asset-override', str(args.override.resolve())] if args.override else []

    def shoot(name: str, view: list[str]) -> None:
        rc = capture(binary, [*view, *override, *COMMON, '--screenshot', str(out / f'{name}.png')],
                     log=out / f'{name}.log')
        if rc != 0:
            raise SystemExit(rc)

    shoot('full', ['--frames', REC, '--at-tick', '2000', '--camera', 'full', '--paused'])
    shoot('follow_s0', ['--frames', REC, '--at-tick', '2000', '--camera', 'follow', '--follow', '0',
                        '--zoom', '2.3', '--paused'])
    for shot in ('full', 'follow_s0'):
        log = (out / f'{shot}.log').read_text(errors='replace')
        if re.search(r'^capture tick:', log, re.M) and not re.search(r'^capture tick: 2000$', log, re.M):
            print(f'unexpected replay tick in {out}/{shot}.log', file=sys.stderr)
            return 1
    for seq in ('1040', '3244'):
        shoot(f'seat_{seq}', ['--seat-capture', SEAT, '--at-seq', seq])
    for png in sorted(out.glob('*.png')):
        print(f'{hashlib.sha256(png.read_bytes()).hexdigest()}  {png}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
