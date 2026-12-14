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


@pytest.mark.parametrize("height", ["0", "-1", "nan", "inf", "-inf"])
def test_baker_refuses_invalid_fixed_height_before_creating_output(tmp_path, height):
    output = tmp_path / "candidate" / "mesh.glb"
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools/viewer/bake_materials.py"),
         str(tmp_path / "unread-source.glb"), str(output), "--profile", "mineral",
         f"--height-units={height}"],
        capture_output=True, text=True, timeout=10,
    )
    assert result.returncode == 2, result.stderr
    assert "height must be finite and positive" in result.stderr
    assert not output.parent.exists()


def test_baker_refuses_conflicting_size_sources(tmp_path):
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools/viewer/bake_materials.py"),
         str(tmp_path / "source.glb"), str(tmp_path / "out.glb"), "--profile", "mineral",
         "--height-units", "14.88", "--match-size", str(tmp_path / "reference.glb")],
        capture_output=True, text=True, timeout=10,
    )
    assert result.returncode == 2, result.stderr
    assert "not allowed with argument" in result.stderr
    assert not (tmp_path / "out.glb").exists()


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
    ("asset_review.py", "complete"), ("asset_review.py", "failed"), ("asset_review.py", "missing"),
    ("ego_review.py", "complete"), ("ego_review.py", "failed"), ("ego_review.py", "missing"),
    ("shotset.py", "failed"), ("shotset.py", "missing"),
])
def test_review_checks_every_renderer_and_refuses_stale_shots(tmp_path, script, mode):
    # Synthetic renderer fixtures test status, arguments, and freshness,
    # not visual quality or a real graphics device.
    failing = "seat250_live_stock_1920x1080.png" if script == "ego_review.py" else "full.png"
    viewer, png = _renderer_fixture(tmp_path, mode, failing)
    output = tmp_path / "captures"
    output.mkdir()
    (output / failing).write_bytes(b"stale capture fixture")
    override = tmp_path / "asset override with spaces"
    override.mkdir()
    runner = sys.executable if script.endswith(".py") else "bash"
    args = [runner, str(ROOT / "tools/viewer" / script), str(viewer), str(output)]
    if script == "shotset.py":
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


def test_shotset_resolves_a_relative_binary_before_changing_directory(tmp_path):
    viewer, _ = _renderer_fixture(tmp_path, "failed", "full.png")
    output = tmp_path / "captures"
    result = subprocess.run(
        [sys.executable, str(ROOT / "tools/viewer/shotset.py"), viewer.name, str(output),
         "--no-clip", "--no-hud", "--no-compare"], cwd=tmp_path,
        capture_output=True, text=True, timeout=20,
        env=os.environ | {"PYTHON": sys.executable},
    )
    assert result.returncode == 1, result.stderr
    assert (output / "full.log").is_file(), result.stderr
    assert "--screenshot" in json.loads((output / "full.log").read_text())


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
        [sys.executable, str(ROOT / "tools/viewer/shotset.py"), str(viewer), str(output),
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
        [sys.executable, str(ROOT / "tools/viewer/shotset.py"), str(viewer), str(tmp_path / "captures"),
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


@pytest.mark.parametrize('group,name,value,diagnostic', [
    ('sample', 'length_m', float('nan'), 'Invalid transfer dimension'),
    ('sample', 'cap_radius_m', True, 'Invalid transfer dimension'),
    ('station_interface', 'socket_depth_m', 0, 'Invalid transfer dimension'),
    ('sample', 'body_radius_m', .13, 'caps must retain'),
    ('sample', 'cap_depth_m', .18, 'leave no body'),
    ('sample', 'body_length_m', .20, 'must meet both'),
    ('sample', 'webbing_length_m', .40, 'overhangs the sample body'),
    ('station_interface', 'socket_radius_m', .12, 'admit the sample cap'),
    ('station_interface', 'socket_radius_m', .13, 'admit the sample latch'),
    ('station_interface', 'socket_outer_radius_m', .15, 'real wall'),
    ('station_interface', 'housing_radius_m', .18, 'retain the socket rim'),
    ('station_interface', 'port_spacing_m', .30, 'sockets collide'),
    ('station_interface', 'panel_width_m', .75, 'panel width'),
    ('station_interface', 'panel_height_m', .30, 'panel height'),
    ('station_interface', 'socket_depth_m', .40, 'hides the complete sample'),
])
def test_equipment_transfer_fit_refuses_unusable_construction(group, name, value, diagnostic):
    from equipment_materials import validate_transfer_fit
    from equipment_surfaces import RECIPE
    recipe = json.loads(RECIPE.read_text())
    recipe[group][name] = value
    with pytest.raises(ValueError, match=diagnostic):
        validate_transfer_fit(recipe)


def test_equipment_transfer_fit_checks_latch_corners_not_only_cap_radius():
    from equipment_materials import validate_transfer_fit
    from equipment_surfaces import RECIPE
    recipe = json.loads(RECIPE.read_text())
    validate_transfer_fit(recipe)
    # A port wide enough for both the cap and the latch front can still strike
    # the corners of the latch when an upright vessel moves through it.
    recipe['station_interface']['socket_radius_m'] = .145
    with pytest.raises(ValueError, match='admit the sample latch'):
        validate_transfer_fit(recipe)


def test_equipment_transfer_fit_checks_retaining_webbing_with_a_flush_latch():
    from equipment_materials import validate_transfer_fit
    from equipment_surfaces import RECIPE
    recipe = json.loads(RECIPE.read_text())
    recipe['sample']['latch_front_m'] = .11
    recipe['station_interface']['socket_radius_m'] = .125
    with pytest.raises(ValueError, match='admit the retaining webbing'):
        validate_transfer_fit(recipe)


@pytest.mark.parametrize('intersecting', [False, True])
def test_equipment_transfer_fit_uses_cap_vertices_and_actual_bore_faces(intersecting):
    from equipment_materials import validate_transfer_fit
    from equipment_surfaces import RECIPE
    recipe = json.loads(RECIPE.read_text())
    if intersecting:
        # This recipe was admitted by the circular-radius comparison. Actual
        # Blender cap vertices penetrated the liner by 0.845 mm on insertion.
        recipe['sample']['latch_front_m'] = .10
        recipe['sample']['webbing_front_m'] = .10
        recipe['station_interface']['socket_radius_m'] = .1222
    # Independent polygon half-planes, rather than the validator's apothem
    # formula: the authored cap has 32 sides and the bore has 24 sides.
    bore_angles = np.arange(24)*2*np.pi/24
    bore = recipe['station_interface']['socket_radius_m']*np.c_[np.cos(bore_angles), np.sin(bore_angles)]
    edge = np.roll(bore, -1, axis=0)-bore
    normals = np.c_[edge[:, 1], -edge[:, 0]]
    normals /= np.linalg.norm(normals, axis=1)[:, None]
    limits = np.sum(normals*bore, axis=1)
    cap_angles = np.arange(32)*2*np.pi/32
    cap = recipe['sample']['cap_radius_m']*np.c_[np.cos(cap_angles), np.sin(cap_angles)]
    penetration = np.max(normals @ cap.T-limits[:, None])
    if intersecting:
        assert recipe['sample']['cap_radius_m'] < recipe['station_interface']['socket_radius_m']
        assert penetration > .0008
        with pytest.raises(ValueError, match='admit the sample cap'):
            validate_transfer_fit(recipe)
    else:
        assert penetration < 0
        validate_transfer_fit(recipe)


@pytest.mark.parametrize('part,socket_radius,diagnostic', [
    ('latch_front_m', .147, 'admit the sample latch'),
    ('webbing_front_m', .1306, 'admit the retaining webbing'),
])
def test_equipment_transfer_fit_uses_bore_face_clearance_for_corner_envelopes(part, socket_radius, diagnostic):
    from equipment_materials import validate_transfer_fit
    from equipment_surfaces import RECIPE
    recipe = json.loads(RECIPE.read_text())
    if part == 'webbing_front_m':
        recipe['sample']['latch_front_m'] = .10
    recipe['station_interface']['socket_radius_m'] = socket_radius
    width = recipe['sample']['latch_width_m' if part == 'latch_front_m' else 'webbing_width_m']
    envelope = np.hypot(width/2, recipe['sample'][part])
    assert envelope < socket_radius
    assert envelope > socket_radius*np.cos(np.pi/24)
    with pytest.raises(ValueError, match=diagnostic):
        validate_transfer_fit(recipe)


def test_equipment_station_material_resolution_never_replaces_role_pigment():
    from equipment_materials import build_materials
    from equipment_surfaces import RECIPE
    recipe = json.loads(RECIPE.read_text())
    names = ('ivory ceramic', 'titanium alloy', 'grip rubber', 'station teal enamel')
    resolved = build_materials(recipe, lambda name, value: value, names)
    assert resolved['station teal enamel']['color'] == [.20, .50, .42]
    assert recipe['materials']['insulated role enamel']['color'] == [.72, .75, .04]
    del recipe['materials']['station teal enamel']
    with pytest.raises(ValueError, match='Missing required equipment materials'):
        build_materials(recipe, lambda name, value: value, names)


def _physical_cloth_source(uv, tangent):
    from optimize_glb_png import pack_glb
    document, binary = unpack_glb(_equipment_source())
    document['materials'][0]['name'] = 'reinforced graphite fabric'
    data = bytearray(binary)
    for index, array in (
        (0, [[0, 0, 0], [1, 0, 0], [0, 0, 1]]),
        (1, [[0, -1, 0]]*3), (2, uv), (3, [tangent]*3),
    ):
        values = np.asarray(array, dtype='<f4')
        view = document['bufferViews'][index]
        data[view['byteOffset']:view['byteOffset']+view['byteLength']] = values.tobytes()
    return pack_glb(document, bytes(data))


def test_equipment_physical_relief_survives_chart_rotation_and_density(monkeypatch):
    from equipment_surfaces import maps, RECIPE
    import equipment_surface_fields
    import equipment_surfaces
    recipe = json.loads(RECIPE.read_text())
    recipe['surfaces']['fabric']['grain_pitch_m'] = .02
    recipe['surfaces']['fabric']['grain_height_m'] = .001
    cases = [
        ([[.125, .125], [.625, .125], [.125, .625]], [1, 0, 0, 1], (77, 65)),
        ([[.75, .125], [.75, .625], [.25, .125]], [0, 0, -1, 1], (65, 146)),
        ([[32.75/256, 32.75/256], [96.75/256, 32.75/256], [32.75/256, 96.75/256]],
         [1, 0, 0, 1], (55, 49)),
    ]
    def linear_surface(position, family, part, recipe, footprint, frame=None):
        return np.ones(len(position)), np.ones(len(position)), .2*position[:, 0]+.35*position[:, 2]
    monkeypatch.setattr(equipment_surface_fields, 'construction', linear_surface)
    monkeypatch.setattr(equipment_surfaces, 'construction', linear_surface)
    # Independent analytic normal for h=.2*x+.35*z over the XZ plane.
    expected_world = np.array((-.2, -1., -.35))
    expected_world /= np.linalg.norm(expected_world)
    for uv, tangent, sample in cases:
        document, binary = unpack_glb(_physical_cloth_source(uv, tangent))
        pixels = maps(document, binary, recipe, 256)
        normal = pixels['normal'][sample].astype(float)/255*2-1
        t = np.array(tangent[:3]); n = np.array([0, -1, 0]); b = np.cross(n, t)*tangent[3]
        world = t*normal[0]+b*normal[1]+n*normal[2]
        assert np.allclose(world, expected_world, atol=.006)


def test_equipment_gutters_cannot_create_relief_on_a_flat_surface():
    from equipment_surfaces import maps, RECIPE
    document, binary = unpack_glb(_physical_cloth_source(
        [[.125, .125], [.625, .125], [.125, .625]], [1, 0, 0, 1]))
    recipe = json.loads(RECIPE.read_text())
    recipe['surfaces']['fabric']['grain_height_m'] = 0
    pixels = maps(document, binary, recipe, 128)
    assert np.all(pixels['normal'] == np.array([128, 128, 255]))


def test_equipment_sewn_regions_use_physical_width_and_keep_role_pigment():
    from equipment_surface_fields import ARM, RIGHT, UP, construction
    from equipment_surfaces import maps, RECIPE
    recipe = json.loads(RECIPE.read_text())
    radial = .04*(RIGHT*np.cos(np.pi/3)+UP*np.sin(np.pi/3))
    midpoint = (recipe['sleeve']['stations'][0]+recipe['sleeve']['stations'][-1])/20
    points = np.stack((ARM*(.13-midpoint)+radial, ARM*(.17-midpoint)+radial))
    frame = (np.zeros(3), np.eye(3), np.array([.2, .05, .05]))
    base, rough, _ = construction(points, 'insulation', 'insulated forearm', recipe, np.array([.0005]*2), frame)
    assert base[0] > base[1]  # reinforced sewn boundary, not an atlas-edge mask
    assert rough[0] > rough[1]
    document, binary = unpack_glb(_equipment_source())
    pixels = maps(document, binary, recipe, 128)
    assert np.array_equal(pixels['base'][..., 0], pixels['base'][..., 1])
    assert np.array_equal(pixels['base'][..., 1], pixels['base'][..., 2])


@pytest.mark.parametrize('value', [0, -.001, float('nan'), float('inf')])
def test_equipment_refuses_invalid_physical_grain_pitch(value):
    from equipment_surfaces import attach as finish_equipment, RECIPE
    recipe = json.loads(RECIPE.read_text())
    recipe['surfaces']['fabric']['grain_pitch_m'] = value
    with pytest.raises(ValueError, match='Invalid equipment physical field: grain_pitch_m'):
        finish_equipment(_equipment_source(), recipe=recipe)


def test_equipment_metric_relief_refuses_a_tangent_parallel_to_the_normal():
    from equipment_surfaces import attach as finish_equipment
    from optimize_glb_png import pack_glb
    document, binary = unpack_glb(_equipment_source())
    data = bytearray(binary)
    view = document['bufferViews'][3]
    data[view['byteOffset']:view['byteOffset']+view['byteLength']] = np.array([[0, 0, 1, 1]]*3, dtype='<f4').tobytes()
    with pytest.raises(ValueError, match='Invalid equipment tangent frame'):
        finish_equipment(pack_glb(document, bytes(data)))


@pytest.mark.parametrize('part', ['knuckle pad 0', 'backhand protective panel 1', 'thumb protective panel'])
def test_equipment_visible_rubber_parts_receive_molded_construction(part):
    from equipment_surfaces import maps, RECIPE
    document, binary = unpack_glb(_equipment_source())
    document['materials'][0]['name'] = 'grip rubber'
    document['meshes'][0]['name'] = part
    recipe = json.loads(RECIPE.read_text())
    molded = maps(document, binary, recipe, 128)
    document['meshes'][0]['name'] = 'ordinary gasket'
    plain = maps(document, binary, recipe, 128)
    assert np.count_nonzero(molded['base'][..., 0].astype(int)+20 < plain['base'][..., 0]) > 250
    assert np.count_nonzero(molded['orm'][..., 1].astype(int)+15 < plain['orm'][..., 1]) > 250
    assert len(np.unique(molded['normal'].reshape(-1, 3), axis=0)) > 15


def test_equipment_molded_part_keeps_construction_when_local_hinge_origin_changes():
    from equipment_surfaces import maps, RECIPE
    document, binary = unpack_glb(_equipment_source())
    document['materials'][0]['name'] = 'grip rubber'
    document['meshes'][0]['name'] = 'knuckle pad 0'
    recipe = json.loads(RECIPE.read_text())
    before = maps(document, binary, recipe, 128)
    data = bytearray(binary)
    view = document['bufferViews'][0]
    shifted = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], dtype='<f4')+np.array([2, 3, 4], dtype='<f4')
    data[view['byteOffset']:view['byteOffset']+view['byteLength']] = shifted.tobytes()
    after = maps(document, bytes(data), recipe, 128)
    for kind in before:
        assert np.max(np.abs(before[kind].astype(int)-after[kind].astype(int))) <= 1


