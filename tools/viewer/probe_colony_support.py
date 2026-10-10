#!/usr/bin/env python3
"""Validate attached colony parts in the actual exported Scene0.

Support metadata uses Blender local Z-up coordinates. Meshes and transforms
use glTF Y-up coordinates. This checks real indexed surfaces and attachment
sockets before an installed-terrain placement consumer uses those points.
It does not approve terrain contact, composition or rendered appearance.
"""

import argparse
import copy
import json
from pathlib import Path

import numpy as np

from colony_support import actual_attachment, surface_vertices, validate
from probe_tool_grip import scene_nodes


def exported_snapshot(path):
    """Resolve Scene0, including every primitive and actual parent transform."""
    nodes = scene_nodes(path, scene_index=0)
    by_index = {node['node']: node for node in nodes}
    records = []
    for node in nodes:
        if not isinstance(node['name'], str) or not node['name']:
            raise ValueError('supported colony objects require names')
        extras = node['extras']
        if not isinstance(extras, dict):
            raise ValueError('supported colony extras must be an object')
        record = {key: node[key] for key in ('name', 'matrix', 'vertices', 'faces')}
        record['parent'] = (by_index[node['parent']]['name']
                            if node['parent'] is not None else None)
        record['root'] = extras.get('colony_root', False)
        if type(record['root']) is not bool:
            raise ValueError('colony_root must be a boolean')
        if record['root']:
            if record['faces']:
                raise ValueError('colony roots cannot hide unowned mesh surfaces')
            record['pods'] = extras.get('colony_pods')
        record['part'] = extras.get('colony_part')
        for source, target in [('colony_attachment', 'attachment'), ('colony_support', 'support')]:
            value = extras.get(source, [])
            if (not isinstance(value, list) or len(value) % 3
                    or any(type(v) not in (int, float) for v in value)):
                raise ValueError('authored colony points require numeric XYZ triples')
            local = np.asarray(value, dtype=float).reshape(-1, 3)
            if not np.isfinite(local).all():
                raise ValueError('authored colony points must be finite')
            # Blender's glTF exporter converts mesh local coordinates, while
            # object extras retain their original Blender coordinate basis.
            record[target] = local[:, [0, 2, 1]].tolist()
            for point in record[target]:
                point[2] = -point[2]
        records.append(record)
    # glTF splits a socket's geometric vertices at UV and material seams.
    # Closed-surface validation must count the actual geometric edges rather
    # than regard identical exported positions as holes. Only exact aliases
    # on referenced socket faces are joined in this temporary validation copy.
    checked = copy.deepcopy(records)
    for record in checked:
        if not str(record['part']).startswith('socket_'):
            continue
        aliases = {}
        for face in record['faces']:
            for k, index in enumerate(face):
                coordinate = tuple(record['vertices'][index])
                face[k] = aliases.setdefault(coordinate, index)
    validate(checked)
    return records


def probe(path):
    records = exported_snapshot(path)
    roots = [record for record in records if record['root']]
    report = []
    for root in roots:
        parts = [record for record in records if record['name'].startswith(root['name'] + '/')]
        vertices = np.concatenate([surface_vertices(record) @ np.asarray(record['matrix'])[:3, :3].T
                                   + np.asarray(record['matrix'])[:3, 3] for record in parts])
        support = {record['part']: actual_attachment(record, 'support').tolist()
                   for record in parts if record['support']}
        report.append({'name': root['name'], 'parts': len(parts),
                       'triangles': sum(len(record['faces']) for record in parts),
                       'world_bounds': [vertices.min(axis=0).tolist(), vertices.max(axis=0).tolist()],
                       'authored_support_world': support})
    return {'scene': 0, 'bushes': report,
            'limits': 'Exported geometry and authored attachments only; installed terrain, placement and visual acceptance remain open.'}, records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('glb', type=Path)
    parser.add_argument('--snapshot', type=Path, help='write complete immutable surface records to a new file')
    args = parser.parse_args()
    try:
        report, records = probe(args.glb)
        if args.snapshot is not None:
            with args.snapshot.open('x') as stream:
                json.dump(records, stream, allow_nan=False)
                stream.write('\n')
        print(json.dumps(report, indent=2, allow_nan=False))
    except (ValueError, OSError, KeyError, IndexError, TypeError) as error:
        parser.exit(1, f'colony export rejected: {error}\n')


if __name__ == '__main__':
    main()
