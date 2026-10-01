"""Build an original, editable Vent Ridge escarpment and a five-view review sheet.

Run with Blender 5.2 in background mode:
  blender -b -t 4 --python tools/viewer/build_vent_section.py

The asset uses authored section topology, not a terrain-height displacement.
The U-shaped rim opens toward the public Moss-to-Vent route. All source geometry
and materials in this file are original; no downloaded mesh or image is used.
"""

from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "reboot" / "art_shots" / "vent_authored_section" / "trial_asset.glb"
SOURCE = ROOT / "tools" / "viewer" / "source" / "thaw_vent_section.blend"
SHEET = ROOT / "docs" / "reboot" / "art_shots" / "vent_authored_section" / "stage"
bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, color, roughness=0.92, metallic=0.0, emission=None):
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1.0)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    if emission:
        shader.inputs["Emission Color"].default_value = (*emission, 1.0)
        shader.inputs["Emission Strength"].default_value = 0.35
    return material


ROCK = [
    mat("Basalt / charcoal 01", (0.025, 0.024, 0.023)),
    mat("Basalt / warm gray 02", (0.040, 0.035, 0.029)),
    mat("Basalt / weathered 03", (0.061, 0.049, 0.038)),
    mat("Basalt / oxidized edge 04", (0.080, 0.049, 0.029)),
    mat("Basalt / deep fracture 05", (0.012, 0.013, 0.013)),
    mat("Basalt / talus 06", (0.054, 0.043, 0.034)),
    mat("Vent / heat seam", (0.25, 0.07, 0.015), emission=(0.82, 0.20, 0.025)),
]


def make_mesh(name, verts, faces, materials, face_materials):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for material in materials:
        mesh.materials.append(material)
    for polygon, index in zip(mesh.polygons, face_materials):
        polygon.material_index = index
        polygon.use_smooth = False
    return obj


def hash01(x):
    return (math.sin(x * 127.143 + 19.718) * 43758.5453) % 1.0


def catmull(a, b, c, d, t):
    return 0.5 * ((2 * b) + (-a + c) * t + (2*a - 5*b + 4*c - d) * t*t
                  + (-a + 3*b - 3*c + d) * t*t*t)


def rim_path():
    # Opening at negative Y. The center of the rear wall is broad and high;
    # near-end shoulders sink into the ground so they have buried boundaries.
    knots = [
        (-53, -34), (-60, -11), (-66, 17), (-57, 43),
        (-34, 56), (-10, 55), (18, 45), (31, 28),
        (27, 8), (14, -4),
    ]
    points = []
    for i in range(len(knots) - 1):
        a = Vector(knots[max(i-1, 0)])
        b = Vector(knots[i])
        c = Vector(knots[i+1])
        d = Vector(knots[min(i+2, len(knots)-1)])
        for j in range(7):
            t = j / 7
            points.append(catmull(a, b, c, d, t))
    points.append(Vector(knots[-1]))
    return points


asset_collection = bpy.data.collections.new("EXPORT / Vent connected section")
bpy.context.scene.collection.children.link(asset_collection)
stage_collection = bpy.data.collections.new("STAGE / not exported")
bpy.context.scene.collection.children.link(stage_collection)

path = rim_path()
n = len(path)
section = [
    (-26.0, -3.8), (-19.0, -2.0), (-14.5, 0.0),
    (-11.0, 4.4), (-8.4, 9.6), (-5.2, 15.2),
    (-1.5, 21.0), (2.7, 18.0), (5.4, 10.6),
    (8.8, 3.7), (13.0, -1.0), (23.0, -3.6),
]
rows = len(section)
verts = []
faces = []
face_materials = []
frames = []