@pytest.mark.parametrize('attribute', ['POSITION', 'NORMAL', 'TANGENT', 'TEXCOORD_0'])
def test_equipment_part_frame_keeps_missing_attribute_diagnostic(attribute):
    from equipment_surfaces import attach as finish_equipment
    from optimize_glb_png import pack_glb
    document, binary = unpack_glb(_equipment_source())
    del document['meshes'][0]['primitives'][0]['attributes'][attribute]
    with pytest.raises(ValueError, match='Equipment requires spatial UVs and authored tangents'):
        finish_equipment(pack_glb(document, binary))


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


# Compact triangles sampled from the frozen authored raw parts, with their
# actual material, local position, normal/tangent and node orientation. Repack
# only UVs to resolve the physical features in a small independent CI fixture.
_AUTHORED_PART_SAMPLES = {
    'finger 0 tip': (
        'reinforced graphite fabric',
        [[.0277994, .0149657, -.069447], [-.0015499, .0040297, -.0751689], [.0015499, -.0040297, .0751689]],
        [[-.3584027, .9318069, .0573004]]*3,
        [[-.9333, -.359, 0, 1]]*3,
        {'translation': [-.430000007, -.145000011, -.044999998]},
    ),
    'glove palm': (
        'reinforced graphite fabric',
        [[.15, -.17, -.22], [.2245818, -.1616796, -.2185084], [.2101783, -.152169, .0420641]],
        [[.002, -.9995018, -.0315001], [.2286981, -.9730918, -.0280998], [.1966988, -.8860946, .4196974]],
        [[.9998, .0013, .0209, -1], [.9734, .2282, .0206, -1], [.973, .229, .0275, -1]],
        {},
    ),
    'service cover': (
        'ivory ceramic',
        [[-.0175, .04925, .12925], [-.0175, -.04925, -.12925], [-.0175, -.04925, .12925]],
        [[-.9998266, .0177005, .0058002], [-.9998266, -.0177005, -.0058002], [-.9998187, -.0180003, .0062001]],
        [[-.0177, -.9998, -.0007, 1], [.0177, -.9998, -.0007, 1], [.018, -.9998, .0007, 1]],
        {'rotation': [.107605822, .076861307, 0, .991218090],
         'translation': [.019999981, .281399995, -1.273000002]},
    ),
}


