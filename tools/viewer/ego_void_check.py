#!/usr/bin/env python3
"""The first-person void check.

    tools/viewer/ego_void_check.py BIN [OUTDIR]

Renders the first-person camera at fixed eyes across the map, eight headings
each, and fails if any pixel shows the clear color or the sky shows below the
horizon. BIN is a built thaw-viewer. Each eye is placed with --ego-at
(fractions of the detailed terrain's rectangle, so 0 and 1 are its edges and
corners, where the far ring begins) and rendered with --ego-void-probe, which
draws the sky pure magenta and clears to pure green with the tone mapping,
grade, bloom and vignette off. A frame fails when a pixel is pure green
(nothing drew there, not even the sky), or when a magenta pixel lies below the
horizon line, the row the camera's pitch puts the horizon on, plus a margin of
HORIZON_MARGIN rows (default 2, for the anti-aliased edge).

Two worlds are checked: a replay fixture, where the view knows every region,
and a seat capture early in its episode, where most regions are still unknown
and must draw as plain public ground. Exits 1 and names the frames that
failed. With SHEET=1 it also renders the same eyes in the real look and writes
contact sheets, one per world and eye row, to OUTDIR/sheet_*.png for review by
eye. JOBS sets the renders run at once (default 1). OUTDIR defaults to a new
temporary directory.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import math
import os
from pathlib import Path
import sys
import tempfile
from typing import Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
from shot_list import capture, need_image_stack  # noqa: E402

SIZE = '960x540'
WORLDS = {
    'replay': ['--frames', 'tests/art_fixtures/art_thaw.thawrec', '--at-tick', '3000', '--paused'],
    'seat': ['--seat-capture', 'tests/seat_fixtures/session_fog_r60.jsonl', '--at-tick', '120'],
}
# Eyes: the middle, the corners of the inner field, the terrain edges and the
# terrain corners.
EYES = ['0.5,0.5', '0.3,0.3', '0.7,0.3', '0.3,0.7', '0.7,0.7', '0.5,0', '1,0.5', '0.5,1', '0,0.5',
        '0,0', '1,0', '0,1', '1,1']
HEADINGS = [0, 45, 90, 135, 180, 225, 270, 315]
# The camera (thaw-viewer/src/ego.rs): 75 degrees across, 8 degrees down.
HFOV, PITCH = 75.0, 8.0


def render(binary: str, out: Path, world: str, mode: str, eye: str, heading: int) -> None:
    shot = out / f"{world}_{mode}_{eye.replace(',', '_', 1)}_{heading}.png"
    probe = ['--ego-void-probe'] if mode == 'probe' else []
    rc = capture(binary, [*WORLDS[world], '--camera', 'ego', '--ego-at', f'{eye},{heading}', *probe,
                          '--world-only', '--screenshot', str(shot), '--screenshot-size', SIZE,
                          '--wait-frames', '20'], log=shot.with_suffix('.log'))
    if rc != 0:
        print(f'render failed: {shot}', flush=True)


def frame_problems(path: Path, margin: int) -> list[str]:
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(path).convert('RGB')).astype(int)
    h, w, _ = a.shape
    tan_half_v = math.tan(math.radians(HFOV / 2)) * h / w
    horizon = h / 2 - math.tan(math.radians(PITCH)) / tan_half_v * h / 2
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    clear = (g >= 250) & (r <= 5) & (b <= 5)
    sky = (r >= 250) & (g <= 5) & (b >= 250)
    low_sky = sky & (np.arange(h)[:, None] > horizon + margin)
    problems = []
    if clear.any():
        problems.append(f'{int(clear.sum())} clear-color pixels')
    if low_sky.any():
        ys, _ = np.nonzero(low_sky)
        problems.append(f'{int(low_sky.sum())} sky pixels below the horizon '
                        f'(row {horizon:.0f}, lowest {ys.max()})')
    return problems


def contact_sheets(out: Path) -> None:
    from PIL import Image
    groups: dict[tuple[str, str], list[tuple[int, Path]]] = {}
    for path in sorted(out.glob('*_look_*.png')):
        world, _, fx, fy, heading = path.stem.split('_')
        groups.setdefault((world, f'{fx},{fy}'), []).append((int(heading), path))
    cell, per_sheet = (320, 180), 4
    keys = sorted(groups)
    for start in range(0, len(keys), per_sheet):
        chunk = keys[start:start + per_sheet]
        canvas = Image.new('RGB', (cell[0] * 8, cell[1] * len(chunk)))
        for row, key in enumerate(chunk):
            for col, (_, path) in enumerate(sorted(groups[key])):
                canvas.paste(Image.open(path).convert('RGB').resize(cell), (col * cell[0], row * cell[1]))
        name = out / f'sheet_{start // per_sheet:02d}.png'
        canvas.save(name)
        print(f'sheet {name}: ' + '; '.join(f'{w} at {e}' for w, e in chunk))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('binary', type=Path, metavar='BIN')
    parser.add_argument('out', type=Path, nargs='?', metavar='OUTDIR')
    args = parser.parse_args(argv)
    need_image_stack()
    binary = str(args.binary.resolve())
    out = (args.out or Path(tempfile.mkdtemp())).resolve()
    out.mkdir(parents=True, exist_ok=True)
    sheet = os.environ.get('SHEET') == '1'
    margin = int(os.environ.get('HORIZON_MARGIN') or 2)
    modes = ['probe', 'look'] if sheet else ['probe']
    jobs = [(world, mode, eye, heading) for world in WORLDS for mode in modes
            for eye in EYES for heading in HEADINGS]
    with ThreadPoolExecutor(max_workers=max(1, int(os.environ.get('JOBS') or 1))) as pool:
        list(pool.map(lambda job: render(binary, out, *job), jobs))

    frames = sorted(out.glob('*_probe_*.png'))
    if not frames:
        print('no frames rendered', file=sys.stderr)
        return 1
    failed = []
    for path in frames:
        problems = frame_problems(path, margin)
        if problems:
            failed.append(f"{path.name}: {', '.join(problems)}")
    print(f'checked {len(frames)} frames')
    if sheet:
        contact_sheets(out)
    if failed:
        print('EGO_VOID_FAIL')
        for line in failed:
            print('  ' + line)
        return 1
    print('EGO_VOID_OK')
    return 0


if __name__ == '__main__':
    sys.exit(main())
