"""Finish the authored equipment charts without changing geometry or hinges.

One packed atlas carries construction regions from the source mesh/material
bindings. Material factors retain role pigment and physical values. Run this
on raw build_field_instrument.py outputs, before any generic tile attachment.
"""
from __future__ import annotations

import argparse
import copy
from io import BytesIO
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from optimize_glb_png import pack_glb, unpack_glb

RECIPE = Path(__file__).resolve().parent / 'materials/equipment_family.json'
_DTYPES = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
_WIDTHS = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def accessor(document, binary, index):
    """Decode the ordinary indexed source charts, including interleaved data."""
    item = document['accessors'][index]
    if 'sparse' in item:
        raise ValueError('Equipment source requires dense accessors')
    view = document['bufferViews'][item['bufferView']]
    width = _WIDTHS[item['type']]
    dtype = np.dtype(_DTYPES[item['componentType']])
    offset = view.get('byteOffset', 0) + item.get('byteOffset', 0)
    stride = view.get('byteStride', width*dtype.itemsize)
    return np.ndarray((item['count'], width), dtype=dtype, buffer=binary,
                      offset=offset, strides=(stride, dtype.itemsize)).copy()


def _triangle(points, size):
    pixels = points * size - .5
    lo = np.maximum(np.floor(pixels.min(axis=0)).astype(int), 0)
    hi = np.minimum(np.ceil(pixels.max(axis=0)).astype(int), size-1)
    if np.any(lo > hi):
        return None
    x, y = np.meshgrid(np.arange(lo[0], hi[0]+1), np.arange(lo[1], hi[1]+1))
    a, b, c = pixels
    denominator = (b[1]-c[1])*(a[0]-c[0]) + (c[0]-b[0])*(a[1]-c[1])
    if abs(denominator) < 1e-8:
        return None
    wa = ((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(y-c[1])) / denominator
    wb = ((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(y-c[1])) / denominator
    wc = 1-wa-wb
    valid = (wa >= -1e-6) & (wb >= -1e-6) & (wc >= -1e-6)
    return y[valid], x[valid], np.stack((wa[valid], wb[valid], wc[valid]), axis=-1)


def charts(document, binary, recipe, size):
    """Rasterize material and construction identity from actual source charts."""
    regions = np.full((size, size), -1, dtype=int)
    positions = np.zeros((size, size, 3), dtype=float)
    chart_normals = np.zeros_like(positions)
    chart_tangents = np.zeros((size, size, 4), dtype=float)
    position_max = np.zeros_like(positions)
    normal_max = np.zeros_like(chart_normals)
    tangent_max = np.zeros_like(chart_tangents)
    part = np.full((size, size), -1, dtype=int)
    names = [mesh.get('name', '') for mesh in document['meshes']]
    for mesh_index, mesh in enumerate(document['meshes']):
        for primitive in mesh['primitives']:
            attributes = primitive['attributes']
            if not {'POSITION', 'NORMAL', 'TEXCOORD_0', 'TANGENT'} <= attributes.keys():
                raise ValueError('Equipment requires spatial UVs and authored tangents')
            uv = accessor(document, binary, attributes['TEXCOORD_0'])
            position = accessor(document, binary, attributes['POSITION'])
            normal = accessor(document, binary, attributes['NORMAL'])
            tangent = accessor(document, binary, attributes['TANGENT'])
            if not np.all(np.isfinite(uv)) or uv.min() < -1e-5 or uv.max() > 1.00001:
                raise ValueError('Equipment source charts must fit the packed atlas')
            indices = accessor(document, binary, primitive['indices']).ravel().reshape(-1, 3)
            material_index = primitive['material']
            name = document['materials'][material_index]['name']
            if name not in recipe['materials']:
                raise ValueError(f'Unknown equipment material: {name}')
            for indices_triangle in indices:
                points = uv[indices_triangle]
                area = np.linalg.det(np.stack((points[1]-points[0], points[2]-points[0])))
                if abs(area) < 1e-12:
                    raise ValueError('Equipment source contains a collapsed UV triangle')
                raster = _triangle(points, size)
                if raster is None:
                    continue
                y, x, weight = raster
                owned = part[y, x] >= 0
                incoming_position = weight @ position[indices_triangle]
                incoming_normal = weight @ normal[indices_triangle]
                incoming_tangent = weight @ tangent[indices_triangle]
                conflict = owned & ((part[y, x] != mesh_index) | (regions[y, x] != material_index))
                for existing, maximum, incoming, tolerance in (
                    (positions[y, x], position_max[y, x], incoming_position, 1e-5),
                    (chart_normals[y, x], normal_max[y, x], incoming_normal, 1e-6),
                    (chart_tangents[y, x], tangent_max[y, x], incoming_tangent, 1e-6),
                ):
                    conflict |= owned & np.any(np.abs(existing-incoming) > tolerance, axis=1)
                    conflict |= owned & np.any(np.abs(maximum-incoming) > tolerance, axis=1)
                if np.any(conflict):
                    raise ValueError('Equipment construction charts overlap with conflicting ownership')
                regions[y, x] = material_index
                part[y, x] = mesh_index
                positions[y, x] = np.where(owned[:, None], np.minimum(positions[y, x], incoming_position), incoming_position)
                chart_normals[y, x] = np.where(owned[:, None], np.minimum(chart_normals[y, x], incoming_normal), incoming_normal)
                chart_tangents[y, x] = np.where(owned[:, None], np.minimum(chart_tangents[y, x], incoming_tangent), incoming_tangent)
                # Retain both ends: pairwise tolerance against only a minimum
                # can forget an earlier maximum and accept a chained overlap.
                position_max[y, x] = np.where(owned[:, None], np.maximum(position_max[y, x], incoming_position), incoming_position)
                normal_max[y, x] = np.where(owned[:, None], np.maximum(normal_max[y, x], incoming_normal), incoming_normal)
                tangent_max[y, x] = np.where(owned[:, None], np.maximum(tangent_max[y, x], incoming_tangent), incoming_tangent)
    if not np.any(regions >= 0):
        raise ValueError('Equipment source has no rasterized chart area')
    return regions, positions, part, names


def _interior(mask, iterations=5):
    """Distance to chart boundary used for narrow fitting wear, never shading."""
    inside = mask.copy()
    depth = np.zeros(mask.shape, dtype=float)
    for _ in range(iterations):
        inside = inside & np.roll(inside, 1, 0) & np.roll(inside, -1, 0)
        inside &= np.roll(inside, 1, 1) & np.roll(inside, -1, 1)
        inside[[0, -1], :] = False
        inside[:, [0, -1]] = False
        depth += inside
    return depth


def maps(document, binary, recipe, size=256):
    if size not in (128, 256, 512):
        raise ValueError('Equipment atlas size must be 128, 256 or 512')
    regions, position, parts, names = charts(document, binary, recipe, size)
    base = np.ones((size, size, 3), dtype=float)
    rough = np.ones((size, size), dtype=float)
    height = np.zeros((size, size), dtype=float)
    for index, material in enumerate(document['materials']):
        mask = regions == index
        if not np.any(mask):
            continue
        family = recipe['materials'][material['name']]['surface']
        edge = 1 - _interior(mask)/5
        if family in ('insulation', 'fabric', 'binding'):
            # Position-based fine yarn stays subordinate to sewn geometry.
            yarn = np.sin(position[..., 0]*90)*np.sin(position[..., 2]*90)
            base[mask] = (.974 + .005*yarn[mask, None])
            rough[mask] = .985 - .018*edge[mask]
            height[mask] = .00010*yarn[mask]
        elif family == 'rubber':
            base[mask] = .98
            rough[mask] = .98 - .075*edge[mask]
            height[mask] = .00012*np.cos(position[..., 2][mask]*65)
        elif family == 'shell':
            # Edge polish changes physical response, without painted light.
            base[mask] = .985
            rough[mask] = .96 - .10*edge[mask]
        elif family == 'alloy':
            base[mask] = .98
            rough[mask] = .97 - .15*edge[mask]
    # Small functional service marks belong to the removable cover chart.
    # They have no emission and cannot indicate an unobserved game state.
    for index, name in enumerate(names):
        if name != 'service cover':
            continue
        mask = parts == index
        if not np.any(mask):
            continue
        y, x = np.where(mask)
        yy = (np.arange(size)[:, None]-y.min())/max(1, y.max()-y.min())
        xx = (np.arange(size)[None, :]-x.min())/max(1, x.max()-x.min())
        mark = mask & (yy > .25) & (yy < .38) & (xx > .22) & (xx < .70)
        base[mark] = (.42, .49, .51)
        rough[mark] = .98
    # Finite chart-local relief. Bleed neighboring construction pixels into
    # gutters before deriving normals to prevent hard mip seams.
    filled = regions >= 0
    for _ in range(recipe['atlas']['padding_pixels']):
        next_filled = filled.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            source_mask = np.roll(filled, (dy, dx), (0, 1))
            available = ~next_filled & source_mask
            if dy == 1: available[0] = False
            if dy == -1: available[-1] = False
            if dx == 1: available[:, 0] = False
            if dx == -1: available[:, -1] = False
            base[available] = np.roll(base, (dy, dx), (0, 1))[available]
            rough[available] = np.roll(rough, (dy, dx), (0, 1))[available]
            height[available] = np.roll(height, (dy, dx), (0, 1))[available]
            next_filled |= available
        filled = next_filled
    dy, dx = np.gradient(height)
    normal = np.stack((-dx*size, -dy*size, np.ones_like(height)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1)[..., None]
    return {
        'base': np.rint(np.clip(base, 0, 1)*255).astype(np.uint8),
        'normal': np.rint((normal*.5+.5)*255).astype(np.uint8),
        # Factors in the source own metalness and roughness. These pixels
        # multiply them, retaining .72 metalness instead of replacing it.
        'orm': np.rint(np.stack((np.ones_like(rough), rough, np.ones_like(rough)), axis=-1)*255).astype(np.uint8),
    }


def _has_texture_binding(properties):
    """Find core and extension texture bindings, excluding application extras."""
    if not isinstance(properties, dict):
        return False
    for name, value in properties.items():
        if name == 'extras':
            continue
        if name.endswith('Texture'):
            return True
        if _has_texture_binding(value):
            return True
    return False


def attach(data, *, size=256, recipe=None):
    recipe = recipe or json.loads(RECIPE.read_text())
    original, old_binary = unpack_glb(data)
    if any(_has_texture_binding(mat) for mat in original['materials']):
        raise ValueError('Equipment finishing requires raw untextured source')
    pixels = maps(original, old_binary, recipe, size)
    document = copy.deepcopy(original)
    binary = bytearray(old_binary)
    sampler = len(document.setdefault('samplers', []))
    document['samplers'].append({'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071})
    textures = {}
    for channel, values in pixels.items():
        output = BytesIO()
        # glTF UV v=0 is the PNG's first row; rasterization already follows it.
        Image.fromarray(values).save(output, format='PNG', optimize=True)
        binary.extend(b'\0'*(-len(binary)%4))
        start = len(binary)
        binary.extend(output.getvalue())
        view = len(document['bufferViews'])
        document['bufferViews'].append({'buffer': 0, 'byteOffset': start, 'byteLength': len(output.getvalue())})
        image = len(document.setdefault('images', []))
        document['images'].append({'bufferView': view, 'mimeType': 'image/png', 'name': f'equipment {channel}'})
        texture = len(document.setdefault('textures', []))
        document['textures'].append({'source': image, 'sampler': sampler})
        textures[channel] = texture
    for material in document['materials']:
        pbr = material['pbrMetallicRoughness']
        pbr['baseColorTexture'] = {'index': textures['base']}
        pbr['metallicRoughnessTexture'] = {'index': textures['orm']}
        material['normalTexture'] = {'index': textures['normal'], 'scale': 1.}
    document['buffers'][0]['byteLength'] = len(binary)
    for key in ('meshes', 'accessors', 'skins', 'nodes', 'animations', 'scenes'):
        assert document.get(key) == original.get(key)
    assert binary[:len(old_binary)] == old_binary
    return pack_glb(document, bytes(binary))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--size', type=int, choices=(128, 256, 512), default=256)
    parser.add_argument('--recipe', type=Path, default=RECIPE)
    args = parser.parse_args()
    result = attach(args.source.read_bytes(), size=args.size, recipe=json.loads(args.recipe.read_text()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(result)
    print(f'Wrote {args.output}; three shared maps, geometry and hinges preserved.')


if __name__ == '__main__':
    main()