def _authored_part_sample(name, shift=None):
    from copy import deepcopy
    document, binary = unpack_glb(_equipment_source())
    material, vertices, normals, tangents, node = _AUTHORED_PART_SAMPLES[name]
    document['materials'][0]['name'] = material
    document['meshes'][0]['name'] = name
    document['nodes'][1] = {'name': name, 'mesh': 0, **deepcopy(node)}
    position = np.array(vertices, dtype='<f4')
    if shift is not None:
        position += shift
        q = np.array(node.get('rotation', [0, 0, 0, 1]))
        rotated = shift+2*np.cross(q[:3], np.cross(q[:3], shift)+q[3]*shift)
        document['nodes'][1]['translation'] = (np.array(node.get('translation', [0, 0, 0]))-rotated).tolist()
    data = bytearray(binary)
    for index, values in ((0, position), (1, normals), (3, tangents)):
        view = document['bufferViews'][index]
        data[view['byteOffset']:view['byteOffset']+view['byteLength']] = np.asarray(values, dtype='<f4').tobytes()
    return document, bytes(data)


@pytest.mark.parametrize('name', list(_AUTHORED_PART_SAMPLES))
@pytest.mark.parametrize('with_yarn', [False, True])
def test_equipment_authored_part_origin_preserves_world_geometry_and_surfaces(name, with_yarn):
    from equipment_surfaces import maps, RECIPE, accessor
    recipe = json.loads(RECIPE.read_text())
    if not with_yarn:
        for family in ('fabric', 'binding', 'insulation'):
            recipe['surfaces'][family]['grain_height_m'] = 0
    before, original = _authored_part_sample(name)
    after, shifted = _authored_part_sample(name, np.array([.2, .3, .4], dtype='<f4'))
    def world_vertices(document, binary):
        node = document['nodes'][1]
        q = np.array(node.get('rotation', [0, 0, 0, 1]))
        p = accessor(document, binary, 0).astype(float)
        return p+2*np.cross(q[:3], np.cross(q[:3], p)+q[3]*p)+node.get('translation', [0, 0, 0])
    assert np.allclose(world_vertices(before, original), world_vertices(after, shifted), atol=1e-7, rtol=0)
    a, b = maps(before, original, recipe, 128), maps(after, shifted, recipe, 128)
    for channel in a:
        assert np.max(np.abs(a[channel].astype(int)-b[channel].astype(int))) <= 1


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


@pytest.mark.parametrize('defect', ['points', 'zero_handedness', 'nan_position', 'texture_layer'])
def test_equipment_refuses_invalid_metric_source(defect):
    from equipment_surfaces import attach as finish_equipment
    from optimize_glb_png import pack_glb
    document, binary = unpack_glb(_equipment_source())
    if defect == 'points':
        document['meshes'][0]['primitives'][0]['mode'] = 0
        diagnostic = 'requires indexed triangles'
    elif defect == 'texture_layer':
        document['materials'][0]['extensions'] = {'CUSTOM': {'layers': [{'normalTexture': {'index': 0}}]}}
        diagnostic = 'requires raw untextured source'
    else:
        data = bytearray(binary)
        index = 3 if defect == 'zero_handedness' else 0
        view = document['bufferViews'][index]
        values = np.array([[1, 0, 0, 0]]*3 if index == 3 else [[float('nan'), 0, 0], [1, 0, 0], [0, 1, 0]], dtype='<f4')
        data[view['byteOffset']:view['byteOffset']+view['byteLength']] = values.tobytes()
        binary = bytes(data)
        diagnostic = 'Invalid equipment tangent handedness' if index == 3 else 'Invalid equipment source positions'
    with pytest.raises(ValueError, match=diagnostic):
        finish_equipment(pack_glb(document, binary), size=128)


def test_equipment_construction_cannot_fall_back_to_an_arbitrary_local_origin():
    from equipment_surface_fields import construction
    from equipment_surfaces import RECIPE
    with pytest.raises(ValueError, match='requires a fixed physical part frame'):
        construction(np.zeros((1, 3)), 'fabric', 'glove palm', json.loads(RECIPE.read_text()), np.array([.001]))


def test_equipment_failed_atomic_replacement_keeps_previous_artifact(tmp_path, monkeypatch):
    import equipment_surfaces
    source, output = tmp_path/'source.glb', tmp_path/'output.glb'
    source.write_bytes(_equipment_source())
    output.write_bytes(b'previous artifact')
    monkeypatch.setattr(sys, 'argv', ['equipment_surfaces.py', str(source), str(output)])
    def fail_replace(source, destination):
        raise OSError('replacement failed')
    monkeypatch.setattr(equipment_surfaces.os, 'replace', fail_replace)
    with pytest.raises(OSError, match='replacement failed'):
        equipment_surfaces.main()
    assert output.read_bytes() == b'previous artifact'
    assert set(tmp_path.iterdir()) == {source, output}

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


def test_baked_crystal_frames_carry_spatial_normal_fields():
    from crystal_material import validate_baked_frames
    validate_baked_frames(_equipment_source())


@pytest.mark.parametrize("defect", ["collapsed_uv", "outside_uv", "parallel_tangent",
                                     "nonunit_tangent", "bad_handedness", "nonfinite_position"])
def test_baked_crystal_frames_refuse_unusable_normal_fields(defect):
    from crystal_material import validate_baked_frames
    from optimize_glb_png import pack_glb
    document, binary = unpack_glb(_equipment_source())
    values = {"collapsed_uv": (2, [[0, 0]] * 3), "outside_uv": (2, [[2, 2]] * 3),
              "parallel_tangent": (3, [[0, 0, 1, 1]] * 3),
              "nonunit_tangent": (3, [[2, 0, 0, 1]] * 3),
              "bad_handedness": (3, [[1, 0, 0, 0]] * 3),
              "nonfinite_position": (0, [[float("nan"), 0, 0]] * 3)}
    index, replacement = values[defect]
    view = document["bufferViews"][document["accessors"][index]["bufferView"]]
    binary = bytearray(binary)
    start = view.get("byteOffset", 0)
    binary[start:start + view["byteLength"]] = np.array(replacement, dtype="<f4").tobytes()
    with pytest.raises(ValueError):
        validate_baked_frames(pack_glb(document, bytes(binary)))


def test_shared_crystal_asset_has_bound_spatial_normal_map():
    from crystal_material import validate_baked_frames
    data = (ROOT / "thaw-viewer/assets/mesh/thaw_crystal_cluster.glb").read_bytes()
    validate_baked_frames(data)
    document, _ = unpack_glb(data)
    for material in document["materials"]:
        assert material["normalTexture"].get("texCoord", 0) == 0
        pbr = material["pbrMetallicRoughness"]
        assert pbr["baseColorTexture"].get("texCoord", 0) == 0
        assert pbr["metallicRoughnessTexture"].get("texCoord", 0) == 0


def _station_surface_source(material='hut shell ivory'):
    from optimize_glb_png import pack_glb
    document, binary = unpack_glb(_equipment_source())
    document['materials'][0]['name'] = material
    document['nodes'][0] = {
        'name': 'service_bay_0', 'scale': [2, 3, 4], 'children': [1, 2],
    }
    document['nodes'].append({'name': 'fx_service_contact_0', 'translation': [0, 7.5, 2]})
    # The raw exporter can omit charts or supply collapsed UVs. Construction
    # finishing must build spatial charts without moving the physical surface.
    del document['meshes'][0]['primitives'][0]['attributes']['TEXCOORD_0']
    return pack_glb(document, binary)


@pytest.mark.parametrize('material, expected_edges', [
    ('hut shell ivory', [[1/3, 0], [0, 1]]),
    ('hab dome teal', [[1/3, 0], [0, 1]]),
    ('door charcoal', [[1/3, 0], [0, 1]]),
    ('console_control_face', [[1/3, 0], [0, 1]]),
    ('console_formed_shell', [[1/3, 0], [0, 1]]),
    ('console_cantilever_rail', [[1, 0], [0, 1.5]]),
])
def test_station_surfaces_keep_indexed_geometry_and_owned_contacts(material, expected_edges):
    from equipment_surfaces import accessor
    from station_surfaces import finish
    source = _station_surface_source(material)
    before, old_binary = unpack_glb(source)
    after, binary = unpack_glb(finish(source, size=128))
    for key in ('nodes', 'scenes', 'scene'):
        assert before[key] == after[key]
    assert binary[:len(old_binary)] == old_binary
    old_primitive = before['meshes'][0]['primitives'][0]
    new_primitive = after['meshes'][0]['primitives'][0]
    old_ids = accessor(before, old_binary, old_primitive['indices']).ravel()
    new_ids = accessor(after, binary, new_primitive['indices']).ravel()
    for attribute in ('POSITION', 'NORMAL'):
        original = accessor(before, old_binary, old_primitive['attributes'][attribute])[old_ids]
        changed = accessor(after, binary, new_primitive['attributes'][attribute])[new_ids]
        assert np.array_equal(original, changed)
    uv = accessor(after, binary, new_primitive['attributes']['TEXCOORD_0'])
    # The parent stretches the one-unit edges to 0.2 and 0.3 meters.
    assert np.allclose(uv[1:3]-uv[0], expected_edges, atol=1e-7)
    frames = accessor(after, binary, new_primitive['attributes']['TANGENT'])
    assert np.allclose(np.linalg.norm(frames[:, :3], axis=1), 1)
    assert np.all(np.abs(frames[:, 3]) == 1)
    assert after['materials'][0]['pbrMetallicRoughness']['baseColorFactor'] == before['materials'][0]['pbrMetallicRoughness']['baseColorFactor']


