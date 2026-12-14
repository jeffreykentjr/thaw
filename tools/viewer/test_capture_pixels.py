"""Capture validation rejects incomplete output and compares actual pixels."""

import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import zlib

import numpy as np
from PIL import Image
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capture_pixels as cp
from tools.viewer.promo import research_camera, research_edit, research_runs


def clips(tmp_path, a, b):
    paths = [tmp_path / "a.rgba", tmp_path / "b.rgba"]
    for path, data in zip(paths, (a, b)):
        path.write_bytes(data)
    return paths


@pytest.mark.parametrize("size", [0, 4, 7, 8, 12, 1801, 1803, 1804])
def test_clip_rejects_matching_wrong_lengths(tmp_path, size):
    # The old gate passed the one-frame-plus-three-byte case (7 bytes) and
    # any matching whole-frame prefix or extra suffix when it found a frame.
    paths = clips(tmp_path, bytes(size), bytes(size))
    with pytest.raises(ValueError, match="expected 1800 bytes.*450 frames"):
        cp.compare_clip(paths, width=1, height=1, frames=450)


def test_clip_validates_both_lengths_before_comparison(tmp_path):
    paths = clips(tmp_path, bytes(8), bytes(7))
    with pytest.raises(ValueError, match="b.rgba: 7 bytes, expected 8"):
        cp.compare_clip(paths, width=1, height=1, frames=2)


def test_clip_accepts_exact_expected_frames(tmp_path):
    paths = clips(tmp_path, bytes(450 * 4), bytes(450 * 4))
    assert cp.compare_clip(paths, width=1, height=1, frames=450)


def test_clip_counts_rgb_pixels_and_keeps_level_and_pixel_limits(tmp_path):
    a = np.zeros((2, 17, 4), dtype=np.uint8)
    b = a.copy()
    b[0, :, :3] = 8
    b[:, :, 3] = 255  # Clip alpha was never part of the RGB tolerance.
    b[1, :16, :3] = 9
    paths = clips(tmp_path, a.tobytes(), b.tobytes())
    assert cp.compare_clip(paths, width=17, height=1, frames=2)
    b[1, 16, 0] = 9
    paths[1].write_bytes(b.tobytes())
    assert not cp.compare_clip(paths, width=17, height=1, frames=2)


def png(path, width, height, filter_kind=0, color=(60, 70, 80, 255)):
    """Write equivalent RGBA pixels with an explicit standard PNG row filter."""
    row = bytes(color) * width
    previous = bytes(len(row))
    filtered = b""
    for _ in range(height):
        encoded = bytearray()
        for i, value in enumerate(row):
            left, above, upper_left = row[i - 4] if i >= 4 else 0, previous[i], previous[i - 4] if i >= 4 else 0
            estimate = left + above - upper_left
            paeth = min((left, above, upper_left), key=lambda v: abs(estimate - v))
            predictor = (0, left, above, (left + above) // 2, paeth)[filter_kind]
            encoded.append((value - predictor) % 256)
        filtered += bytes([filter_kind]) + encoded
        previous = row

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(filtered))
        + chunk(b"IEND", b"")
    )
    return filtered


def test_stills_reject_matching_tiny_images(tmp_path):
    paths = [tmp_path / "a.png", tmp_path / "b.png"]
    for path in paths:
        png(path, 1, 1)
    with pytest.raises(ValueError, match="1x1, expected 1920x1080"):
        cp.compare_stills(paths, width=1920, height=1080)


def test_stills_reject_different_dimensions_with_identical_prefix(tmp_path):
    paths = [tmp_path / "a.png", tmp_path / "b.png"]
    png(paths[0], 1, 1, color=(0, 0, 0, 0))
    png(paths[1], 2, 1, color=(0, 0, 0, 0))
    with pytest.raises(ValueError, match="2x1, expected 1x1"):
        cp.compare_stills(paths, width=1, height=1)


def test_same_pixels_with_different_png_filters_pass(tmp_path):
    paths = [tmp_path / "none.png", tmp_path / "sub.png"]
    none = png(paths[0], 16, 2, filter_kind=0)
    sub = png(paths[1], 16, 2, filter_kind=1)
    # The old IDAT comparison failed despite identical decoded pixels.
    assert sum(p != q for p, q in zip(none, sub)) > 16
    assert cp.compare_stills(paths, width=16, height=2, tolerance_bytes=0)


