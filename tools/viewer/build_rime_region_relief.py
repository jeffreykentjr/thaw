"""Bake hand-placed Rime/Glass fracture contours into a small public relief field.

This is a scene-scale visual trial. Values are signed 0.2 m samples on a 2 m
grid, stored as base and ice channels. Geometry still uses the viewer's own
public base and clipped-shelf triangles so feet and routes sample the same
surface. No resource position, replay state, or seat visibility enters here.
"""

from pathlib import Path

import numpy as np


OUT = Path(__file__).resolve().parents[2] / "thaw-viewer/assets/mesh/rime_region_relief_2m.bin"
X0, Y0, STEP = -36, -78, 2
NX, NY = 145, 139


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def path(x, anchors):
    return np.interp(x, *zip(*anchors))


def distance_to_segments(x, y, points):
    best = np.full_like(x, 1e5)
    for (ax, ay), (bx, by) in zip(points[:-1], points[1:]):
        dx, dy = bx - ax, by - ay
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
        best = np.minimum(best, np.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


xs = X0 + STEP * np.arange(NX, dtype=np.float32)
ys = Y0 + STEP * np.arange(NY, dtype=np.float32)
x, y = np.meshgrid(xs, ys)

# The upper bank has two separately drawn broken beds. Its height change is
# broad enough for the 3 m native top mesh; the cuts split the otherwise long
# parallel silhouette. Outer 20 m feathers exactly back into public ground.
crest = path(x, [(42, -38), (65, -43), (82, -34), (98, -39), (113, -29),
                 (134, -38), (154, -32), (175, -43), (192, -30),
                 (211, -37), (237, -32), (254, -38)])
lower = path(x, [(42, -6), (68, -10), (89, -4), (109, -13), (130, -8),
                 (152, -2), (175, -12), (196, -6), (218, -11), (254, -6)])
reach = smooth(42, 65, x) * (1.0 - smooth(224, 251, x))
reach *= smooth(-75, -58, y) * (1.0 - smooth(12, 31, y))
upper_bed = 1.0 - smooth(crest - 3, crest + 4, y)
mid_face = smooth(crest + 1, crest + 5, y) * (1.0 - smooth(lower - 5, lower + 2, y))
lower_bed = smooth(lower - 4, lower + 2, y) * (1.0 - smooth(12, 26, y))
base = (8.0 * upper_bed - 5.8 * mid_face + 2.0 * lower_bed) * reach
for points, width, depth in [
    ([(78, -55), (83, -39), (94, -23), (89, -7)], 5.0, 5.5),
    ([(118, -55), (123, -38), (113, -17), (126, 4)], 6.0, 7.0),
    ([(159, -56), (152, -33), (165, -13), (156, 6)], 5.0, 6.5),
    ([(201, -50), (193, -30), (207, -13), (201, 8)], 6.0, 5.5),
]:
    base -= depth * (1.0 - smooth(width * 0.35, width, distance_to_segments(x, y, points))) * reach

# The broad foreground shelf is neutral public ice. Three hand-placed shear
# lines interrupt the smooth wedge without exposing Rime or Glass landmarks.
ice_reach = smooth(-29, -10, x) * (1.0 - smooth(92, 119, x))
ice_reach *= smooth(63, 81, y) * (1.0 - smooth(176, 199, y))
ice = np.zeros_like(x)
for points, width, depth in [
    ([(-23, 126), (7, 119), (35, 130), (66, 116), (105, 125)], 8.0, 2.8),
    ([(-15, 165), (21, 153), (54, 158), (88, 145), (115, 149)], 7.0, 3.2),
    ([(8, 93), (37, 86), (70, 92), (108, 84)], 6.0, 2.0),
]:
    d = distance_to_segments(x, y, points)
    ice += (1.1 * (1.0 - smooth(width, width * 2.4, d))
            - depth * (1.0 - smooth(width * 0.35, width, d))) * ice_reach

channels = np.stack([base, ice], axis=-1)
quantized = np.rint(np.clip(channels / 0.2, -127, 127)).astype(np.int8)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(quantized.tobytes())
print(f"{OUT}: {quantized.nbytes} bytes; base {base.min():.1f}..{base.max():.1f} m; "
      f"ice {ice.min():.1f}..{ice.max():.1f} m")