@pytest.mark.parametrize('defect', ['rig', 'finished', 'shared_mesh', 'targets'])
def test_station_surfaces_refuse_sources_that_cannot_keep_the_contract(defect):
    from optimize_glb_png import pack_glb
    from station_surfaces import finish
    source = _station_surface_source()
    document, binary = unpack_glb(source)
    if defect == 'rig':
        document['skins'] = [{'joints': [0]}]
    elif defect == 'finished':
        source = finish(source, size=128)
    elif defect == 'shared_mesh':
        document['nodes'].append({'mesh': 0})
        document['scenes'][0]['nodes'].append(3)
    else:
        document['meshes'][0]['primitives'][0]['targets'] = [{'POSITION': 0}]
    if defect != 'finished':
        source = pack_glb(document, binary)
    with pytest.raises(ValueError):
        finish(source, size=128)


def test_station_construction_maps_preserve_orm_and_have_recessed_fittings():
    from station_surfaces import maps
    pixels = maps('panel', .62, 0, size=256)
    assert np.all(pixels['orm'][..., 0] == 255)
    assert np.all(pixels['orm'][..., 2] == 0)
    # Construction markings have four symmetric fitting seats, and the flat
    # plate interior keeps its pigment rather than receiving a light bake.
    assert np.all(pixels['base'][100:150, 100:150] == 255)
    assert pixels['base'][25, 15, 0] < 240
    assert np.array_equal(pixels['base'], pixels['base'][::-1, ::-1])
    normals = pixels['normal'].astype(float)/255*2-1
    assert np.allclose(np.linalg.norm(normals, axis=-1), 1, atol=.015)


def test_station_dome_coating_keeps_pigment_and_has_continuous_physical_response():
    from station_surfaces import maps
    pixels = maps('coating', .45, .1, size=128)
    assert np.all(pixels['orm'][..., 0] == 255)
    assert np.all(pixels['orm'][..., 2] == 26)
    assert pixels['base'].min() >= 251
    assert np.array_equal(pixels['base'][..., 0], pixels['base'][..., 2])
    assert np.ptp(pixels['orm'][..., 1]) >= 12
    normal = pixels['normal'].astype(float) / 255 * 2 - 1
    assert np.allclose(np.linalg.norm(normal, axis=-1), 1, atol=.015)
    assert np.max(np.abs(normal[..., :2])) < .02
    # Tile boundaries are continuous painted surface, not dark plate seams.
    for channel in ('base', 'normal', 'orm'):
        field = pixels[channel].astype(int)
        assert np.max(np.abs(field[:, 0] - field[:, -1])) <= 2
        assert np.max(np.abs(field[0] - field[-1])) <= 2


def test_actual_station_dome_and_doors_finish_without_changing_owned_geometry():
    from equipment_surfaces import accessor
    from station_surfaces import SURFACES, finish
    source = (ROOT / 'tools/viewer/spacious_station/candidate/assets/mesh/'
              'station-front-console-six.glb').read_bytes()
    before, old = unpack_glb(source)
    after, binary = unpack_glb(finish(source, size=128))
    for key in ('nodes', 'scenes', 'scene'):
        assert after.get(key) == before.get(key)
    assert binary[:len(old)] == old
    found = set()
    for old_mesh, new_mesh in zip(before['meshes'], after['meshes'], strict=True):
        for original, changed in zip(old_mesh['primitives'], new_mesh['primitives'], strict=True):
            name = before['materials'][original['material']]['name']
            old_ids = accessor(before, old, original['indices']).ravel()
            new_ids = accessor(after, binary, changed['indices']).ravel()
            assert len(old_ids) == len(new_ids)
            for attribute in ('POSITION', 'NORMAL'):
                a = accessor(before, old, original['attributes'][attribute])[old_ids]
                b = accessor(after, binary, changed['attributes'][attribute])[new_ids]
                assert np.array_equal(a, b), (old_mesh.get('name'), attribute)
            if name not in SURFACES:
                assert original == changed
                continue
            uv = accessor(after, binary, changed['attributes']['TEXCOORD_0'])[new_ids]
            triangles = uv.reshape(-1, 3, 2)
            edges = triangles[:, 1:] - triangles[:, :1]
            area = edges[:, 0, 0] * edges[:, 1, 1] - edges[:, 0, 1] * edges[:, 1, 0]
            assert np.all(np.isfinite(uv)) and np.all(np.abs(area) > 1e-12)
            tangents = accessor(after, binary, changed['attributes']['TANGENT'])[new_ids]
            normals = accessor(after, binary, changed['attributes']['NORMAL'])[new_ids]
            assert np.allclose(np.linalg.norm(tangents[:, :3], axis=1), 1, atol=1e-6)
            assert np.allclose(np.sum(tangents[:, :3] * normals, axis=1), 0, atol=1e-6)
            assert np.all(np.abs(tangents[:, 3]) == 1)
            material = after['materials'][changed['material']]
            pbr = material['pbrMetallicRoughness']
            assert pbr['baseColorFactor'] == before['materials'][original['material']]['pbrMetallicRoughness']['baseColorFactor']
            assert 'baseColorTexture' in pbr and 'metallicRoughnessTexture' in pbr
            assert 'normalTexture' in material and 'occlusionTexture' not in material
            if name == 'hab dome teal':
                # The real hemisphere and teal workface boxes retain authored
                # charts. Shared source corners must keep exactly one UV.
                authored = accessor(before, old, original['attributes']['TEXCOORD_0'])[old_ids]
                scale = np.linalg.lstsq(authored, uv, rcond=None)[0]
                assert np.allclose(uv, authored @ scale, atol=1e-5)
                assert np.allclose(scale - np.diag(np.diag(scale)), 0, atol=1e-5)
                found.add(name)
            elif name == 'door charcoal':
                found.add(name)
    assert found == {'hab dome teal', 'door charcoal'}


def test_station_half_shell_charts_join_across_triangles_and_keep_end_caps():
    from equipment_surfaces import accessor
    from optimize_glb_png import pack_glb
    from station_surfaces import finish
    document, _ = unpack_glb(_station_surface_source())
    lo, hi = .2, .7
    positions = np.array([
        [-1, np.sin(lo), np.cos(lo)], [1, np.sin(lo), np.cos(lo)],
        [-1, np.sin(hi), np.cos(hi)], [1, np.sin(hi), np.cos(hi)],
        [-1, 0, 0], [-1, np.sin(lo), np.cos(lo)], [-1, np.sin(hi), np.cos(hi)],
    ], dtype='<f4')
    normals = np.array([
        [0, np.sin(lo), np.cos(lo)], [0, np.sin(lo), np.cos(lo)],
        [0, np.sin(hi), np.cos(hi)], [0, np.sin(hi), np.cos(hi)],
        [-1, 0, 0], [-1, 0, 0], [-1, 0, 0],
    ], dtype='<f4')
    indices = np.array([0, 1, 2, 1, 3, 2, 4, 6, 5], dtype='<u4')
    binary = bytearray()
    document['bufferViews'] = []
    document['accessors'] = []
    for values, kind in ((positions, 'VEC3'), (normals, 'VEC3'), (indices, 'SCALAR')):
        document['bufferViews'].append({'buffer': 0, 'byteOffset': len(binary), 'byteLength': values.nbytes})
        document['accessors'].append({'bufferView': len(document['bufferViews'])-1,
                                      'componentType': 5125 if kind == 'SCALAR' else 5126,
                                      'count': len(values), 'type': kind})
        binary.extend(values.tobytes())
    document['buffers'][0]['byteLength'] = len(binary)
    document['nodes'][0]['scale'] = [2, 2, 2]
    document['meshes'][0]['name'] = 'hut shell'
    document['meshes'][0]['primitives'][0].update(attributes={'POSITION': 0, 'NORMAL': 1}, indices=2)
    after, output = unpack_glb(finish(pack_glb(document, bytes(binary)), size=128))
    primitive = after['meshes'][0]['primitives'][0]
    ids = accessor(after, output, primitive['indices']).ravel()
    uv = accessor(after, output, primitive['attributes']['TEXCOORD_0'])[ids].reshape(-1, 3, 2)
    assert np.array_equal(uv[0, 1], uv[1, 0])
    assert np.array_equal(uv[0, 2], uv[1, 2])
    edges = uv[:, 1:]-uv[:, :1]
    area = edges[:, 0, 0]*edges[:, 1, 1]-edges[:, 0, 1]*edges[:, 1, 0]
    assert np.all(np.abs(area)>1e-8), 'The physical end cap needs a planar chart'
    assert np.allclose(uv[0, 2, 1]-uv[0, 0, 1], (hi-lo)*.2/.3, atol=1e-7)


