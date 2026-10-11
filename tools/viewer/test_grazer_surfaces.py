"""Verify projected grazer material authoring preserves the reviewed animal."""
import copy
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from equipment_surfaces import accessor
from grazer_surfaces import RECIPE, finish, image_pixels, layout, regions
from optimize_glb_png import pack_glb, unpack_glb

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(scope='module')
def source():
    return (ROOT / 'thaw-viewer/assets/mesh/thaw_grazer.glb').read_bytes()


@pytest.fixture(scope='module')
def recipe():
    return json.loads(RECIPE.read_text())


@pytest.fixture(scope='module')
def generated(source, recipe):
    return finish(source, recipe)


def pixels(doc, binary, texture):
    from PIL import Image
    image = doc['images'][doc['textures'][texture]['source']]
    view = doc['bufferViews'][image['bufferView']]
    start = view.get('byteOffset', 0)
    with Image.open(BytesIO(binary[start:start+view['byteLength']])) as decoded:
        assert decoded.size == (512, 512)
        return np.asarray(decoded).copy()


def test_actual_geometry_rig_palette_emission_and_motion_are_exact(source, generated):
    old, before = unpack_glb(source)
    new, after = unpack_glb(generated)
    assert after[:len(before)] == before
    for field in ('nodes', 'skins', 'animations', 'scenes', 'scene'):
        assert new[field] == old[field]
    for field in ('accessors', 'bufferViews', 'images', 'textures', 'samplers'):
        assert new[field][:len(old[field])] == old[field]
    meshes = copy.deepcopy(new['meshes'])
    del meshes[0]['primitives'][0]['attributes']['TEXCOORD_1']
    assert meshes == old['meshes']
    attrs = old['meshes'][0]['primitives'][0]['attributes']
    for attribute, index in attrs.items():
        np.testing.assert_array_equal(accessor(old, before, index), accessor(new, after, index))
    material = copy.deepcopy(new['materials'][0])
    for slot in ('baseColorTexture', 'metallicRoughnessTexture'):
        material['pbrMetallicRoughness'][slot] = old['materials'][0]['pbrMetallicRoughness'][slot]
    assert material == old['materials'][0]
    assert 'normalTexture' not in new['materials'][0]
    assert 'TANGENT' not in new['meshes'][0]['primitives'][0]['attributes']


def test_deterministic_output_and_repeat_finish_refused(source, recipe, generated):
    assert finish(source, recipe) == generated
    with pytest.raises(ValueError, match='already has'):
        finish(generated, recipe)


def test_spatial_channel_and_physical_tissue_response(source, recipe, generated):
    old, before = unpack_glb(source)
    new, after = unpack_glb(generated)
    parts, _ = regions(old, before, recipe)
    attrs = new['meshes'][0]['primitives'][0]['attributes']
    uv = accessor(new, after, attrs['TEXCOORD_1'])
    assert uv.shape == (3670, 2) and np.isfinite(uv).all()
    assert np.all((uv > 0) & (uv < 1))
    pbr = new['materials'][0]['pbrMetallicRoughness']
    assert pbr['baseColorTexture']['texCoord'] == pbr['metallicRoughnessTexture']['texCoord'] == 1
    base = pixels(new, after, pbr['baseColorTexture']['index'])
    mr = pixels(new, after, pbr['metallicRoughnessTexture']['index'])
    rough = {}
    for part in parts:
        xy = np.rint(uv[part['vertices']]*512-.5).astype(int)
        colors = base[xy[:, 1], xy[:, 0]]
        samples = mr[xy[:, 1], xy[:, 0]]
        role = part['role']
        rough.setdefault(role, []).extend(samples[:, 1]/255)
        if role == 'eye':
            old_pbr = old['materials'][0]['pbrMetallicRoughness']
            palette = image_pixels(old, before, old_pbr['baseColorTexture']['index'])
            np.testing.assert_array_equal(colors, np.broadcast_to(palette[2, 6], colors.shape))
        if role == 'scute':
            assert np.ptp(colors.astype(float), axis=0).max() > 8
            assert np.ptp(samples[:, 1].astype(float)) > 20
    assert np.mean(rough['hide']) > np.mean(rough['scute'])+.10
    assert np.mean(rough['hide']) > np.mean(rough['horn'])+.15
    assert mr[:, :, 2].max() <= 8


