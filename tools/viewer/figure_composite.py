#!/usr/bin/env python3
"""Join viewer captures side by side into one paper figure.

    tools/viewer/figure_composite.py OUT.png LEFT.png RIGHT.png [--panel-height 450] [--gap 12]

Each panel is resized to the same height with Lanczos resampling, keeping its
aspect ratio, and the panels are separated by a white gap. The ICLR Figure 1
is two 1920x1080 world-only captures (full camera on the left, follow camera
on the right) at the defaults, which gives 1612x450. An optional --crop
X0,Y0,X1,Y1 per panel (repeat the flag once per panel, in order) trims a
capture before it is resized. The output is RGB with no metadata, so the same
inputs give the same bytes.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Sequence

from PIL import Image

Box = tuple[int, int, int, int]


def parse_box(text: str) -> Box:
    """Parse X0,Y0,X1,Y1 into a crop box."""
    parts = [int(p) for p in text.split(',')]
    if len(parts) != 4 or parts[0] >= parts[2] or parts[1] >= parts[3]:
        raise argparse.ArgumentTypeError(f'bad crop box {text!r}; want X0,Y0,X1,Y1')
    return parts[0], parts[1], parts[2], parts[3]


def compose(panels: Sequence[Image.Image], height: int, gap: int,
            crops: Sequence[Box | None] = ()) -> Image.Image:
    """Return the panels resized to one height and joined left to right."""
    sized = []
    for i, panel in enumerate(panels):
        crop = crops[i] if i < len(crops) else None
        image = panel.convert('RGB')
        if crop is not None:
            image = image.crop(crop)
        width = round(image.width * height / image.height)
        sized.append(image.resize((width, height), Image.Resampling.LANCZOS))
    total = sum(p.width for p in sized) + gap * (len(sized) - 1)
    out = Image.new('RGB', (total, height), (255, 255, 255))
    x = 0
    for panel in sized:
        out.paste(panel, (x, 0))
        x += panel.width + gap
    return out


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('out', type=Path, metavar='OUT.png')
    parser.add_argument('panels', type=Path, nargs='+', metavar='PANEL.png')
    parser.add_argument('--panel-height', type=int, default=450)
    parser.add_argument('--gap', type=int, default=12)
    parser.add_argument('--crop', type=parse_box, action='append', default=[],
                        help='X0,Y0,X1,Y1 for each panel in order')
    args = parser.parse_args(argv)
    if len(args.crop) not in (0, len(args.panels)):
        parser.error('give --crop once per panel or not at all')
    images = [Image.open(p) for p in args.panels]
    out = compose(images, args.panel_height, args.gap, args.crop)
    out.save(args.out, optimize=True)
    print(f'{args.out} {out.width}x{out.height}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
