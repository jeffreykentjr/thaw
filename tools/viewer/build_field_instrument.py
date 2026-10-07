"""Author the close-view field-kit family from equipment_family.json.

Run with Blender 5, then equipment_surfaces.py on each raw GLB. Coordinates
use ten viewer units per meter. Hinge origins and the contact point are fixed
by the existing viewer. All geometry and surface charts are original to Thaw.
"""

import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from equipment_materials import COLLAR_SIDES, MATERIAL_NAMES, build_materials, validate_transfer_fit

ROOT = Path(__file__).resolve().parents[2]
RECIPE = ROOT / 'tools/viewer/materials/equipment_family.json'
TIP = Vector((-.3, .42, -1.9))
ARM = Vector((1.1, -.45, .55)).normalized()


def xyz(point):
    """Viewer Y-up coordinates to Blender Z-up coordinates."""
    x, y, z = point
    return Vector((x, -z, y))


def material(name, recipe):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*recipe['color'], 1.)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*recipe['color'], 1.)
    shader.inputs['Roughness'].default_value = recipe['roughness']
    shader.inputs['Metallic'].default_value = recipe['metallic']
    return mat


def finish(obj, name, surface, bevel=0.):
    obj.name = name
    obj.data.name = name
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
    # Thin guards need a real side wall; an oversized bevel can collapse it.
    finish(obj, name, surface, min(bevel, min(size)*.45))
    triangulate = obj.modifiers.new('formed face triangles', 'TRIANGULATE')
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=triangulate.name)
    # Project formed faces after beveling. Global packing below normalizes
    # their physical density against the continuous soft-part charts.
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.1, island_margin=.008)
    bpy.ops.object.mode_set(mode='OBJECT')
    return obj


def frame(direction):
    direction = Vector(direction).normalized()
    seed = Vector((0, 0, 1)) if abs(direction.z) < .85 else Vector((1, 0, 0))
    right = direction.cross(seed).normalized()
    return right, right.cross(direction).normalized()


