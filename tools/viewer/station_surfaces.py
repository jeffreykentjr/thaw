#!/usr/bin/env python3
"""Add metric panel and deck surfaces to an optional raw station GLB.

Scene ownership, locators, positions and normals stay unchanged. Triangle
corners gain spatial charts and tangent frames; this never imports Blender.
Use the raw station builder output, before a palette-collapse material pass.
"""
from __future__ import annotations
from optimize_glb_png import pack_glb, unpack_glb
from glb_report import local_matrix
from equipment_surfaces import accessor

import argparse
import copy
from io import BytesIO
from pathlib import Path
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))

SURFACES = {
    'hut shell ivory': ('panel', .6, .3),
    'hab dome teal': ('coating', .6, .3),
    'door charcoal': ('panel', .6, .3),
    'safety orange': ('panel', .6, .3),
    'tank amber': ('panel', .6, .3),
    'deck dark steel': ('deck', .4, .4),
    'hut rib pale steel': ('metal', .2, .2),
    'trim steel': ('metal', .2, .2),
    'tube pale grey': ('metal', .2, .2),
    'stack oxide red': ('metal', .2, .2),
    'dish ceramic finish': ('metal', .2, .2),
    'console_control_face': ('panel', .6, .3),
    'console_cantilever_rail': ('metal', .2, .2),
    'console_formed_shell': ('panel', .6, .3),
}
WIDTHS = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
DTYPES = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}


def maps(kind, roughness, metallic, size=256):
    """Construction relief and wear, without baked illumination."""
    v, u = (np.mgrid[:size, :size].astype(float) + .5) / size
    edge = np.minimum.reduce((u, 1 - u, v, 1 - v))
    base = np.ones((size, size))
    height = np.zeros_like(base)
    rough = np.full_like(base, roughness)
    if kind == 'panel':
        joint = np.exp(-(edge / .009)**2)
        lip = np.exp(-((edge - .016) / .007)**2)
        # Four recessed screw seats belong to the plate corners.
        screw = np.zeros_like(base)
        for x, y in ((.06, .1), (.94, .1), (.06, .9), (.94, .9)):
            radius = np.hypot((u - x) * 2, v - y)
            screw = np.maximum(screw, np.exp(-(radius / .018)**4))
        height = -.0012 * joint + .0003 * lip - .0007 * screw
        base -= .23 * joint + .10 * screw
        rough += .08 * joint - .025 * lip
    elif kind == 'deck':
        # Raised diamond treads on a steel plate; joints remain distinct.
        diagonal = np.minimum(np.abs(np.sin(2 * np.pi * (u + v))),
                              np.abs(np.sin(2 * np.pi * (u - v))))
        tread = np.clip(1 - diagonal / .18, 0, 1)**2
        joint = np.exp(-(edge / .012)**2)
        height = .0015 * tread - .001 * joint
        base -= .16 * joint
        rough -= .06 * tread
    elif kind == 'coating':
        # The dome already has physical ribs. Continuous paint application
        # lanes add response between them without inventing bolted joints.
        lane = .5 + .5 * np.cos(2 * np.pi * u)
        flow = np.sin(2 * np.pi * (20 * u + np.sin(2 * np.pi * v) / 8))
        height = .000025 * lane + .000008 * flow
        base -= .015 * lane
        rough += .045 * lane + .008 * flow
    else:
        # A restrained brushed finish supports the existing physical ribs.
        height = .000015 * np.sin(u * 2 * np.pi * 64)
        rough += .018 * np.sin(u * 2 * np.pi * 64)
    # Physical texel distances differ for the rectangular panel tile.
    tile = (.6, .3) if kind in ('panel', 'coating') else (
        (.4, .4) if kind == 'deck' else (.2, .2))
    du = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / \
        (2 * tile[0] / size)
    dv = (np.roll(height, -1, 0) - np.roll(height, 1, 0)) / \
        (2 * tile[1] / size)
    normal = np.stack((-du, -dv, np.ones_like(du)), axis=-1)
    normal /= np.linalg.norm(normal, axis=-1, keepdims=True)
    return {
        'base': np.repeat(np.clip(base[..., None] * 255, 0, 255).round().astype('u1'), 3, axis=-1),
        'normal': np.clip((normal * .5 + .5) * 255, 0, 255).round().astype('u1'),
        'orm': (np.stack((np.ones_like(base), np.clip(rough, .04, 1),
                          np.full_like(base, metallic)), axis=-1) * 255).round().astype('u1'),
    }


