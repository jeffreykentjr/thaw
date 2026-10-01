"""Tests for tools/viewer/bake_landform_patch.py.

A synthetic export stands in for THAW_LANDFORM_EXPORT output. The checks
are the ones the viewer's patch loader (thaw-viewer/src/art/landform_patch.rs)
relies on: the height file holds nx * ny little-endian floats on the stored
lattice, the bounds are cropped to the changed samples on that lattice, the
route tread keeps its height, the detail and class PNGs cover the export
resolution, and the descriptor names every file.
"""

from __future__ import annotations

import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bake_landform_patch as bake  # noqa: E402


def png_size_and_pixels(path: Path) -> tuple[int, int, np.ndarray]:
    data = path.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat = 8, b""
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos : pos + 4])
        kind = data[pos + 4 : pos + 8]
        if kind == b"IHDR":
            width, height = struct.unpack(">II", data[pos + 8 : pos + 16])
        if kind == b"IDAT":
            idat += data[pos + 8 : pos + 8 + length]
        pos += 12 + length
    raw = np.frombuffer(zlib.decompress(idat), np.uint8).reshape(height, width * 4 + 1)
    return width, height, raw[:, 1:].reshape(height, width, 4)


def write_export(tmp: Path) -> Path:
    export = tmp / "export"
    export.mkdir()
    nx, ny, cell = 81, 61, 0.5
    meta = {
        "min": [10.0, -5.0],
        "cell": cell,
        "nx": nx,
        "ny": ny,
        "zones": [],
        "routes": [{"a": [10.0, 10.0], "b": [50.0, 10.0]}],
    }
    (export / "ground.json").write_text(json.dumps(meta))
    xs = 10.0 + cell * np.arange(nx)
    ys = -5.0 + cell * np.arange(ny)
    x, y = np.meshgrid(xs, ys)
    (0.1 * x).astype("<f4").tofile(export / "base.f32")
    np.zeros((ny, nx), "<f4").tofile(export / "patch.f32")
    np.abs(y - 10.0).astype("<f4").tofile(export / "route.f32")
    return export


def test_bake_writes_a_patch_the_viewer_can_load(tmp_path):
    export = bake.load_export(write_export(tmp_path))
    x, y = export["x"], export["y"]
    # A mound away from the route and a ridge that crosses it.
    mound = 6.0 * np.exp(-((x - 30.0) ** 2 + (y - 18.0) ** 2) / 20.0)
    ridge = 3.0 * np.exp(-((x - 40.0) ** 2) / 8.0)
    target = export["ground"] + mound + ridge
    classes = np.zeros(target.shape + (4,), np.float32)
    classes[..., 1] = mound > 1.0
    out = tmp_path / "patches"
    summary = bake.bake(
        export,
        target.astype(np.float32),
        "t",
        [{"id": 3, "x": 90.0, "y": 30.0}],
        falloff=2.0,
        route_clear=1.5,
        out_dir=out,
        height_stride=2,
        classes=classes,
        mesh_cell=1.5,
        detail=True,
        map_stride=1,
    )
    desc = json.loads((out / "t.json").read_text())
    assert desc["version"] == bake.FORMAT_VERSION
    assert desc["heights"] == "t.f32" and desc["detail"] == "t_detail.png"
    assert desc["classes"] == "t_classes.png" and desc["mesh_cell"] == 1.5
    assert desc["cell"] == 1.0 and desc["sites"][0]["id"] == 3
    heights = np.fromfile(out / "t.f32", "<f4")
    assert heights.size == desc["nx"] * desc["ny"]
    heights = heights.reshape(desc["ny"], desc["nx"])
    # The stored origin lies on the export lattice.
    for axis in (0, 1):
        offset = (desc["min"][axis] - export["meta"]["min"][axis]) / export["meta"]["cell"]
        assert abs(offset - round(offset)) < 1e-6
    # The route tread (y == 10) keeps its height.
    row = round((10.0 - desc["min"][1]) / desc["cell"])
    assert np.abs(heights[row]).max() < 1e-4
    # The mound survives at its peak.
    col = round((30.0 - desc["min"][0]) / desc["cell"])
    peak = round((18.0 - desc["min"][1]) / desc["cell"])
    assert heights[peak, col] > 5.0
    assert summary["delta_max"] > 5.0
    for name in ("t_detail.png", "t_classes.png"):
        width, height, pixels = png_size_and_pixels(out / name)
        assert (width, height) == tuple(summary["detail"])
        # Coverage (alpha on the detail map) is zero at the bounds.
        if name == "t_detail.png":
            assert pixels[0, :, 3].max() == 0 and pixels[:, -1, 3].max() == 0
            assert pixels[..., 2].min() < 250  # some occlusion somewhere
    assert 0.0 <= summary["ao_range"][0] <= summary["ao_range"][1] <= 1.0
    # Without --detail no detail map is written or named, and the class map
    # can be stored coarser than the export grid.
    lean = tmp_path / "lean"
    bake.bake(export, target.astype(np.float32), "t", [], 2.0, None, lean, 2, classes, map_stride=2)
    assert not (lean / "t_detail.png").exists()
    assert "detail" not in json.loads((lean / "t.json").read_text())
    width, height, _ = png_size_and_pixels(lean / "t_classes.png")
    assert (width, height) == ((summary["detail"][0] + 1) // 2, (summary["detail"][1] + 1) // 2)


def test_parse_sites():
    assert bake.parse_sites("3:90:30,4:180.5:-2") == [
        {"id": 3, "x": 90.0, "y": 30.0},
        {"id": 4, "x": 180.5, "y": -2.0},
    ]
