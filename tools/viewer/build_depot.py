"""Build the departure depot: an open cargo pod on its loading pad.

    .venv/bin/python tools/viewer/build_depot.py OUTPUT.glb

Scene 0 is the pad and pod, scene 1 the bare cradle that marks a unit still
owed. The pod faces +Z with its lid up behind three steps, so a camera above
the front sees every place. `thaw-viewer/src/art/cargo.rs` sets the loaded
goods and the cradles on the steps; `STEPS` and `COLUMNS` match it. Viewer
units, with the ground at zero and the pad's skirt reaching below it.
"""

import argparse
from math import cos, sin
from pathlib import Path

import numpy as np
from build_fieldworks import FieldKit
from polar_station import (
    ALLOY,
    BRASS,
    COAT,
    GRILLE,
    IVORY,
    LAB,
    NIGHT,
    OXIDE,
    STEEL,
    TEAL,
    UP,
    VERMILION,
    WHITE,
    X,
    Z,
    casing,
)

# Height and depth of each step's top, front first, and places along one.
STEPS = ((5.5, 3.5), (7.6, 0.0), (10.6, -3.5))
COLUMNS = 6
PITCH = 2.9
LEAN = 0.26


def depot(hull, lit):
    casing(
        hull,
        np.zeros(3),
        [
            (-9.0, 27.0, 21.0, 4.6, STEEL),
            (-1.9, 27.0, 21.0, 4.6, OXIDE),
            (-1.3, 27.0, 21.0, 4.6, STEEL),
            (0.35, 27.0, 21.0, 4.6, ALLOY),
            (0.80, 26.0, 20.0, 4.3, NIGHT),
            (0.81, 25.0, 19.0, 4.0, STEEL),
        ],
        slot=COAT,
    )
    # Corner brackets painted on the pad, where a crew sets a load down.
    for x in (-1, 1):
        for z in (-1, 1):
            hull.box(X * x * 7.2 + Z * z * 8.3 + UP * 0.84, (4.2, 0.10, 0.55), IVORY)
            hull.box(X * x * 11.2 + Z * z * 5.0 + UP * 0.84, (0.55, 0.10, 4.2), IVORY)
    # Hull: a shallow boat with a red wale, hollow above the floor.
    casing(
        hull,
        np.zeros(3),
        [
            (2.0, 15.5, 7.5, 1.6, NIGHT),
            (2.7, 18.6, 11.0, 2.2, IVORY),
            (4.4, 20.4, 13.0, 2.4, VERMILION),
            (5.3, 20.6, 13.2, 2.4, IVORY),
            (5.8, 20.2, 12.8, 2.3, STEEL),
            (5.8, 19.2, 11.8, 2.0, NIGHT),
            (3.4, 18.6, 11.2, 1.9, NIGHT),
        ],
        slot=COAT,
    )
    for top, z in STEPS:
        hull.box(UP * (top + 3.2) / 2 + Z * z, (18.0, top - 3.2, 3.5), STEEL)
        hull.box(UP * (top - 0.13) + Z * z, (17.9, 0.3, 3.3), NIGHT, slot=GRILLE)
        hull.box(UP * (top - 0.18) + Z * (z + 1.72), (18.1, 0.5, 0.22), OXIDE)
    # Four landing legs with round pads.
    for x in (-1, 1):
        for z in (-1, 1):
            foot = X * x * 9.6 + Z * z * 6.4 + UP * 0.8
            hull.pipe(foot + UP * 0.4, X * x * 7.6 + Z * z * 4.4 + UP * 3.4, 0.42, ALLOY, 8)
            hull.pipe(foot + UP * 0.4, X * x * 9.0 + Z * z * 3.4 + UP * 4.2, 0.24, STEEL, 7)
            hull.lathe(foot, [(0, 1.35), (0.25, 1.35), (0.55, 0.6)], [BRASS, STEEL], 12)
    # The lid stands up behind the load, its white lining toward the camera.
    up = UP * cos(LEAN) - Z * sin(LEAN)
    out = Z * cos(LEAN) + UP * sin(LEAN)
    root = UP * 6.0 - Z * 6.7
    mid = root + up * 5.6
    hull.box(mid - out * 0.35, (20.4, 11.2, 0.7), TEAL, tilt=LEAN)
    hull.box(mid + out * 0.12, (18.8, 9.8, 0.4), IVORY, tilt=LEAN)
    # Dark behind the top step, so its brackets show.
    hull.box(mid - up * 2.2 + out * 0.2, (18.8, 5.4, 0.4), NIGHT, tilt=LEAN)
    for x in (-10.1, 10.1):
        hull.box(mid + X * x + out * 0.35, (0.6, 11.4, 1.5), VERMILION, tilt=LEAN)
    for y in (-5.5, 5.6):
        hull.box(mid + up * y + out * 0.35, (20.8, 0.6, 1.5), VERMILION, tilt=LEAN)
    for x in (-6.3, 6.3):
        hull.box(mid + X * x + out * 0.45, (0.45, 9.6, 0.5), ALLOY, tilt=LEAN)
        hull.box(mid + X * x * 1.0 - out * 0.95, (0.8, 10.4, 0.6), STEEL, tilt=LEAN)
    hull.plate(mid + out * 0.46 + up * 3.0, X * 5.2, up * 2.2, WHITE, LAB)
    for x in (-1, 1):
        hinge = root + X * x * 7.4
        hull.pipe(hinge - X * 1.3, hinge + X * 1.3, 0.55, STEEL, 9, caps=True)
        # Gas struts hold the lid.
        hull.pipe(X * x * 10.1 - Z * 2.2 + UP * 5.4, mid + X * x * 10.1 + up * 1.4, 0.28, ALLOY, 7)
        lamp = mid + X * x * 8.4 + up * 6.3
        hull.lathe(lamp - up * 0.4, [(0, 0.8), (0.5, 0.8)], [STEEL], 10, axis=up)
        lit.lathe(lamp + up * 0.1, [(0, 0.6), (0.8, 0.6), (1.1, 0.3)], [WHITE] * 2, 10, axis=up)
    return 3


def cradle(hull, lit):
    """Four pale corner stops round an empty place, seen from above, and a
    low rail at its back, seen from the front."""
    for x in (-1, 1):
        for z in (-1, 1):
            corner = X * x * 1.12 + Z * z * 1.2
            hull.box(corner - X * x * 0.28 + UP * 0.16, (0.72, 0.30, 0.18), IVORY)
            hull.box(corner - Z * z * 0.28 + UP * 0.16, (0.18, 0.30, 0.72), IVORY)
        hull.box(X * x * 1.05 - Z * 1.3 + UP * 0.55, (0.32, 1.1, 0.3), IVORY)
    hull.box(UP * 1.15 - Z * 1.3, (2.42, 0.34, 0.3), IVORY)
    return 3


def build():
    kit = FieldKit(signs={LAB: ("OUT", "DEPARTURE   HOLD", (19, 76, 81))})
    kit.part("Departure depot", depot)
    kit.part("Empty cradle", cradle)
    return kit


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    build().save(args.output)


if __name__ == "__main__":
    main()