@pytest.mark.parametrize("filter_kind", range(5))
def test_stills_accept_all_standard_png_filters(tmp_path, filter_kind):
    paths = [tmp_path / "plain.png", tmp_path / "filtered.png"]
    png(paths[0], 13, 9)
    png(paths[1], 13, 9, filter_kind=filter_kind)
    assert cp.compare_stills(paths, width=13, height=9, tolerance_bytes=0)


def test_stills_keep_differing_byte_limit_including_alpha(tmp_path):
    paths = [tmp_path / "a.png", tmp_path / "b.png"]
    a = np.zeros((1, 17, 4), dtype=np.uint8)
    b = a.copy()
    b[0, :16, 3] = 1
    Image.fromarray(a).save(paths[0])
    Image.fromarray(b).save(paths[1])
    assert cp.compare_stills(paths, width=17, height=1)
    b[0, 16, 0] = 1
    Image.fromarray(b).save(paths[1])
    assert not cp.compare_stills(paths, width=17, height=1)


def test_stills_decode_rgb_and_rgba_to_the_same_pixels(tmp_path):
    paths = [tmp_path / "a.png", tmp_path / "b.png"]
    Image.new("RGB", (2, 1), (60, 70, 80)).save(paths[0])
    png(paths[1], 2, 1)
    assert cp.compare_stills(paths, width=2, height=1, tolerance_bytes=0)


def black_png(path, width, height, depth, color_type, *, interlace=False, trim=0, zlib_eof=True, idat_tail=b"", split_idat=False):
    """Generate black PNGs in standard sample formats, with optional damage."""
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    # Adam7 writes seven separate filtered subimages in this order.
    passes = (
        ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4),
         (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2))
        if interlace else ((0, 0, 1, 1),)
    )
    raster = b""
    for x, y, dx, dy in passes:
        xs, ys = len(range(x, width, dx)), len(range(y, height, dy))
        if xs and ys:
            raster += bytes(ys * (1 + (xs * depth * channels + 7) // 8))
    if trim:
        raster = raster[:-trim] if trim > 0 else raster + bytes(-trim)
    compressed = zlib.compress(raster)
    if not zlib_eof:
        compressed = compressed[:-4]  # Keep all raster bytes, omit the zlib checksum.
    compressed += idat_tail

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, depth, color_type, 0, 0, int(interlace)))
        + (chunk(b"PLTE", bytes(6)) if color_type == 3 else b"")
        + (chunk(b"IDAT", compressed[:1]) + chunk(b"IDAT", b"") + chunk(b"IDAT", compressed[1:])
           if split_idat else chunk(b"IDAT", compressed))
        + chunk(b"IEND", b"")
    )


@pytest.mark.parametrize("mode,color_type,channels", [("RGB", 2, 3), ("RGBA", 6, 4)])
@pytest.mark.parametrize("missing", ["rows", "last_byte"])
def test_cli_rejects_missing_png_raster_even_with_matching_black_pixels(tmp_path, capsys, mode, color_type, channels, missing):
    paths = [tmp_path / "valid.png", tmp_path / "short.png"]
    Image.new(mode, (12, 3), 0).save(paths[0])
    trim = 2 * (1 + 12 * channels) if missing == "rows" else 1
    black_png(paths[1], 12, 3, 8, color_type, trim=trim)
    assert cp.main(["still", "--width", "12", "--height", "3", "--tolerance-bytes", "0", *map(str, paths)]) == 1
    assert "incomplete PNG raster" in capsys.readouterr().out


@pytest.mark.parametrize("damage", ["missing_eof", "excess_byte"])
def test_cli_rejects_invalid_png_raster_end(tmp_path, capsys, damage):
    paths = [tmp_path / "valid.png", tmp_path / "invalid.png"]
    black_png(paths[0], 12, 3, 8, 6)
    black_png(paths[1], 12, 3, 8, 6, trim=-1 if damage == "excess_byte" else 0, zlib_eof=damage != "missing_eof")
    assert cp.main(["still", "--width", "12", "--height", "3", *map(str, paths)]) == 1
    output = capsys.readouterr().out
    assert "zlib EOF missing" in output if damage == "missing_eof" else "PNG raster exceeds" in output


