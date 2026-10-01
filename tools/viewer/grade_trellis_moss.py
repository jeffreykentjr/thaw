"""Grade TRELLIS Moss albedo atlases to the viewer's ochre and olive palette.

The same pixel transform applies to adult, juvenile, and spent forms. Source
atlases are read from pinned local inference outputs; this script does not
need model weights or Blender.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image


def grade(source: Path, target: Path, size: int) -> None:
    image = Image.open(source).convert("RGB")
    if size:
        image = image.resize((size, size), Image.Resampling.LANCZOS)
    hsv = np.asarray(image.convert("HSV"), dtype=np.float32).copy()
    hue, saturation, value = hsv[..., 0], hsv[..., 1], hsv[..., 2]

    # Separate saturated fungal cups from olive root tissue by color rather
    # than atlas position, so the rule transfers to every growth age.
    cup = np.clip((saturation - 76.0) / 75.0, 0.0, 1.0)
    cup *= np.clip((38.0 - hue) / 19.0, 0.0, 1.0)
    cup.setflags(write=False)
    graded_hue = np.clip(hue + 7.0 * cup, 0.0, 255.0).copy()
    graded_saturation = np.clip(saturation * (0.91 - 0.18 * cup), 0.0, 255.0).copy()
    graded_value = np.clip(
        value * (0.97 - 0.06 * cup) + 23.0 * (1.0 - cup), 0.0, 255.0
    ).copy()
    hue[:] = graded_hue
    saturation[:] = graded_saturation
    value[:] = graded_value

    target.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB").save(target)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    parser.add_argument("--size", type=int, default=0, help="square output atlas size")
    args = parser.parse_args()
    grade(args.source, args.target, args.size)


if __name__ == "__main__":
    main()
