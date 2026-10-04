"""Bake the near-field surface textures for the first-person ground scatter.

Usage: build_near_surfaces.py OUT_DIR [--source ZIP] [--size 512]

The first-person eye stands 16.5 units over the ground and sees stones a few
units away, closer than any isometric camera. The scatter inside the zones
(`thaw-viewer/src/art/iso_eye_zone.rs`) is drawn in first person only, so it
can carry a finer surface than the terrain's 256 px layers without changing
an isometric frame. This bakes that surface from one CC0 scan, ambientCG
Rock030 (1K-JPG), pinned by SHA-256, into two tiles:

- near_rock_albedo_512.png: sRGB luminance only, divided by its mean linear
  value, its contrast cut to CONTRAST of the source, and scaled to MEAN, so
  the mesh's vertex colors (the art bible's rock tokens) set the hue and the
  scan adds only relative grain. No baked light: the scan's AO is not used.
- near_rock_normal_512.png: the OpenGL normal map, its tilt cut to
  NORMAL_STRENGTH so the grain stays below the facets' own shading.

Both tiles are wrapped (the scan tiles) and written as plain 8-bit PNGs.
Without --source the zip is downloaded from ambientCG.
"""

import argparse
import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

ASSET = "Rock030"
URL = f"https://ambientcg.com/get?file={ASSET}_1K-JPG.zip"
SHA256 = "2fd0bc2d214e2487c19062ed0798a85dd135b41cfc12bbaed42d5acae238f989"
# The albedo's mean linear value. `iso_eye_zone::NEAR_ALBEDO_MEAN` divides
# the vertex colors by it, so a tinted stone keeps its token's value.
MEAN = 0.8
CONTRAST = 0.45
NORMAL_STRENGTH = 0.6


def srgb_to_linear(c: np.ndarray) -> np.ndarray:
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(c: np.ndarray) -> np.ndarray:
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def read(archive: zipfile.ZipFile, suffix: str, size: int) -> np.ndarray:
    name = f"{ASSET}_1K-JPG_{suffix}.jpg"
    image = Image.open(io.BytesIO(archive.read(name))).convert("RGB")
    image = image.resize((size, size), Image.LANCZOS)
    return np.asarray(image).astype(np.float64) / 255.0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("out_dir", type=Path)
    parser.add_argument("--source", type=Path, help="the downloaded 1K-JPG zip")
    parser.add_argument("--size", type=int, default=512)
    args = parser.parse_args()

    if args.source:
        data = args.source.read_bytes()
    else:
        request = urllib.request.Request(URL, headers={"User-Agent": "thaw-viewer-build"})
        with urllib.request.urlopen(request, timeout=60) as response:
            data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"{ASSET} zip SHA-256 {digest} is not the pinned {SHA256}")
    archive = zipfile.ZipFile(io.BytesIO(data))

    color = srgb_to_linear(read(archive, "Color", args.size))
    luma = color @ np.array([0.2126, 0.7152, 0.0722])
    relative = luma / luma.mean()
    albedo = MEAN * (1.0 + (relative - 1.0) * CONTRAST)
    gray = np.round(linear_to_srgb(albedo) * 255.0).astype(np.uint8)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.stack([gray] * 3, axis=-1), "RGB").save(
        args.out_dir / "near_rock_albedo_512.png", optimize=True
    )

    normal = read(archive, "NormalGL", args.size) * 2.0 - 1.0
    normal[..., :2] *= NORMAL_STRENGTH
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    encoded = np.round((normal * 0.5 + 0.5) * 255.0).astype(np.uint8)
    Image.fromarray(encoded, "RGB").save(
        args.out_dir / "near_rock_normal_512.png", optimize=True
    )
    for name in ("near_rock_albedo_512.png", "near_rock_normal_512.png"):
        path = args.out_dir / name
        print(name, path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
