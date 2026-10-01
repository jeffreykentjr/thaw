#!/usr/bin/env python3
"""Measured image statistics for the look judge.

Usage:
    judge_stats.py CANDIDATE.png BEST.png [TARGET.png] [--crop X,Y,W,H]

Prints one JSON object. Every image gets a summary: CIE L* lightness
percentiles (p5, p50, p95), mean HSV saturation and Lab chroma, value-group
shares and contrast, a warm/cool hue balance, and the same numbers per
quadrant. The candidate also gets SSIM (on L*) against the best and the
target, and the difference of its summary from theirs. Images of another
size are resized to the candidate's size before comparison.

Value groups are fixed L* bands: dark below 33, mid 33 to 66, light above
66. `key_contrast` is the mean L* of the lightest fifth minus the darkest
fifth. Warm hues are HSV 0 to 70 and 330 to 360 degrees, cool hues 170 to
270; each pixel counts by its saturation, and `warm_cool_balance` runs from
-1 (all cool) to +1 (all warm).
"""

from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np
from PIL import Image

# numpy before 2.3 on Python 3.14 reuses temporaries it must not (its
# temporary elision misreads the new reference counts) and returns wrong
# values on large arrays without an error. Rerun under a fixed numpy.
if sys.version_info >= (3, 14) and tuple(int(v) for v in np.__version__.split(".")[:2]) < (2, 3):
    if os.environ.get("JUDGE_STATS_REEXEC"):
        sys.exit("judge_stats.py needs numpy 2.3 or newer on Python 3.14")
    os.environ["JUDGE_STATS_REEXEC"] = "1"
    uv = ["uv", "run", "--no-project", "--with", "numpy>=2.3", "--with", "pillow"]
    os.execvp("uv", [*uv, "python", os.path.abspath(__file__), *sys.argv[1:]])


def load(path: str, size: tuple[int, int] | None, crop: tuple[int, int, int, int] | None):
    image = Image.open(path).convert("RGB")
    if size is not None and image.size != size:
        image = image.resize(size, Image.Resampling.LANCZOS)
    if crop is not None:
        x, y, w, h = crop
        image = image.crop((x, y, x + w, y + h))
    return np.asarray(image, dtype=np.float32) / np.float32(255.0)


def srgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    linear = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    m = np.array(
        [
            [0.4124564, 0.3575761, 0.1804375],
            [0.2126729, 0.7151522, 0.0721750],
            [0.0193339, 0.1191920, 0.9503041],
        ]
    )
    xyz = linear @ m.T / np.array([0.95047, 1.0, 1.08883])
    eps = 216 / 24389
    f = np.where(xyz > eps, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    lab = np.empty_like(xyz)
    lab[..., 0] = 116 * f[..., 1] - 16
    lab[..., 1] = 500 * (f[..., 0] - f[..., 1])
    lab[..., 2] = 200 * (f[..., 1] - f[..., 2])
    return lab


def hsv(rgb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Hue in degrees and saturation, both per pixel."""
    mx = rgb.max(axis=-1)
    mn = rgb.min(axis=-1)
    delta = mx - mn
    sat = np.where(mx > 0, delta / np.maximum(mx, 1e-12), 0.0)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    safe = np.maximum(delta, 1e-12)
    hue = np.where(
        mx == r,
        ((g - b) / safe) % 6,
        np.where(mx == g, (b - r) / safe + 2, (r - g) / safe + 4),
    )
    hue = np.where(delta > 0, hue * 60.0, 0.0)
    return hue, sat


def r3(value: float) -> float:
    return round(float(value), 3)


def planes(rgb: np.ndarray) -> dict:
    """Per-pixel L*, a*, b*, chroma, hue and saturation, computed once."""
    lab = srgb_to_lab(rgb)
    hue, sat = hsv(rgb)
    return {
        "L": lab[..., 0],
        "a": lab[..., 1],
        "b": lab[..., 2],
        "chroma": np.hypot(lab[..., 1], lab[..., 2]),
        "hue": hue,
        "sat": sat,
    }


def summary(p: dict) -> dict:
    lightness = p["L"].ravel()
    hue, sat = p["hue"].ravel(), p["sat"].ravel()
    ordered = np.sort(lightness)
    n = ordered.size
    p5, p50, p95 = (ordered[min(n - 1, int(q * (n - 1) + 0.5))] for q in (0.05, 0.5, 0.95))
    fifth = max(1, n // 5)
    groups = {}
    for name, lo, hi in (("dark", -1.0, 33.0), ("mid", 33.0, 66.0), ("light", 66.0, 101.0)):
        mask = (lightness >= lo) & (lightness < hi)
        groups[name] = {
            "share": r3(mask.mean()),
            "mean_L": r3(lightness[mask].mean()) if mask.any() else None,
        }
    warm = float(sat[(hue < 70) | (hue >= 330)].sum())
    cool = float(sat[(hue >= 170) & (hue < 270)].sum())
    return {
        "L_p5": r3(p5),
        "L_p50": r3(p50),
        "L_p95": r3(p95),
        "L_mean": r3(lightness.mean()),
        "L_std": r3(lightness.std()),
        "clip_dark": r3((lightness < 2).mean()),
        "clip_light": r3((lightness > 98).mean()),
        "saturation_mean": r3(sat.mean()),
        "chroma_mean": r3(p["chroma"].mean()),
        "value_groups": groups,
        "key_contrast": r3(ordered[-fifth:].mean() - ordered[:fifth].mean()),
        "warm_weight": r3(warm / n),
        "cool_weight": r3(cool / n),
        "warm_cool_balance": r3((warm - cool) / (warm + cool)) if warm + cool > 0 else 0.0,
        "lab_a_mean": r3(p["a"].mean()),
        "lab_b_mean": r3(p["b"].mean()),
    }


def quadrants(p: dict) -> dict:
    h, w = p["L"].shape
    hh, hw = h // 2, w // 2
    cuts = {
        "top_left": (slice(None, hh), slice(None, hw)),
        "top_right": (slice(None, hh), slice(hw, None)),
        "bottom_left": (slice(hh, None), slice(None, hw)),
        "bottom_right": (slice(hh, None), slice(hw, None)),
    }
    keep = ("L_p5", "L_p50", "L_p95", "saturation_mean", "key_contrast", "warm_cool_balance")
    out = {}
    for name, cut in cuts.items():
        stats = summary({k: v[cut] for k, v in p.items()})
        out[name] = {k: stats[k] for k in keep}
    return out


def box_mean(x: np.ndarray, k: int) -> np.ndarray:
    """Mean over every k-by-k window (valid positions only)."""
    c = np.cumsum(np.cumsum(np.pad(x, ((1, 0), (1, 0))), axis=0), axis=1)
    return (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)


def ssim(a: np.ndarray, b: np.ndarray, data_range: float = 100.0, k: int = 7) -> float:
    """Mean SSIM with a uniform 7x7 window and sample covariances, as in
    scikit-image's default structural_similarity."""
    a = a.astype(np.float64)
    b = b.astype(np.float64)
    c1 = (0.01 * data_range) ** 2
    c2 = (0.03 * data_range) ** 2
    n = k * k
    cov_norm = n / (n - 1)
    mu_a, mu_b = box_mean(a, k), box_mean(b, k)
    var_a = cov_norm * (box_mean(a * a, k) - mu_a**2)
    var_b = cov_norm * (box_mean(b * b, k) - mu_b**2)
    cov = cov_norm * (box_mean(a * b, k) - mu_a * mu_b)
    num = (2 * mu_a * mu_b + c1) * (2 * cov + c2)
    den = (mu_a**2 + mu_b**2 + c1) * (var_a + var_b + c2)
    # The valid windows are exactly the centers scikit-image averages.
    return float((num / den).mean())


def delta(cand: dict, other: dict) -> dict:
    keys = (
        "L_p5",
        "L_p50",
        "L_p95",
        "L_std",
        "saturation_mean",
        "chroma_mean",
        "key_contrast",
        "warm_cool_balance",
    )
    return {k: r3(cand[k] - other[k]) for k in keys}


def report(paths: list[str], crop: tuple[int, int, int, int] | None) -> dict:
    names = ["candidate", "best", "target"][: len(paths)]
    size = Image.open(paths[0]).size
    per = {n: planes(load(p, size, crop)) for n, p in zip(names, paths)}
    out: dict = {"size": list(size), "crop": list(crop) if crop else None, "images": {}}
    for n, p in zip(names, paths):
        stats = summary(per[n])
        stats["path"] = p
        stats["quadrants"] = quadrants(per[n])
        out["images"][n] = stats
    cand = out["images"]["candidate"]
    for other in names[1:]:
        out[f"ssim_to_{other}"] = r3(ssim(per["candidate"]["L"], per[other]["L"]))
        out[f"candidate_minus_{other}"] = delta(cand, out["images"][other])
    return out


def parse_crop(text: str) -> tuple[int, int, int, int]:
    parts = [int(v) for v in text.split(",")]
    if len(parts) != 4 or parts[2] <= 7 or parts[3] <= 7:
        raise argparse.ArgumentTypeError("crop takes X,Y,W,H with W and H above 7")
    return parts[0], parts[1], parts[2], parts[3]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("images", nargs="+", help="candidate, best, optional target")
    parser.add_argument("--crop", type=parse_crop, help="X,Y,W,H in candidate pixels")
    args = parser.parse_args(argv)
    if not 1 <= len(args.images) <= 3:
        parser.error("give one to three images: candidate, best, optional target")
    json.dump(report(args.images, args.crop), sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