@pytest.fixture(scope='module')
def formed_station():
    from spacious_station.formed import author
    source = (ROOT / 'tools/viewer/spacious_station/candidate/assets/mesh/'
              'station-ice-raised-console-aprons.glb').read_bytes()
    before, old = unpack_glb(source)
    output = author(source)
    after, binary = unpack_glb(output)
    return source, before, old, after, binary, output


def test_formed_station_changes_construction_without_moving_workfaces_or_support(formed_station):
    from equipment_surfaces import accessor
    from spacious_station.console_height import PARTS, bounds, closest_triangle, validate_owned_face
    _, before, old, after, binary, _ = formed_station
    for key in ('nodes', 'scenes', 'scene', 'materials', 'images', 'textures', 'samplers'):
        assert after.get(key) == before.get(key)
    assert binary[:len(old)] == old
    assert after['accessors'][:len(before['accessors'])] == before['accessors']
    assert after['bufferViews'][:len(before['bufferViews'])] == before['bufferViews']
    targets = {'habitat_Sphere'} | {f'service_bay_{i}_{part}' for i in range(4) for part in ('Cube.001', 'Cube.007')}
    for node in before['nodes']:
        if 'mesh' not in node:
            continue
        if node['name'] not in targets:
            assert before['meshes'][node['mesh']] == after['meshes'][node['mesh']]
        elif node['name'].endswith('Cube.007'):
            # The formed hood and captive covers retain the receiver body,
            # its complete underside and its original mounting geometry.
            assert before['meshes'][node['mesh']]['primitives'][0] == after['meshes'][node['mesh']]['primitives'][0]
        elif node['name'].endswith('Cube.001'):
            a = before['meshes'][node['mesh']]['primitives'][0]
            b = after['meshes'][node['mesh']]['primitives'][0]
            ids = accessor(before, old, a['indices']).ravel().reshape(-1, 3)
            kept = accessor(after, binary, b['indices']).ravel().reshape(-1, 3)
            normals = accessor(before, old, a['attributes']['NORMAL'])[ids]
            removed = np.all(normals[:, :, 2] > .99999, axis=1) | np.all(normals[:, :, 0] < -.99999, axis=1)
            assert np.array_equal(kept, ids[~removed])
            assert b['attributes'] == a['attributes']
    nodes = {n.get('name'): n for n in after['nodes']}
    for owner in range(4):
        prefix = f'service_bay_{owner}'
        parts = [nodes[f'{prefix}_console_{part}'] for part in PARTS]
        anchor = nodes[f'fx_service_contact_{owner}']['translation']
        front = bounds(after, binary, parts[0])[0][2]
        validate_owned_face(after, binary, parts, anchor, front)
        # Newly formed equipment must not steal the actual owned contact.
        for suffix in ('Cube.001', 'Cube.007'):
            node = nodes[f'{prefix}_{suffix}']
            offset = np.array(node['translation'])
            for p in after['meshes'][node['mesh']]['primitives']:
                triangles = accessor(after, binary, p['attributes']['POSITION'])[accessor(after, binary, p['indices']).ravel()].reshape(-1, 3, 3) + offset
                for a, b, c in triangles:
                    point = closest_triangle(anchor, a, b, c)
                    assert np.linalg.norm(np.asarray(point)-anchor) > .45


def test_formed_station_has_closed_shells_valid_frames_and_visible_recesses(formed_station):
    from collections import Counter
    from equipment_surfaces import accessor
    from spacious_station.formed import OUTPUT_CAP, TRIANGLE_CAP, dome_dimensions
    _, before, old, after, binary, output = formed_station
    sphere = next(n for n in before['nodes'] if n.get('name') == 'habitat_Sphere')
    radii, angles, rows = dome_dimensions(before, old, sphere)
    assert len(angles) == 12 and len(rows) == 2
    assert np.allclose(radii, [16.741731643676758, 19.549999237060547, 16.999998092651367])
    count = sum(after['accessors'][p['indices']]['count']//3 for m in after['meshes'] for p in m['primitives'])
    assert count <= TRIANGLE_CAP and len(output) <= OUTPUT_CAP
    for node in after['nodes']:
        if 'mesh' not in node:
            continue
        mesh = after['meshes'][node['mesh']]
        if not mesh.get('name', '').startswith('formed '):
            continue
        geometry = []
        for p in mesh['primitives']:
            ids = accessor(after, binary, p['indices']).ravel()
            position = accessor(after, binary, p['attributes']['POSITION'])[ids]
            normal = accessor(after, binary, p['attributes']['NORMAL'])[ids]
            uv = accessor(after, binary, p['attributes']['TEXCOORD_0'])[ids]
            tangent = (accessor(after, binary, p['attributes']['TANGENT'])[ids]
                       if 'TANGENT' in p['attributes'] else None)
            triangles = position.reshape(-1, 3, 3)
            geometry.extend(triangles)
            faces = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])
            assert np.all(np.linalg.norm(faces, axis=1) > 1e-8)
            assert np.all(np.sum(faces*normal.reshape(-1, 3, 3).sum(axis=1), axis=1) > 0)
            assert np.allclose(np.linalg.norm(normal, axis=1), 1, atol=1e-5)
            if node['name'] == 'habitat_Sphere':
                face_unit = faces / np.linalg.norm(faces, axis=1, keepdims=True)
                deviation = np.linalg.norm(normal.reshape(-1, 3, 3)-face_unit[:, None], axis=-1)
                assert np.count_nonzero(deviation > .02) > len(position)//4
                _, corners = np.unique(position, axis=0, return_inverse=True)
                hard_joints = 0
                for corner in np.unique(corners):
                    n = normal[corners == corner]
                    hard_joints += np.max(np.linalg.norm(n-n[0], axis=1)) > .2
                assert hard_joints > 100
            if tangent is not None:
                assert np.allclose(np.linalg.norm(tangent[:, :3], axis=1), 1, atol=1e-5)
                assert np.allclose(np.sum(tangent[:, :3]*normal, axis=1), 0, atol=1e-5)
                assert np.all(np.abs(tangent[:, 3]) == 1)
            else:
                assert p == before['meshes'][node['mesh']]['primitives'][0]
            assert np.all(np.isfinite(uv))
            edges = uv.reshape(-1, 3, 2)[:, 1:] - uv.reshape(-1, 3, 2)[:, :1]
            assert np.all(np.abs(edges[:, 0, 0]*edges[:, 1, 1]-edges[:, 0, 1]*edges[:, 1, 0]) > 1e-12)
        triangles = np.array(geometry)
        _, ids = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
        faces = ids.reshape(-1, 3)
        edges = Counter(tuple(sorted(e)) for face in faces for e in ((face[0], face[1]), (face[1], face[2]), (face[2], face[0])))
        assert set(edges.values()) == {2}, node['name']
        adjacent = {i: set() for i in set(ids)}
        for a, b, c in faces:
            adjacent[a].update((b, c))
            adjacent[b].update((a, c))
            adjacent[c].update((a, b))
        labels = {}
        components = 0
        for first in adjacent:
            if first in labels:
                continue
            todo = [first]
            while todo:
                vertex = todo.pop()
                if vertex in labels:
                    continue
                labels[vertex] = components
                todo.extend(adjacent[vertex]-labels.keys())
            components += 1
        volume = np.einsum('ij,ij->i', triangles[:, 0], np.cross(triangles[:, 1], triangles[:, 2])) / 6
        for component in range(components):
            selected = [i for i, face in enumerate(faces) if labels[face[0]] == component]
            assert volume[selected].sum() > 0, (node['name'], component)
        if node['name'] == 'habitat_Sphere':
            # The construction contains smooth plate interiors and hard walls,
            # with exactly the source's measured rib angles and two tiers.
            assert components == len(angles)*(len(rows)+1)+1
            assert np.all(np.abs(triangles[:, :, [0, 2]]) <= radii[[0, 2]]+1e-5)
            assert triangles[:, :, 1].min() >= 0 and triangles[:, :, 1].max() <= radii[1]+1e-5
        elif node['name'].endswith('Cube.001'):
            assert np.any(np.isclose(triangles[:, :, 2], 2.22))
            assert np.any(np.isclose(triangles[:, :, 0], -5.1))


@pytest.mark.parametrize('defect', ['repeat', 'rig', 'shared', 'missing_rib', 'moved_rib', 'moved_target', 'material', 'receiver_size'])
def test_formed_station_refuses_inputs_that_break_the_construction_contract(formed_station, defect):
    import copy
    from optimize_glb_png import pack_glb
    from spacious_station.formed import author
    _, document, binary, _, _, output = formed_station
    if defect == 'repeat':
        data = output
    else:
        document = copy.deepcopy(document)
        nodes = {n.get('name'): n for n in document['nodes']}
        if defect == 'rig':
            document['skins'] = [{'joints': [0]}]
        elif defect == 'shared':
            nodes['service_bay_0_Cube.007']['mesh'] = nodes['service_bay_1_Cube.007']['mesh']
        elif defect == 'missing_rib':
            del nodes['habitat_Cylinder.003']['mesh']
        elif defect == 'moved_rib':
            nodes['habitat_Cylinder.003']['translation'][0] += 1
        elif defect == 'moved_target':
            nodes['habitat_Sphere']['scale'] = [1, 1.1, 1]
        elif defect == 'material':
            mesh = document['meshes'][nodes['habitat_Sphere']['mesh']]
            mesh['primitives'][0]['material'] = next(i for i,m in enumerate(document['materials']) if m['name'] == 'window glow')
        else:
            node = nodes['service_bay_0_Cube.007']
            node['scale'] = [2, 1, 1]
        data = pack_glb(document, binary)
    with pytest.raises(ValueError):
        author(data)


