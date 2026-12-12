#!/usr/bin/env python3
"""Render showcase specs with Blender, four at a time.

    tools/viewer/promo/render_showcase.py OUT_DIR NAME...

NAME is tools/viewer/promo/specs/NAME.json, layered over specs/base.json.
Meshes come from thaw-viewer/assets/mesh (THAW_MESH_DIR overrides). Blender
5.2.1 comes from THAW_BLENDER or tools/viewer/blender_path.py. Each render's
output goes to OUT_DIR/logs/NAME.txt; afterwards its WROTE, Error and
Traceback lines are printed, prefixed with NAME. A failed render does not
change the exit status: read the printed lines.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import re
import subprocess
import sys
from typing import Sequence

HERE = Path(__file__).resolve().parent
RESULT = re.compile(r'WROTE|Error|Traceback')


def find_blender() -> str:
    if os.environ.get('THAW_BLENDER'):
        return os.environ['THAW_BLENDER']
    sys.path.insert(0, str(HERE.parent))
    import blender_path  # tools/viewer/blender_path.py
    return str(blender_path.find_blender())


def render(blender: str, out: Path, name: str) -> None:
    with open(out / 'logs' / f'{name}.txt', 'w') as log:
        subprocess.run([blender, '-b', '--python', str(HERE / 'showcase.py'), '--',
                        str(HERE / 'specs/base.json'), str(HERE / 'specs' / f'{name}.json')],
                       env=dict(os.environ, THAW_PROMO_OUT=str(out)),
                       stdout=log, stderr=subprocess.STDOUT)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('out', type=Path, metavar='OUT_DIR')
    parser.add_argument('names', nargs='*', metavar='NAME')
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    out = args.out.resolve()
    (out / 'logs').mkdir(exist_ok=True)
    blender = find_blender()
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda name: render(blender, out, name), args.names))
    for name in args.names:
        for line in (out / 'logs' / f'{name}.txt').read_text(errors='replace').splitlines():
            if RESULT.search(line):
                print(f'{name}: {line}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
