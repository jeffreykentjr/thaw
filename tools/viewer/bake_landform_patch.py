"""Bake an authored landform into a viewer terrain patch.

The viewer reads patches from ``thaw-viewer/assets/terrain/patches/`` (see
``thaw-viewer/src/art/landform_patch.rs`` for the format). A patch is the
difference between an authored ground surface and the public ground the
viewer already draws, so the authored landform replaces the runtime relief
instead of standing beside it as a separate mesh.

The path for a new region:

1. Export the public ground and the exact game camera from a real capture,
   with a viewer built with ``--features dev-landform-export``:

       THAW_LANDFORM_EXPORT=OUT THAW_LANDFORM_EXPORT_BOUNDS=x0,y0,x1,y1,0.5 \
           thaw-viewer --seat-capture FIXTURE --at-seq N --screenshot shot.png

   This writes ``OUT/ground.json``, ``OUT/base.f32`` (ground before patches),
   ``OUT/patch.f32`` (patches already visible there) and ``OUT/camera.json``.
2. Author the landform in Blender against ``base + patch`` (a script such as
   ``tools/viewer/build_rime_glass_section.py`` builds the scene, renders the
   clay at the game camera and saves the authored absolute heights as a
   ``.npy`` on the export grid).
3. Bake with Blender's Python (NumPy 2). The repository venv pairs NumPy
   1.26 with Python 3.14, whose temporary elision corrupts expressions such
   as ``t * t * (3 - 2 * t)`` and moved about 1% of samples by up to 1.6 m:

       blender -b --python tools/viewer/bake_landform_patch.py -- --export OUT \
           --target target.npy --name my_patch --sites 3:90:30,4:180:30 \
           --falloff 12 --route-clear 9

   which writes ``my_patch.json`` and ``my_patch.f32``, and with ``--detail``
   ``my_patch_detail.png``. Nothing samples the detail map yet, so the
   shipped sections leave it out; bake it once the material reads it.
4. Add the files to ``EMBEDDED`` in ``landform_patch.rs`` (after the patches
   it was authored over) and a row to ``thaw-viewer/assets/LICENSES.md``.

With ``--classes``, ``<name>_classes.png`` holds authored terrain layer
weights (snow, rock, gravel, ice in R, G, B, A, or the four layers
``--layers`` names, from snow, rock, gravel, ice, wet, moss and vent) that
the splat rules blend in over the patch. ``--anchors`` records public anchor points for dressing
that belongs to the landform (``kind: "mineral"`` roots the crystal
clusters in the mineral beds). ``--regions`` writes ``<name>_regions.png``,
semantic masks for the material: R basin floor (smooth low-roughness ice),
G cliff face, B cap snow shelf, A talus toe. The detail PNG holds the authored surface normal (R, G = x, z mapped to
0..1), horizon ambient occlusion (B) and edge coverage (A) at the export
resolution. Everything here is derived from public map geometry.
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

FORMAT_VERSION = 1
ROOT = Path(__file__).resolve().parents[2]
PATCH_DIR = ROOT / "thaw-viewer/assets/terrain/patches"


def load_export(export: Path) -> dict:
    """The exported public ground grid and camera, as numpy arrays."""
    meta = json.loads((export / "ground.json").read_text())
    shape = (meta["ny"], meta["nx"])
    base = np.fromfile(export / "base.f32", dtype="<f4").reshape(shape)
    prior = np.fromfile(export / "patch.f32", dtype="<f4").reshape(shape)
    camera_path = export / "camera.json"
    camera = json.loads(camera_path.read_text()) if camera_path.exists() else None
    xs = meta["min"][0] + meta["cell"] * np.arange(meta["nx"], dtype=np.float32)
    ys = meta["min"][1] + meta["cell"] * np.arange(meta["ny"], dtype=np.float32)
    x, y = np.meshgrid(xs, ys)
    route_path = export / "route.f32"
    route = (
        np.fromfile(route_path, dtype="<f4").reshape(shape) if route_path.exists() else None
    )
    return {
        "meta": meta,
        "route": route,
        "base": base,
        "prior": prior,
        "ground": base + prior,
        "camera": camera,
        "x": x,
        "y": y,
    }


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def route_distance(x, y, routes) -> np.ndarray:
    best = np.full(x.shape, 1e9, dtype=np.float32)
    for route in routes:
        (ax, ay), (bx, by) = route["a"], route["b"]
        dx, dy = bx - ax, by - ay
        length2 = max(dx * dx + dy * dy, 1e-6)
        t = np.clip(((x - ax) * dx + (y - ay) * dy) / length2, 0.0, 1.0)
        best = np.minimum(best, np.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


def coverage(shape, cell: float, falloff: float) -> np.ndarray:
    """The runtime edge fade, `Patch::coverage`, on the grid."""
    ny, nx = shape
    i = np.arange(nx) * cell
    j = np.arange(ny) * cell
    edge = np.minimum.outer(np.minimum(j, j[-1] - j), np.minimum(i, i[-1] - i))
    if falloff <= 0:
        return np.ones(shape, dtype=np.float32)
    return smooth(0.0, falloff, edge).astype(np.float32)


def normals(height: np.ndarray, cell: float) -> np.ndarray:
    gy, gx = np.gradient(height, cell)
    n = np.stack([-gx, np.ones_like(height), -gy], axis=-1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def horizon_ao(height: np.ndarray, cell: float, radius: float = 12.0, dirs: int = 12) -> np.ndarray:
    """Horizon-based occlusion: 1 is open sky, lower in pits and at cliff feet."""
    steps = [s for s in (1, 2, 3, 5, 8, 12, 17, 24, 32) if s * cell <= radius]
    occlusion = np.zeros_like(height)
    pad = max(steps)
    padded = np.pad(height, pad, mode="edge")
    ny, nx = height.shape
    for k in range(dirs):
        angle = 2 * np.pi * k / dirs
        dx, dy = np.cos(angle), np.sin(angle)
        best = np.zeros_like(height)
        for s in steps:
            ox, oy = int(round(dx * s)), int(round(dy * s))
            shifted = padded[pad + oy : pad + oy + ny, pad + ox : pad + ox + nx]
            dist = np.hypot(ox, oy) * cell
            if dist == 0:
                continue
            best = np.maximum(best, (shifted - height) / dist)
        occlusion += np.sin(np.arctan(best))
    return np.clip(1.0 - occlusion / dirs, 0.0, 1.0)


def write_png(path: Path, rgba: np.ndarray) -> None:
    """A plain RGBA8 PNG, no imaging library needed (Blender's Python lacks one)."""
    h, w, _ = rgba.shape
    raw = b"".join(b"\x00" + rgba[row].tobytes() for row in range(h))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def bake(
    export: dict,
    target: np.ndarray,
    name: str,
    sites: list[dict],
    falloff: float,
    route_clear: float | None,
    out_dir: Path,
    height_stride: int = 2,
    classes: np.ndarray | None = None,
    mesh_cell: float | None = None,
    anchors: list[dict] | None = None,
    regions: np.ndarray | None = None,
    layers: list[str] | None = None,
    detail: bool = False,
    map_stride: int = 2,
) -> dict:
    """Write the patch files and return a summary.

    ``target`` is the authored absolute ground on the export grid. The height
    delta is stored every ``height_stride`` samples; the detail map keeps the
    export resolution.
    """
    meta = export["meta"]
    cell = float(meta["cell"])
    if target.shape != export["ground"].shape:
        raise ValueError(f"target {target.shape} is not on the export grid {export['ground'].shape}")
    delta = (target - export["ground"]).astype(np.float32)
    if route_clear is not None:
        # The route tread keeps its accepted height so feet and wheels agree.
        dist = export["route"]
        if dist is None:
            dist = route_distance(export["x"], export["y"], meta["routes"])
        delta *= smooth(route_clear, route_clear + 4.0, dist)
    # Crop to the samples the landform changes, on the stored lattice.
    rows = np.flatnonzero(np.abs(delta).max(axis=1) > 1e-3)
    cols = np.flatnonzero(np.abs(delta).max(axis=0) > 1e-3)
    if len(rows) == 0:
        raise ValueError("the target does not change the ground")
    pad = 2 * height_stride
    j0 = max(0, (rows[0] - pad) // height_stride * height_stride)
    i0 = max(0, (cols[0] - pad) // height_stride * height_stride)
    j1 = min(delta.shape[0] - 1, rows[-1] + pad)
    i1 = min(delta.shape[1] - 1, cols[-1] + pad)
    j1 = j0 + (j1 - j0) // height_stride * height_stride
    i1 = i0 + (i1 - i0) // height_stride * height_stride
    delta = delta[j0 : j1 + 1, i0 : i1 + 1]
    ground = export["ground"][j0 : j1 + 1, i0 : i1 + 1]
    origin = [float(meta["min"][0]) + i0 * cell, float(meta["min"][1]) + j0 * cell]
    stored = delta[::height_stride, ::height_stride]
    ny, nx = stored.shape
    stored_cell = cell * height_stride
    # What the runtime will draw, to bake the detail map from the same surface.
    cov_full = coverage(delta.shape, cell, falloff)
    drawn = ground + delta * cov_full
    n = normals(drawn, cell)
    ao = horizon_ao(drawn, cell)
    rgba = np.empty(drawn.shape + (4,), dtype=np.uint8)
    rgba[..., 0] = np.clip((n[..., 0] * 0.5 + 0.5) * 255 + 0.5, 0, 255)
    rgba[..., 1] = np.clip((n[..., 2] * 0.5 + 0.5) * 255 + 0.5, 0, 255)
    rgba[..., 2] = np.clip(np.multiply(ao, 255.0) + 0.5, 0, 255)
    rgba[..., 3] = np.clip(cov_full * 255 + 0.5, 0, 255)
    out_dir.mkdir(parents=True, exist_ok=True)
    stored.astype("<f4").tofile(out_dir / f"{name}.f32")
    if detail:
        write_png(out_dir / f"{name}_detail.png", rgba)
    if classes is not None:
        # Authored splat weights on the same grid: snow, rock, gravel, ice.
        cls = (classes[j0 : j1 + 1, i0 : i1 + 1] * cov_full[..., None])[::map_stride, ::map_stride]
        write_png(out_dir / f"{name}_classes.png", np.clip(cls * 255 + 0.5, 0, 255).astype(np.uint8))
    if regions is not None:
        # Semantic regions on the same grid: basin floor, cliff face, cap
        # shelf, talus toe.
        reg = (regions[j0 : j1 + 1, i0 : i1 + 1] * cov_full[..., None])[::map_stride, ::map_stride]
        write_png(out_dir / f"{name}_regions.png", np.clip(reg * 255 + 0.5, 0, 255).astype(np.uint8))
    descriptor = {
        "version": FORMAT_VERSION,
        "name": name,
        "heights": f"{name}.f32",
        **({"detail": f"{name}_detail.png"} if detail else {}),
        **({"classes": f"{name}_classes.png"} if classes is not None else {}),
        **({"regions": f"{name}_regions.png"} if regions is not None else {}),
        **({"layers": layers} if layers else {}),
        **({"mesh_cell": mesh_cell} if mesh_cell else {}),
        "min": origin,
        "cell": stored_cell,
        "nx": nx,
        "ny": ny,
        "falloff": falloff,
        "sites": sites,
        **({"anchors": anchors} if anchors else {}),
    }
    (out_dir / f"{name}.json").write_text(json.dumps(descriptor, indent=2) + "\n")
    return {
        "delta_min": float(delta.min()),
        "delta_max": float(delta.max()),
        "grid": [nx, ny],
        "detail": list(drawn.shape[::-1]),
        "ao_range": [float(ao.min()), float(ao.max())],
    }


def parse_sites(text: str) -> list[dict]:
    sites = []
    for part in filter(None, text.split(",")):
        zone, x, y = part.split(":")
        sites.append({"id": int(zone), "x": float(x), "y": float(y)})
    return sites


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--export", type=Path, required=True, help="THAW_LANDFORM_EXPORT directory")
    parser.add_argument("--target", type=Path, required=True, help="authored absolute heights (.npy)")
    parser.add_argument("--name", required=True)
    parser.add_argument("--sites", required=True, help="zone:x:y,... that must be known")
    parser.add_argument("--falloff", type=float, default=12.0)
    parser.add_argument("--route-clear", type=float, default=None, help="meters of route tread kept")
    parser.add_argument("--stride", type=int, default=2, help="height samples per stored sample")
    parser.add_argument("--out", type=Path, default=PATCH_DIR)
    parser.add_argument("--classes", type=Path, default=None, help="authored layer weights (.npy, H x W x 4)")
    parser.add_argument("--detail", action="store_true", help="also write the normal and AO detail map")
    parser.add_argument("--map-stride", type=int, default=2, help="export samples per class and region map texel")
    parser.add_argument("--layers", default=None, help="layers the class map weights, e.g. snow,rock,gravel,vent")
    parser.add_argument("--regions", type=Path, default=None, help="semantic region masks (.npy, H x W x 4)")
    parser.add_argument("--anchors", type=Path, default=None, help="JSON list of {kind, x, y, size} dressing anchors")
    parser.add_argument("--mesh-cell", type=float, default=None, help="terrain mesh spacing over the patch")
    # Under Blender (`blender -b --python bake_landform_patch.py -- ARGS`)
    # the script's own arguments follow "--".
    argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else None
    args = parser.parse_args(argv)
    export = load_export(args.export)
    summary = bake(
        export,
        np.load(args.target).astype(np.float32),
        args.name,
        parse_sites(args.sites),
        args.falloff,
        args.route_clear,
        args.out,
        args.stride,
        np.load(args.classes).astype(np.float32) if args.classes else None,
        args.mesh_cell,
        json.loads(args.anchors.read_text()) if args.anchors else None,
        np.load(args.regions).astype(np.float32) if args.regions else None,
        args.layers.split(",") if args.layers else None,
        args.detail,
        args.map_stride,
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
