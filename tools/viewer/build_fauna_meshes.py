"""Build the authored grazer mesh used by the viewer.

Run with Blender 5.2 or newer:
  blender --background --python tools/viewer/build_fauna_meshes.py

The accepted stalker and leviathan are built separately. Their old procedural
forms can be exported for historical comparison with --legacy-stalker or
--legacy-leviathan. The default build never overwrites either accepted GLB.
Grazer geometry and materials are source-authored here. Coordinates are Y-up.
"""

from pathlib import Path
import math
import sys

import bpy
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "thaw-viewer" / "assets" / "mesh"
PREVIEW = ROOT / "docs" / "reboot" / "art_shots"
OUT.mkdir(parents=True, exist_ok=True)
PREVIEW.mkdir(parents=True, exist_ok=True)


def point(p):
    return (p[0], p[2], p[1])


def material(name, rgb, metallic=0.0, roughness=0.76, glow=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if glow:
        bsdf.inputs["Emission Color"].default_value = (*rgb, 1.0)
        bsdf.inputs["Emission Strength"].default_value = glow
    return m


SHELL = material("deep midnight shell", (0.08, 0.14, 0.20), 0.22)
PLATE = material("deep slate pectoral membrane", (0.14, 0.24, 0.29), 0.12, 0.68)
EDGE = material("glacial carapace edges", (0.47, 0.67, 0.68), 0.18)
BELLY = material("pale mineral underside", (0.27, 0.36, 0.35))
LEVIATHAN_DORSAL = material("weathered teal dorsal mantle", (0.19, 0.33, 0.34), 0.11, 0.65)
LUMEN = material("cyan bioluminescence", (0.08, 0.93, 0.89), glow=3.2)
EYE = material("amber sensory organs", (1.0, 0.36, 0.08), glow=3.8)
GRAZER_EDGE = material("sea-glass grazer saddle", (0.30, 0.68, 0.82), 0.05)
STALKER = material("dark hematite stalker", (0.34, 0.12, 0.16), 0.08)
STALKER_EDGE = material("scarlet claw tips", (0.85, 0.24, 0.21), 0.04)
GRAZER_HIDE = material("dark grazer hide", (0.11, 0.085, 0.075), 0.0, 0.87)
GRAZER_SCUTE = material("weathered sage grazer carapace", (0.075, 0.22, 0.21), 0.03, 0.84)
GRAZER_SEAM = material("pale sage scute lip", (0.24, 0.38, 0.31), 0.0, 0.78)
GRAZER_HORN = material("weathered horn", (0.58, 0.46, 0.30), 0.0, 0.79)
GRAZER_FACE = material("dark grazer face", (0.08, 0.12, 0.11), 0.0, 0.82)
STALKER_LIGHT = material("hot rust hunting marks", (1.0, 0.42, 0.24), 0.0, 0.53, 0.85)
LEVIATHAN_LIGHT = material("glacier white warning ridges", (0.75, 0.90, 0.87), 0.13, 0.49)


def clear():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)