for i, center in enumerate(path):
    tangent = (path[min(i+1, n-1)] - path[max(0, i-1)]).normalized()
    inward = Vector((tangent.y, -tangent.x))
    center = center + tangent * (0.32 * math.sin(i * 2.4))
    frames.append((center, tangent, inward))
    longitudinal = i / (n-1)
    crest_envelope = 0.12 + 0.88 * math.sin(math.pi * longitudinal) ** 0.56
    crest_envelope *= (1.15 + 0.40*math.exp(-((longitudinal-0.29)/0.18)**2)
                       - 0.74 / (1.0+math.exp(-(longitudinal-0.61)*23.0))
                       + 0.17*math.sin(longitudinal*18.0 + 0.3))
    section_width = 1.0 + 0.24*math.sin(longitudinal*13.0 + 0.5)
    for j, (offset, elevation) in enumerate(section):
        cross_displacement = (0.65 * math.sin(i*0.83 + j*1.74)
                              + 0.28 * math.sin(i*2.13 - j*0.89))
        if j in (0, 1, 10, 11):
            cross_displacement *= 0.34
        xy = center + inward * (offset*section_width + cross_displacement)
        facet = (1.25 * math.sin(i*0.91 + j*2.1)
                 + 0.45 * math.sin(i*2.7 - j*1.2))
        z = elevation * crest_envelope + facet * (0.15 if j < 3 or j > 9 else 0.75)
        if j in (0, 11):
            z = -4.0
        verts.append((xy.x, xy.y, z))

