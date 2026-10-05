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


def _equipment_source():
    from optimize_glb_png import pack_glb
    positions = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype='<f4')
    normal = np.tile([0, 0, 1], (3, 1)).astype('<f4')
    uv = np.array([[.1, .1], [.8, .1], [.1, .8]], dtype='<f4')
    tangent = np.tile([1, 0, 0, 1], (3, 1)).astype('<f4')
    indices = np.array([0, 1, 2], dtype='<u4')
    binary, views, accessors = bytearray(), [], []
    for values, kind in ((positions, 'VEC3'), (normal, 'VEC3'), (uv, 'VEC2'),
                         (tangent, 'VEC4'), (indices, 'SCALAR')):
        views.append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': values.nbytes})
        binary.extend(values.tobytes())
        accessors.append({'bufferView': len(views)-1, 'componentType': 5125 if kind == 'SCALAR' else 5126,
                          'count': 3, 'type': kind})
    document = {'asset': {'version': '2.0'}, 'buffers': [{'byteLength': len(binary)}],
                'bufferViews': views, 'accessors': accessors,
                'materials': [{'name': 'titanium alloy', 'pbrMetallicRoughness': {
                    'baseColorFactor': [.25, .28, .29, 1], 'roughnessFactor': .46, 'metallicFactor': .72}}],
                'meshes': [{'name': 'service cover', 'primitives': [{'attributes': {
                    'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2, 'TANGENT': 3}, 'indices': 4, 'material': 0}]}],
                'nodes': [{'name': 'finger 0', 'translation': [.16, .1, .03], 'children': [1]},
                          {'name': 'finger 0 tip', 'mesh': 0, 'translation': [-.43, -.145, -.045]}],
                'scenes': [{'nodes': [0]}], 'scene': 0}
    return pack_glb(document, bytes(binary))


def test_equipment_atlas_preserves_factors_hinges_and_original_bytes():
    from equipment_surfaces import attach as finish_equipment
    source = _equipment_source()
    before, old_binary = unpack_glb(source)
    output = finish_equipment(source, size=128)
    after, binary = unpack_glb(output)
    for key in ('meshes', 'accessors', 'nodes', 'scenes'):
        assert after[key] == before[key]
    assert binary[:len(old_binary)] == old_binary
    pbr = after['materials'][0]['pbrMetallicRoughness']
    for key in ('baseColorFactor', 'roughnessFactor', 'metallicFactor'):
        assert pbr[key] == before['materials'][0]['pbrMetallicRoughness'][key]
    assert len(after['images']) == len(after['textures']) == 3
    assert finish_equipment(source, size=128) == output
    assert after['materials'][0]['normalTexture']['scale'] == 1


def test_equipment_maps_have_no_light_bake_and_keep_surface_values():
    from equipment_surfaces import maps, RECIPE
    document, binary = unpack_glb(_equipment_source())
    pixels = maps(document, binary, json.loads(RECIPE.read_text()), 128)
    assert np.all(pixels['orm'][..., 0] == 255)
    assert np.all(pixels['orm'][..., 2] == 255)  # authored .72 factor owns metalness
    assert pixels['orm'][..., 1].min() >= 200
    normals = pixels['normal'].astype(float)/255*2-1
    assert np.allclose(np.linalg.norm(normals, axis=-1), 1, atol=.014)
    assert pixels['normal'][..., 2].min() == 255  # restrained subpixel relief
    assert pixels['base'].min() < 200  # deliberate service marking, not only noise


def test_equipment_finishing_refuses_finished_source():
    from equipment_surfaces import attach as finish_equipment
    with pytest.raises(ValueError, match='raw untextured source'):
        finish_equipment(finish_equipment(_equipment_source(), size=128), size=128)


@pytest.mark.parametrize('defect', ['collapsed', 'outside', 'missing_tangent'])
def test_equipment_finishing_refuses_broken_charts(defect):
    from equipment_surfaces import attach as finish_equipment
    from optimize_glb_png import pack_glb
    document, binary = unpack_glb(_equipment_source())
    data = bytearray(binary)
    if defect == 'missing_tangent':
        del document['meshes'][0]['primitives'][0]['attributes']['TANGENT']
    else:
        view = document['bufferViews'][2]
        uv = np.zeros((3, 2), dtype='<f4') if defect == 'collapsed' else np.full((3, 2), 2., dtype='<f4')
        data[view['byteOffset']:view['byteOffset']+view['byteLength']] = uv.tobytes()
    with pytest.raises(ValueError, match='collapsed UV|packed atlas|authored tangents'):
        finish_equipment(pack_glb(document, bytes(data)), size=128)


@pytest.mark.parametrize('binding', [
    ('pbrMetallicRoughness', 'baseColorTexture'),
    ('pbrMetallicRoughness', 'metallicRoughnessTexture'),
    ('normalTexture',), ('occlusionTexture',), ('emissiveTexture',),
    ('extensions', 'KHR_materials_clearcoat', 'clearcoatTexture'),
    ('extensions', 'KHR_materials_clearcoat', 'clearcoatNormalTexture'),
    ('extensions', 'KHR_materials_specular', 'specularColorTexture'),
])
def test_equipment_finishing_refuses_every_partial_texture_binding(binding):
    from equipment_surfaces import attach as finish_equipment
    from optimize_glb_png import pack_glb
    document, binary = unpack_glb(_equipment_source())
    encoded = BytesIO()
    Image.new('RGB', (2, 2), '#6f8291').save(encoded, format='PNG')
    image_data = encoded.getvalue()
    view = len(document['bufferViews'])
    document['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': len(image_data)})
    document['images'] = [{'bufferView': view, 'mimeType': 'image/png'}]
    document['textures'] = [{'source': 0}]
    document['buffers'][0]['byteLength'] = len(binary) + len(image_data)
    owner = document['materials'][0]
    for field in binding[:-1]:
        owner = owner.setdefault(field, {})
    owner[binding[-1]] = {'index': 0}
    if binding[0] == 'extensions':
        document['extensionsUsed'] = [binding[1]]
    source = pack_glb(document, binary + image_data)
    with pytest.raises(ValueError, match='raw untextured source'):
        finish_equipment(source, size=128)


def test_equipment_raw_guard_ignores_application_metadata():
    from equipment_surfaces import attach as finish_equipment
    from optimize_glb_png import pack_glb
    document, binary = unpack_glb(_equipment_source())
    document['materials'][0]['extras'] = {'normalTexture': 'creator note only'}
    output, _ = unpack_glb(finish_equipment(pack_glb(document, binary), size=128))
    assert output['materials'][0]['extras'] == {'normalTexture': 'creator note only'}


@pytest.mark.parametrize('ordering', ['alphabetic', 'reverse'])
def test_equipment_material_resolution_is_independent_of_recipe_order(ordering):
    from equipment_materials import build_materials
    from equipment_surfaces import RECIPE
    recipe = json.loads(RECIPE.read_text())
    factory = lambda name, values: (name, values.copy())
    original = build_materials(recipe, factory)
    items = recipe['materials'].items()
    recipe['materials'] = dict(sorted(items) if ordering == 'alphabetic' else reversed(list(items)))
    reordered = build_materials(recipe, factory)
    assert list(reordered) == list(original)
    assert reordered == original
    assert reordered['insulated role enamel'][0] == 'insulated role enamel'
    assert reordered['insulated role enamel'][1]['color'] == [.72, .75, .04]
    assert reordered['grip rubber'][1]['surface'] == 'rubber'
    assert reordered['titanium alloy'][1]['metallic'] == .72


@pytest.mark.parametrize('name', [
    'insulated role enamel', 'reinforced graphite fabric', 'grip rubber',
    'woven seam binding', 'ivory ceramic', 'titanium alloy',
])
def test_equipment_material_resolution_refuses_a_missing_required_role(name):
    from equipment_materials import build_materials
    from equipment_surfaces import RECIPE
    recipe = json.loads(RECIPE.read_text())
    del recipe['materials'][name]
    called = []
    with pytest.raises(ValueError, match='Missing required equipment materials') as error:
        build_materials(recipe, lambda label, values: called.append(label))
    assert name in str(error.value)
    assert called == []


def _conflicting_equipment_charts(reverse=False):
    from copy import deepcopy
    from optimize_glb_png import pack_glb
    document, binary = unpack_glb(_equipment_source())
    material = deepcopy(document['materials'][0])
    material['name'] = 'ivory ceramic'
    document['materials'].append(material)
    primitive = deepcopy(document['meshes'][0]['primitives'][0])
    primitive['material'] = 1
    document['meshes'][0]['primitives'].append(primitive)
    if reverse:
        document['meshes'][0]['primitives'].reverse()
    return pack_glb(document, binary)


@pytest.mark.parametrize('reverse', [False, True])
def test_equipment_rejects_conflicting_material_chart_ownership(reverse):
    from equipment_surfaces import attach as finish_equipment
    with pytest.raises(ValueError, match='charts overlap with conflicting ownership'):
        finish_equipment(_conflicting_equipment_charts(reverse), size=128)


def test_equipment_chart_rejection_keeps_existing_output(tmp_path, monkeypatch):
    from equipment_surfaces import main as finish_main
    source, output = tmp_path/'source.glb', tmp_path/'output.glb'
    source.write_bytes(_conflicting_equipment_charts())
    output.write_bytes(b'previous artifact')
    monkeypatch.setattr(sys, 'argv', ['equipment_surfaces.py', str(source), str(output)])
    with pytest.raises(ValueError, match='charts overlap with conflicting ownership'):
        finish_main()
    assert output.read_bytes() == b'previous artifact'


def test_equipment_agreeing_shared_chart_samples_are_order_independent():
    from copy import deepcopy
    from equipment_surfaces import maps, RECIPE
    document, binary = unpack_glb(_equipment_source())
    recipe = json.loads(RECIPE.read_text())
    plain = maps(document, binary, recipe, 128)
    document['meshes'][0]['primitives'].append(deepcopy(document['meshes'][0]['primitives'][0]))
    shared = maps(document, binary, recipe, 128)
    document['meshes'][0]['primitives'].reverse()
    reversed_maps = maps(document, binary, recipe, 128)
    for channel in plain:
        assert np.array_equal(plain[channel], shared[channel])
        assert np.array_equal(shared[channel], reversed_maps[channel])


@pytest.mark.parametrize('attribute', ['POSITION', 'NORMAL', 'TANGENT'])
def test_equipment_rejects_shared_charts_with_conflicting_geometry_frame(attribute):
    from copy import deepcopy
    from equipment_surfaces import attach as finish_equipment, accessor
    from optimize_glb_png import pack_glb
    document, binary = unpack_glb(_equipment_source())
    primitive = deepcopy(document['meshes'][0]['primitives'][0])
    source = primitive['attributes'][attribute]
    values = accessor(document, binary, source)
    if attribute == 'POSITION':
        values[:, 0] += .1
    elif attribute == 'NORMAL':
        values *= -1
    else:
        values[:, 3] *= -1
    document['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': values.nbytes})
    item = deepcopy(document['accessors'][source])
    item['bufferView'] = len(document['bufferViews'])-1
    document['accessors'].append(item)
    primitive['attributes'][attribute] = len(document['accessors'])-1
    document['meshes'][0]['primitives'].append(primitive)
    binary += values.tobytes()
    document['buffers'][0]['byteLength'] = len(binary)
    with pytest.raises(ValueError, match='charts overlap with conflicting ownership'):
        finish_equipment(pack_glb(document, binary), size=128)

@pytest.mark.parametrize('attribute', ['POSITION', 'NORMAL', 'TANGENT'])
@pytest.mark.parametrize('order', [(0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)])
def test_equipment_rejects_tolerance_chain_in_every_order(attribute, order, tmp_path, monkeypatch):
    from copy import deepcopy
    from equipment_surfaces import accessor, main as finish_main
    from optimize_glb_png import pack_glb
    document, binary = unpack_glb(_equipment_source())
    template = document['meshes'][0]['primitives'][0]
    step = 8e-6 if attribute == 'POSITION' else 8e-7
    primitives = []
    for offset in (0, step, 2*step):
        primitive = deepcopy(template)
        source = primitive['attributes'][attribute]
        values = accessor(document, binary, source)
        values[:, 0] += offset
        document['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': values.nbytes})
        item = deepcopy(document['accessors'][source])
        item['bufferView'] = len(document['bufferViews'])-1
        item.pop('byteOffset', None)
        for key, reduction in [('min', np.min), ('max', np.max)]:
            if key in item:
                item[key] = reduction(values, axis=0).tolist()
        document['accessors'].append(item)
        primitive['attributes'][attribute] = len(document['accessors'])-1
        primitives.append(primitive)
        binary += values.tobytes()
    document['meshes'][0]['primitives'] = [primitives[index] for index in order]
    document['buffers'][0]['byteLength'] = len(binary)
    source, output = tmp_path/'source.glb', tmp_path/'output.glb'
    source.write_bytes(pack_glb(document, binary))
    output.write_bytes(b'previous artifact')
    monkeypatch.setattr(sys, 'argv', ['equipment_surfaces.py', str(source), str(output)])
    with pytest.raises(ValueError, match='charts overlap with conflicting ownership'):
        finish_main()
    assert output.read_bytes() == b'previous artifact'