def mesh(name, verts, faces, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata([point(v) for v in verts], [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def join_by_material():
    """Keep the exported scene to one mesh node per material for WebGL2."""
    groups = {}
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            groups.setdefault(obj.data.materials[0].name, []).append(obj)
    bpy.ops.object.select_all(action="DESELECT")
    for key in sorted(groups):
        objects = sorted(groups[key], key=lambda obj: obj.name)
        bpy.ops.object.select_all(action="DESELECT")
        for obj in objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        if len(objects) > 1:
            bpy.ops.object.join()
    bpy.ops.object.select_all(action="DESELECT")


def export(name):
    join_by_material()
    objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    # Coarse mesh-to-mesh color drift breaks up perfectly uniform expanses
    # without a texture fetch or a repeated photographic noise pattern.
    # Keep emissive eye and gill colors stable so gameplay cues stay legible.
    for obj in objects:
        if name in ("leviathan", "grazer"):
            scale = 0.84 if name == "leviathan" else 0.72
            inverse = obj.matrix_world.inverted()
            for vert in obj.data.vertices:
                vert.co = inverse @ ((obj.matrix_world @ vert.co) * scale)
        colors = obj.data.color_attributes.new(
            name="Skin variation", type="FLOAT_COLOR", domain="CORNER")
        for poly in obj.data.polygons:
            mat_name = obj.data.materials[poly.material_index].name
            for loop_index in poly.loop_indices:
                p = obj.data.vertices[obj.data.loops[loop_index].vertex_index].co
                field = math.sin(p.x*0.22 + math.sin(p.z*0.19))*0.55
                field += math.sin(p.z*0.41 - p.y*0.23)*0.28
                field += math.sin(p.x*0.83 + p.z*0.71)*0.17
                level = 0.92 + 0.075*field
                if "emission" in mat_name or "eye" in mat_name or "luminous" in mat_name:
                    level = 1.0
                colors.data[loop_index].color = (
                    min(level*1.012,1.0), level,
                    min(level*0.987,1.0), 1.0)
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.export_scene.gltf(
        filepath=str(OUT / f"thaw_{name}.glb"), export_format="GLB",
        use_selection=True, export_apply=True, export_materials="EXPORT",
        export_vertex_color="ACTIVE",
    )
    print(f"Exported {name}: {len(objects)} material meshes")


def _catmull(a, b, c, d, t):
    return 0.5 * ((2 * b) + (-a + c) * t
                  + (2*a - 5*b + 4*c - d) * t*t
                  + (-a + 3*b - 3*c + d) * t*t*t)


def _sample_rows(rows, count=4):
    out = []
    for i in range(len(rows)-1):
        p, a = rows[max(0, i-1)], rows[i]
        b, q = rows[i+1], rows[min(len(rows)-1, i+2)]
        for j in range(count):
            t = j/count
            out.append(tuple(_catmull(p[k], a[k], b[k], q[k], t)
                             for k in range(len(a))))
    return out + [rows[-1]]


def organic_loft(name, rings, base, dorsal=None, underside=None, sides=24):
    """One smoothly shaded animal volume with integral dorsal color."""
    rings = _sample_rows(rings, 4)
    verts = []
    for z, width, high, thick in rings:
        for j in range(sides):
            a = math.tau*j/sides
            verts.append((width*math.cos(a), high+thick*math.sin(a), z))
    faces = []
    materials = []
    for i in range(len(rings)-1):
        for j in range(sides):
            a=i*sides+j
            b=i*sides+(j+1)%sides
            c=(i+1)*sides+(j+1)%sides
            d=(i+1)*sides+j
            faces.append((a,b,c,d))
            sy = math.sin(math.tau*(j+0.5)/sides)
            materials.append(1 if dorsal and sy>0.53 else
                             2 if underside and sy< -0.62 else 0)
    faces.extend((tuple(reversed(range(sides))),
                  tuple((len(rings)-1)*sides+j for j in range(sides))))
    materials.extend((0,0))
    obj = mesh(name, verts, faces, base)
    if dorsal:
        obj.data.materials.append(dorsal)
    if underside:
        obj.data.materials.append(underside)
    for poly, index in zip(obj.data.polygons, materials):
        poly.material_index = index
        poly.use_smooth = True
    return obj


def tube_path(name, path, radii, mat, sides=10):
    """Continuous taper for flexible limbs, fins, gills, and tails."""
    rows = _sample_rows([(*p, r) for p,r in zip(path,radii)], 4)
    verts = []
    for i,(x,y,z,radius) in enumerate(rows):
        direction = Vector(rows[min(i+1,len(rows)-1)][:3])-Vector(
            rows[max(i-1,0)][:3])
        direction.normalize()
        first = direction.cross(Vector((0,1,0)))
        if first.length < 0.05:
            first = direction.cross(Vector((1,0,0)))
        first.normalize()
        second = direction.cross(first).normalized()
        for j in range(sides):
            angle=math.tau*j/sides
            v=Vector((x,y,z))+radius*(first*math.cos(angle)+second*math.sin(angle))
            verts.append(tuple(v))
    faces = []
    for i in range(len(rows)-1):
        for j in range(sides):
            k=(j+1)%sides
            faces.append((i*sides+j,i*sides+k,(i+1)*sides+k,(i+1)*sides+j))
    faces.extend((tuple(reversed(range(sides))),
                  tuple((len(rows)-1)*sides+j for j in range(sides))))
    obj=mesh(name,verts,faces,mat)
    for poly in obj.data.polygons:
        poly.use_smooth=True
    return obj


def smooth_orb(name, at, size, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,
                                         location=point(at))
    obj=bpy.context.object
    obj.name=name
    obj.scale=point(size)
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth=True
    return obj


def wing_surface(name, side, spans, top, bottom, ribs=8):
    """Closed swept membrane with camber rather than paper-thin polygons."""
    spans=_sample_rows(spans,3)
    verts=[]
    for x,y,front,rear,depth in spans:
        for lower in (False,True):
            for j in range(ribs+1):
                t=j/ribs
                z=front+(rear-front)*t
                camber=math.sin(math.pi*t)*depth*(0.40 if not lower else -0.32)
                verts.append((side*x,y+camber+(-depth*0.32 if lower else 0),z))
    stride=2*(ribs+1)
    faces=[]
    indices=[]
    for s in range(len(spans)-1):
        for layer in (0,1):
            for j in range(ribs):
                a=s*stride+layer*(ribs+1)+j
                b=(s+1)*stride+layer*(ribs+1)+j
                faces.append((a,b,b+1,a+1) if not layer else (a+1,b+1,b,a))
                indices.append(layer)
        for j in (0,ribs):
            a=s*stride+j
            b=(s+1)*stride+j
            faces.append((a,a+ribs+1,b+ribs+1,b))
            indices.append(0)
    obj=mesh(name,verts,faces,top)
    obj.data.materials.append(bottom)
    for poly,index in zip(obj.data.polygons,indices):
        poly.material_index=index
        poly.use_smooth=True
    return obj


def leviathan_v3():
    clear()
    # A single manta-like torso and pair of lift surfaces replace the
    # disconnected triangular armor of the original visual pass.
    organic_loft("continuous thorax",[
        (-30,0.25,8.6,0.3),(-26,2.2,8.7,1.7),(-21,5.2,9.0,3.0),
        (-13,8.0,9.4,4.0),(-3,9.2,9.6,4.4),(9,7.4,9.2,3.8),
        (20,3.6,8.2,2.4),(28,0.45,7.3,0.5),
    ],SHELL,LEVIATHAN_DORSAL,BELLY)
    spans=[(6.6,10.7,-22,20,2.4),(11.0,11.0,-24,22,2.0),
           (17.5,11.9,-22,25,1.5),(23.0,12.7,-17,22,0.9),
           (29.5,13.1,-12,10,0.3)]
    for side in (-1,1):
        wing_surface(f"continuous pectoral wing {side}",side,spans,PLATE,SHELL)
        tube_path(f"luminous leading cartilage {side}",[
            (side*8,11.0,-22),(side*17,12.1,-22),
            (side*25.5,13.1,-15),(side*29.5,13.2,-11),
        ],[0.36,0.34,0.21,0.03],EDGE,8)
        for z in (-10, 3, 15):
            tube_path(f"pectoral cartilage rib {side} {z}",[
                (side*8.5,11.25,z),
                (side*17.5,12.4,z+2.0),
                (side*25.0,13.45,z+1.0),
            ],[0.26,0.20,0.025],GRAZER_EDGE,8)
        for z in (-16,-10,-4,2):
            tube_path(f"ventral filtering gill {side} {z}",[
                (side*6.2,8.4,z),(side*7,7.9,z+1.5),
                (side*7.5,7.2,z+2.4),
            ],[0.18,0.22,0.025],LUMEN,7)
        smooth_orb(f"deep eye socket {side}",
                   (side*4.15,10.55,-24.25),(1.08,0.72,1.18),SHELL)
        smooth_orb(f"amber eye lens {side}",
                   (side*4.72,10.75,-24.5),(0.72,0.45,0.75),EYE)
        tube_path(f"jaw palp {side}",[
            (side*2.9,6.7,-27),(side*3.8,5.6,-30),
            (side*5.2,4.7,-31.5),
        ],[0.30,0.17,0.025],BELLY,8)
    for z,width in [(-12,2.8),(-4,3.5),(5,3.5),(13,2.7)]:
        smooth_orb(f"low armored dorsal saddle {z}",
                   (0,13.0,z),(width,0.55,3.3),PLATE)
        tube_path(f"transverse photophore {z}",[
            (-width*0.65,13.65,z-0.9),(0,13.9,z-1.2),
            (width*0.65,13.65,z-0.9),
        ],[0.08,0.15,0.08],LUMEN,6)
    tube_path("flexible tail peduncle",[
        (0,7.4,24),(0,6.7,33),(0,6.4,42),
    ],[2.0,1.0,0.48],SHELL,14)
    for side in (-1,1):
        wing_surface(f"tail fluke {side}",side,[
            (0,6.5,39,44,0.7),(4.2,6.9,39,48,0.55),
            (10.5,7.7,41,52,0.18),
        ],EDGE,PLATE,5)
    export("leviathan")


def grazer_scute(z, width, depth, crown):
    """A thick, curved overlapping plate following the barrel's dorsal arc."""
    count = 20
    verts = []
    for tier in range(3):
        for j in range(count):
            a = math.tau * j / count
            x = width * math.cos(a)
            local_z = depth * math.sin(a)
            inset = (0.0, 0.17, 0.43)[tier]
            x *= 1.0 - inset
            local_z *= 1.0 - inset
            y = crown + (0.0, 0.22, 0.48)[tier] - 0.24 * (x / width) ** 2
            y += 0.045 * math.sin(a * 5 + z)
            verts.append((x, y, z + local_z))
    verts.append((0, crown + 0.54, z))
    faces = []
    for tier in range(2):
        for j in range(count):
            k = (j + 1) % count
            faces.append((tier * count + j, tier * count + k,
                          (tier + 1) * count + k, (tier + 1) * count + j))
    for j in range(count):
        faces.append((2 * count + j, 2 * count + (j + 1) % count,
                      3 * count))
    obj = mesh(f"overlapping dorsal scute {z}", verts, faces, GRAZER_SCUTE)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    tube_path(f"worn scute rim {z}", [
        (-width * 0.91, crown - 0.12, z - depth * 0.15),
        (-width * 0.54, crown + 0.18, z - depth * 0.80),
        (0, crown + 0.25, z - depth),
        (width * 0.54, crown + 0.18, z - depth * 0.80),
        (width * 0.91, crown - 0.12, z - depth * 0.15),
    ], [0.09, 0.12, 0.13, 0.12, 0.09], GRAZER_SEAM, 7)


def grazer_v4():
    clear()
    # Low, heavy browsing body. The earlier paired white sails consumed most
    # of the play-sized silhouette and looked like folded paper in Moss.
    organic_loft("continuous broad grazer trunk", [
        (-9.5, 0.25, 4.0, 0.25), (-7.5, 2.4, 4.2, 1.6),
        (-4.0, 3.75, 4.4, 2.3), (0.0, 4.0, 4.3, 2.55),
        (4.5, 3.55, 4.05, 2.25), (8.5, 2.2, 3.9, 1.55),
        (10.7, 0.24, 3.7, 0.20),
    ], GRAZER_HIDE, GRAZER_HIDE, BELLY, 28)
    for z, width, depth, crown in [
        (-5.9, 2.65, 1.80, 6.28), (-3.2, 3.35, 1.91, 6.67),
        (-0.25, 3.68, 2.02, 6.88), (2.9, 3.55, 1.98, 6.70),
        (5.9, 2.92, 1.79, 6.16), (8.2, 1.88, 1.46, 5.38),
    ]:
        grazer_scute(z, width, depth, crown)
    tube_path("arched browsing neck", [
        (0, 4.7, -7.3), (0, 5.1, -9.6),
        (0, 5.4, -11.5), (0, 5.0, -13.1),
    ], [1.55, 1.48, 1.15, 0.90], GRAZER_HIDE, 16)
    organic_loft("broad wedge-shaped browsing head", [
        (-17.0, 0.70, 4.75, 0.43), (-15.4, 1.12, 5.10, 0.70),
        (-13.2, 1.65, 5.48, 1.06), (-11.2, 1.23, 5.75, 0.88),
        (-10.4, 0.22, 5.60, 0.20),
    ], GRAZER_FACE, GRAZER_HIDE, BELLY, 20)
    smooth_orb("split blunt browsing beak", (0, 4.39, -16.5),
               (1.20, 0.45, 0.71), GRAZER_SEAM)
    for side in (-1,1):
        for z in (-5.4, 5.7):
            knee_z = z + (-0.45 if z < 0 else 0.75)
            tube_path(f"formed upper leg {side} {z}", [
                (side * 2.60, 3.88, z), (side * 3.55, 2.57, knee_z),
                (side * 3.93, 1.37, knee_z + 0.45),
            ], [0.88, 0.74, 0.48], GRAZER_HIDE, 14)
            tube_path(f"angled lower leg {side} {z}", [
                (side * 3.93, 1.37, knee_z + 0.45),
                (side * 4.35, 0.60, knee_z - 0.25),
                (side * 4.43, 0.37, knee_z - 0.71),
            ], [0.51, 0.43, 0.38], GRAZER_FACE, 12)
            for split in (-0.35, 0.35):
                smooth_orb(f"split ivory hoof {side} {z} {split}",
                           (side * 4.50 + split, 0.28, knee_z - 1.0),
                           (0.42, 0.26, 0.74), GRAZER_SEAM)
        # The horns frame the face rather than filling the scene with sails.
        tube_path(f"outward curled browsing horn {side}", [
            (side * 1.15, 6.13, -12.2), (side * 1.85, 6.96, -13.2),
            (side * 2.69, 7.52, -14.5), (side * 2.80, 7.28, -16.0),
            (side * 2.33, 7.05, -17.0),
        ], [0.39, 0.40, 0.30, 0.19, 0.025], GRAZER_HORN, 12)
        smooth_orb(f"black eye socket {side}",
                   (side * 1.22, 5.73, -14.04),
                   (0.40, 0.35, 0.51), GRAZER_FACE)
        smooth_orb(f"bright amber grazer eye {side}",
                   (side * 1.45, 5.77, -14.14),
                   (0.25, 0.23, 0.29), EYE)
        tube_path(f"flank protective ridge {side}", [
            (side * 2.27, 6.20, -6.8), (side * 3.21, 6.26, -2.0),
            (side * 3.38, 5.93, 3.1), (side * 2.45, 5.40, 7.2),
        ], [0.12, 0.17, 0.13, 0.025], GRAZER_SEAM, 8)
    tube_path("short flexible tail", [
        (0, 3.70, 9.9), (0, 3.38, 11.1),
        (0.35, 2.92, 12.2),
    ], [0.62, 0.41, 0.06], GRAZER_HIDE, 12)
    export("grazer")


def stalker_v3():
    clear()
    organic_loft("low muscled hunter trunk",[
        (-12,0.18,3.55,0.2),(-9,1.9,3.9,1.38),(-4,2.85,4.15,1.92),
        (3,2.7,4.1,1.75),(9,1.9,3.8,1.35),(12.5,0.25,3.4,0.3),
    ],STALKER,SHELL,STALKER,20)
    smooth_orb("broad hunting shoulder",(0,4.6,-6.5),
               (2.6,1.48,3.1),STALKER)
    tube_path("arched armored neck",[
        (0,4.3,-8.4),(0,4.8,-10.8),(0,4.2,-12.6),
    ],[1.8,1.37,0.88],STALKER,14)
    smooth_orb("long predator head",(0,3.95,-13.2),
               (1.42,0.82,2.7),SHELL)
    smooth_orb("jaw and chin",(0,3.2,-14.8),
               (1.1,0.38,1.45),STALKER_LIGHT)
    for side in (-1,1):
        for z,forward in ((-6.5,True),(5.4,False)):
            knee_z=z-2.2 if forward else z+2.7
            tube_path(f"muscled upper leg {side} {z}",[
                (side*2.3,3.6,z),(side*3.6,2.7,z-0.2),
                (side*4.6,1.9,knee_z),
            ],[0.75,0.59,0.43],STALKER,12)
            tube_path(f"grounded lower leg {side} {z}",[
                (side*4.6,1.9,knee_z),
                (side*5.1,0.48,knee_z-1.1),
                (side*5.5,0.31,knee_z-2),
            ],[0.46,0.29,0.23],SHELL,10)
            for spread in (-0.46,0.46):
                tube_path(f"recurved hooked toe {side} {z} {spread}",[
                    (side*5.5+spread,0.4,knee_z-1.9),
                    (side*5.75+spread,0.27,knee_z-2.8),
                    (side*5.55+spread,0.52,knee_z-3.5),
                ],[0.23,0.17,0.025],STALKER_LIGHT,8)
        tube_path(f"forward grasping sickle {side}",[
            (side*2.2,4.2,-10.3),(side*3.4,3.4,-12.5),
            (side*4.7,2.8,-14.7),(side*4.0,3.2,-16.7),
        ],[0.62,0.46,0.24,0.025],STALKER_EDGE,10)
        smooth_orb(f"amber sensory eye {side}",
                   (side*1.15,4.27,-14.5),(0.4,0.26,0.5),EYE)
        tube_path(f"long dorsal warning line {side}",[
            (side*0.8,5.47,-8),(side*1.65,5.77,-3),
            (side*1.68,5.62,4.5),(side*0.72,4.9,9),
        ],[0.20,0.31,0.25,0.025],STALKER_LIGHT,8)
    tube_path("whip tail",[
        (0,3.5,11),(0,3.8,15),(0.6,4.1,20),(1.3,4.4,24),
    ],[1.1,0.55,0.29,0.04],SHELL,10)
    for z in (-4.5,0.5,5):
        smooth_orb(f"low dorsal scute {z}",
                   (0,5.82,z),(1.05,0.31,1.45),SHELL)
    export("stalker")


GRAZER_ONLY = "--grazer-only" in sys.argv
LEGACY_STALKER = "--legacy-stalker" in sys.argv
LEGACY_LEVIATHAN = "--legacy-leviathan" in sys.argv
if GRAZER_ONLY and (LEGACY_STALKER or LEGACY_LEVIATHAN):
    raise SystemExit("--grazer-only cannot be combined with legacy exports")
if LEGACY_LEVIATHAN:
    leviathan_v3()
grazer_v4()
if LEGACY_STALKER:
    stalker_v3()

if not LEGACY_LEVIATHAN:
    print(f"Grazer mesh: {OUT / 'thaw_grazer.glb'}; legacy stalker: {LEGACY_STALKER}")
    raise SystemExit(0)

# Clay-and-material review at the same azimuth as the playable camera.
clear()
bpy.ops.import_scene.gltf(filepath=str(OUT / "thaw_leviathan.glb"))
bpy.ops.mesh.primitive_plane_add(size=85, location=(0, 0, 0))
floor = bpy.context.object
floor.data.materials.append(material("preview frozen ground", (0.23, 0.31, 0.37)))
bpy.ops.object.camera_add(location=point((-75, 58, 83)))
camera = bpy.context.object
camera.rotation_euler = (Vector(point((0, 7, 2))) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 86
bpy.context.scene.camera = camera
bpy.ops.object.light_add(type="AREA", location=point((-25, 52, 10)))
lamp = bpy.context.object
lamp.data.energy = 7000
lamp.data.shape = "DISK"
lamp.data.size = 32
lamp.rotation_euler = (Vector((0, 0, 0)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.world.use_nodes = True
bpy.context.scene.world.node_tree.nodes.get("Background").inputs["Color"].default_value = (0.33, 0.43, 0.50, 1)
bpy.context.scene.render.engine = "BLENDER_EEVEE"
bpy.context.scene.render.resolution_x = 1024
bpy.context.scene.render.resolution_y = 1024
bpy.context.scene.render.resolution_percentage = 100
bpy.context.scene.render.filepath = str(PREVIEW / "thaw_leviathan_preview.png")
bpy.ops.render.render(write_still=True)

# One contact sheet at comparable follow-view scale catches material and
# silhouette regressions before the real replay captures below are inspected.
clear()
for name, offset in (("leviathan", -41), ("grazer", 13), ("stalker", 42)):
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(OUT / f"thaw_{name}.glb"))
    for obj in set(bpy.context.scene.objects) - before:
        if obj.parent is None:
            obj.location.x += offset
bpy.ops.mesh.primitive_plane_add(size=150, location=(0, 0, -0.08))
floor = bpy.context.object
floor.data.materials.append(material("studio icy ground", (0.19, 0.28, 0.35)))
bpy.ops.object.camera_add(location=point((-48, 85, 125)))
camera = bpy.context.object
camera.rotation_euler = (Vector(point((0, 5, 0))) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 122
bpy.context.scene.camera = camera
bpy.ops.object.light_add(type="AREA", location=point((-48, 70, 20)))
lamp = bpy.context.object
lamp.data.energy = 11000
lamp.data.shape = "DISK"
lamp.data.size = 45
lamp.rotation_euler = (Vector((0, 0, 0)) - lamp.location).to_track_quat("-Z", "Y").to_euler()
bpy.context.scene.render.resolution_x = 1600
bpy.context.scene.render.resolution_y = 1000
bpy.context.scene.render.filepath = str(PREVIEW / "thaw_fauna_studio.png")
bpy.ops.render.render(write_still=True)
print(f"Fauna meshes and review render: {OUT}")