def tube(name, points, radii, surface, sides=16, oval=1., recess=0.):
    """Physical-distance side chart with the seam on the inner surface.

    Caps have independent planar islands. No chart uses a swatch coordinate.
    Three shallow longitudinal recesses divide the insulated sleeve panels.
    """
    points = [Vector(p) for p in points]
    verts, faces, uvs = [], [], []
    distance = 0.
    circumference = math.tau * sum(radii) / len(radii) * math.sqrt((1 + oval*oval)/2)
    for i, (point, radius) in enumerate(zip(points, radii)):
        right, up = frame(points[min(i+1, len(points)-1)] - points[max(0, i-1)])
        if i:
            distance += (point - points[i-1]).length
        for j in range(sides+1):
            angle = math.tau*j/sides + math.pi
            inset = recess * math.exp(-((math.sin(1.5*angle))/.24)**2)
            verts.append(xyz(point + (radius-inset)*(right*math.cos(angle) + up*math.sin(angle)*oval)))
            uvs.append((j/sides*circumference, distance))
        if i:
            for j in range(sides):
                a = (i-1)*(sides+1)+j
                b = i*(sides+1)+j
                faces.append((a, b, b+1, a+1))
    faces.append(tuple(range(sides)))
    faces.append(tuple((len(points)-1)*(sides+1)+j for j in reversed(range(sides))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    chart = mesh.uv_layers.new(name='UVMap')
    for face in mesh.polygons:
        cap = face.index >= len(mesh.polygons)-2
        for loop in face.loop_indices:
            index = mesh.loops[loop].vertex_index
            if cap:
                end = 0 if face.index == len(mesh.polygons)-2 else len(points)-1
                angle = math.tau*(index % (sides+1))/sides + math.pi
                # Keep both caps away from the longitudinal chart before packing.
                chart.data[loop].uv = (circumference + 3*radii[end] + end*2,
                                      radii[end]*oval*math.sin(angle))
                chart.data[loop].uv.x += radii[end]*math.cos(angle)
            else:
                chart.data[loop].uv = uvs[index]
    return finish(obj, name, surface)


def ring(name, center, axis, radius, width, surface):
    center, axis = Vector(center), Vector(axis).normalized()
    return tube(name, [center-axis*width*.5, center+axis*width*.5],
                [radius, radius], surface, sides=24)


def hollow_collar(name, center, axis, outside, inside, width, surface):
    """Open annular throat with visible wall thickness, rather than a disk."""
    center, axis = Vector(center), Vector(axis).normalized()
    right, up = frame(axis)
    verts, faces = [], []
    for radius, offset in ((outside, -width/2), (outside, width/2),
                           (inside, width/2), (inside, -width/2)):
        for j in range(COLLAR_SIDES):
            angle = j/COLLAR_SIDES*math.tau
            verts.append(xyz(center+axis*offset+radius*(right*math.cos(angle)+up*math.sin(angle))))
    for k in range(4):
        for j in range(COLLAR_SIDES):
            faces.append((k*COLLAR_SIDES+j, ((k+1)%4)*COLLAR_SIDES+j,
                          ((k+1)%4)*COLLAR_SIDES+(j+1)%COLLAR_SIDES,
                          k*COLLAR_SIDES+(j+1)%COLLAR_SIDES))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    chart = mesh.uv_layers.new(name='UVMap')
    for face in mesh.polygons:
        k, j = divmod(face.index, COLLAR_SIDES)
        for loop, uv in zip(face.loop_indices,
                            ((j/COLLAR_SIDES*math.tau*outside, k*width),
                             (j/COLLAR_SIDES*math.tau*outside, (k+1)*width),
                             ((j+1)/COLLAR_SIDES*math.tau*outside, (k+1)*width),
                             ((j+1)/COLLAR_SIDES*math.tau*outside, k*width)), strict=True):
            chart.data[loop].uv = uv
    return finish(obj, name, surface)


def hinge(obj, point):
    """Move origin to the existing hinge without moving any geometry."""
    at = xyz(point)
    obj.data.transform(Matrix.Translation(-(at - obj.location)))
    obj.location = at
    return obj


def parent(child, to):
    bpy.context.view_layer.update()
    world = child.matrix_world.copy()
    child.parent = to
    child.matrix_parent_inverse = Matrix.Identity(4)
    child.matrix_world = world


def export(path, recipe, meters=False):
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
    # Packing all construction charts together allocates area by surface area.
    # It changes UVs only: no joining, transform baking, or hinge flattening.
    bpy.ops.object.select_all(action='DESELECT')
    for obj in meshes:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=False, margin_method='FRACTION',
                            margin=recipe['atlas']['padding_pixels']/recipe['atlas']['size'])
    bpy.ops.object.mode_set(mode='OBJECT')
    for obj in meshes:
        bpy.context.view_layer.objects.active = obj
        triangulate = obj.modifiers.new('export triangles', 'TRIANGULATE')
        bpy.ops.object.modifier_apply(modifier=triangulate.name)
    if meters:
        # Goods and station parts load in meters, unlike the helmet model.
        # Keep mesh coordinates at the surface recipe's ten units per meter.
        root = bpy.data.objects.new('meter attachment root', None)
        bpy.context.collection.objects.link(root)
        for obj in meshes:
            if obj.parent is None:
                parent(obj, root)
        root.scale = (.1, .1, .1)
        root.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB',
        use_selection=True, export_apply=True, export_animations=False,
        export_tangents=True)


def clear():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    # Names must stay exact across the two exports in the same Blender process.
    for mat in list(bpy.data.materials):
        bpy.data.materials.remove(mat)


