"""Author the close-view forearm, glove and sampling instrument.

Run with Blender 5, then apply procedural_surfaces.py to the two raw GLBs.
Coordinates use the viewer's ten-units-per-meter convention. The instrument's
contact point matches ego.VM_TIP. All geometry is original to Thaw.
"""

import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[2]
TIP = Vector((-.3, .42, -1.9))
ARM = Vector((1.1, -.45, .55)).normalized()


def xyz(point):
    """Viewer Y-up coordinates to Blender Z-up coordinates."""
    x, y, z = point
    return Vector((x, -z, y))


def material(name, color, rough=.7, metal=0.):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1.)
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metal
    return mat


def finish(obj, name, surface, bevel=0.):
    obj.name = name
    obj.data.materials.append(surface)
    if bevel:
        edge = obj.modifiers.new('formed edges', 'BEVEL')
        edge.width, edge.segments = bevel, 3
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=edge.name)
    for face in obj.data.polygons:
        face.use_smooth = len(face.vertices) <= 4
    if bevel:
        normal = obj.modifiers.new('panel normals', 'WEIGHTED_NORMAL')
        normal.keep_sharp = True
        bpy.ops.object.modifier_apply(modifier=normal.name)
    return obj


def box(name, center, size, surface, bevel=.025, axis=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=xyz(center))
    obj = bpy.context.object
    obj.dimensions = (size[0], size[2], size[1])
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if axis is not None:
        obj.rotation_mode = 'QUATERNION'
        obj.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(xyz(axis).normalized())
    return finish(obj, name, surface, bevel)


def tube(name, points, radii, surface, sides=16, oval=1.):
    """Continuous charts around a loft, with a single longitudinal seam."""
    points = [Vector(p) for p in points]
    verts, faces, uvs = [], [], []
    distance = 0.
    for i, (point, radius) in enumerate(zip(points, radii)):
        direction = (points[min(i+1, len(points)-1)] - points[max(0, i-1)]).normalized()
        seed = Vector((0, 0, 1)) if abs(direction.z) < .85 else Vector((1, 0, 0))
        right = direction.cross(seed).normalized()
        up = right.cross(direction).normalized()
        if i:
            distance += (point - points[i-1]).length
        for j in range(sides+1):
            angle = math.tau*j/sides
            verts.append(xyz(point + radius*(right*math.cos(angle) + up*math.sin(angle)*oval)))
            uvs.append((j/sides*2, distance*1.5))
        if i:
            for j in range(sides):
                a = (i-1)*(sides+1)+j
                b = i*(sides+1)+j
                faces.append((a, b, b+1, a+1))
    # Close both ends. Their separate planar islands are projected below.
    faces.append(tuple(range(sides)))
    faces.append(tuple((len(points)-1)*(sides+1)+j for j in reversed(range(sides))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    chart = mesh.uv_layers.new(name='UVMap')
    for face in mesh.polygons:
        for loop in face.loop_indices:
            index = mesh.loops[loop].vertex_index
            if face.index >= len(mesh.polygons)-2:
                angle = math.tau*(index % (sides+1))/sides
                chart.data[loop].uv = (.5+.48*math.cos(angle), .5+.48*math.sin(angle))
            else:
                chart.data[loop].uv = uvs[index]
    return finish(obj, name, surface)


def ring(name, center, axis, radius, width, surface):
    center, axis = Vector(center), Vector(axis).normalized()
    return tube(name, [center-axis*width*.5, center+axis*width*.5],
                [radius, radius], surface, sides=24)


def hinge(obj, point):
    """Move the object's origin to `point` (viewer coordinates) without
    moving its geometry, so it turns about that point."""
    at = xyz(point)
    obj.data.transform(Matrix.Translation(-(at - obj.location)))
    obj.location = at
    return obj


def parent(child, to):
    """Parent `child` to `to`, keeping it where it is in the world."""
    bpy.context.view_layer.update()
    world = child.matrix_world.copy()
    child.parent = to
    child.matrix_parent_inverse = Matrix.Identity(4)
    child.matrix_world = world


def export(path):
    # Project the formed boxes and end caps while retaining loft charts.
    for obj in list(bpy.context.scene.objects):
        if obj.type != 'MESH':
            continue
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        if not obj.data.uv_layers:
            obj.data.uv_layers.new(name='UVMap')
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=1.1, island_margin=.015)
            bpy.ops.object.mode_set(mode='OBJECT')
        triangulate = obj.modifiers.new('export triangles', 'TRIANGULATE')
        bpy.ops.object.modifier_apply(modifier=triangulate.name)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB',
        use_selection=True, export_apply=True, export_animations=False,
        export_tangents=True)


def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)


