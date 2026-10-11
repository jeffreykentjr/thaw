#!/usr/bin/env python3
"""Refine existing optional station coatings without changing scene geometry.

Use a finished rigid station GLB. Existing construction maps, physical charts,
materials and binary data are retained. Selected owned parts receive private
material bindings with shallow coating relief and restrained roughness wear.
"""
from __future__ import annotations

import argparse
import copy
from io import BytesIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
from PIL import Image

from glb_report import local_matrix
from optimize_glb_png import pack_glb, unpack_glb

INPUT_CAP = 16 * 1024 * 1024
OUTPUT_CAP = 24 * 1024 * 1024
PREFIX = 'field finish: '
TARGETS = {'habitat_Sphere': {'hab dome teal': 'paint'},
           'habitat_Cylinder.001': {'hut shell ivory': 'paint'}}
for _bay in range(4):
    TARGETS[f'service_bay_{_bay}_Cube.001'] = {
        'hut shell ivory': 'paint', 'door charcoal': 'paint', 'trim steel': 'metal'}
    TARGETS[f'service_bay_{_bay}_Cube.007'] = {
        'hab dome teal': 'paint', 'door charcoal': 'paint', 'trim steel': 'metal'}
    TARGETS[f'service_bay_{_bay}_Cube.002'] = {'trim steel': 'metal'}
    for _rail in range(2):
        TARGETS[f'service_bay_{_bay}_console_rail_{_rail}'] = {
            'console_cantilever_rail': 'metal'}


def referenced(items, index):
    if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < len(items):
        raise ValueError('Invalid station construction reference')
    return items[index]


def integer(value, minimum=0):
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError('Invalid station construction byte layout')
    return value


def frame_accessor(document, binary, index, field, buffer_length):
    """Read selected dense frames only after checking their declared footprint."""
    item = referenced(document['accessors'], index)
    view = referenced(document['bufferViews'], item['bufferView'])
    component = integer(item['componentType'])
    dtypes = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2',
              5125: '<u4', 5126: '<f4'}
    widths = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    normalized = item.get('normalized', False)
    if component not in dtypes or item['type'] not in widths or 'sparse' in item \
            or not isinstance(normalized, bool) \
            or normalized and component not in (5120, 5121, 5122, 5123):
        raise ValueError('Unsupported target accessor descriptor')
    if field == 'indices':
        valid = item['type'] == 'SCALAR' and component in (5121, 5123, 5125) \
            and not normalized and 'byteStride' not in view
    elif field == 'TEXCOORD_0':
        valid = item['type'] == 'VEC2' and (
            component == 5126 and not normalized or component in (5121, 5123) and normalized)
    elif field in ('POSITION', 'NORMAL', 'TANGENT'):
        valid = item['type'] == ('VEC4' if field == 'TANGENT' else 'VEC3') \
            and component == 5126 and not normalized
    else:
        valid = True
    if not valid:
        raise ValueError('Unsupported target accessor representation')
    if integer(view['buffer']) != 0:
        raise ValueError('Target frames require dense embedded accessors')
    count = integer(item['count'], 1)
    start = integer(view.get('byteOffset', 0))
    length = integer(view['byteLength'], 1)
    offset = integer(item.get('byteOffset', 0))
    dtype = np.dtype(dtypes[component])
    width = widths[item['type']]
    element = width * dtype.itemsize
    stride = integer(view.get('byteStride', element), 1)
    if start + length > buffer_length or start + length > len(binary) \
            or offset + (count-1)*stride + element > length \
            or offset % dtype.itemsize or (start+offset) % dtype.itemsize \
            or stride < element or stride % dtype.itemsize:
        raise ValueError('Target accessor exceeds its declared buffer view or alignment')
    if field != 'indices' and (offset % 4 or (start+offset) % 4 or stride % 4 \
            or 'byteStride' in view and not 4 <= stride <= 252):
        raise ValueError('Invalid target vertex alignment or stride')
    values = np.ndarray((count, width), dtype=dtype, buffer=binary,
                        offset=start+offset, strides=(stride, dtype.itemsize)).copy()
    if normalized:
        values = values.astype(float) / np.iinfo(dtype).max
        if dtype.kind == 'i':
            values = np.maximum(values, -1)
    return values


