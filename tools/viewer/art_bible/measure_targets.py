"""Measure the Thaw art-bible target frames, and score a candidate against them.

Run from the repository root:

    uv run --with 'numpy>=2.3' --with pillow python3 \
        tools/viewer/art_bible/measure_targets.py            # target table
    ... measure_targets.py --captures DIR                           # plus DIR/<camera>.png
    ... measure_targets.py --check CANDIDATE.png --camera follow_s0 # pass band
    ... --check SEAT.png --camera seat_3244 --mirrored SEAT_MIRROR.png  # see SUN_CHECKS
    ... measure_targets.py --json OUT.json                          # everything, as JSON

Do not use the repo .venv or the system numpy: both miscompute on large arrays.

The frame statistics use the same definitions as tools/viewer/judge_stats.py
(CIE L* from sRGB with D65, HSV hue and saturation, warm hues 0-70 and
330-360 degrees, cool hues 170-270, each pixel weighted by its saturation).
The core math is inlined here so the script runs on its own; if judge_stats.py
changes its definitions, change them here too and rerun.

Added on top of judge_stats:
- center: the same stats over the center half of the world crop (the middle
  50% of width and height), so bright haze at the frame edge cannot pass.
- cool_light_share: share of pixels with L* > 60, hue 170-270 and HSV
  saturation >= .08, i.e. lit blue snow and ice. A cool tint on dark pixels
  does not move it.
- tokens: the median color of pixel classes (lit snow, cerulean snow shadow,
  vent crack, lit ochre), found by color, not by hand-placed boxes.
- seat cameras measure the whole frame: the HUD sidebar and the dark compound
  their old crops and masks cut are gone from the repainted targets.
- seat_3244 was painted with the key light on the screen right and the rig
  lights from the left, so its sun-dependent checks (SUN_CHECKS) score a
  second render of the same build with the rig mirrored (--mirrored), against
  the raw target. The other checks score the ordinary frame.
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TARGETS = os.path.join(REPO, "docs", "reboot", "art_shots", "game_look_targets")

# World crop (x, y, w, h) per camera: the HUD column and bottom bar are cut.
CROPS = {
    "full": (0, 0, 1640, 990),
    "follow_s0": (0, 0, 1640, 990),
    "seat_3244": (0, 0, 1920, 1080),
    "seat_1040": (0, 0, 1920, 1080),
    "preset_dusk_full": (0, 0, 1640, 990),
}
# Boxes (x, y, w, h, in 1920x1080 frame pixels) left out of every number.
# None now: the repainted seat targets (2026-09-29) show the kit station, so
# the compound boxes (seat_3244 560,0,1080,200; seat_1040 770,460,870,550)
# were dropped on 2026-10-01 with the seat crops (then 0,0,1640,1010).
MASKS = {}

# Checks whose target value depends on which side the key light comes from,
# per camera. seat_3244.jpg was painted with the key on the screen right
# (sun azimuth about 100 in look.ron terms) while the rig keys from the left
# (280): in a sweep of the rig's azimuth these eight moved by more than half
# their tolerance (ratio checks: outside 0.8-1.25) between 280 and 100, and
# the other four did not. They score a mirrored-rig render of the same build
# (--sun-azimuth 100 --fill-azimuth 280) against the raw target.
SUN_CHECKS = {
    "seat_3244": {
        ("frame", "key_contrast"), ("frame", "light"), ("frame", "sat_mean"),
        ("frame", "balance"), ("frame", "cool"), ("frame", "cool_light_share"),
        ("center", "light"), ("center", "cool"),
    },
}
WORLD = ("full", "follow_s0", "seat_3244", "seat_1040")

# Pixel classes for the palette tokens: (L lo, L hi, hue lo, hue hi, sat lo, sat hi).
TOKENS = {
    "snow_lit": (75, 101, 170, 230, 0.0, 0.25),
    "snow_shadow": (25, 60, 195, 230, 0.35, 1.01),
    "vent_crack": (50, 101, 0, 45, 0.70, 1.01),
    "ochre_lit": (45, 66, 25, 50, 0.35, 0.70),
}
# Only the cameras with a vent in view sample the vent crack.
TOKEN_CAMERAS = {"vent_crack": ("full", "seat_3244")}


def srgb_to_lab(rgb):
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124564, 0.3575761, 0.1804375],
                  [0.2126729, 0.7151522, 0.0721750],
                  [0.0193339, 0.1191920, 0.9503041]])
    xyz = linear @ m.T / np.array([0.95047, 1.0, 1.08883])
    eps = 216 / 24389
    f = np.where(xyz > eps, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    lab = np.empty_like(xyz)
    lab[..., 0] = 116 * f[..., 1] - 16
    lab[..., 1] = 500 * (f[..., 0] - f[..., 1])
    lab[..., 2] = 200 * (f[..., 1] - f[..., 2])
    return lab


def hsv(rgb):
    mx, mn = rgb.max(axis=-1), rgb.min(axis=-1)
    delta = mx - mn
    sat = np.where(mx > 0, delta / np.maximum(mx, 1e-12), 0.0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    safe = np.maximum(delta, 1e-12)
    hue = np.where(mx == r, ((g - b) / safe) % 6,
                   np.where(mx == g, (b - r) / safe + 2, (r - g) / safe + 4))
    return np.where(delta > 0, hue * 60.0, 0.0), sat


def r3(v):
    return round(float(v), 3)


def stats(rgb, L, hue, sat):
    """judge_stats summary over a flat set of pixels, plus cool_light_share."""
    n = L.size
    o = np.sort(L)
    p5, p50, p95 = (o[min(n - 1, int(q * (n - 1) + 0.5))] for q in (0.05, 0.5, 0.95))
    fifth = max(1, n // 5)
    warm = float(sat[(hue < 70) | (hue >= 330)].sum())
    cool = float(sat[(hue >= 170) & (hue < 270)].sum())
    return {
        "L_p5": r3(p5), "L_p50": r3(p50), "L_p95": r3(p95), "L_std": r3(L.std()),
        "clip_light": r3((L > 98).mean()),
        "key_contrast": r3(o[-fifth:].mean() - o[:fifth].mean()),
        "dark": r3((L < 33).mean()), "mid": r3(((L >= 33) & (L < 66)).mean()),
        "light": r3((L >= 66).mean()),
        "sat_mean": r3(sat.mean()),
        "warm": r3(warm / n), "cool": r3(cool / n),
        "balance": r3((warm - cool) / (warm + cool)) if warm + cool > 0 else 0.0,
        "cool_light_share": r3(((L > 60) & (hue >= 170) & (hue < 270) & (sat >= 0.08)).mean()),
    }


def to_hex(c):
    return "#%02X%02X%02X" % tuple(int(round(float(v) * 255)) for v in c)


# The targets blank the HUD rects with flat #0E141B. Those pixels are left
# out of every number, in the target and in the candidate alike.
HUD_BLOCK = np.array([14, 20, 27]) / 255.0


def load(path):
    img = Image.open(path).convert("RGB")
    if img.size != (1920, 1080):
        img = img.resize((1920, 1080), Image.Resampling.LANCZOS)
    return np.asarray(img, dtype=np.float64) / 255.0


def _box_any(m, k):
    """Whether any pixel of the k-by-k window centered on each pixel is set."""
    p = k // 2
    c = np.pad(m.astype(np.int32), ((p + 1, p), (p + 1, p))).cumsum(0).cumsum(1)
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) > 0


def hud_mask(a):
    """The flat #0E141B blocks: pixels within 6 levels of it whose whole
    9x9 neighbourhood is too (so dark rock of that tone is not taken),
    grown back to the block edges."""
    near = np.abs(a - HUD_BLOCK).max(-1) <= 6 / 255.0
    core = ~_box_any(~near, 9)
    return _box_any(core, 9) & near


def measure(path, cam, masked=None):
    """Stats of the frame at `path`; `masked` pixels are left out."""
    a = load(path)
    keep = np.zeros(a.shape[:2], bool)
    x, y, w, h = CROPS[cam]
    keep[y:y + h, x:x + w] = True
    for mx, my, mw, mh in MASKS.get(cam, []):
        keep[my:my + mh, mx:mx + mw] = False
    if masked is not None:
        keep &= ~masked
    center = np.zeros_like(keep)
    center[y + h // 4:y + 3 * h // 4, x + w // 4:x + 3 * w // 4] = True
    center &= keep
    L = srgb_to_lab(a)[..., 0]
    hue, sat = hsv(a)
    out = {"path": os.path.relpath(path, REPO) if path.startswith(REPO) else path,
           "frame": stats(a[keep], L[keep], hue[keep], sat[keep]),
           "center": stats(a[center], L[center], hue[center], sat[center]),
           "tokens": {}}
    for name, (l0, l1, h0, h1, s0, s1) in TOKENS.items():
        if cam not in TOKEN_CAMERAS.get(name, (cam,)):
            continue
        m = keep & (L >= l0) & (L < l1) & (hue >= h0) & (hue < h1) & (sat >= s0) & (sat < s1)
        if m.sum() < 200:
            continue
        c = np.median(a[m], axis=0)
        ch, cs = hsv(c[None, :])
        out["tokens"][name] = {"hex": to_hex(c), "L": round(float(np.median(L[m])), 1),
                               "hue": int(round(float(ch[0]))), "sat": round(float(cs[0]), 2),
                               "share": r3(m.sum() / keep.sum())}
    return out


# Pass band: (section, metric, kind, tolerance). kind "abs" is |cand - target| <= tol;
# "ratio" is lo <= cand / target <= hi; "max" is cand <= tol.
BAND = [
    ("frame", "L_p95", "abs", 4), ("frame", "L_p50", "abs", 6),
    ("frame", "key_contrast", "abs", 6), ("frame", "light", "abs", 0.08),
    ("frame", "sat_mean", "abs", 0.06), ("frame", "balance", "abs", 0.2),
    ("frame", "cool", "ratio", (0.6, 1.5)), ("frame", "cool_light_share", "ratio", (0.6, 1.5)),
    ("frame", "clip_light", "max", 0.01),
    ("center", "L_p95", "abs", 5), ("center", "light", "abs", 0.08),
    ("center", "cool", "ratio", (0.6, 1.5)),
]


def check(cand, target, mirrored=None, sun_checks=()):
    """Hits against the band. With `mirrored`, the `sun_checks` take the
    candidate value from that mirrored-rig render instead."""
    rows, hits = [], 0
    for sec, key, kind, tol in BAND:
        from_mirror = mirrored is not None and (sec, key) in sun_checks
        c, t = (mirrored if from_mirror else cand)[sec][key], target[sec][key]
        if kind == "abs":
            ok = abs(c - t) <= tol
        elif kind == "ratio":
            ok = t > 0 and tol[0] <= c / t <= tol[1]
        else:
            ok = c <= tol
        hits += ok
        rows.append(f"  {'PASS' if ok else 'miss'}  {sec}.{key:<17} cand {c:7.3f}  target {t:7.3f}  ({kind} {tol})"
                    + ("  [mirrored rig]" if from_mirror else ""))
    return hits, rows


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--targets", default=TARGETS)
    ap.add_argument("--captures", help="directory with <camera>.png current captures")
    ap.add_argument("--check", help="candidate frame (1920x1080) to score")
    ap.add_argument("--camera", choices=list(CROPS))
    ap.add_argument("--mirrored", help="the same frame rendered with the rig mirrored "
                    "(--sun-azimuth 100 --fill-azimuth 280); scores SUN_CHECKS")
    ap.add_argument("--json", help="write every number to this file")
    args = ap.parse_args(argv)

    def tpath(cam):
        return os.path.join(args.targets, cam + ".jpg")

    if args.check:
        if not args.camera:
            ap.error("--check needs --camera")
        # One mask for both: the target's HUD blocks and any in the candidate.
        masked = hud_mask(load(tpath(args.camera))) | hud_mask(load(args.check))
        sun = SUN_CHECKS.get(args.camera, set())
        if args.mirrored:
            masked |= hud_mask(load(args.mirrored))
        t = measure(tpath(args.camera), args.camera, masked)
        c = measure(args.check, args.camera, masked)
        m = measure(args.mirrored, args.camera, masked) if args.mirrored and sun else None
        print(f"masked {masked.mean():.3f} of the frame as HUD (#0E141B)")
        hits, rows = check(c, t, m, sun)
        note = " (no mirrored render: sun checks scored on the ordinary frame)" if sun and m is None else ""
        print(f"{args.camera}: {hits}/{len(BAND)} pass-band checks hold{note}")
        print("\n".join(rows))
        for k, v in c["tokens"].items():
            tv = t["tokens"].get(k)
            print(f"  token {k:<11} cand {v['hex']} L {v['L']} hue {v['hue']}  "
                  f"target {tv['hex'] + ' L ' + str(tv['L']) + ' hue ' + str(tv['hue']) if tv else '-'}")
        return 0

    res = {}
    for cam in list(WORLD) + ["preset_dusk_full"]:
        masked = hud_mask(load(tpath(cam)))
        cp = os.path.join(args.captures, cam + ".png") if args.captures else None
        if cp and os.path.exists(cp):
            masked |= hud_mask(load(cp))
        res[cam] = {"target": measure(tpath(cam), cam, masked)}
        if cp and os.path.exists(cp):
            res[cam]["current"] = measure(cp, cam, masked)
    cols = ("L_p5", "L_p50", "L_p95", "key_contrast", "light", "sat_mean", "cool",
            "cool_light_share", "balance")
    print("camera           frame    sect   " + " ".join(f"{c[:8]:>8}" for c in cols))
    for cam, e in res.items():
        for kind, m in e.items():
            for sec in ("frame", "center"):
                print(f"{cam:<16} {kind:<8} {sec:<6} " + " ".join(f"{m[sec][c]:8.3f}" for c in cols))
    for cam, e in res.items():
        tok = e["target"]["tokens"]
        print(cam, "tokens:", "; ".join(f"{k} {v['hex']} L{v['L']} h{v['hue']} s{v['sat']}"
                                        for k, v in tok.items()))
    if args.json:
        with open(args.json, "w") as f:
            json.dump(res, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