def build(out, recipe_path=RECIPE):
    recipe = json.loads(recipe_path.read_text())
    validate_transfer_fit(recipe)
    build_materials(recipe, lambda name, values: None, (*MATERIAL_NAMES, 'station teal enamel'))
    out.mkdir(parents=True, exist_ok=True)
    clear()
    surfaces = build_materials(recipe, material)
    enamel = surfaces['insulated role enamel']
    fabric = surfaces['reinforced graphite fabric']
    rubber = surfaces['grip rubber']
    seam = surfaces['woven seam binding']
    ceramic = surfaces['ivory ceramic']
    alloy = surfaces['titanium alloy']
    sleeve = recipe['sleeve']
    tube('insulated forearm', [ARM*t for t in sleeve['stations']], sleeve['radii'],
         enamel, sides=36, oval=sleeve['oval'], recess=sleeve['longitudinal_recess'])
    right, up = frame(ARM)
    for panel in range(3):
        angle = panel*math.tau/3
        radial = right*math.cos(angle) + up*math.sin(angle)*sleeve['oval']
        points = [ARM*t + radial*(radius-sleeve['longitudinal_recess']+.003)
                  for t, radius in zip(sleeve['stations'][2:], sleeve['radii'][2:], strict=True)]
        tube(f'longitudinal panel binding {panel}', points, [.009]*len(points), seam, sides=10)
    for i, t in enumerate(sleeve['panel_boundaries']):
        radius = sleeve['radii'][sleeve['stations'].index(t)]
        tube(f'panel seam {i}', [ARM*(t-.020), ARM*(t+.020)], [radius+.008]*2,
             seam, sides=36, oval=sleeve['oval'], recess=sleeve['longitudinal_recess'])
    cuff = recipe['cuff']
    hollow_collar('sealed wrist cuff', ARM*.37, ARM, cuff['radius'], .235, cuff['width'], rubber)
    hollow_collar('cuff retention rim', ARM*.46, ARM, cuff['rim_radius'], .265, cuff['rim_width'], alloy)
    box('cuff closure strap', ARM*.40+Vector((0, .24, 0)), (.27, .08, .23), fabric, .035)
    box('wrist latch', ARM*.42+Vector((0, .285, 0)), (.18, .06, .12), ceramic, .025)
    tube('flexible wrist gusset', [ARM*t for t in (.08, .16, .24, .34, .41)],
         [.15, .18, .21, .26, .26], fabric, sides=20, oval=.9)
    # Palm stays within the established cartridge/grip envelope, but has volume
    # through its heel, knuckles, and thumb web instead of six flat box faces.
    tube('glove palm', [(.14, 0, .17), (.14, 0, .12), (.14, 0, .04), (.15, 0, -.22),
                        (.15, 0, -.46), (.16, .015, -.59), (.16, .015, -.64)],
         [.006, .075, .16, .17, .145, .07, .006], fabric, sides=20, oval=1.42)
    tube('thumb web reinforcement', [(.25, .035, -.42), (.23, .045, -.55), (.18, .03, -.61)],
         [.012, .095, .015], rubber, sides=14, oval=.75)
    for i, z in enumerate((-.02, -.23, -.43)):
        tube(f'backhand protective panel {i}', [(.245, .151, z+.085), (.245, .154, z+.045),
                                              (.245, .151, z-.045), (.245, .145, z-.085)],
             [.005, .018, .017, .004], rubber, sides=16, oval=4-i*.3)
    for i, z in enumerate((.03, -.15, -.33, -.51)):
        points = [(.16, .10, z), (-.12, .08, z-.025),
                  (-.27, -.045, z-.045), (-.16, -.17, z-.055)]
        radius = recipe['glove']['finger_radii'][i]
        base = tube(f'finger {i}', [points[0], (.08, .10, z-.006), (-.035, .095, z-.016),
                                    points[1], (-.20, .015, z-.035), points[2]],
                    [radius*.94, radius, radius*1.025, radius*1.035, radius*.98, radius*.93],
                    fabric, sides=16, oval=.9)
        tip = tube(f'finger {i} tip', [points[2], (-.245, -.11, z-.049), points[3]],
                   [radius*.93, radius*.84, radius*.68], fabric, sides=16, oval=.92)
        pad = tube(f'knuckle pad {i}', [(.015, .193, z-.008), (-.07, .191, z-.018),
                                       (-.14, .175, z-.027), (-.21, .113, z-.036)],
                   [.009, recipe['glove']['guard_thickness'], .020, .008], rubber, sides=16, oval=3.0)
        joint = ring(f'finger joint {i}', points[1], Vector(points[2])-Vector(points[0]), radius*1.055, .016, seam)
        hinge(base, points[0])
        hinge(tip, points[2])
        hinge(pad, (-.08, .155, z-.02))
        for child in (pad, joint, tip):
            parent(child, base)
    thumb = tube('opposing thumb', [(.18, .03, -.61), (.03, .18, -.67),
                                    (-.14, .22, -.52), (-.18, .13, -.38)],
                 [.115, .11, .092, .071], fabric, sides=16, oval=.9)
    hinge(thumb, (.18, .03, -.61))
    thumb_pad = tube('thumb protective panel', [(.03, .255, -.64), (-.115, .28, -.52)],
                     [.018, .015], rubber, sides=12, oval=2.8)
    parent(thumb_pad, thumb)
    export(out/'thaw_field_forearm_raw.glb', recipe)
    clear()
    surfaces = build_materials(recipe, material)
    enamel = surfaces['insulated role enamel']
    fabric = surfaces['reinforced graphite fabric']
    rubber = surfaces['grip rubber']
    seam = surfaces['woven seam binding']
    ceramic = surfaces['ivory ceramic']
    alloy = surfaces['titanium alloy']
    axis = TIP.normalized()
    at = lambda t: TIP*t
    ring('insulated hand grip', at(.20), axis, .13, .73, rubber)
    for i in range(4):
        ring(f'grip rib {i}', at(.065+i*.085), axis, .142, .025, rubber)
    ring('handle collar', at(.42), axis, .17, .105, alloy)
    ring('service shell gasket', at(.50), axis, .183, .055, rubber)
    shell = recipe['instrument']
    tube('sampling instrument body', [at(t) for t in shell['shell_stations']],
         shell['shell_radii'], ceramic, sides=24, oval=shell['shell_oval'])
    # A recessed service region and split cover establish how the shell opens.
    box('service inset', at(.67)+Vector((.205, 0, 0)), (.025, .16, .39), rubber, .012, axis)
    box('service cover', at(.67)+Vector((.221, 0, 0)), (.035, .13, .29), ceramic, .022, axis)
    for side in (-1, 1):
        tube(f'exposed frame rail {side}', [at(.47)+Vector((side*.205, -.08, 0)),
                                          at(.84)+Vector((side*.205, -.08, 0))],
             [.032, .032], alloy, sides=12)
    box('status instrument window', at(.65)+Vector((0, .178, .02)),
        (.19, .026, .25), rubber, .018, axis)
    for i in range(2):
        box(f'status indicator {i}', at(.62+i*.07)+Vector((0, .195, 0)),
            (.115, .012, .025), ceramic, .006, axis)
    hollow_collar('ceramic pressure bezel', at(.90), axis, shell['collar_radius'], .126, .105, ceramic)
    hollow_collar('contact collar', at(.96), axis, .151, shell['throat_radius'], .095, alloy)
    hollow_collar('sample throat liner', at(.965), axis, shell['throat_radius'], .060, .11, rubber)
    # Two shoes protect a recessed throat. Their midpoint retains VM_TIP.
    for side in (-1, 1):
        box(f'contact jaw {side}', TIP+Vector((side*.13, 0, 0)),
            (.068, .12, .19), alloy, .022, axis)
    hollow_collar('central sample contact', TIP, axis, .056, .045, .075, ceramic)
    export(out/'thaw_field_instrument_raw.glb', recipe)
    build_sample(out, recipe)
    build_station_interface(out, recipe)


