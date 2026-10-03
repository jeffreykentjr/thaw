"""Offline surface maps keep rigs intact and use valid PBR channels."""
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from procedural_surfaces import attach, tiles
from optimize_glb_png import unpack_glb
from bake_materials import PROFILES
from clean_rig_surfaces import clean

ROOT = Path(__file__).resolve().parents[2]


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
