"""Opt-in Blender construction of attached colony support parts.

Original faces, coordinates, UVs, shade and random draws are retained. Added
rounded sockets are explicit morphology, kept within the original basal radius.
"""

from __future__ import annotations

import math


def weld_original(part):
    """Keep the default weld, rebinding only explicit authored contact points."""
    import bmesh
    references = [(mapping, role, [v.co.copy() for v in vertices])
                  for mapping in (part.attachments, part.supports)
                  for role, vertices in mapping.items()]
    bmesh.ops.remove_doubles(part.bm, verts=part.bm.verts, dist=1e-5)
    for mapping, role, coordinates in references:
        vertices = list(dict.fromkeys(v for f in part.bm.faces if part.sections[f] == role for v in f.verts))
        rebound = []
        for point in coordinates:
            vertex = min(vertices, key=lambda v:(v.co-point).length)
            if (vertex.co-point).length > 1e-5:
                raise ValueError('default weld removed an authored contact point')
            rebound.append(vertex)
        mapping[role] = rebound


def add_socket(part, role, center, radius):
    import bmesh
    part.route(role)
    sphere = bmesh.new()
    kind = role if role == 'socket_stem_canopy' else role.rsplit('_', 1)[0]
    u_segments, v_segments = getattr(part, 'socket_resolution', {}).get(kind, (16, 8))
    bmesh.ops.create_uvsphere(sphere, u_segments=u_segments, v_segments=v_segments, radius=radius)
    vertices = {v:part.bm.verts.new(v.co+center) for v in sphere.verts}
    for face in sphere.faces:
        new = part.face([vertices[v] for v in face.verts], 'stalk')
        for source, loop in zip(face.verts, new.loops):
            unit = source.co / radius
            loop[part.uv].uv = ((math.atan2(unit.y, unit.x)/math.tau) % 1,
                                 math.acos(max(-1, min(1, unit.z)))/math.pi)
    sphere.free()


def finish(part, name, offset, pods):
    import bmesh
    import bpy
    from mathutils import Vector
    from colony_support import blender_snapshot, validate

    weld_original(part)
    joint = part.pivots['basal_core']
    for role, vertices in part.supports.items():
        if role not in part.pivots:
            part.pivots[role] = sum((v.co for v in vertices), Vector()) / len(vertices)
    part.pivots['stem_canopy'] = Vector((0, 0, 0))
    add_socket(part, 'socket_stem_canopy', joint, part.socket_radius)
    part.pivots['socket_stem_canopy'] = joint.copy()
    for kind in ('buttress', 'tendril'):
        for i in range(5):
            role = f'{kind}_{i}'
            center = part.pivots[role]
            vertices = part.attachments[role]
            radius = (max((v.co-center).length for v in vertices)*1.12
                      if kind == 'tendril' else part.socket_radius*0.12)
            add_socket(part, 'socket_'+role, center, radius)
            part.pivots['socket_'+role] = center.copy()
    bmesh.ops.recalc_face_normals(part.bm, faces=part.bm.faces)
    part.bm.normal_update()
    color = part.bm.loops.layers.color.new('Color')
    for face in part.bm.faces:
        for loop in face.loops:
            shade = part.shade.get(loop.vert, 1.0)
            loop[color] = (shade, shade, shade, 1)
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    root.location = offset
    root['colony_root'] = True
    root['colony_pods'] = pods
    objects = {}
    roles = sorted(set(part.sections.values()))
    for role in roles:
        faces = [f for f in part.bm.faces if part.sections[f] == role]
        verts = list(dict.fromkeys(v for f in faces for v in f.verts))
        indices = {v:i for i,v in enumerate(verts)}
        pivot = part.pivots.get(role, Vector((0, 0, 0)))
        mesh = bpy.data.meshes.new(name+'/'+role)
        mesh.from_pydata([v.co-pivot for v in verts], [], [[indices[v] for v in f.verts] for f in faces])
        mesh.update()
        for material in part.names:
            mesh.materials.append(part.mats[material])
        uv = mesh.uv_layers.new(name='SurfaceUV')
        colors = mesh.color_attributes.new(name='Color', type='BYTE_COLOR', domain='CORNER')
        for face, poly in zip(faces, mesh.polygons):
            poly.material_index = face.material_index
            poly.use_smooth = face.smooth
            for source, index in zip(face.loops, poly.loop_indices):
                uv.data[index].uv = source[part.uv].uv
                colors.data[index].color_srgb = source[color]
        mesh.color_attributes.active_color = colors
        mesh.normals_split_custom_set_from_vertices([v.normal for v in verts])
        obj = bpy.data.objects.new(name+'/'+role, mesh)
        bpy.context.scene.collection.objects.link(obj)
        obj['colony_part'] = role
        if role in part.attachments:
            # Bind explicit authored ring/top points to real local vertices.
            # glTF may split vertices at UV/material seams, so do not export
            # Blender indices as though they were stable glTF accessor indices.
            obj['colony_attachment'] = [float(c) for v in part.attachments[role] for c in v.co-pivot]
        if role in part.supports:
            obj['colony_support'] = [float(c) for v in part.supports[role] for c in v.co-pivot]
        objects[role] = obj
    for role, obj in objects.items():
        if role.startswith(('tendril_', 'socket_tendril_')) or role == 'socket_stem_canopy':
            parent_role = 'basal_core'
        elif role.startswith(('buttress_', 'socket_buttress_')):
            parent_role = 'stem_canopy'
        else:
            parent_role = None
        obj.parent = objects[parent_role] if parent_role else root
        obj.location = part.pivots.get(role, Vector((0,0,0))) - (part.pivots[parent_role] if parent_role else Vector((0,0,0)))
    bpy.context.view_layer.update()
    validate(blender_snapshot([root]+list(objects.values())))
    part.bm.free()
    return root