@pytest.mark.parametrize('defect', [
    'nan_translation', 'nan_rotation', 'infinite_scale', 'nan_matrix',
    'projective_matrix', 'short_matrix', 'matrix_and_trs', 'non_target_translation',
])
def test_formed_station_requires_complete_finite_affine_frames(formed_station, defect):
    import copy
    from glb_report import local_matrix
    from optimize_glb_png import pack_glb
    from spacious_station.formed import author
    _, before, binary, _, _, _ = formed_station
    document = copy.deepcopy(before)
    nodes = {node.get('name'): node for node in document['nodes']}
    node = nodes['service_bay_0_Cube.007']
    if defect == 'nan_translation':
        node['translation'][0] = float('nan')
    elif defect == 'nan_rotation':
        node['rotation'] = [0, 0, float('nan'), 1]
    elif defect == 'infinite_scale':
        node['scale'] = [1, float('inf'), 1]
    elif defect == 'non_target_translation':
        nodes['fx_service_contact_0']['translation'][1] = float('nan')
    else:
        matrix = list(local_matrix(node))
        if defect != 'matrix_and_trs':
            for field in ('translation', 'rotation', 'scale'):
                node.pop(field, None)
        node['matrix'] = matrix
        if defect == 'nan_matrix':
            matrix[12] = float('nan')
        elif defect == 'projective_matrix':
            matrix[3] = .01
        elif defect == 'short_matrix':
            node['matrix'] = matrix[:-1]
    with pytest.raises(ValueError):
        author(pack_glb(document, binary))


def test_formed_station_refuses_a_closed_shifted_maintenance_perimeter(formed_station):
    import copy
    from collections import Counter
    from equipment_surfaces import accessor
    from optimize_glb_png import pack_glb
    from spacious_station.formed import author
    _, before, old, _, _, _ = formed_station
    document, binary = copy.deepcopy(before), bytearray(old)
    node = next(n for n in document['nodes'] if n.get('name') == 'service_bay_0_Cube.001')
    primitive = document['meshes'][node['mesh']]['primitives'][0]
    positions = accessor(document, binary, primitive['attributes']['POSITION'])
    prior = positions.copy()
    selected = positions[:, 2] > 2
    positions[selected, 0] += .2*(1-(positions[selected, 0]/5.5)**2)
    assert np.array_equal(prior.min(axis=0), positions.min(axis=0))
    assert np.array_equal(prior.max(axis=0), positions.max(axis=0))
    assert np.all(np.isfinite(positions)) and np.max(np.abs(positions-prior)) > .03
    indices = accessor(document, binary, primitive['indices']).ravel()
    triangles = positions[indices].reshape(-1, 3, 3)
    _, welded = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    edges = Counter(tuple(sorted((a, b))) for face in welded.reshape(-1, 3)
                    for a, b in zip(face, np.roll(face, -1)))
    assert set(edges.values()) == {2}
    assert np.einsum('ij,ij->', triangles[:, 0], np.cross(triangles[:, 1], triangles[:, 2])) > 0
    normals = accessor(document, binary, primitive['attributes']['NORMAL'])[indices].reshape(-1, 3, 3)
    face = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])
    assert np.all(np.sum(face*normals.sum(axis=1), axis=1) > 0)
    item = document['accessors'][primitive['attributes']['POSITION']]
    view = document['bufferViews'][item['bufferView']]
    assert view.get('byteStride', 12) == 12
    start = view.get('byteOffset', 0)+item.get('byteOffset', 0)
    binary[start:start+positions.nbytes] = positions.tobytes()
    with pytest.raises(ValueError):
        author(pack_glb(document, bytes(binary)))


@pytest.mark.parametrize('direction', ['radial', 'height'])
def test_formed_station_refuses_detached_complete_meridian_chains(formed_station, direction):
    import copy
    from equipment_surfaces import accessor
    from optimize_glb_png import pack_glb
    from spacious_station.formed import author
    _, before, binary, _, _, _ = formed_station
    document = copy.deepcopy(before)
    origin = next(n['translation'] for n in document['nodes'] if n.get('name') == 'habitat_Sphere')
    shifted = 0
    for node in document['nodes']:
        if not node.get('name', '').startswith('habitat_Cylinder') or 'mesh' not in node:
            continue
        primitive = document['meshes'][node['mesh']]['primitives'][0]
        if document['materials'][primitive['material']].get('name') != 'trim steel':
            continue
        points = accessor(document, binary, primitive['attributes']['POSITION'])
        if len(np.unique(points, axis=0)) != 8 or np.ptp(points[:, 1]) < 1:
            continue
        if direction == 'height':
            node['translation'][1] += 1
        else:
            radial = np.asarray(node['translation'])[[0, 2]]-np.asarray(origin)[[0, 2]]
            radial /= np.linalg.norm(radial)
            node['translation'][0] += radial[0]
            node['translation'][2] += radial[1]
        shifted += 1
    assert shifted == 60, 'All actual sloping ribs retain their names, counts and angles'
    with pytest.raises(ValueError):
        author(pack_glb(document, binary))


@pytest.fixture(scope='module')
def field_finished_station():
    from station_surfaces import finish as construction
    from spacious_station.surfaces import finish
    source = construction((ROOT / 'tools/viewer/spacious_station/candidate/assets/mesh/'
                           'station-front-console-six.glb').read_bytes(), size=128)
    before, old = unpack_glb(source)
    output = finish(source)
    after, binary = unpack_glb(output)
    return source, before, old, after, binary, output


def test_station_field_finish_keeps_all_geometry_contacts_and_original_dependencies(field_finished_station):
    from spacious_station.surfaces import TARGETS, PREFIX, OUTPUT_CAP
    _, before, old, after, binary, output = field_finished_station
    assert len(output) < OUTPUT_CAP
    assert binary[:len(old)] == old
    for key in ('nodes', 'scenes', 'scene', 'accessors', 'samplers'):
        assert before.get(key) == after.get(key)
    for key in ('materials', 'images', 'textures', 'bufferViews'):
        assert after[key][:len(before[key])] == before[key]
    target_meshes = {node['mesh'] for node in before['nodes'] if node.get('name') in TARGETS}
    changed = set()
    for index, (original, current) in enumerate(zip(before['meshes'], after['meshes'], strict=True)):
        if index not in target_meshes:
            assert original == current
            continue
        for p, q in zip(original['primitives'], current['primitives'], strict=True):
            assert p['material'] != q['material']
            assert after['materials'][q['material']]['name'].startswith(PREFIX)
            assert {k: v for k, v in p.items() if k != 'material'} == {
                k: v for k, v in q.items() if k != 'material'}
            assert before['materials'][p['material']]['pbrMetallicRoughness']['baseColorFactor'] == \
                after['materials'][q['material']]['pbrMetallicRoughness']['baseColorFactor']
        changed.add(index)
    assert changed == target_meshes


@pytest.mark.parametrize('kind,source_kind', [('paint', 'panel'), ('paint', 'coating'), ('metal', 'metal')])
def test_station_field_finish_changes_reflection_without_noise_color_or_light_bake(kind, source_kind):
    from station_surfaces import maps
    from spacious_station.surfaces import refine
    source = maps(source_kind, .5, .8, size=128)
    result = refine(**source, kind=kind)
    assert np.array_equal(result['orm'][..., 0], source['orm'][..., 0])
    assert np.array_equal(result['orm'][..., 2], source['orm'][..., 2])
    assert np.all(result['base'] <= source['base'])
    assert np.max(source['base'].astype(int)-result['base']) <= 4
    assert np.array_equal(result['base'][..., 0], result['base'][..., 2])
    delta = result['orm'][..., 1].astype(int)-source['orm'][..., 1]
    assert np.ptp(delta) >= (18 if kind == 'paint' else 8)
    assert np.max(np.abs(result['normal'].astype(int)-source['normal'])) <= 2
    assert not np.array_equal(result['normal'], source['normal'])
    n = result['normal'].astype(float)/255*2-1
    assert np.allclose(np.linalg.norm(n, axis=-1), 1, atol=.015)
    # Clean tile interiors receive only low-frequency application in albedo.
    # Grain is present in normals and reflection, not as visible speckles.
    clean = np.full_like(source['base'], 255)
    flat = np.full_like(source['normal'], 128); flat[..., 2] = 255
    flat_result = refine(clean, flat, source['orm'], kind)
    assert np.ptp(flat_result['base']) <= 2
    for channel in ('base', 'normal', 'orm'):
        # Existing panel grooves and brushed samples retain their original
        # opposite edge response. The added field must not introduce a seam.
        pixels = result[channel].astype(int)-source[channel].astype(int)
        assert np.max(np.abs(pixels[:, 0]-pixels[:, -1])) <= 4
        assert np.max(np.abs(pixels[0]-pixels[-1])) <= 4
    assert all(np.array_equal(result[k], refine(**source, kind=kind)[k]) for k in result)


