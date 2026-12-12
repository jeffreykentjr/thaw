#!/usr/bin/env python3
"""Fixed 900 x 740 captures of one art override for asset review.

    tools/viewer/asset_review.py BIN OUTDIR [ASSET_OVERRIDE_DIR]

Writes full.png, follow.png (scientist 0) and seat.png (restricted seat), each
with its viewer log, taking the three at once. Earlier PNGs are removed first,
so a failed capture never leaves a stale one. Exits 1 when any capture fails or
is missing.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
from typing import Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shot_list import capture  # noqa: E402

REPLAY = ['--frames', 'tests/art_fixtures/art_fauna.thawrec', '--at-tick', '2000', '--paused']
VIEWS = {
    'full': [*REPLAY, '--camera', 'full'],
    'follow': [*REPLAY, '--camera', 'follow', '--follow', '0', '--zoom', '2.3'],
    'seat': ['--seat-capture', 'tests/seat_fixtures/session_fog_r60.jsonl', '--at-seq', '3244'],
}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('binary', type=Path, metavar='BIN')
    parser.add_argument('out', type=Path, metavar='OUTDIR')
    parser.add_argument('override', type=Path, nargs='?', metavar='ASSET_OVERRIDE_DIR')
    args = parser.parse_args(argv)
    binary = str(args.binary.resolve())
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    common = ['--screenshot-size', '900x740', '--wait-frames', '90']
    if args.override:
        common += ['--asset-override', str(args.override.resolve())]
    for name in VIEWS:
        (out / f'{name}.png').unlink(missing_ok=True)

    def shoot(name: str) -> int:
        return capture(binary, [*VIEWS[name], *common, '--screenshot', str(out / f'{name}.png')],
                       log=out / f'{name}.log')

    with ThreadPoolExecutor(max_workers=len(VIEWS)) as pool:
        failed = any(rc != 0 for rc in pool.map(shoot, VIEWS))
    for name in VIEWS:
        png = out / f'{name}.png'
        if not png.exists() or png.stat().st_size == 0:
            print(f'missing capture: {name} (see {out}/{name}.log)', file=sys.stderr)
            failed = True
    if failed:
        print(f'asset review capture failed; inspect {out}/*.log', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