def build(out):
    out.mkdir(parents=True, exist_ok=True)
    clear()
    enamel = material('insulated role enamel', (.72, .75, .04), .82)
    fabric = material('reinforced graphite fabric', (.075, .095, .10), .89)
    rubber = material('grip rubber', (.022, .030, .033), .92)
    seam = material('woven seam binding', (.22, .25, .25), .88)
    ceramic = material('ivory ceramic', (.69, .66, .59), .48)
    alloy = material('titanium alloy', (.22, .23, .22), .46, .72)
    # Insulated panels taper to the sealed wrist. Shallow ribs are large
    # enough to survive mipmapping; the shared weave supplies fine detail.
    ts = [.35, .48, .8, 1.2, 1.65, 2.1, 2.55, 3.1, 3.65]
    tube('insulated forearm', [ARM*t for t in ts],
         [.33, .36, .38, .405, .43, .45, .47, .47, .45], enamel, sides=24, oval=.93)
    for i, t in enumerate((.75, 1.25, 1.8, 2.4, 3.05)):
        ring(f'panel seam {i}', ARM*t, ARM, .385+.03*t, .023, seam)
    ring('sealed wrist cuff', ARM*.37, ARM, .385, .22, rubber)
    ring('cuff retention rim', ARM*.49, ARM, .395, .065, alloy)
    box('wrist latch', ARM*.47+Vector((0, .30, 0)), (.22, .075, .15), ceramic, .03)
    # A formed palm and four jointed fingers curl around the instrument
    # grip. Each finger is two segments: the proximal one hinges at the
    # knuckle and carries its knuckle pad and joint seam, the distal one
    # hinges at the middle joint. The viewer curls them about the viewer's
    # Z axis from these grip shapes (ego::FINGER_* in thaw-viewer), so the
    # objects keep their origins at the hinges and no rotation of their own.
    box('glove palm', (.13, 0, -.22), (.49, .34, .78), fabric, .12)
    box('backhand protective panel', (.17, .19, -.21), (.40, .09, .59), rubber, .045)
    for i, z in enumerate((.03, -.15, -.33, -.51)):
        points = [( .16, .10, z), (-.12, .08, z-.025),
                  (-.27, -.045, z-.045), (-.16, -.17, z-.055)]
        base = tube(f'finger {i}', points[:3], [.09, .095, .085], fabric, sides=12)
        tip = tube(f'finger {i} tip', points[2:], [.085, .065], fabric, sides=12)
        pad = box(f'knuckle pad {i}', (-.08, .155, z-.02), (.16, .07, .13), rubber, .026)
        joint = ring(f'finger joint {i}', points[1], Vector(points[2])-Vector(points[0]), .10, .022, seam)
        hinge(base, points[0])
        hinge(tip, points[2])
        for child in (pad, joint, tip):
            parent(child, base)
    thumb = tube('opposing thumb', [(.18, .03, -.61), (.03, .18, -.67),
                                    (-.14, .22, -.52), (-.18, .13, -.38)],
                 [.12, .115, .10, .075], fabric, sides=14)
    hinge(thumb, (.18, .03, -.61))
    export(out/'thaw_field_forearm_raw.glb')
    clear()
    axis = TIP.normalized()
    at = lambda t: TIP*t
    ring('insulated hand grip', at(.20), axis, .13, .73, rubber)
    for i in range(5):
        ring(f'grip rib {i}', at(.05+i*.075), axis, .144, .035, rubber)
    ring('handle collar', at(.42), axis, .17, .105, alloy)
    box('sampling instrument body', at(.67), (.48, .30, .75), ceramic, .09, axis)
    box('service inset', at(.66)+Vector((.245, 0, 0)), (.025, .19, .48), rubber, .012, axis)
    for side in (-1, 1):
        tube(f'exposed frame rail {side}', [at(.47)+Vector((side*.225, -.10, 0)),
                                          at(.9)+Vector((side*.225, -.10, 0))],
             [.044, .044], alloy, sides=12)
    box('status instrument window', at(.68)+Vector((0, .155, .02)),
        (.23, .032, .23), rubber, .025, axis)
    for i in range(3):
        box(f'status indicator {i}', at(.62+i*.06)+Vector((0, .176, 0)),
            (.15, .012, .025), ceramic, .006, axis)
    ring('ceramic pressure bezel', at(.92), axis, .225, .14, ceramic)
    ring('contact collar', at(.98), axis, .165, .09, alloy)
    for side in (-1, 1):
        box(f'contact jaw {side}', TIP+Vector((side*.16, 0, 0)),
            (.075, .15, .25), alloy, .025, axis)
    ring('central sample contact', TIP, axis, .068, .10, ceramic)
    export(out/'thaw_field_instrument_raw.glb')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'target/art/field_instrument')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    build(args.output)