def finish(data, size=256):
    if len(data) > 64 * 1024 * 1024 or size not in (128, 256, 512):
        raise ValueError(
            'Station input or texture size exceeds the supported budget')
    source, old = unpack_glb(data)
    if source.get('skins') or source.get(
            'animations') or len(source.get('buffers', [])) != 1:
        raise ValueError(
            'Station surfaces require a rigid single-buffer scene')
    if source.get('images') or source.get('textures'):
        raise ValueError(
            'Use the untextured raw station before material finishing')
    if set(source.get('extensionsUsed', [])) - \
            {'KHR_lights_punctual', 'KHR_materials_emissive_strength'}:
        raise ValueError('Unsupported station extension')
    document = copy.deepcopy(source)
    binary = bytearray(old)

    def append_array(values, component, type_name):
        array = np.asarray(values,
                           dtype=DTYPES[component]).reshape(-1,
                                                            WIDTHS[type_name])
        binary.extend(b'\0' * (-len(binary) % 4))
        start = len(binary)
        binary.extend(array.tobytes())
        view = len(document['bufferViews'])
        document['bufferViews'].append(
            dict(
                buffer=0,
                byteOffset=start,
                byteLength=array.nbytes))
        item = dict(
            bufferView=view,
            componentType=component,
            count=len(array),
            type=type_name)
        if type_name == 'VEC3' and component == 5126:
            item.update(
                min=array.min(
                    axis=0).tolist(), max=array.max(
                    axis=0).tolist())
        index = len(document['accessors'])
        document['accessors'].append(item)
        return index
    transforms = {}
    owners = {}
    visiting = set()
    seen = set()

    def visit(index, parent):
        if index in visiting or index in seen:
            raise ValueError(
                'Station hierarchy is cyclic or has shared ownership')
        visiting.add(index)
        seen.add(index)
        node = source['nodes'][index]
        matrix = parent @ np.asarray(local_matrix(node)).reshape(4, 4).T
        if not np.all(np.isfinite(matrix)):
            raise ValueError('Invalid station transform')
        if 'mesh' in node:
            if node['mesh'] in transforms:
                raise ValueError(
                    'Shared station mesh instances require separate metric charts')
            transforms[node['mesh']] = matrix
            owners[node['mesh']] = node.get('name', '')
        for child in node.get('children', []):
            visit(child, matrix)
        visiting.remove(index)
    for root in source['scenes'][source.get('scene', 0)]['nodes']:
        visit(root, np.eye(4))
    count = 0
    for mesh_index, mesh in enumerate(document['meshes']):
        if mesh_index not in transforms:
            raise ValueError('Unowned station mesh')
        linear = transforms[mesh_index][:3, :3]
        for primitive in mesh['primitives']:
            if primitive.get('mode', 4) != 4 or primitive.get(
                    'targets') or primitive.get('extensions'):
                raise ValueError(
                    'Station requires ordinary rigid indexed triangles')
            material = source['materials'][primitive['material']]
            if material.get('name') not in SURFACES:
                continue
            if owners[mesh_index].startswith('communications_') and material['name'] == 'hut shell ivory':
                # The builder's communication dish shares the ivory swatch,
                # but it is a continuous ceramic surface, not a bolted plate.
                material = copy.deepcopy(material)
                material['name'] = 'dish ceramic finish'
                primitive['material'] = len(document['materials'])
                document['materials'].append(material)
            attributes = primitive['attributes']
            if set(attributes) - {'POSITION', 'NORMAL', 'TEXCOORD_0', 'TANGENT',
                                  'COLOR_0'} or not {'POSITION', 'NORMAL'} <= set(attributes):
                raise ValueError('Unsupported station attributes')
            indices = accessor(source, old, primitive['indices']).ravel()
            position = accessor(
                source, old, attributes['POSITION']).astype(float)
            normal = accessor(source, old, attributes['NORMAL']).astype(float)
            if len(indices) % 3 or indices.max() >= len(position) or not np.all(
                    np.isfinite(position)) or not np.all(np.isfinite(normal)):
                raise ValueError('Invalid station triangle arrays')
            if not np.allclose(np.linalg.norm(normal, axis=1), 1, atol=1e-4):
                raise ValueError('Station normals must be unit length')
            count += len(indices) // 3
            if count > 20000:
                raise ValueError('Station surface triangle budget exceeded')
            points = position[indices].reshape(-1, 3, 3)
            physical = points @ linear.T / 10
            face = np.cross(physical[:, 1] -
                            physical[:, 0], physical[:, 2] -
                            physical[:, 0])
            if np.any(np.linalg.norm(face, axis=1) < 1e-10):
                raise ValueError('Degenerate station triangle')
            axis = np.abs(face).argmax(axis=1)
            kind, wide, tall = SURFACES[material['name']]
            uv = np.empty((len(points), 3, 2))
            for a, pair in enumerate(((1, 2), (2, 0), (0, 1))):
                uv[axis == a] = physical[axis == a][:, :, pair] / (wide, tall)
            if mesh.get('name', '').startswith('hut shell'):
                # Authored half-shells run along X; their cross section is
                # the Y/Z semicircle. Arc charts keep seams off triangle edges.
                radius = np.hypot(points[:, :, 1], points[:, :, 2])
                arc = np.arctan2(points[:, :, 1], points[:, :, 2])
                local_face = np.cross(points[:, 1]-points[:, 0], points[:, 2]-points[:, 0])
                curved = np.abs(local_face).argmax(axis=1) != 0
                uv[curved, :, 0] = points[curved, :, 0]*np.linalg.norm(linear[:, 0])/10/wide
                uv[curved, :, 1] = arc[curved]*radius[curved]*np.linalg.norm(linear[:, 1])/10/tall
            elif 'TEXCOORD_0' in attributes:
                authored = accessor(source, old, attributes['TEXCOORD_0'])[
                    indices].reshape(-1, 3, 2).astype(float)
                chart_edges = authored[:, 1:] - authored[:, :1]
                chart_area = (chart_edges[:, 0, 0] * chart_edges[:, 1, 1]
                              - chart_edges[:, 0, 1] * chart_edges[:, 1, 0])
                if np.all(np.abs(chart_area) > 1e-12):
                    # Preserve the exporter's continuous cylinder and box
                    # charts. Match their typical physical texel scale;
                    # curved caps can have a different density from the sides.
                    metric = np.linalg.solve(
                        chart_edges, physical[:, 1:] - physical[:, :1])
                    density = np.median(
                        np.linalg.norm(
                            metric, axis=-1), axis=0)
                    uv = authored * density / (wide, tall)
            edges = points[:, 1:] - points[:, :1]
            delta = uv[:, 1:] - uv[:, :1]
            det = delta[:, 0, 0] * delta[:, 1, 1] - \
                delta[:, 0, 1] * delta[:, 1, 0]
            if not np.all(np.isfinite(uv)) or np.any(np.abs(det)<1e-12):
                raise ValueError('Station construction charts have a collapsed triangle')
            tangent = (edges[:, 0] * delta[:, 1, 1, None] -
                       edges[:, 1] * delta[:, 0, 1, None]) / det[:, None]
            bitangent = (-edges[:, 0] * delta[:, 1, 0, None] +
                         edges[:, 1] * delta[:, 0, 0, None]) / det[:, None]
            n = normal[indices].reshape(-1, 3, 3)
            t = np.repeat(tangent[:, None, :], 3, axis=1)
            t -= n * np.sum(n * t, axis=-1, keepdims=True)
            length = np.linalg.norm(t, axis=-1, keepdims=True)
            if not np.all(np.isfinite(t)) or np.any(length < 1e-10):
                raise ValueError('Degenerate station tangent')
            t /= length
            w = np.where(
                np.sum(np.cross(n, t) * bitangent[:, None, :], axis=-1) >= 0, 1., -1.)
            for name, index in list(attributes.items()):
                if name in ('TEXCOORD_0', 'TANGENT'):
                    continue
                item = source['accessors'][index]
                values = accessor(source, old, index)[indices]
                new = append_array(values, item['componentType'], item['type'])
                if item.get('normalized'):
                    document['accessors'][new]['normalized'] = True
                attributes[name] = new
            attributes['TEXCOORD_0'] = append_array(
                uv.reshape(-1, 2), 5126, 'VEC2')
            attributes['TANGENT'] = append_array(np.concatenate(
                (t, w[..., None]), axis=-1).reshape(-1, 4), 5126, 'VEC4')
            primitive['indices'] = append_array(
                np.arange(len(indices)), 5125, 'SCALAR')
    if not count:
        raise ValueError('No supported station construction materials')
    sampler = len(document.setdefault('samplers', []))
    document['samplers'].append(
        dict(
            magFilter=9729,
            minFilter=9987,
            wrapS=10497,
            wrapT=10497))
    for material in document['materials']:
        name = material.get('name')
        if name not in SURFACES:
            continue
        pbr = material['pbrMetallicRoughness']
        kind = SURFACES[name][0]
        textures = {}
        for channel, pixels in maps(kind, pbr.get(
                'roughnessFactor', 1), pbr.get('metallicFactor', 1), size).items():
            stream = BytesIO()
            Image.fromarray(pixels).save(stream, format='PNG', optimize=True)
            binary.extend(b'\0' * (-len(binary) % 4))
            start = len(binary)
            binary.extend(stream.getvalue())
            view = len(document['bufferViews'])
            document['bufferViews'].append(
                dict(
                    buffer=0,
                    byteOffset=start,
                    byteLength=len(
                        stream.getvalue())))
            image = len(document.setdefault('images', []))
            document['images'].append(
                dict(bufferView=view, mimeType='image/png'))
            texture = len(document.setdefault('textures', []))
            document['textures'].append(dict(source=image, sampler=sampler))
            textures[channel] = dict(index=texture)
        pbr.update(
            baseColorTexture=textures['base'],
            metallicRoughnessTexture=textures['orm'],
            roughnessFactor=1.,
            metallicFactor=1.)
        material['normalTexture'] = textures['normal']
    document['buffers'][0]['byteLength'] = len(binary)
    assert binary[:len(old)] == old
    for key in ('nodes', 'scenes', 'scene', 'skins', 'animations'):
        assert document.get(key) == source.get(key)
    result = pack_glb(document, bytes(binary))
    if len(result) > 128 * 1024 * 1024:
        raise ValueError('Station output exceeds the supported budget')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument(
        '--size',
        type=int,
        choices=(
            128,
            256,
            512),
        default=256)
    args = parser.parse_args()
    result = finish(args.source.read_bytes(), args.size)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(result)
    print(f'Wrote optional station construction surfaces: {args.output}')


if __name__ == '__main__':
    main()