def refine(base, normal, orm, kind):
    """Compose periodic physical finish; color remains a neutral multiplier.

    Recess wear follows the existing construction albedo. It does not introduce
    dirt on clean plate interiors or a baked light direction. Grain affects
    reflection and micrometer-scale relief, never visible albedo speckles.
    """
    if kind not in ('paint', 'metal'):
        raise ValueError('Unsupported station finish')
    if any(a.dtype != np.uint8 or a.ndim != 3 or a.shape[2] != 3
           for a in (base, normal, orm)) or not base.shape == normal.shape == orm.shape:
        raise ValueError('Finish requires matching RGB construction maps')
    size = base.shape[0]
    if base.shape[1] != size or size not in (128, 256, 512):
        raise ValueError('Construction maps must be square and budgeted')
    v, u = (np.mgrid[:size, :size].astype(float) + .5) / size
    application = .5 + .5 * np.cos(2*np.pi*(u + .12*np.sin(2*np.pi*v)))
    grain = np.cos(2*np.pi*13*u) * np.cos(2*np.pi*17*v)
    # The source already defines recessed seats and panel boundaries. Their
    # coating is slightly duller than the surrounding regularly handled lips.
    recess = np.clip((1 - base.mean(axis=-1)/255 - .03)/.20, 0, 1)
    if kind == 'paint':
        height = .000025 * application + .000020 * grain
        rough_delta = .055*application + .014*grain + .035*recess
        gain = 1 - .006*application - .012*recess
        tile = (.6, .3)
    else:
        brush = np.cos(2*np.pi*32*u)
        height = .000010*brush
        rough_delta = .020*application + .012*brush + .025*recess
        gain = 1 - .003*application - .006*recess
        tile = (.2, .2)
    slope_u = (np.roll(height, -1, 1)-np.roll(height, 1, 1))/(2*tile[0]/size)
    slope_v = (np.roll(height, -1, 0)-np.roll(height, 1, 0))/(2*tile[1]/size)
    n = normal.astype(float)/255*2 - 1
    if np.any(n[..., 2] <= .1) or np.any(np.abs(np.linalg.norm(n, axis=-1)-1) > .03):
        raise ValueError('Construction normals require a finite forward tangent frame')
    # Add height derivatives in the original tangent frame, retaining relief.
    n = np.stack((n[..., 0]/n[..., 2]-slope_u,
                  n[..., 1]/n[..., 2]-slope_v, np.ones_like(slope_u)), axis=-1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    result_orm = orm.copy()
    result_orm[..., 1] = np.round(np.clip(orm[..., 1]/255+rough_delta, .04, 1)*255).astype('u1')
    return {'base': np.round(base*gain[..., None]).astype('u1'),
            'normal': np.round((n*.5+.5)*255).astype('u1'), 'orm': result_orm}


def _finish(data):
    if len(data) > INPUT_CAP:
        raise ValueError('Station finish input exceeds budget')
    source, old = unpack_glb(data)
    if source.get('skins') or source.get('animations') or len(source.get('buffers', [])) != 1 \
            or source['buffers'][0].get('uri'):
        raise ValueError('Station finish requires a rigid embedded single-buffer scene')
    if set(source.get('extensionsUsed', [])) - {
            'KHR_lights_punctual', 'KHR_materials_emissive_strength'}:
        raise ValueError('Unsupported station extension')
    if any(m.get('name', '').startswith(PREFIX) for m in source.get('materials', [])):
        raise ValueError('Station already has field finish bindings')
    buffer_length = integer(source['buffers'][0]['byteLength'], 1)
    if not 0 <= len(old)-buffer_length <= 3:
        raise ValueError('Invalid embedded station buffer length')
    owners, mesh_owners, seen = {}, {}, set()

    def visit(index, parent):
        if index in seen:
            raise ValueError('Station hierarchy has cyclic or shared ownership')
        seen.add(index)
        node = referenced(source['nodes'], index)
        if 'matrix' in node and any(key in node for key in ('translation', 'rotation', 'scale')):
            raise ValueError('Station node cannot combine a matrix with TRS')
        matrix = parent @ np.asarray(local_matrix(node)).reshape(4, 4).T
        if not np.all(np.isfinite(matrix)) or not np.allclose(matrix[3], [0, 0, 0, 1]) \
                or abs(np.linalg.det(matrix[:3, :3])) < 1e-10:
            raise ValueError('Station requires finite invertible affine transforms')
        name = node.get('name', '')
        if name in TARGETS:
            if name in owners or 'mesh' not in node:
                raise ValueError('Missing or duplicated target mesh owner')
            owners[name] = node['mesh']
        if 'mesh' in node:
            referenced(source['meshes'], node['mesh'])
            if node['mesh'] in mesh_owners:
                raise ValueError('Station mesh instances cannot share finish ownership')
            mesh_owners[node['mesh']] = name
        for child in node.get('children', []):
            visit(child, matrix)

    for index in referenced(source['scenes'], source.get('scene', 0))['nodes']:
        visit(index, np.eye(4))
    if set(owners) != set(TARGETS):
        raise ValueError('Missing visible habitat or service hardware owner')
    # Material bindings live on meshes, including instances outside the active scene.
    for mesh_index in set(owners.values()):
        if sum('mesh' in node and node['mesh'] == mesh_index for node in source['nodes']) != 1:
            raise ValueError('Station mesh instances cannot share finish ownership')
    document, binary = copy.deepcopy(source), bytearray(old)
    bindings = {}

    def decode(info):
        if set(info) != {'index'}:
            raise ValueError('Construction texture must use its unchanged primary chart')
        texture = referenced(source['textures'], info['index'])
        if set(texture) - {'source', 'sampler'}:
            raise ValueError('Unsupported construction texture binding')
        sampler = referenced(source.get('samplers', []), texture['sampler'])
        if sampler.get('wrapS', 10497) != 10497 or sampler.get('wrapT', 10497) != 10497:
            raise ValueError('Construction charts require repeat sampling')
        image = referenced(source['images'], texture['source'])
        if set(image) - {'bufferView', 'mimeType', 'name'} or image.get('mimeType') != 'image/png':
            raise ValueError('Construction maps must be embedded PNG images')
        view = referenced(source['bufferViews'], image['bufferView'])
        if integer(view['buffer']) != 0 or 'byteStride' in view:
            raise ValueError('Invalid embedded construction image view')
        start = integer(view.get('byteOffset', 0))
        length = integer(view['byteLength'], 1)
        if start+length > buffer_length:
            raise ValueError('Construction image exceeds embedded buffer')
        with Image.open(BytesIO(old[start:start+length])) as image_data:
            if image_data.size not in ((128, 128), (256, 256), (512, 512)) or image_data.mode != 'RGB':
                raise ValueError('Construction image exceeds supported RGB budget')
            return np.asarray(image_data).copy(), texture['sampler']

    def bind(index, kind):
        key = (index, kind)
        if key in bindings:
            return bindings[key]
        material = copy.deepcopy(source['materials'][index])
        if set(material) - {'name', 'doubleSided', 'pbrMetallicRoughness', 'normalTexture'}:
            raise ValueError('Selected coating must be ordinary opaque PBR')
        pbr = material['pbrMetallicRoughness']
        pigment = np.asarray(pbr.get('baseColorFactor', []), dtype=float)
        if pigment.shape != (4,) or not np.all(np.isfinite(pigment)) \
                or np.any(pigment < 0) or np.any(pigment > 1) or pigment[3] != 1:
            raise ValueError('Selected coating must retain an opaque finite pigment')
        if set(pbr) != {'baseColorFactor', 'roughnessFactor', 'metallicFactor',
                       'baseColorTexture', 'metallicRoughnessTexture'} \
                or pbr['roughnessFactor'] != 1 or pbr['metallicFactor'] != 1:
            raise ValueError('Selected coating requires existing absolute construction maps')
        channels, samplers = {}, {}
        for channel, info in (('base', pbr['baseColorTexture']),
                              ('normal', material['normalTexture']),
                              ('orm', pbr['metallicRoughnessTexture'])):
            channels[channel], samplers[channel] = decode(info)
        for channel, pixels in refine(**channels, kind=kind).items():
            stream = BytesIO()
            Image.fromarray(pixels).save(stream, format='PNG', optimize=True)
            encoded = stream.getvalue()
            binary.extend(b'\0' * (-len(binary) % 4))
            start = len(binary)
            binary.extend(encoded)
            view = len(document['bufferViews'])
            document['bufferViews'].append({'buffer': 0, 'byteOffset': start, 'byteLength': len(encoded)})
            image = len(document['images'])
            document['images'].append({'bufferView': view, 'mimeType': 'image/png'})
            texture = len(document['textures'])
            document['textures'].append({'source': image, 'sampler': samplers[channel]})
            info = {'index': texture}
            if channel == 'normal':
                material['normalTexture'] = info
            else:
                pbr['baseColorTexture' if channel == 'base' else 'metallicRoughnessTexture'] = info
        material['name'] = PREFIX + material['name']
        bindings[key] = len(document['materials'])
        document['materials'].append(material)
        return bindings[key]

    triangles = 0
    for name, mesh_index in owners.items():
        found = set()
        for primitive in document['meshes'][mesh_index]['primitives']:
            material_index = primitive['material']
            material_name = referenced(source['materials'], material_index).get('name')
            if material_name not in TARGETS[name]:
                raise ValueError('Target hardware has incompatible material roles')
            found.add(material_name)
            attributes = primitive['attributes']
            if primitive.get('mode', 4) != 4 or primitive.get('targets') or primitive.get('extensions') \
                    or not {'POSITION', 'NORMAL', 'TEXCOORD_0', 'TANGENT'} <= set(attributes):
                raise ValueError('Finish requires existing rigid charted triangle frames')
            ids = frame_accessor(source, old, primitive['indices'], 'indices', buffer_length)[:, 0]
            frames = {field: frame_accessor(source, old, index, field, buffer_length)
                      for field, index in attributes.items()}
            position = frames['POSITION']
            if len(ids) % 3 or ids.max() >= len(position) or ids.max() == np.iinfo(ids.dtype).max:
                raise ValueError('Invalid indexed target triangles')
            triangles += len(ids)//3
            if triangles > 20000:
                raise ValueError('Target construction triangle budget exceeded')
            if any(len(values) != len(position) or not np.all(np.isfinite(values))
                   for values in frames.values()):
                raise ValueError('Invalid target construction frame')
            n = frames['NORMAL']
            t = frames['TANGENT']
            p = position[ids].reshape(-1, 3, 3)
            uv = frames['TEXCOORD_0'][ids].reshape(-1, 3, 2)
            delta = uv[:, 1:]-uv[:, :1]
            if np.any(np.linalg.norm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]), axis=1) < 1e-10) \
                    or np.any(np.abs(delta[:, 0, 0]*delta[:, 1, 1]-delta[:, 0, 1]*delta[:, 1, 0]) < 1e-12):
                raise ValueError('Target geometry or construction chart has a collapsed triangle')
            if not np.allclose(np.linalg.norm(n, axis=1), 1, atol=1e-4) \
                    or not np.allclose(np.linalg.norm(t[:, :3], axis=1), 1, atol=1e-4) \
                    or not np.allclose(np.sum(n*t[:, :3], axis=1), 0, atol=1e-4) \
                    or not np.all(np.abs(t[:, 3]) == 1):
                raise ValueError('Invalid orthonormal target tangent frame')
            primitive['material'] = bind(material_index, TARGETS[name][material_name])
        if not found:
            raise ValueError('Empty station finish target')
    document['buffers'][0]['byteLength'] = len(binary)
    result = pack_glb(document, bytes(binary))
    if len(result) > OUTPUT_CAP:
        raise ValueError('Station finish output exceeds budget')
    return result


def finish(data):
    try:
        return _finish(data)
    except (KeyError, IndexError, TypeError, OverflowError, BufferError) as error:
        raise ValueError('Malformed station finish input') from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error('Output must be a fresh optional candidate')
    if args.source.stat().st_size > INPUT_CAP:
        parser.error('Station finish input exceeds budget')
    result = finish(args.source.read_bytes())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('xb') as stream:
        stream.write(result)
    print(f'Wrote optional field hardware finish: {args.out} ({len(result)} bytes)')


if __name__ == '__main__':
    main()
