"""Grade the Moss support frond atlas to subdued olive and shadowed roots."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image


def grade(source: Path, target: Path) -> None:
    image = Image.open(source).convert("RGB").resize(
        (512, 512), Image.Resampling.LANCZOS
    )
    hsv = np.asarray(image.convert("HSV"), dtype=np.float32).copy()
    hue, saturation, value = hsv[..., 0], hsv[..., 1], hsv[..., 2]

    # Bright veined leaves occupy this band in the source atlas. Lower their
    # value and turn them toward olive while leaving amber seed pods warm.
    frond = np.clip((hue - 29.0) / 12.0, 0.0, 1.0)
    frond *= np.clip((68.0 - hue) / 16.0, 0.0, 1.0)
    frond *= np.clip((value - 57.0) / 31.0, 0.0, 1.0)
    frond.setflags(write=False)
    graded_hue = np.clip(hue + 10.0 * frond, 0.0, 255.0).copy()
    graded_saturation = np.clip(saturation * (0.96 - 0.08 * frond), 0.0, 255.0).copy()
    graded_value = np.clip(value * (0.91 - 0.25 * frond), 0.0, 255.0).copy()
    hue[:] = graded_hue
    saturation[:] = graded_saturation
    value[:] = graded_value

    target.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB").save(target)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    grade(args.source, args.target)


if __name__ == "__main__":
    main()
