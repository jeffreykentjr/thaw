"""Offline materials preserve rigs and refuse incomplete review captures."""
from pathlib import Path
from io import BytesIO
import json
import os
import subprocess
import sys

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from procedural_surfaces import attach, tiles
from optimize_glb_png import unpack_glb
from bake_materials import PROFILES
from clean_rig_surfaces import clean

ROOT = Path(__file__).resolve().parents[2]


def _renderer_fixture(tmp_path, mode, failing_shot):
    pixels = BytesIO()
    Image.new("RGB", (1, 1), "white").save(pixels, format="PNG")
    png = pixels.getvalue()
    viewer = tmp_path / "renderer"
    viewer.write_text(f"""#!{sys.executable}
from pathlib import Path
import json
import sys
args = sys.argv[1:]
print(json.dumps(args))
if '--screenshot' not in args:
    raise SystemExit(0)
image = Path(args[args.index('--screenshot') + 1])
selected = image.name == {failing_shot!r}
if not (selected and {mode!r} == 'missing'):
    image.write_bytes({png!r})
raise SystemExit(17 if selected and {mode!r} == 'failed' else 0)
""")
    viewer.chmod(0o755)
    return viewer, png


@pytest.mark.parametrize("script,mode", [
    ("asset_review.sh", "complete"), ("asset_review.sh", "failed"), ("asset_review.sh", "missing"),
    ("ego_review.sh", "complete"), ("ego_review.sh", "failed"), ("ego_review.sh", "missing"),
    ("shotset.sh", "failed"), ("shotset.sh", "missing"),
])
def test_review_checks_every_renderer_and_refuses_stale_shots(tmp_path, script, mode):
    # Synthetic renderer fixtures test status, arguments, and freshness,
    # not visual quality or a real graphics device.
    failing = "seat250_live_stock_1920x1080.png" if script == "ego_review.sh" else "full.png"
    viewer, png = _renderer_fixture(tmp_path, mode, failing)
    output = tmp_path / "captures"
    output.mkdir()
    (output / failing).write_bytes(b"stale capture fixture")
    override = tmp_path / "asset override with spaces"
    override.mkdir()
    args = ["bash", str(ROOT / "tools/viewer" / script), str(viewer), str(output)]
    if script == "shotset.sh":
        args += ["--asset-override", str(override), "--no-clip", "--no-hud", "--no-compare", "--jobs", "4"]
    else:
        args.append(str(override))
    result = subprocess.run(args, capture_output=True, text=True, timeout=20,
                            env=os.environ | {"PYTHON": sys.executable, "JOBS": "4", "FULL": "1920x1080"})
    assert result.returncode == (0 if mode == "complete" else 1), result.stderr
    logged = json.loads((output / Path(failing).with_suffix(".log")).read_text())
    assert logged[logged.index("--asset-override") + 1] == str(override)
    if mode == "missing":
        assert not (output / failing).exists()
    else:
        assert (output / failing).read_bytes() == png


def test_shotset_refuses_encoder_failure_when_every_still_capture_succeeds(tmp_path):
    viewer, _ = _renderer_fixture(tmp_path, "complete", "full.png")
    commands = tmp_path / "bin"
    commands.mkdir()
    encoder = commands / "ffmpeg"
    encoder.write_text("#!/bin/bash\nexit 17\n")
    encoder.chmod(0o755)
    output = tmp_path / "captures"
    output.mkdir()
    (output / "clip.webm").write_bytes(b"stale movie fixture")
    result = subprocess.run(
        ["bash", str(ROOT / "tools/viewer/shotset.sh"), str(viewer), str(output),
         "--no-hud", "--no-compare", "--jobs", "4"],
        capture_output=True, text=True, timeout=20,
        env=os.environ | {"PATH": str(commands) + os.pathsep + os.environ["PATH"],
                          "PYTHON": sys.executable},
    )
    assert result.returncode == 1, result.stderr
    assert "encode" in result.stderr
    assert not (output / "clip.webm").exists()


def test_shotset_refuses_incomplete_movie_even_when_encoder_exits_successfully(tmp_path):
    viewer, _ = _renderer_fixture(tmp_path, "complete", "full.png")
    commands = tmp_path / "bin"
    commands.mkdir()
    encoder = commands / "ffmpeg"
    encoder.write_text(f"""#!{sys.executable}
from pathlib import Path
import sys
for arg in sys.argv[1:]:
    if arg.endswith(('.webm', '_strip.png', '_beat.png')):
        Path(arg).write_bytes(b'synthetic encoder artifact')
""")
    encoder.chmod(0o755)
    probe = commands / "ffprobe"
    probe.write_text("#!/bin/bash\nprintf '290\\n'\n")
    probe.chmod(0o755)
    result = subprocess.run(
        ["bash", str(ROOT / "tools/viewer/shotset.sh"), str(viewer), str(tmp_path / "captures"),
         "--no-hud", "--no-compare", "--jobs", "4"],
        capture_output=True, text=True, timeout=20,
        env=os.environ | {"PATH": str(commands) + os.pathsep + os.environ["PATH"],
                          "PYTHON": sys.executable},
    )
    assert result.returncode == 1, result.stderr
    assert "290 frames; expected 300" in result.stderr