def test_padded_tiles_do_not_touch_other_material_fields(source, recipe, generated):
    doc, binary = unpack_glb(source)
    parts, _ = regions(doc, binary, recipe)
    packed = layout(parts, 512, 4)
    new, after = unpack_glb(generated)
    pbr = new['materials'][0]['pbrMetallicRoughness']
    owner = np.full((512, 512), -1)
    for slot in ('baseColorTexture', 'metallicRoughnessTexture'):
        atlas = pixels(new, after, pbr[slot]['index'])
        for index, (x, y, width, height) in packed.items():
            if slot == 'baseColorTexture':
                assert np.all(owner[y:y+height, x:x+width] == -1)
                owner[y:y+height, x:x+width] = index
            tile = atlas[y:y+height, x:x+width]
            np.testing.assert_array_equal(tile[:, 0], tile[:, 4])
            np.testing.assert_array_equal(tile[0], tile[4])
            np.testing.assert_array_equal(tile[:, -1], tile[:, -5])
            np.testing.assert_array_equal(tile[-1], tile[-5])


@pytest.mark.parametrize('fault', ['uv1', 'unknown_palette', 'mixed_palette', 'nonfinite_position',
                                    'bad_index', 'normal_map', 'missing_skin_attribute', 'missing_clip'])
def test_invalid_animal_inputs_are_refused(source, recipe, fault):
    doc, binary = unpack_glb(source)
    primitive = doc['meshes'][0]['primitives'][0]
    if fault == 'uv1':
        primitive['attributes']['TEXCOORD_1'] = primitive['attributes']['TEXCOORD_0']
    elif fault == 'normal_map':
        doc['materials'][0]['normalTexture'] = {'index': 0}
    elif fault == 'missing_skin_attribute':
        del primitive['attributes']['WEIGHTS_0']
    elif fault == 'missing_clip':
        doc['animations'].pop()
    else:
        binary = bytearray(binary)
        key = 'POSITION' if fault == 'nonfinite_position' else 'TEXCOORD_0'
        index = primitive['indices'] if fault == 'bad_index' else primitive['attributes'][key]
        a = doc['accessors'][index]
        view = doc['bufferViews'][a['bufferView']]
        offset = view.get('byteOffset', 0)+a.get('byteOffset', 0)
        if fault == 'bad_index':
            binary[offset:offset+2] = (65535).to_bytes(2, 'little')
        else:
            val = float('nan') if fault == 'nonfinite_position' else .8
            binary[offset:offset+4] = np.float32(val).tobytes()
            if fault == 'unknown_palette':
                uv = doc['accessors'][primitive['attributes']['TEXCOORD_0']]
                count = uv['count']
                for i in range(count):
                    binary[offset+i*8:offset+i*8+4] = np.float32(.8).tobytes()
    with pytest.raises(ValueError):
        finish(pack_glb(doc, bytes(binary)), recipe)


@pytest.mark.parametrize('fault', ['size', 'padding', 'roughness', 'frequency', 'roles'])
def test_invalid_recipe_is_refused(source, recipe, fault):
    bad = copy.deepcopy(recipe)
    if fault == 'size':
        bad['size'] = 4096
    elif fault == 'padding':
        bad['padding_pixels'] = 0
    elif fault == 'roughness':
        bad['surfaces']['scute']['roughness'][0] = float('nan')
    elif fault == 'frequency':
        bad['surfaces']['horn']['growth_bands'] = 1000
    else:
        bad['swatches']['5'] = 'hide'
    with pytest.raises(ValueError):
        finish(source, bad)


def test_cli_never_replaces_source_or_existing_output(tmp_path, source):
    source_path = tmp_path/'source.glb'
    source_path.write_bytes(source)
    script = Path(__file__).with_name('grazer_surfaces.py')
    for output in (source_path, tmp_path/'existing.glb'):
        output.write_bytes(source)
        result = subprocess.run([sys.executable, str(script), str(source_path), str(output)],
                                capture_output=True, text=True, timeout=10)
        assert result.returncode != 0 and 'separate output' in result.stderr
        assert output.read_bytes() == source