def build_sample(out, recipe):
    """Preserve the cargo vessel's meter envelope, origin and upright axis."""
    clear()
    surfaces = build_materials(recipe, material)
    ceramic, alloy = surfaces['ivory ceramic'], surfaces['titanium alloy']
    rubber, seam = surfaces['grip rubber'], surfaces['woven seam binding']
    sample = recipe['sample']
    radius = sample['body_radius_m']*10
    cap = sample['cap_radius_m']*10
    half_length = sample['length_m']*5
    depth = sample['cap_depth_m']*10
    axis = Vector((0, 1, 0))
    ring('sealed specimen vessel', (0, 0, 0), axis, radius,
         sample['body_length_m']*10, ceramic)
    for sign, label in ((1, 'upper'), (-1, 'lower')):
        bevel = min(depth*.20, .045)
        stations = [half_length-depth, half_length-depth+bevel,
                    half_length-bevel, half_length]
        rim = min(cap*.30, .06)
        tube(f'{label} pressure cap', [axis*sign*t for t in stations],
             [cap-rim, cap, cap, cap-rim], alloy, sides=32)
        ring(f'{label} seal gasket', axis*sign*(half_length-depth), axis,
             min(radius+.01, cap), min(depth*.15, .06), rubber)
    # Keep the existing webbing and latch envelope. The socket checks include
    # the latch's corners, not merely the vessel's circular pressure cap.
    webbing_depth = min(.20, sample['webbing_front_m']*10)
    box('retaining webbing', (0, 0, -sample['webbing_front_m']*10+webbing_depth/2),
        (sample['webbing_width_m']*10, sample['webbing_length_m']*10, webbing_depth), seam, .06)
    latch_depth = min(.18, sample['latch_front_m']*10)
    latch_height = min(.50, sample['body_length_m']*2.5)
    latch_y = min(.60, sample['body_length_m']*5-latch_height/2)
    box('pressure latch', (0, latch_y, -sample['latch_front_m']*10+latch_depth/2),
        (sample['latch_width_m']*10, latch_height, latch_depth), alloy, .04)
    export(out/'thaw_cargo_vessel_raw.glb', recipe, meters=True)


