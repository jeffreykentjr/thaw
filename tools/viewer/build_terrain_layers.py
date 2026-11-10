"""Pack the CC0 terrain layer sources into the two stacked layer textures.

Usage: build_terrain_layers.py SOURCE_DIR OUT_DIR [--size 512]

SOURCE_DIR holds the downloads named in thaw-viewer/assets/LICENSES.md
(Poly Haven 1K JPGs as <asset>_{diff,nor_gl,rough,disp}.jpg, ambientCG
1K-JPG zips unpacked into <asset>/). Each layer becomes one square tile in two
vertical strips, in the order of `LAYERS` (the order the terrain shader and
`iso_thermal_material::LAYER_*` use):

- layers_albedo_height.png: sRGB albedo divided by the tile's mean linear
  color and scaled by ALBEDO_SCALE, so the shader's per-layer palette tint
  sets the hue and the texture carries only relative detail; alpha is the
  displacement map stretched to 0..1 for height blending.
- layers_normal_rough.png: OpenGL normal X and Y, roughness, and a cavity term
  from the displacement map (1 is open, 0 is a crease).
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ALBEDO_SCALE = 0.4

LAYERS = [
    ("rock", "cliff_side"),
    ("gravel", "gravel_ground_01"),
    ("snow", "Snow013"),
    ("ice", "Ice003"),
    ("wet", "brown_mud_02"),
    ("moss", "mossy_rock"),
    ("vent", "cracked_red_ground"),
]


def paths(src: Path, asset: str) -> dict[str, Path]:
    folder = src / asset
    if folder.is_dir():
        stem = f"{asset}_1K-JPG"
        return {
            "diff": folder / f"{stem}_Color.jpg",
            "nor": folder / f"{stem}_NormalGL.jpg",
            "rough": folder / f"{stem}_Roughness.jpg",
            "disp": folder / f"{stem}_Displacement.jpg",
        }
    return {
        "diff": src / f"{asset}_diff.jpg",
        "nor": src / f"{asset}_nor_gl.jpg",
        "rough": src / f"{asset}_rough.jpg",
        "disp": src / f"{asset}_disp.jpg",
    }


def load(path: Path, size: int, mode: str) -> np.ndarray:
    image = Image.open(path).convert(mode).resize((size, size), Image.LANCZOS)
    return np.asarray(image).astype(np.float64) / 255.0


# Masked assignment rather than np.where: the repository venv's numpy 1.26 on
# Python 3.14 returns wrong values from np.where on large float arrays.
def to_linear(c: np.ndarray) -> np.ndarray:
    c = np.asarray(c, dtype=np.float64)
    out = np.power((c + 0.055) / 1.055, 2.4)
    low = c <= 0.04045
    out[low] = c[low] / 12.92
    return out


def to_srgb(c: np.ndarray) -> np.ndarray:
    c = np.clip(np.asarray(c, dtype=np.float64), 0.0, 1.0)
    out = 1.055 * np.power(c, 1 / 2.4) - 0.055
    low = c <= 0.0031308
    out[low] = c[low] * 12.92
    return out


def layer(src: Path, asset: str, size: int) -> tuple[np.ndarray, np.ndarray, list[float]]:
    p = paths(src, asset)
    albedo = to_linear(load(p["diff"], size, "RGB"))
    mean = albedo.reshape(-1, 3).mean(axis=0)
    relative = np.clip(albedo / mean * ALBEDO_SCALE, 0.0, 1.0)
    disp = load(p["disp"], size, "L")
    lo, hi = np.percentile(disp, [1, 99])
    height = np.clip((disp - lo) / max(hi - lo, 1e-6), 0.0, 1.0)
    blurred = Image.fromarray((height * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(size / 64)
    )
    cavity = np.clip(1.0 - (np.asarray(blurred) / 255.0 - height) * 3.0, 0.0, 1.0)
    normal = load(p["nor"], size, "RGB")
    rough = load(p["rough"], size, "L")
    albedo_height = np.dstack([to_srgb(relative), height])
    normal_rough = np.dstack([normal[..., 0], normal[..., 1], rough, cavity])
    return albedo_height, normal_rough, [round(float(x), 4) for x in to_srgb(mean)]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("src", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--size", type=int, default=512)
    args = parser.parse_args()
    strips = [layer(args.src, asset, args.size) for _, asset in LAYERS]
    args.out.mkdir(parents=True, exist_ok=True)
    for index, name in enumerate(["layers_albedo_height", "layers_normal_rough"]):
        stacked = np.vstack([strip[index] for strip in strips])
        pixels = np.round(stacked * 255).astype(np.uint8)
        Image.fromarray(pixels, "RGBA").save(args.out / f"{name}.png", optimize=True)
    for (name, asset), strip in zip(LAYERS, strips):
        print(f"{name:7} {asset:20} mean sRGB {strip[2]}")


if __name__ == "__main__":
    main()