for i in range(n-1):
    for j in range(rows-1):
        a, b = i*rows+j, (i+1)*rows+j
        c, d = a+1, b+1
        if (i+j) % 2:
            tris = ((a,b,c),(c,b,d))
        else:
            tris = ((a,b,d),(a,d,c))
        if j in (4, 5, 6, 7, 8):
            band = (i // 5 + j*3) % 7
            material = [0,1,1,2,2,3,4][band]
            if j == 7 and (i % 11) in (0,1):
                material = 4
        elif j <= 2 or j >= 9:
            material = 5 if (i+j) % 4 else 2
        else:
            material = 1
        for tri in tris:
            faces.append(tri)
            face_materials.append(material)

rim = make_mesh("Escarpment / one open rim with buried toes", verts, faces, ROCK, face_materials)


def shard(name, center, longitudinal, lateral, height, material_index, seed):
    # A low rock plate rooted in the continuous apron. These are geometric
    # extensions of the wall, not free-standing repeated cone props.
    cx, cy, cz = center
    dx, dy = longitudinal
    nx, ny = lateral
    length = 2.0 + hash01(seed)*5.5
    width = 1.2 + hash01(seed+1)*4.1
    h = height * (0.65 + hash01(seed+2)*0.7)
    p = []
    for along, across, high in [
        (-0.6,-0.6,-1.0),(0.5,-0.5,-0.8),(0.65,0.35,-0.7),
        (-0.45,0.7,-0.9),(-0.28,-0.15,h),(0.18,0.12,h*0.8),
    ]:
        p.append((cx+dx*along*length+nx*across*width,
                  cy+dy*along*length+ny*across*width,cz+high))
    q = [(0,1,4),(1,5,4),(1,2,5),(2,3,5),(3,4,5),(3,0,4)]
    return make_mesh(name, p, q, ROCK, [material_index]*len(q))


shards = []
for i in range(0, n, 2):
    if hash01(i+47) < 0.22:
        continue
    center, tangent, inward = frames[i]
    along = (tangent.x, tangent.y)
    lateral = (inward.x, inward.y)
    for side, offset in ((-1, -20.5), (1, 13.5)):
        for local in range(1 if hash01(i+16) < 0.48 else 2):
            k = i*5 + local*7 + (0 if side < 0 else 251)
            distance = offset + (hash01(k)-0.5)*5.0
            at = center + inward*distance + tangent*(hash01(k+2)-0.5)*4.0
            shards.append(shard(f"Talus / rooted {i:02d}.{side}.{local}",
                                (at.x, at.y, -0.8), along, lateral,
                                1.1 + hash01(k+5)*2.8, 5 if k % 4 else 2,k))

# Broad broken plates protrude from the face. Their backs remain buried in
# the parent escarpment, while the bevel and shear surfaces make the strata
# visible from the route without adding detached stand-alone rocks.
plates = []
for number, i in enumerate((8, 14, 22, 27, 37, 43, 50, 57)):
    center, tangent, inward = frames[i]
    width = 6.0 + hash01(i+30)*8.5
    lower = 1.5 + hash01(i+45)*3.5
    upper = lower + 7.0 + hash01(i+23)*7.0
    protrusion = 1.6 + hash01(i+7)*2.8
    def plate_vertex(along, out, z):
        at = center + tangent*along + inward*out
        return (at.x, at.y, z)
    v = [
        plate_vertex(-width*0.54,5.0,lower-1.6),
        plate_vertex(width*0.48,5.0,lower-1.5),
        plate_vertex(width*0.35,5.5,upper+1.0),
        plate_vertex(-width*0.41,5.3,upper-0.8),
        plate_vertex(-width*0.57,5.0+protrusion,lower+0.4),
        plate_vertex(width*0.36,5.0+protrusion,lower+0.2),
        plate_vertex(width*0.26,5.2+protrusion,upper-1.4),
        plate_vertex(-width*0.45,5.0+protrusion,upper-2.1),
    ]
    f = [(0,1,2),(0,2,3),(4,6,5),(4,7,6),(0,4,5),(0,5,1),
         (3,2,6),(3,6,7),(0,3,7),(0,7,4),(1,5,6),(1,6,2)]
    plates.append(make_mesh(f"Face / embedded shear plate {number:02d}",
                            v,f,ROCK,[0,0,4,4,2,2,3,3,1,1,0,0]))

# A narrow heat core cuts through a broader charcoal fracture on the rear
# inner wall. The dark flanks bury the emissive center; none is ground decal.
seam_verts = []
seam_faces = []
seam_materials = []
center, tangent, inward = frames[31]
for row, (h, exposure) in enumerate(((2.3,10.2),(6.1,8.6),(11.7,6.5),(17.6,4.6))):
    inner = center + inward*exposure + tangent*(0.75*math.sin(row*1.73))
    for offset in (-2.2,-0.28,0.28,2.0):
        xy = inner + tangent*offset
        seam_verts.append((xy.x,xy.y,h + (0.5 if offset < 0 else -0.4)*math.sin(row*2.1)))
for row in range(3):
    for band in range(3):
        a,b = row*4+band,(row+1)*4+band
        seam_faces.extend(((a,a+1,b),(a+1,b+1,b)))
        seam_materials.extend((6 if band == 1 else 4,)*2)
seam = make_mesh("Vent / fractured heat core", seam_verts,
                 seam_faces, ROCK, seam_materials)

def fissure_ribbon(name, half_width, lift, material_index):
    vertices = []
    triangles = []
    for row in range(10):
        t = row / 9
        y = 14.0 + 31.0*t
        x = -0.8 + 1.25*math.sin(t*7.8) + 0.45*math.sin(t*20.0)
        width = half_width*(0.70 + 0.30*math.sin(math.pi*t))
        vertices.extend(((x-width,y,lift),(x+width,y,lift)))
    for row in range(9):
        a = row*2
        triangles.extend(((a,a+1,a+2),(a+1,a+3,a+2)))
    return make_mesh(name,vertices,triangles,ROCK,[material_index]*len(triangles))

fissure_rim = fissure_ribbon("Vent / chipped ground fracture",2.1,0.16,4)
fissure_core = fissure_ribbon("Vent / narrow heat in fracture",0.46,0.24,6)

bpy.ops.object.select_all(action="DESELECT")
for obj in shards:
    obj.select_set(True)
bpy.context.view_layer.objects.active = shards[0]
bpy.ops.object.join()
talus = shards[0]
talus.name = "Talus / graded apron attached to rim"

# Export only source-controlled asset geometry. The staging ground and lights
# remain editable in the .blend but are excluded from the game GLB.
asset_objects = [rim, seam, talus, fissure_rim, fissure_core, *plates]
for obj in asset_objects:
    for collection in tuple(obj.users_collection):
        collection.objects.unlink(obj)
    asset_collection.objects.link(obj)

OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action="DESELECT")
for obj in asset_objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = rim
bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB",
                          use_selection=True, export_apply=True)
