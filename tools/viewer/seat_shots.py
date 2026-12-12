#!/usr/bin/env python3
"""The seat view's screenshots (HS-4a, docs/reboot/human_seat_design.md section 15).

    tools/viewer/seat_shots.py BIN OUTDIR

The committed seat session fixture played to a few points, in the art theme
with the follow camera on the seat's scientist, plus one full-map shot of the
seat's fog. BIN is a thaw-viewer binary. Each shot holds still at its cut of
the capture (--at-tick, or --at-seq to stop right after a turn opens), so two
runs of one build give identical files. Prints FAILED: NAME for a failed shot,
then the files in OUTDIR.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shot_list import SESSION, shoot_all  # noqa: E402

SHOTS = [
    ('seat_follow_start_60', ['--at-tick', '60']),
    ('seat_follow_running_1500', ['--at-tick', '1500']),
    ('seat_follow_your_turn_3273', ['--at-seq', '3244']),
    ('seat_full_map_fog_3273', ['--at-seq', '3244', '--camera', 'full']),
    ('seat_end_6225', []),
]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('binary', metavar='BIN')
    parser.add_argument('out', type=Path, metavar='OUTDIR')
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    shoot_all(args.binary, [(name, ['--seat-capture', str(SESSION), *extra])
                            for name, extra in SHOTS], args.out)
    return 0


if __name__ == '__main__':
    sys.exit(main())
