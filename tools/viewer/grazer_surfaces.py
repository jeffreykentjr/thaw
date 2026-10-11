"""Stage a projected color/roughness finish without rewriting the grazer rig.

UV0 remains the original palette. UV1 supplies component-local material
projections, with intentionally shared opposite-face pigment and roughness.
These are not nonoverlapping anatomical charts or tangent-normal maps.
"""
from __future__ import annotations

import argparse
import copy
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from equipment_surfaces import accessor
from optimize_glb_png import pack_glb, unpack_glb

RECIPE = Path(__file__).with_name('materials') / 'grazer_surfaces.json'


def image_pixels(doc, binary, texture):
    image = doc['images'][doc['textures'][texture]['source']]
    if image.get('mimeType') != 'image/png' or 'uri' in image:
        raise ValueError('Grazer palette must use embedded PNGs')
    view = doc['bufferViews'][image['bufferView']]
    start = view.get('byteOffset', 0)
    raw = binary[start:start+view['byteLength']]
    with Image.open(BytesIO(raw)) as decoded:
        if decoded.size != (64, 4):
            raise ValueError('Expected the original 64 by 4 grazer palette')
        return np.asarray(decoded.convert('RGB')).copy()


def components(indices, count):
    parent = list(range(count))
    def root(v):
        while parent[v] != v:
            parent[v] = parent[parent[v]]
            v = parent[v]
        return v
    for triangle in indices:
        for v in triangle[1:]:
            parent[root(int(v))] = root(int(triangle[0]))
    groups = {}
    for v in range(count):
        groups.setdefault(root(v), []).append(v)
    return [np.asarray(v, dtype=int) for v in groups.values()]