@pytest.mark.parametrize('defect', [
    'missing', 'duplicate', 'shared', 'hidden', 'skin', 'animation', 'extension',
    'external', 'wrong-role', 'untextured', 'bad-factor', 'alpha', 'bad-image',
    'texture-transform', 'clamp', 'nan-frame', 'bad-tangent', 'collapsed-chart',
    'collapsed-geometry', 'float-indices', 'morph', 'non-affine', 'singular', 'repeat',
    'negative-texture', 'bool-texture', 'negative-material', 'negative-accessor',
    'negative-node', 'matrix-and-trs'])
def test_station_field_finish_refuses_incompatible_inputs(field_finished_station, defect):
    import copy
    from optimize_glb_png import pack_glb
    from spacious_station.surfaces import finish
    _, original, old, _, _, output = field_finished_station
    d, binary = copy.deepcopy(original), bytearray(old)
    target = next(n for n in d['nodes'] if n.get('name') == 'habitat_Sphere')
    p = d['meshes'][target['mesh']]['primitives'][0]
    m = d['materials'][p['material']]
    if defect == 'missing': target['name'] = 'other'
    elif defect == 'duplicate': d['nodes'].append(dict(target)); d['scenes'][0]['nodes'].append(len(d['nodes'])-1)
    elif defect == 'shared': d['nodes'].append({'mesh': target['mesh']}); d['scenes'][0]['nodes'].append(len(d['nodes'])-1)
    elif defect == 'hidden': d['scenes'][0]['nodes'].remove(d['nodes'].index(target))
    elif defect == 'skin': d['skins'] = [{'joints': [0]}]
    elif defect == 'animation': d['animations'] = [{'channels': []}]
    elif defect == 'extension': d['extensionsUsed'] = ['KHR_draco_mesh_compression']
    elif defect == 'external': d['buffers'][0]['uri'] = 'other.bin'
    elif defect == 'wrong-role': m['name'] = 'roof snow'
    elif defect == 'untextured': del m['normalTexture']
    elif defect == 'bad-factor': m['pbrMetallicRoughness']['roughnessFactor'] = .5
    elif defect == 'alpha': m['pbrMetallicRoughness']['baseColorFactor'][3] = .5
    elif defect == 'bad-image':
        texture = d['textures'][m['normalTexture']['index']]
        d['images'][texture['source']]['uri'] = 'other.png'
    elif defect == 'texture-transform': m['normalTexture']['extensions'] = {'KHR_texture_transform': {}}
    elif defect == 'clamp': d['samplers'][0]['wrapS'] = 33071
    elif defect in ('nan-frame', 'bad-tangent', 'collapsed-chart', 'collapsed-geometry'):
        field = {'nan-frame': 'NORMAL', 'bad-tangent': 'TANGENT', 'collapsed-chart': 'TEXCOORD_0',
                 'collapsed-geometry': 'POSITION'}[defect]
        a = d['accessors'][p['attributes'][field]]
        v = d['bufferViews'][a['bufferView']]
        start = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        count = {'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        values = np.frombuffer(binary, dtype='<f4', count=a['count']*count, offset=start).reshape(-1, count)
        values[:] = np.nan if defect == 'nan-frame' else 0
    elif defect == 'float-indices': d['accessors'][p['indices']]['componentType'] = 5126
    elif defect == 'morph': p['targets'] = [{'POSITION': 0}]
    elif defect == 'non-affine': target['matrix'] = [1, 0, 0, .1, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]
    elif defect == 'singular': target['scale'] = [1, 0, 1]
    elif defect == 'negative-texture': m['normalTexture']['index'] = -1
    elif defect == 'bool-texture': m['normalTexture']['index'] = True
    elif defect == 'negative-material': p['material'] = -1
    elif defect == 'negative-accessor': p['attributes']['NORMAL'] = -1
    elif defect == 'negative-node': d['scenes'][0]['nodes'][0] = -1
    elif defect == 'matrix-and-trs': target['matrix'] = np.eye(4).ravel().tolist()
    if defect == 'repeat':
        data = output
    else:
        data = pack_glb(d, bytes(binary))
    with pytest.raises(ValueError):
        finish(data)


def test_station_field_finish_refuses_overwrite_and_keeps_failed_output_absent(tmp_path, monkeypatch, field_finished_station):
    from spacious_station.surfaces import main
    source = tmp_path / 'input.glb'; source.write_bytes(field_finished_station[0])
    output = tmp_path / 'output.glb'; output.write_bytes(b'keep original')
    monkeypatch.setattr(sys, 'argv', ['surfaces.py', '--source', str(source), '--out', str(output)])
    with pytest.raises(SystemExit): main()
    assert output.read_bytes() == b'keep original'
    output.unlink()
    source.write_bytes(field_finished_station[-1])
    with pytest.raises(ValueError, match='already'): main()
    assert not output.exists()


@pytest.mark.parametrize('defect', ['short-view', 'vec3-indices', 'normalized-float',
                                  'inactive-instance', 'detached-instance'])
def test_station_field_finish_review_counterexamples_write_no_output(
        tmp_path, monkeypatch, field_finished_station, defect):
    import copy
    from optimize_glb_png import pack_glb
    from spacious_station.surfaces import main
    _, original, binary, _, _, _ = field_finished_station
    d = copy.deepcopy(original)
    target = next(n for n in d['nodes'] if n.get('name') == 'habitat_Sphere')
    p = d['meshes'][target['mesh']]['primitives'][0]
    uv = d['accessors'][p['attributes']['TEXCOORD_0']]
    if defect == 'short-view':
        d['bufferViews'][uv['bufferView']]['byteLength'] = 1
    elif defect == 'vec3-indices':
        item = d['accessors'][p['indices']]
        assert item['count'] % 3 == 0
        item['type'], item['count'] = 'VEC3', item['count']//3
    elif defect == 'normalized-float':
        uv['normalized'] = True
    else:
        d['nodes'].append({'name': 'unrelated', 'mesh': target['mesh']})
        if defect == 'inactive-instance':
            d['scenes'].append({'nodes': [len(d['nodes'])-1]})
    source, output = tmp_path/'source.glb', tmp_path/'output.glb'
    source.write_bytes(pack_glb(d, binary))
    monkeypatch.setattr(sys, 'argv', ['surfaces.py', '--source', str(source), '--out', str(output)])
    with pytest.raises(ValueError):
        main()
    assert not output.exists()


@pytest.mark.parametrize('field', ['indices', 'POSITION', 'NORMAL', 'TEXCOORD_0', 'TANGENT'])
@pytest.mark.parametrize('defect', ['short-view', 'past-buffer', 'negative-offset',
                                  'bool-count', 'float-count', 'zero-count',
                                  'misaligned-offset', 'bool-component', 'sparse'])
def test_station_field_finish_refuses_selected_accessor_layouts(field_finished_station, field, defect):
    import copy
    from optimize_glb_png import pack_glb
    from spacious_station.surfaces import finish
    _, original, binary, _, _, _ = field_finished_station
    d = copy.deepcopy(original)
    target = next(n for n in d['nodes'] if n.get('name') == 'habitat_Sphere')
    p = d['meshes'][target['mesh']]['primitives'][0]
    a = d['accessors'][p['indices'] if field == 'indices' else p['attributes'][field]]
    v = d['bufferViews'][a['bufferView']]
    if defect == 'short-view': v['byteLength'] = 1
    elif defect == 'past-buffer': v['byteOffset'] = d['buffers'][0]['byteLength']
    elif defect == 'negative-offset': a['byteOffset'] = -4
    elif defect == 'bool-count': a['count'] = True
    elif defect == 'float-count': a['count'] = float(a['count'])
    elif defect == 'zero-count': a['count'] = 0
    elif defect == 'misaligned-offset': a['byteOffset'] = 1
    elif defect == 'bool-component': a['componentType'] = True
    elif defect == 'sparse': a['sparse'] = {}
    with pytest.raises(ValueError):
        finish(pack_glb(d, binary))


@pytest.mark.parametrize('field,defect', [
    ('indices', 'stride'), ('indices', 'normalized'), ('indices', 'normalized-number'),
    ('POSITION', 'wrong-type'), ('NORMAL', 'integer'), ('TANGENT', 'wrong-type'),
    ('TEXCOORD_0', 'normalized'), ('TEXCOORD_0', 'normalized-number'),
    ('TEXCOORD_0', 'count-mismatch'), ('TEXCOORD_0', 'short-stride'),
    ('TEXCOORD_0', 'long-stride'), ('TEXCOORD_0', 'misaligned-stride'),
    ('TEXCOORD_0', 'bool-stride'), ('TEXCOORD_0', 'bool-view-length'),
    ('TEXCOORD_0', 'bool-view-offset'), ('TEXCOORD_0', 'bool-buffer')])
def test_station_field_finish_refuses_selected_frame_descriptors(field_finished_station, field, defect):
    import copy
    from optimize_glb_png import pack_glb
    from spacious_station.surfaces import finish
    _, original, binary, _, _, _ = field_finished_station
    d = copy.deepcopy(original)
    target = next(n for n in d['nodes'] if n.get('name') == 'habitat_Sphere')
    p = d['meshes'][target['mesh']]['primitives'][0]
    a = d['accessors'][p['indices'] if field == 'indices' else p['attributes'][field]]
    v = d['bufferViews'][a['bufferView']]
    if defect == 'stride': v['byteStride'] = 4
    elif defect == 'normalized': a['normalized'] = True
    elif defect == 'normalized-number': a['normalized'] = 0
    elif defect == 'wrong-type': a['type'] = 'SCALAR'
    elif defect == 'integer': a['componentType'] = 5123
    elif defect == 'count-mismatch': a['count'] -= 1
    elif defect == 'short-stride': v['byteStride'] = 4
    elif defect == 'long-stride': v['byteStride'] = 256
    elif defect == 'misaligned-stride': v['byteStride'] = 10
    elif defect == 'bool-stride': v['byteStride'] = True
    elif defect == 'bool-view-length': v['byteLength'] = True
    elif defect == 'bool-view-offset': v['byteOffset'] = False
    elif defect == 'bool-buffer': v['buffer'] = False
    with pytest.raises(ValueError):
        finish(pack_glb(d, binary))


@pytest.mark.parametrize('component,interleaved', [(5126, False), (5126, True),
                                                (5121, False), (5123, True)])
def test_station_field_finish_preserves_valid_bounded_and_normalized_uv_frames(
        field_finished_station, component, interleaved):
    import copy
    from optimize_glb_png import pack_glb
    from equipment_surfaces import accessor
    from spacious_station.surfaces import finish, frame_accessor
    _, original, old, _, _, _ = field_finished_station
    d, binary = copy.deepcopy(original), bytearray(old)
    target = next(n for n in d['nodes'] if n.get('name') == 'habitat_Sphere')
    p = d['meshes'][target['mesh']]['primitives'][0]
    ids = accessor(original, old, p['indices']).ravel()[:3]
    arrays = {field: accessor(original, old, index)[ids] for field, index in p['attributes'].items()}
    uv = np.array([[0, 0], [1, 0], [0, 1]], dtype=float)
    dtype = {5126: '<f4', 5121: 'u1', 5123: '<u2'}[component]
    arrays['TEXCOORD_0'] = (uv if component == 5126 else uv*np.iinfo(dtype).max).astype(dtype)
    arrays['indices'] = np.arange(3, dtype='<u2').reshape(3, 1)
    for field, values in arrays.items():
        binary.extend(b'\0' * (-len(binary) % 4))
        start = len(binary)
        element = values.shape[1]*values.dtype.itemsize
        stride = element if field == 'indices' else (element+3)//4*4 + (4 if interleaved else 0)
        offset = 4 if interleaved and field != 'indices' else 0
        # Exact last-element footprint exercises the boundary and accessor offset.
        payload = bytearray(offset + 2*stride + element)
        np.ndarray(values.shape, dtype=values.dtype, buffer=payload, offset=offset,
                   strides=(stride, values.dtype.itemsize))[:] = values
        binary.extend(payload)
        view = {'buffer': 0, 'byteOffset': start, 'byteLength': len(payload)}
        if field != 'indices' and (interleaved or stride != element):
            view['byteStride'] = stride
        view_index = len(d['bufferViews']); d['bufferViews'].append(view)
        item = {'bufferView': view_index, 'byteOffset': offset, 'count': 3,
                'componentType': component if field == 'TEXCOORD_0' else (5123 if field == 'indices' else 5126),
                'type': 'SCALAR' if field == 'indices' else {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[values.shape[1]]}
        if field == 'TEXCOORD_0': item['normalized'] = component != 5126
        index = len(d['accessors']); d['accessors'].append(item)
        if field == 'indices': p['indices'] = index
        else: p['attributes'][field] = index
    d['buffers'][0]['byteLength'] = len(binary)
    assert np.array_equal(frame_accessor(d, binary, p['attributes']['TEXCOORD_0'],
                                        'TEXCOORD_0', len(binary)), uv)
    source = pack_glb(d, bytes(binary))
    output = finish(source)
    after, retained = unpack_glb(output)
    assert after['accessors'] == d['accessors']
    assert retained[:len(binary)] == binary
    assert finish(source) == output


def test_station_field_finish_preserves_unrelated_scene_sharing_materials_and_charts(field_finished_station):
    import copy
    from optimize_glb_png import pack_glb
    from spacious_station.surfaces import finish
    _, original, binary, _, _, _ = field_finished_station
    d = copy.deepcopy(original)
    target = next(n for n in d['nodes'] if n.get('name') == 'habitat_Sphere')
    mesh = len(d['meshes'])
    d['meshes'].append(copy.deepcopy(d['meshes'][target['mesh']]))
    d['nodes'].append({'name': 'unrelated', 'mesh': mesh})
    d['scenes'].append({'nodes': [len(d['nodes'])-1]})
    after, retained = unpack_glb(finish(pack_glb(d, binary)))
    assert after['meshes'][mesh] == d['meshes'][mesh]
    assert after['nodes'] == d['nodes'] and after['scenes'] == d['scenes']
    assert after['materials'][:len(d['materials'])] == d['materials']
    assert retained[:len(binary)] == binary


@pytest.mark.parametrize('defect', ['bool-buffer-length', 'float-buffer-length',
                                  'past-bin-length', 'short-bin-length',
                                  'bool-image-buffer', 'bool-image-offset',
                                  'float-image-length', 'image-stride', 'image-past-buffer'])
def test_station_field_finish_refuses_declared_buffer_and_selected_image_layouts(field_finished_station, defect):
    import copy
    from optimize_glb_png import pack_glb
    from spacious_station.surfaces import finish
    _, original, binary, _, _, _ = field_finished_station
    d = copy.deepcopy(original)
    target = next(n for n in d['nodes'] if n.get('name') == 'habitat_Sphere')
    p = d['meshes'][target['mesh']]['primitives'][0]
    material = d['materials'][p['material']]
    texture = d['textures'][material['normalTexture']['index']]
    v = d['bufferViews'][d['images'][texture['source']]['bufferView']]
    if defect == 'bool-buffer-length': d['buffers'][0]['byteLength'] = True
    elif defect == 'float-buffer-length': d['buffers'][0]['byteLength'] = float(len(binary))
    elif defect == 'past-bin-length': d['buffers'][0]['byteLength'] = len(binary)+1
    elif defect == 'short-bin-length': d['buffers'][0]['byteLength'] = len(binary)-4
    elif defect == 'bool-image-buffer': v['buffer'] = False
    elif defect == 'bool-image-offset': v['byteOffset'] = False
    elif defect == 'float-image-length': v['byteLength'] = float(v['byteLength'])
    elif defect == 'image-stride': v['byteStride'] = 0
    elif defect == 'image-past-buffer': v['byteOffset'] = len(binary)
    with pytest.raises(ValueError):
        finish(pack_glb(d, binary))


@pytest.mark.parametrize('name,constant', [('cryo_outcrop', 'CRYO_OUTCROP'),
                                         ('geothermal_site', 'GEOTHERMAL_SITE'),
                                         ('moss_colony', 'MOSS_COLONY')])
def test_bundled_work_contacts_are_on_current_exported_triangle_surfaces(name, constant):
    import ast
    import re
    from asset_contact_points import triangle_centers

    source = (ROOT / 'thaw-viewer/src/art/work_surface.rs').read_text()
    match = re.search(rf'{constant}: &\[\[f32; 3\]\] = &(\[.*?\]);', source, re.S)
    assert match, f'missing work contacts for {name}'
    points = ast.literal_eval(match.group(1))
    if constant == 'GEOTHERMAL_SITE':
        rim = re.search(r'ORE_RIM: &\[\[f32; 3\]\] = &(\[.*?\]);', source, re.S)
        assert rim
        points.extend(ast.literal_eval(rim.group(1)))
    if constant == 'CRYO_OUTCROP':
        crown = re.search(r'CRYO_CROWN: \[f32; 3\] = (\[.*?\]);', source)
        assert crown, 'missing raised contact for buried crystal faces'
        points.append(ast.literal_eval(crown.group(1)))
    centers = triangle_centers(ROOT / f'thaw-viewer/assets/mesh/thaw_{name}.glb')
    assert len(points) >= 8
    for point in points:
        assert np.min(np.linalg.norm(centers - point, axis=1)) < 0.00001, (name, point)


def test_bundled_station_panel_uses_a_current_mesh_triangle_and_door_anchor():
    import ast
    import re
    from asset_contact_points import triangle_centers
    from glb_report import read_glb
    source = (ROOT / 'thaw-viewer/src/art/work_surface.rs').read_text()
    def point(name):
        return np.asarray(ast.literal_eval(re.search(rf'{name}: \[f32; 3\] = (\[.*?\]);', source).group(1)))
    path = ROOT / 'thaw-viewer/assets/mesh/thaw_station.glb'
    centers = triangle_centers(path)
    assert np.min(np.linalg.norm(centers - point('STATION_PANEL'), axis=1)) < .00001
    document, _, _ = read_glb(path)
    anchor = next(n for n in document['nodes'] if n.get('name') == 'fx_door')
    assert np.linalg.norm(np.asarray(anchor['translation']) - point('STATION_DOOR')) < .00001
