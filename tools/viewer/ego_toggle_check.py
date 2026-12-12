#!/usr/bin/env python3
"""Leaving first person must leave nothing behind.

    tools/viewer/ego_toggle_check.py BIN [OUTDIR]

Renders the seat's orthographic camera directly, and again after the view key
has gone into first person and back, and requires identical pixels. First
person on the full tier adds the atmosphere, SSAO, contact shadows and their
prepasses to the same camera entity (render_tier.rs), so a leak shows up here.
STAY sets the frames spent in first person (default 20). OUTDIR defaults to a
new temporary directory. Exits 1 when the two frames differ, and names how
many pixels do. Needs numpy and Pillow (the repository venv).
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys
import tempfile
from typing import Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shot_list import capture, need_image_stack  # noqa: E402

ARGS = ['--seat-capture', 'tests/seat_fixtures/session_fog_r60.jsonl', '--at-seq', '3244',
        '--seat-play', '--world-only', '--wait-frames', '90', '--screenshot-size', '1280x720']


def differing_pixels(a_path: Path, b_path: Path) -> tuple[int, int]:
    import numpy as np
    from PIL import Image
    a, b = (np.asarray(Image.open(p).convert('RGB'), dtype=np.int16) for p in (a_path, b_path))
    return int(np.count_nonzero(np.any(a != b, axis=2))), a.shape[0] * a.shape[1]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('binary', type=Path, metavar='BIN')
    parser.add_argument('out', type=Path, nargs='?', metavar='OUTDIR')
    args = parser.parse_args(argv)
    need_image_stack()
    binary = str(args.binary.resolve())
    out = (args.out or Path(tempfile.mkdtemp())).resolve()
    out.mkdir(parents=True, exist_ok=True)
    idle = 'idle ' * int(os.environ.get('STAY') or 20)
    for name, keys in (('direct', []), ('toggled', ['--seat-keys', f'view {idle}view'])):
        rc = capture(binary, [*ARGS, *keys, '--screenshot', str(out / f'{name}.png')],
                     log=out / f'{name}.log')
        if rc != 0:
            return rc
    differ, total = differing_pixels(out / 'direct.png', out / 'toggled.png')
    if differ:
        print(f'EGO_TOGGLE_DIFFERS: {differ} px of {total}')
        return 1
    print('EGO_TOGGLE_OK: the toggled frame is byte-identical to the direct one')
    return 0


if __name__ == '__main__':
    sys.exit(main())