@pytest.mark.parametrize("profile", PROFILES)
def test_local_tiles_are_repeatable_with_valid_normals_and_orm(profile):
    first, second = tiles(profile, 128), tiles(profile, 128)
    assert all(np.array_equal(first[k], second[k]) for k in first)
    normals = first["normal"].astype(float) / 255 * 2 - 1
    assert np.allclose(np.linalg.norm(normals, axis=2), 1., atol=.014)
    assert np.all(first["orm"][..., 0] == 255)  # no baked AO or light
    assert first["orm"][..., 1].min() > 0
    assert np.ptp(first["orm"][..., 1]) > 0
    assert np.all(first["orm"][..., 2] == round(PROFILES[profile]["metallic"] * 255))
    assert first["base"].min() >= 245  # material factor owns the role hue


def test_scientist_skin_geometry_and_clips_survive_material_attachment():
    source = (ROOT / "thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb").read_bytes()
    before, original_binary = unpack_glb(source)
    output = attach(source, size=128)
    after, binary = unpack_glb(output)
    for key in ("meshes", "accessors", "skins", "nodes", "animations", "scenes"):
        assert before[key] == after[key]
    assert binary[:len(original_binary)] == original_binary
    assert len(after["textures"]) > len(before.get("textures", []))
    assert attach(source, size=128) == output


def test_surface_repair_preserves_skin_and_position_bindings():
    source = (ROOT / "thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb").read_bytes()
    before, original_binary = unpack_glb(source)
    output = clean(source, "surveyor")
    after, binary = unpack_glb(output)
    assert binary[:len(original_binary)] == original_binary
    for key in ("skins", "nodes", "animations", "scenes"):
        assert before[key] == after[key]
    assert before["accessors"] == after["accessors"][:len(before["accessors"])]
    changed = 0
    for old_mesh, new_mesh in zip(before["meshes"], after["meshes"], strict=True):
        for old, new in zip(old_mesh["primitives"], new_mesh["primitives"], strict=True):
            assert old.get("indices") == new.get("indices")
            for key, value in old["attributes"].items():
                if key not in ("NORMAL", "COLOR_0"):
                    assert new["attributes"][key] == value
            if old["attributes"].get("NORMAL") != new["attributes"].get("NORMAL"):
                changed += 1
                accessor = after["accessors"][new["attributes"]["NORMAL"]]
                view = after["bufferViews"][accessor["bufferView"]]
                normals = np.frombuffer(binary, dtype="<f4", count=accessor["count"] * 3,
                                        offset=view["byteOffset"]).reshape(-1, 3)
                assert np.allclose(np.linalg.norm(normals, axis=1), 1., atol=.001)
    assert changed > 0
    assert clean(source, "surveyor") == output


def test_material_recipe_changes_relief_without_changing_geometry_or_other_surfaces():
    source = (ROOT / "thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb").read_bytes()
    before, original_binary = unpack_glb(source)
    name = next(m["name"] for m in before["materials"]
                if "baseColorTexture" not in m.get("pbrMetallicRoughness", {}))
    default, _ = unpack_glb(attach(source, size=128))
    result, binary = unpack_glb(attach(source, size=128, overrides={
        name: {"profile": "fabric", "normal_strength": .025}}))
    assert binary[:len(original_binary)] == original_binary
    for key in ("meshes", "accessors", "skins", "nodes", "animations", "scenes"):
        assert result[key] == before[key]
    for original, normal, changed in zip(before["materials"], default["materials"], result["materials"], strict=True):
        if original["name"] == name:
            assert changed["normalTexture"]["scale"] == 1.
            texture = result["textures"][changed["normalTexture"]["index"]]
            image = result["images"][texture["source"]]
            view = result["bufferViews"][image["bufferView"]]
            start = view["byteOffset"]
            pixels = np.asarray(Image.open(BytesIO(binary[start:start + view["byteLength"]])))
            assert np.array_equal(pixels, tiles("fabric", 128, normal_strength=.025)["normal"])
            assert np.ptp(pixels[..., :2]) < np.ptp(tiles("fabric", 128)["normal"][..., :2])
        elif "normalTexture" in normal:
            assert changed["normalTexture"]["scale"] == normal["normalTexture"]["scale"]


@pytest.mark.parametrize("scale", [-.01, 2.01, float("nan"), float("inf")])
def test_material_recipe_refuses_invalid_normal_strength(scale):
    source = (ROOT / "thaw-viewer/assets/mesh/thaw_scientist_surveyor.glb").read_bytes()
    before, _ = unpack_glb(source)
    name = next(m["name"] for m in before["materials"]
                if "baseColorTexture" not in m.get("pbrMetallicRoughness", {}))
    with pytest.raises(ValueError, match="Invalid normal strength"):
        attach(source, size=128, overrides={name: {"profile": "fabric", "normal_strength": scale}})