def build_station_interface(out, recipe):
    """Two open transfer sockets, facing +Z, with independently named parts."""
    clear()
    names = ('ivory ceramic', 'titanium alloy', 'grip rubber', 'station teal enamel')
    surfaces = build_materials(recipe, material, names)
    ceramic, alloy = surfaces['ivory ceramic'], surfaces['titanium alloy']
    rubber, teal = surfaces['grip rubber'], surfaces['station teal enamel']
    station = recipe['station_interface']
    depth = station['socket_depth_m']*10
    radius = station['socket_radius_m']*10
    outside = station['socket_outer_radius_m']*10
    housing = station['housing_radius_m']*10
    wall = outside-radius
    axis = Vector((0, 0, 1))
    # The panel sits behind both sockets. Front faces and seated vessels remain
    # accessible without intersecting a sealed decorative front plate.
    box('station transfer panel', (0, 0, -depth-.30),
        (station['panel_width_m']*10, station['panel_height_m']*10, .60), ceramic, .12)
    for sign, label in ((-1, 'input'), (1, 'output')):
        center = Vector((sign*station['port_spacing_m']*5, 0, 0))
        hollow_collar(f'{label} socket liner', center-axis*depth/2, axis,
                      radius+wall*.90, radius, depth, rubber)
        hollow_collar(f'{label} socket pressure rim', center, axis,
                      outside, radius, min(.12, depth*.10), alloy)
        hollow_collar(f'{label} socket housing', center-axis*(depth*.70), axis,
                      housing, radius+wall*.80, depth*.55, teal)
        # Upper input bar and split output bars are physical registration marks.
        for offset in ((0,) if label == 'input' else (-.24, .24)):
            box(f'{label} port marker {offset}', center+Vector((offset, outside+.23, -depth-.005)),
                (.28, .09, .08), teal, .025)
    export(out/'thaw_station_interface_raw.glb', recipe, meters=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT/'target/art/equipment_family/raw')
    parser.add_argument('--recipe', type=Path, default=RECIPE)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    build(args.output, args.recipe)
