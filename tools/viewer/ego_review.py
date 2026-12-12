#!/usr/bin/env python3
"""The first-person review set.

    tools/viewer/ego_review.py BIN OUTDIR [ASSET_OVERRIDE_DIR]

Six seat positions across the map (replay fixtures and the seat fixture), each
live (the HUD a player sees) and captured (world only, as a dataset frame), at
the stock sun and a low sun, at a full size and at 640x480. Writes one PNG per
frame and one contact sheet per size and sun to OUTDIR, for review by eye and
by a judge.

FULL sets the full size (default 1920x1080). LOW_SUN sets the low sun's
elevation in degrees (default 9; the stock look has 35). JOBS sets the renders
run at once (default 1); renders go in batches of JOBS, and the run stops after
a batch with a failed or missing capture. Needs a display (a headless mutter
works) and the repository Python (PYTHON, default .venv/bin/python) with Pillow
for the sheets.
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

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parents[1]
sys.path.insert(0, str(TOOLS))
from shot_list import VIEWER_DIR  # noqa: E402

SEAT = 'tests/seat_fixtures/session_fog_r60.jsonl'
# name, live arguments, captured arguments (both get --camera ego). The seat
# ticks stand the seat's scientist in zones 2, 3 and 1 and on the route to
# zone 6, away from the station.
POSITIONS = [
    (f'seat{tick}', f'--seat-capture {SEAT} --at-tick {tick} --seat-play',
     f'--seat-capture {SEAT} --at-tick {tick} --world-only') for tick in (250, 1180, 1900, 3250)
] + [
    ('fauna0', '--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --follow 0 --paused',
     '--frames tests/art_fixtures/art_fauna.thawrec --at-tick 2000 --follow 0 --paused --world-only'),
    ('pacing1', '--frames tests/art_fixtures/art_pacing.thawrec --at-tick 3000 --follow 1 --paused',
     '--frames tests/art_fixtures/art_pacing.thawrec --at-tick 3000 --follow 1 --paused --world-only'),
]
SUN = re.compile(r'(sun: \(azimuth_deg: [0-9.]+, elevation_deg: )[0-9.]+')


def low_sun_look(out: Path, elevation: str) -> Path:
    """The stock look with only the key's elevation changed."""
    look = out / 'look_low_sun.ron'
    text = SUN.sub(lambda m: f'{m.group(1)}{elevation}.0', (VIEWER_DIR / 'assets/look.ron').read_text())
    look.write_text(text)
    if f'elevation_deg: {elevation}.0' not in text:
        raise SystemExit(1)
    return look


def sheets(python: str, out: Path, full: str) -> None:
    script = '''
import sys
from pathlib import Path
from PIL import Image, ImageDraw
out, full = Path(sys.argv[1]), sys.argv[2]
for size in (full, "640x480"):
    for sun in ("stock", "low"):
        files = sorted(out.glob(f"*_{sun}_{size}.png"))
        if not files:
            continue
        tw = 640
        ims = [Image.open(f).convert("RGB") for f in files]
        th = round(tw * ims[0].height / ims[0].width)
        cols = 4
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (th + 18)), "black")
        d = ImageDraw.Draw(sheet)
        for i, (f, im) in enumerate(zip(files, ims)):
            x, y = (i % cols) * tw, (i // cols) * (th + 18)
            sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y + 18))
            d.text((x + 4, y + 3), f.stem, fill="white")
        sheet.save(out / f"sheet_{sun}_{size}.png")
        print(f"sheet_{sun}_{size}.png: {len(files)} frames", flush=True)
'''
    # The sheets need Pillow, so they run under the repository Python.
    subprocess.run([python, '-c', script, str(out), full], check=True)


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
    python = os.environ.get('PYTHON') or str(ROOT / '.venv/bin/python')
    if not os.access(python, os.X_OK):
        print(f'repository Python unavailable: {python}', file=sys.stderr)
        return 2
    jobs_text = os.environ.get('JOBS') or '1'
    if not re.fullmatch(r'[1-9][0-9]*', jobs_text):
        print('JOBS must be a positive integer', file=sys.stderr)
        return 2
    jobs = int(jobs_text)
    full = os.environ.get('FULL') or '1920x1080'
    look = low_sun_look(out, os.environ.get('LOW_SUN') or '9')

    def render(frame: tuple[Path, str, str, list[str]]) -> bool:
        shot, sun, size, view = frame
        shot.unlink(missing_ok=True)
        env = dict(os.environ, THAW_LOOK_FILE=str(look)) if sun == 'low' else None
        log = shot.with_suffix('.log')
        with open(log, 'w') as stream:
            rc = subprocess.run([binary, *view, *override, '--camera', 'ego', '--screenshot', str(shot),
                                 '--screenshot-size', size, '--wait-frames', '60'], cwd=VIEWER_DIR,
                                env=env, stdout=stream, stderr=subprocess.STDOUT).returncode
        if rc != 0:
            print(f'render failed: {shot} (see {log})', file=sys.stderr, flush=True)
            return False
        if not shot.exists() or shot.stat().st_size == 0:
            print(f'missing capture: {shot} (see {log})', file=sys.stderr, flush=True)
            return False
        return True

    frames = [(out / f'{name}_{kind}_{sun}_{size}.png', sun, size, view.split())
              for name, live, captured in POSITIONS for sun in ('stock', 'low')
              for size in (full, '640x480') for kind, view in (('live', live), ('captured', captured))]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        for start in range(0, len(frames), jobs):
            if not all(pool.map(render, frames[start:start + jobs])):
                return 1
    sheets(python, out, full)
    print(f'rendered {len(frames)} frames into {out}')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