def test_stills_accept_split_idat_chunks_and_unused_tail(tmp_path):
    paths = [tmp_path / "plain.png", tmp_path / "split.png"]
    black_png(paths[0], 13, 9, 8, 6)
    black_png(paths[1], 13, 9, 8, 6, split_idat=True, idat_tail=bytes(7))
    assert cp.compare_stills(paths, width=13, height=9, tolerance_bytes=0)


@pytest.mark.parametrize("depth,color_type", [
    (1, 0), (2, 0), (4, 0), (8, 0), (16, 0),
    (1, 3), (2, 3), (4, 3), (8, 3),
    (8, 2), (16, 2), (8, 4), (16, 4), (8, 6), (16, 6),
])
@pytest.mark.parametrize("interlace", [False, True])
def test_stills_accept_standard_modes_bit_depths_and_adam7(tmp_path, depth, color_type, interlace):
    paths = [tmp_path / "plain.png", tmp_path / "candidate.png"]
    black_png(paths[0], 13, 9, depth, color_type)
    black_png(paths[1], 13, 9, depth, color_type, interlace=interlace)
    assert cp.compare_stills(paths, width=13, height=9, tolerance_bytes=0)


@pytest.mark.parametrize("size", [(1, 1), (2, 1), (1, 2), (2, 3), (7, 5)])
def test_stills_accept_adam7_with_empty_passes(tmp_path, size):
    paths = [tmp_path / "plain.png", tmp_path / "adam7.png"]
    for path, interlace in zip(paths, (False, True)):
        black_png(path, *size, 8, 6, interlace=interlace)
    assert cp.compare_stills(paths, width=size[0], height=size[1], tolerance_bytes=0)


def test_stills_reject_short_adam7_raster(tmp_path):
    paths = [tmp_path / "plain.png", tmp_path / "short-adam7.png"]
    black_png(paths[0], 13, 9, 8, 6)
    black_png(paths[1], 13, 9, 8, 6, interlace=True, trim=1)
    with pytest.raises(ValueError, match="incomplete PNG raster"):
        cp.compare_stills(paths, width=13, height=9, tolerance_bytes=0)


@pytest.mark.parametrize("broken", ["missing", "corrupt", "not_png", "animated"])
def test_cli_rejects_invalid_stills(tmp_path, broken, capsys):
    paths = [tmp_path / "a.png", tmp_path / "b.png"]
    png(paths[0], 2, 1)
    if broken == "corrupt":
        paths[1].write_bytes(paths[0].read_bytes()[:40])
    elif broken == "not_png":
        Image.new("RGB", (2, 1)).save(paths[1], format="JPEG")
    elif broken == "animated":
        Image.new("RGBA", (2, 1)).save(
            paths[1], save_all=True, append_images=[Image.new("RGBA", (2, 1), "red")],
        )
    assert cp.main(["still", "--width", "2", "--height", "1", *map(str, paths)]) == 1
    assert "CAPTURE_FAIL" in capsys.readouterr().out


@pytest.mark.parametrize("camera,expected_frames", [("iso", 450), ("ego", 300), ("all", 450)])
def test_shell_rejects_one_frame_plus_three_bytes(tmp_path, camera, expected_frames):
    viewer = tmp_path / "viewer"
    viewer.write_text('''#!/bin/sh
exec "$PYTHON" - "$@" <<'PY'
import sys
from pathlib import Path
from PIL import Image
args = sys.argv[1:]
if "--clip" in args:
    Path(args[args.index("--clip") + 1]).write_bytes(bytes(1280 * 720 * 4 + 3))
else:
    Image.new("RGBA", (1920, 1080)).save(args[args.index("--screenshot") + 1])
PY
''')
    viewer.chmod(0o755)
    result = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("determinism_check.py")), str(viewer), str(tmp_path / "out")],
        env={**os.environ, "PYTHON": sys.executable, "CAMERA": camera},
        capture_output=True, text=True, timeout=25,
    )
    assert result.returncode == 1, result.stdout + result.stderr
    assert f"{expected_frames} frames at 1280x720 RGBA" in result.stdout
    if camera == "all":
        assert "300 frames at 1280x720 RGBA" in result.stdout
    assert "3 stills, up to 0 bytes differ -> ok" in result.stdout