def regions(doc, binary, recipe):
    if len(doc.get('meshes', [])) != 1 or len(doc['meshes'][0]['primitives']) != 1:
        raise ValueError('Expected one grazer mesh and primitive')
    if len(doc.get('materials', [])) != 1 or doc['materials'][0].get('name') != 'fauna palette':
        raise ValueError('Expected the original fauna palette material')
    primitive = doc['meshes'][0]['primitives'][0]
    attrs = primitive['attributes']
    if primitive.get('mode', 4) != 4 or 'indices' not in primitive:
        raise ValueError('Expected indexed grazer triangles')
    if 'TEXCOORD_1' in attrs or 'normalTexture' in doc['materials'][0]:
        raise ValueError('Grazer already has a spatial surface finish')
    if not {'POSITION', 'NORMAL', 'COLOR_0', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0'} <= attrs.keys():
        raise ValueError('Expected the retained skinned grazer surface attributes')
    if {clip.get('name') for clip in doc.get('animations', [])} != {'Idle', 'Walk', 'Feed'}:
        raise ValueError('Expected retained Idle, Walk, Feed clips')
    position = accessor(doc, binary, attrs['POSITION']).astype(float)
    uv0 = accessor(doc, binary, attrs['TEXCOORD_0'])
    if len(position) != len(uv0) or not np.isfinite(position).all() or not np.isfinite(uv0).all():
        raise ValueError('Invalid grazer positions or palette coordinates')
    indices = accessor(doc, binary, primitive['indices']).ravel()
    if len(indices) % 3 or np.any(indices >= len(position)):
        raise ValueError('Invalid grazer indices')
    indices = indices.reshape(-1, 3)
    result = []
    for vertices in components(indices, len(position)):
        swatches = np.unique(uv0[vertices], axis=0)
        if len(swatches) != 1 or not np.isclose(swatches[0, 1], .5):
            raise ValueError('Ambiguous grazer component palette identity')
        cell = swatches[0, 0]*16-.5
        if not np.isclose(cell, round(cell)) or str(round(cell)) not in recipe['swatches']:
            raise ValueError('Unknown grazer surface swatch')
        role = recipe['swatches'][str(round(cell))]
        points = position[vertices]
        if role == 'lip':
            if points[:, 1].max() < .6:
                role = 'hoof'
            elif points[:, 2].min() > 14:
                role = 'beak'
            elif points[:, 1].min() < 4.8:
                raise ValueError('Ambiguous pale grazer tissue')
        axes = recipe['surfaces'][role]['axes']
        projected = points[:, axes]
        low, high = projected.min(axis=0), projected.max(axis=0)
        span = high-low
        if np.any(span < 1e-6):
            raise ValueError('Grazer projection has no physical extent')
        result.append({'vertices': vertices, 'role': role, 'cell': round(cell),
                       'local': (projected-low)/span, 'span': span})
    counts = Counter(r['role'] for r in result)
    for role, required in recipe['required_parts'].items():
        if counts[role] != required:
            raise ValueError(f'Ambiguous grazer anatomy: expected {required} {role} components')
    return result, position


def layout(parts, size, padding):
    """Pack padded affine projections with more room for the six scutes."""
    area = sum(np.prod(p['span']) * (1.7 if p['role'] == 'scute' else 1) for p in parts)
    density = np.sqrt(size*size*.62/area)
    for _ in range(30):
        rectangles = []
        for i, part in enumerate(parts):
            scale = density * (np.sqrt(1.7) if part['role'] == 'scute' else 1)
            dims = np.maximum(np.ceil(part['span']*scale).astype(int), 8)
            rectangles.append((i, int(dims[0])+2*padding, int(dims[1])+2*padding))
        x = y = height = 0
        packed = {}
        for i, width, tall in sorted(rectangles, key=lambda r: (-r[2], -r[1], r[0])):
            if width > size:
                break
            if x+width > size:
                y += height
                x = height = 0
            if y+tall > size:
                break
            packed[i] = (x, y, width, tall)
            x += width
            height = max(height, tall)
        if len(packed) == len(parts):
            return packed
        density *= .92
    raise ValueError('Grazer atlas cannot fit its projected tissue components')


def fields(role, u, v, settings):
    """Coherent growth and wear fields, with no baked illumination or noise."""
    rough_low, rough_high = settings['roughness']
    if role == 'scute':
        radius = np.sqrt(((u-.5)*1.85)**2+((v-.54)*1.8)**2)
        growth = np.cos(radius*settings['growth_bands']*np.pi*2+.2*np.sin(u*4))
        growth_line = np.clip((.25-growth)/1.1, 0, 1)
        crown = np.exp(-radius*radius*2.5)
        lip = np.exp(-((v-.09)/.065)**2)
        # Broad growth boundaries remain legible when a plate spans few pixels.
        pigment = .98+.09*crown-.21*growth_line+.09*lip
        rough = .80-.19*crown-.12*lip+.06*growth_line
    elif role == 'horn':
        band = np.cos((u+.15*np.sin(v*3))*settings['growth_bands']*np.pi*2)
        pigment = .82+.22*u+.07*band
        rough = rough_high-(rough_high-rough_low)*u+.045*band
    elif role in ('hoof', 'beak'):
        contact = 1-np.clip(v/.24, 0, 1)
        grain = np.cos(u*settings['growth_bands']*np.pi*2)
        pigment = 1-.25*contact+.045*grain
        rough = rough_high-(rough_high-rough_low)*u+.06*contact
    elif role in ('hide', 'face'):
        folds = np.cos((u+.06*np.sin(v*6))*settings['growth_bands']*np.pi*2)
        flank = np.sin(v*np.pi)
        crease = (.5-.5*folds)**3
        pigment = .99+.06*flank-.20*crease*flank
        rough = rough_high-.04*flank-.10*crease*flank
    else:
        pigment = .97+.025*np.sin(u*np.pi)*np.sin(v*np.pi)
        rough = np.full_like(u, (rough_low+rough_high)/2)
    if role == 'eye':
        pigment = np.ones_like(u)
        rough = np.full_like(u, settings['roughness'][0])
    return pigment, np.clip(rough, rough_low, rough_high)


def validate_recipe(recipe):
    if recipe.get('size') != 512 or recipe.get('padding_pixels') != 4:
        raise ValueError('Grazer finish requires a 512 atlas with four-pixel gutters')
    if recipe.get('swatches') != {'0': 'lip', '1': 'eye', '2': 'horn', '3': 'face',
                                  '4': 'belly', '5': 'scute', '6': 'hide'}:
        raise ValueError('Grazer tissue identities must retain the original palette contract')
    if recipe.get('required_parts') != {'scute': 6, 'horn': 2, 'hoof': 8, 'beak': 1}:
        raise ValueError('Grazer anatomical controls are required')
    for role in set(recipe['swatches'].values()) | {'hoof', 'beak'}:
        surface = recipe['surfaces'][role]
        if surface['axes'] not in ([0, 1], [0, 2], [2, 1]):
            raise ValueError('Invalid grazer projection axes')
        lo, hi = surface['roughness']
        if not np.isfinite([lo, hi, surface['growth_bands']]).all() or not 0 < lo <= hi <= 1:
            raise ValueError('Invalid grazer physical response')
        if not 0 <= surface['growth_bands'] <= 12:
            raise ValueError('Invalid grazer growth frequency')


def finish(data, recipe):
    validate_recipe(recipe)
    original, old_binary = unpack_glb(data)
    parts, position = regions(original, old_binary, recipe)
    size, padding = recipe['size'], recipe['padding_pixels']
    packed = layout(parts, size, padding)
    material = original['materials'][0]
    pbr = material['pbrMetallicRoughness']
    base_palette = image_pixels(original, old_binary, pbr['baseColorTexture']['index'])
    mr_palette = image_pixels(original, old_binary, pbr['metallicRoughnessTexture']['index'])
    base = np.full((size, size, 3), 128, dtype=np.uint8)
    mr = np.zeros_like(base)
    mr[:, :, 0] = 255
    mr[:, :, 1] = 230
    uv1 = np.zeros((len(position), 2), dtype='<f4')
    for index, part in enumerate(parts):
        x, y, width, height = packed[index]
        # Raster rows and glTF UVs both use top-left origin. Fill each complete
        # gutter from the clamped physical projection, without leaking tiles.
        u = np.clip((np.arange(width)-padding)/(width-2*padding-1), 0, 1)
        v = np.clip((np.arange(height)-padding)/(height-2*padding-1), 0, 1)
        u, v = np.meshgrid(u, v)
        pigment, rough = fields(part['role'], u, v, recipe['surfaces'][part['role']])
        cell = part['cell']*4+2
        color = base_palette[2, cell].astype(float)
        # Preserve amber eye color and its existing material response exactly.
        region_mr = np.zeros((height, width, 3), dtype=np.uint8)
        region_mr[:, :, 0] = 255
        region_mr[:, :, 1] = np.rint(rough*255).astype(np.uint8)
        region_mr[:, :, 2] = mr_palette[2, cell, 2]
        if part['role'] == 'eye':
            region_mr[:, :, 1:] = mr_palette[2, cell, 1:]
        base[y:y+height, x:x+width] = np.rint(np.clip(color*pigment[:, :, None], 0, 255)).astype(np.uint8)
        mr[y:y+height, x:x+width] = region_mr
        origin = np.array([x+padding+.5, y+padding+.5])
        extent = np.array([width-2*padding-1, height-2*padding-1])
        uv1[part['vertices']] = (origin+part['local']*extent)/size
    document = copy.deepcopy(original)
    binary = bytearray(old_binary)
    def append_view(payload):
        binary.extend(b'\0'*(-len(binary)%4))
        start = len(binary)
        binary.extend(payload)
        view = len(document['bufferViews'])
        document['bufferViews'].append({'buffer': 0, 'byteOffset': start, 'byteLength': len(payload)})
        return view
    uv_view = append_view(uv1.tobytes())
    uv_index = len(document['accessors'])
    document['accessors'].append({'bufferView': uv_view, 'componentType': 5126,
                                  'count': len(uv1), 'type': 'VEC2'})
    document['meshes'][0]['primitives'][0]['attributes']['TEXCOORD_1'] = uv_index
    sampler = len(document.setdefault('samplers', []))
    document['samplers'].append({'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071})
    textures = []
    for name, pixels in [('base color', base), ('roughness metalness', mr)]:
        output = BytesIO()
        Image.fromarray(pixels).save(output, format='PNG', optimize=True)
        view = append_view(output.getvalue())
        image_index = len(document['images'])
        document['images'].append({'bufferView': view, 'mimeType': 'image/png', 'name': f'grazer projected {name}'})
        textures.append(len(document['textures']))
        document['textures'].append({'source': image_index, 'sampler': sampler})
    pbr = document['materials'][0]['pbrMetallicRoughness']
    pbr['baseColorTexture'] = {'index': textures[0], 'texCoord': 1}
    pbr['metallicRoughnessTexture'] = {'index': textures[1], 'texCoord': 1}
    document['buffers'][0]['byteLength'] = len(binary)
    return pack_glb(document, bytes(binary))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--recipe', type=Path, default=RECIPE)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve() or args.output.exists():
        parser.error('Use a separate output that does not already exist')
    data = finish(args.source.read_bytes(), json.loads(args.recipe.read_text()))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('xb') as output:
        output.write(data)
    print(f'Staged {args.output}: {len(data)} bytes; geometry and rig retained; color/MR only')


if __name__ == '__main__':
    main()