bpy.ops.object.select_all(action="DESELECT")

# Review stage: neutral earth, a route cut, and a scale figure. These are
# deliberately absent from the GLB so the sheet tests the section silhouette.
ground = mat("STAGE / soil", (0.32,0.32,0.285))
road = mat("STAGE / route", (0.42,0.37,0.30))
figure = mat("STAGE / scientist scale", (0.78,0.62,0.27))
bpy.ops.mesh.primitive_plane_add(size=250, location=(0,0,0))
stage_ground = bpy.context.object
stage_ground.name = "STAGE / ground"
stage_ground.data.materials.append(ground)
stage_road = make_mesh("STAGE / flush tapered approach", [
    (-7,-135,0.08),(7,-135,0.08),(5,8,0.08),(-5,8,0.08),
],[(0,1,2),(0,2,3)],[road],[0,0])
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=1,
                                     location=(0,-18,2.4))
stage_figure = bpy.context.object
stage_figure.name = "STAGE / 2 m scale figure"
stage_figure.scale = (0.68,0.68,2.0)
stage_figure.data.materials.append(figure)
for obj in (stage_ground,stage_road,stage_figure):
    for collection in tuple(obj.users_collection):
        collection.objects.unlink(obj)
    stage_collection.objects.link(obj)

world = bpy.data.worlds.new("STAGE / neutral overcast")
bpy.context.scene.world = world
world.color = (0.25,0.27,0.29)
world.use_nodes = True
world.node_tree.nodes.get("Background").inputs["Color"].default_value = (0.38,0.42,0.43,1)
world.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.85

def area_light(name, location, power, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name,data)
    stage_collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector((0,0,5))-obj.location).to_track_quat("-Z","Y").to_euler()

area_light("STAGE / broad cold key", (20,-35,110), 32000, 140)
area_light("STAGE / warm rim", (-65,40,72), 22000, 110)

camera_data = bpy.data.cameras.new("STAGE / camera")
camera = bpy.data.objects.new("STAGE / camera",camera_data)
stage_collection.objects.link(camera)
bpy.context.scene.camera = camera
camera_data.type = "ORTHO"
bpy.context.scene.render.engine = "CYCLES"
bpy.context.scene.cycles.device = "CPU"
bpy.context.scene.cycles.samples = 12
bpy.context.scene.render.resolution_x = 900
bpy.context.scene.render.resolution_y = 620
bpy.context.scene.render.resolution_percentage = 100
bpy.context.scene.render.image_settings.file_format = "PNG"
bpy.context.scene.render.film_transparent = False

SHEET.mkdir(parents=True, exist_ok=True)
views = [
    ("01_approach", (84,-120,84), (0,9,5), 155),
    ("02_low_approach", (55,-108,43), (0,14,8), 132),
    ("03_inner_face", (-3,-52,48), (0,29,8), 110),
    ("04_side_profile", (150,15,72), (0,14,7), 156),
    ("05_plan", (0,-8,180), (0,8,0), 156),
]
for name, location, aim, scale in views:
    camera.location = location
    camera.rotation_euler = (Vector(aim)-camera.location).to_track_quat("-Z","Y").to_euler()
    camera_data.ortho_scale = scale
    bpy.context.scene.render.filepath = str(SHEET / f"{name}.png")
    bpy.ops.render.render(write_still=True)

SOURCE.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE))
print(f"Wrote {OUT} ({OUT.stat().st_size} bytes), {SOURCE}, and five staged views")