def test_shell_requires_configured_python_without_fallback(tmp_path):
    viewer = tmp_path / "viewer"
    viewer.write_text("#!/bin/sh\nexit 99\n")
    viewer.chmod(0o755)
    result = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("determinism_check.py")), str(viewer)],
        env={**os.environ, "PYTHON": str(tmp_path / "missing-python")},
        capture_output=True, text=True,
    )
    assert result.returncode == 2
    assert "Python not found:" in result.stderr


def test_shell_removes_previous_captures_before_recording(tmp_path):
    viewer = tmp_path / "viewer"
    viewer.write_text("#!/bin/sh\nexit 0\n")
    viewer.chmod(0o755)
    out = tmp_path / "out"
    out.mkdir()
    for name in ("clip_a.rgba", "clip_b.rgba", "full_1.png", "seat_2.png", "fig5a_3.png", "fig5b_1.png"):
        (out / name).write_bytes(b"old capture")
    result = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("determinism_check.py")), str(viewer), str(out)],
        env={**os.environ, "PYTHON": sys.executable, "CAMERA": "iso"},
        capture_output=True, text=True, timeout=10,
    )
    assert result.returncode == 1
    assert "CAPTURE_FAIL" in result.stdout
    assert not list(out.glob("*.rgba"))
    assert not list(out.glob("*.png"))


# Paired research captures also need matching clocks, actions and observations.
def test_sight_uses_reported_sites_and_only_reported_teammates():
    obs = {
        "tick": 60, "self_state": {
            "position": {"x": 1, "y": 2}, "current_zone": 2, "energy": 12,
            "is_exhausted": False, "inventory": [],
        },
        "visible_agents": [{"position": {"x": 10, "y": 20}}],
        "visible_resources": [{"zone_id": 9}, {"zone_id": 9}, {"zone_id": 2}],
    }
    first = research_runs.state(obs)
    obs.update(visible_agents=[], visible_resources=[{"zone_id": 2}], tick=61)
    second = research_runs.state(obs)
    assert first["teammates"] == [[10, 20]] and first["visible_sites"] == [2, 9]
    assert not second["teammates"] and second["visible_sites"] == [2]


def test_same_order_names_with_different_targets_are_not_a_delay_control(tmp_path, monkeypatch):
    def simulated_run(folder, config, wait=0):
        target = 114 if wait == 0 else 121
        return {"commands": [{"call": ("move_to", {"target_zone": target})}]}

    monkeypatch.setattr(research_runs, "record_seat", simulated_run)
    with pytest.raises(ValueError, match="same decisions"):
        research_runs.delay(tmp_path)
    assert not (tmp_path / "data.json").exists()


def test_camera_refuses_truncated_frames_before_encoding(tmp_path, monkeypatch):
    def truncated(command, *, stdout, **kwargs):
        assert "--clip" in command
        path = command[command.index("--clip") + 1]
        print("clip: 96 frames at 24 fps from tick 46 at 30 ticks/s", file=stdout, flush=True)
        with open(path, "wb") as output:
            output.write(b"partial frame")

    monkeypatch.setattr(research_camera.subprocess, "run", truncated)
    with pytest.raises(RuntimeError, match="capture length"):
        research_camera.render(tmp_path, "viewer", 3.3, "follow", None, 46, 4)
    assert not (tmp_path / "camera.json").exists()


@pytest.mark.parametrize("change", [{"start": 47}, {"zoom": 2.4}, {"seat": 1}, {"fps": 12}])
def test_both_camera_headers_checked_before_decode(tmp_path, change):
    base = {"speed": 30, "fps": 24, "seconds": 4, "start": 46, "zoom": 3.3, "seat": 0}
    for name in ("valley", "basin"):
        props = base.copy()
        if name == "basin":
            props.update(change)
        (tmp_path / name).mkdir()
        (tmp_path / name / "camera.json").write_text(json.dumps(props))
    with pytest.raises(ValueError, match="Inconsistent camera"):
        research_edit.paired_frames(tmp_path, ("valley", "basin"), 46, 4)
