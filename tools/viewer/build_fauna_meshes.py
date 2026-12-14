"""Build the palette grazer for the older rig and surface examples.

For the current viewer mesh use build_trellis_grazer.py.

Run with Blender 5.2 or newer:
  blender --background --python tools/viewer/build_fauna_meshes.py -- \
      --grazer-only --out target/art

The grazer then goes through the family restyle (palette atlas, scale chart,
baked occlusion multiplied into the corner colors painted here) and the
offline quadruped rig:
  .venv/bin/python tools/viewer/restyle_family.py tools/viewer/families/pbr.json \
      --out target/art/restyled --only thaw_grazer
  cp target/art/restyled/mesh/thaw_grazer.glb tools/viewer/rigs/source/
  .venv/bin/python tools/viewer/rig_quadruped.py \
      tools/viewer/rigs/source/thaw_grazer.glb NEW_OUTPUT.glb \
      --profile tools/viewer/rigs/grazer.json
Without --out the raw mesh is written to target/art.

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
OUT = ROOT / "target" / "art"
if "--out" in sys.argv:
    OUT = Path(sys.argv[sys.argv.index("--out") + 1]).resolve()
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
GRAZER_HIDE = material("dark grazer hide", (0.30, 0.215, 0.16), 0.0, 0.87)
GRAZER_SCUTE = material("weathered sage grazer carapace", (0.11, 0.29, 0.27), 0.03, 0.70)
GRAZER_SEAM = material("pale sage scute lip", (0.24, 0.38, 0.31), 0.0, 0.78)
GRAZER_HORN = material("weathered horn", (0.58, 0.46, 0.30), 0.0, 0.79)
GRAZER_FACE = material("dark grazer face", (0.10, 0.13, 0.12), 0.0, 0.82)
STALKER_LIGHT = material("hot rust hunting marks", (1.0, 0.42, 0.24), 0.0, 0.53, 0.85)
LEVIATHAN_LIGHT = material("glacier white warning ridges", (0.75, 0.90, 0.87), 0.13, 0.49)


PAINT = "Skin variation"


def paint(obj, tone):
    """Paint corner colors from `tone(x, y, z, vertex) -> rgb` in authoring
    axes. The restyle multiplies them into the baked occlusion (COLOR_0).
    Tones are given as display values and stored linear, as glTF expects:
    a tone of 0.5 renders about half as bright as the swatch."""
    colors = obj.data.color_attributes.get(PAINT) or obj.data.color_attributes.new(
        name=PAINT, type="FLOAT_COLOR", domain="CORNER")
    basis = obj.matrix_basis
    for loop in obj.data.loops:
        p = basis @ obj.data.vertices[loop.vertex_index].co
        rgb = tone(p.x, p.z, p.y, loop.vertex_index)
        colors.data[loop.index].color = (
            *(min(max(c, 0.0), 1.0) ** 2.2 for c in rgb), 1.0)
    return obj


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


# The grazer's palette cells, in the order `materials/grazer_surfaces.json`
# names them. The restyle lays the atlas out in material slot order.
GRAZER_SLOTS = (GRAZER_SEAM, EYE, GRAZER_HORN, GRAZER_FACE, BELLY,
                GRAZER_SCUTE, GRAZER_HIDE)


def join_in_slot_order(order):
    """One mesh whose material slots follow `order`."""
    objects = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    data = bpy.context.view_layer.objects.active.data
    names = [m.name for m in order]
    slot = [names.index(m.name) for m in data.materials]
    indices = [slot[poly.material_index] for poly in data.polygons]
    data.materials.clear()
    for m in order:
        data.materials.append(m)
    for poly, index in zip(data.polygons, indices):
        poly.material_index = index


def export(name):
    join_by_material()
    if name == "grazer":
        join_in_slot_order(GRAZER_SLOTS)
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
        colors = obj.data.color_attributes.get(PAINT)
        painted = colors is not None
        if not painted:
            colors = obj.data.color_attributes.new(
                name=PAINT, type="FLOAT_COLOR", domain="CORNER")
        obj.data.color_attributes.active_color = colors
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
                prior = colors.data[loop_index].color if painted else (1, 1, 1)
                colors.data[loop_index].color = (
                    prior[0]*min(level*1.012,1.0), prior[1]*level,
                    prior[2]*min(level*0.987,1.0), 1.0)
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


def tube_path(name, path, radii, mat, sides=10, samples=4, ripple=None):
    """Continuous taper for flexible limbs, fins, gills, and tails.

    `ripple` maps the fraction along the tube to a radius factor, for skin
    folds and horn growth rings; it needs `samples` high enough to carry it.
    """
    rows = _sample_rows([(*p, r) for p,r in zip(path,radii)], samples)
    if ripple:
        rows = [(*row[:3], row[3]*ripple(i/(len(rows)-1)))
                for i, row in enumerate(rows)]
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


def smooth_orb(name, at, size, mat, segments=20, rings=10):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,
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


GRAZER_TRUNK = [
    # z, half width, spine height, half depth. The head is at -z.
    (-9.6, 0.40, 4.30, 0.40), (-8.2, 2.60, 4.45, 1.90),
    (-5.4, 4.15, 4.58, 2.78), (-1.5, 4.20, 4.25, 2.60),
    (2.5, 4.35, 4.12, 2.66), (5.8, 4.10, 4.22, 2.52),
    (8.6, 2.50, 4.00, 1.70), (10.7, 0.30, 3.70, 0.25),
]


def _smooth(lo, hi, v):
    t = min(max((v - lo) / (hi - lo), 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def _mix(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def _trunk_at(z):
    """Half width, spine height and half depth of the trunk at z."""
    rows = _trunk_at.rows
    if z <= rows[0][0]:
        return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            return tuple(a[k] + (b[k] - a[k]) * t for k in (1, 2, 3))
    return rows[-1][1:]


_trunk_at.rows = _sample_rows(GRAZER_TRUNK, 8)


def _trunk_top(x, z):
    width, high, thick = _trunk_at(z)
    return high + thick * math.sqrt(max(1.0 - (x / width) ** 2, 0.0))


def _trunk_fold(z, sy):
    """Depth of the skin folds behind the shoulder and ahead of the haunch,
    on the flank and belly only: the back is under the plates."""
    flank = 1.0 - _smooth(0.05, 0.60, sy)
    folds = (math.exp(-((z + 2.9) / 0.42) ** 2)
             + 0.7 * math.exp(-((z + 1.6) / 0.36) ** 2)
             + 0.8 * math.exp(-((z - 3.3) / 0.40) ** 2)
             + math.exp(-((z - 4.4) / 0.42) ** 2))
    return flank * min(folds, 1.0)


def _hide_tone(x, y, z):
    """Dark slate along the back, warm dust on the legs and lower flank, with
    broad blotches. The hide swatch is the dusty tone; paint only darkens."""
    rise = _smooth(0.4, 5.4, y)
    tone = _mix((1.0, 0.90, 0.74), (0.76, 0.70, 0.68), _smooth(0.0, 0.5, rise))
    tone = _mix(tone, (0.52, 0.52, 0.60), _smooth(0.5, 1.0, rise))
    blotch = (math.sin(x * 1.9 + 1.4 * math.sin(z * 1.3))
              * math.sin(z * 1.7 + y * 1.1))
    fine = math.sin(z * 4.3 + x * 3.1) * math.sin(y * 3.7 - z * 1.9)
    level = 1.0 - 0.26 * _smooth(0.10, 0.8, blotch) + 0.06 * fine
    return tuple(c * level for c in tone)


def grazer_trunk():
    """The barrel: a shoulder hump, a sagging belly and creased flanks."""
    sides = 26
    rings = _trunk_at.rows
    verts, fold = [], []
    for z, width, high, thick in rings:
        for j in range(sides):
            a = math.tau * j / sides
            sy = math.sin(a)
            depth = _trunk_fold(z, sy)
            fold.append(depth)
            pull = 1.0 - 0.055 * depth
            # A flatter, slightly slack underside reads as weight.
            drop = thick * (sy if sy > 0 else 0.88 * sy - 0.10 * sy * sy)
            verts.append((width * math.cos(a) * pull, high + drop * pull, z))
    faces, slots = [], []
    for i in range(len(rings) - 1):
        for j in range(sides):
            k = (j + 1) % sides
            faces.append((i * sides + j, i * sides + k,
                          (i + 1) * sides + k, (i + 1) * sides + j))
            slots.append(1 if math.sin(math.tau * (j + 0.5) / sides) < -0.62 else 0)
    faces.extend((tuple(reversed(range(sides))),
                  tuple((len(rings) - 1) * sides + j for j in range(sides))))
    slots.extend((0, 0))
    obj = mesh("creased grazer barrel", verts, faces, GRAZER_HIDE)
    obj.data.materials.append(BELLY)
    for poly, slot in zip(obj.data.polygons, slots):
        poly.material_index = slot
        poly.use_smooth = True

    def tone(x, y, z, i):
        crease = 1.0 - 0.34 * fold[i]
        return tuple(c * crease for c in _hide_tone(x, y, z))
    return paint(obj, tone)


# Growth terraces of one plate: radius fraction and rise above the plate's
# base surface. Each close pair is a crisp step where a growth band ends.
PLATE_RINGS = [
    (0.80, -0.42), (0.955, -0.30), (1.00, 0.0), (0.93, 0.085), (0.70, 0.11), (0.665, 0.215),
    (0.43, 0.24), (0.395, 0.335), (0.15, 0.36),
]


def grazer_plate(index, z0, half_width, depth):
    """A shingled dorsal plate that wraps the back: three stepped growth
    bands around an umbo set toward the rear, a keel, and a lobed trailing
    edge that rides over the next plate."""
    count = 24

    def at(r, rise, a):
        s, c = math.sin(a), math.cos(a)
        rear = max(s, 0.0)
        lobe = 1.0 + 0.45 * rear ** 3 + 0.07 * rear * math.cos(3.0 * (a - math.pi / 2))
        x = half_width * r * c
        along = depth * r * s * lobe + depth * 0.32 * (1.0 - r)
        z = z0 + along
        y = _trunk_top(x * 0.985, z) + 0.20 + 0.30 * along / depth + rise
        if 0.0 <= rise and r < 0.99:
            keel = math.exp(-(x / (0.17 * half_width)) ** 2)
            y += 0.26 * keel * _smooth(-0.9, 0.9, along / depth) * _smooth(1.0, 0.6, r)
        return (x, y, z)

    verts, band = [], []
    for k, (r, rise) in enumerate(PLATE_RINGS):
        for j in range(count):
            verts.append(at(r, rise, math.tau * j / count))
            band.append(k)
    verts.append(at(0.0, 0.40, 0.0))
    band.append(len(PLATE_RINGS))
    faces = []
    for k in range(len(PLATE_RINGS) - 1):
        for j in range(count):
            n = (j + 1) % count
            faces.append((k * count + j, k * count + n,
                          (k + 1) * count + n, (k + 1) * count + j))
    top = (len(PLATE_RINGS) - 1) * count
    for j in range(count):
        faces.append((top + j, top + (j + 1) % count, len(verts) - 1))
    obj = mesh(f"shingled dorsal plate {index}", verts, faces, GRAZER_SCUTE)
    for polygon in obj.data.polygons:
        polygon.use_smooth = True
    # Outer bands are the youngest and darkest; the umbo is worn pale. The
    # lower ring of each step sits in the groove, and the lip is chalky.
    tones = [
        (0.30, 0.32, 0.34), (0.42, 0.46, 0.48), (0.94, 1.0, 0.95),
        (0.44, 0.60, 0.70), (0.26, 0.38, 0.46), (0.62, 0.78, 0.82),
        (0.34, 0.46, 0.50), (0.86, 0.94, 0.86), (0.99, 0.96, 0.84),
        (1.0, 0.97, 0.86),
    ]

    def tone(x, y, z, i):
        streak = 1.0 + 0.10 * math.sin(9.0 * math.atan2(z - z0, x) + index * 1.7)
        return tuple(c * streak for c in tones[band[i]])
    return paint(obj, tone)


def _plain(level):
    return lambda x, y, z, i: level


def grazer_v5():
    clear()
    hide = lambda x, y, z, i: _hide_tone(x, y, z)
    grazer_trunk()
    for index, (z0, cover, depth) in enumerate([
        (-6.5, 0.86, 1.75), (-3.9, 0.93, 1.95), (-1.1, 0.94, 2.05),
        (1.8, 0.94, 2.05), (4.6, 0.92, 1.90), (7.0, 0.84, 1.50),
    ]):
        grazer_plate(index, z0, cover * _trunk_at(z0)[0], depth)

    # Neck with slack folds, a dewlap, and the wedge head.
    paint(tube_path("folded browsing neck", [
        (0, 4.7, -7.3), (0, 5.1, -9.6), (0, 5.4, -11.5), (0, 5.0, -13.1),
    ], [1.78, 1.60, 1.22, 0.95], GRAZER_HIDE, 16, 6,
        lambda t: 1.0 + 0.055 * math.sin(t * math.tau * 5.0)), hide)
    paint(smooth_orb("slack dewlap", (0, 4.05, -9.2), (0.55, 1.0, 1.9),
                     GRAZER_HIDE, 12, 6), hide)
    paint(organic_loft("deep wedge-shaped browsing head", [
        (-17.3, 0.55, 4.58, 0.40), (-16.6, 0.98, 4.72, 0.68),
        (-15.2, 1.05, 5.00, 0.76), (-13.4, 1.78, 5.50, 1.14),
        (-11.6, 1.45, 5.72, 1.00), (-10.4, 0.30, 5.60, 0.25),
    ], GRAZER_FACE, GRAZER_HIDE, BELLY, 20),
        lambda x, y, z, i: tuple(
            c * (0.72 + 0.28 * _smooth(-17.2, -14.0, z)) for c in _hide_tone(x, y + 0.6, z)))
    paint(smooth_orb("split blunt browsing beak", (0, 4.32, -16.72),
                     (0.86, 0.40, 0.72), GRAZER_SEAM, 12, 6),
          lambda x, y, z, i: _mix((0.50, 0.44, 0.36), (1, 1, 1), _smooth(-17.4, -16.2, z)))
    for side in (-1, 1):
        for z in (-5.4, 5.7):
            knee_z = z + (-0.45 if z < 0 else 0.75)
            paint(smooth_orb(f"shoulder and haunch mass {side} {z}",
                             (side * 2.95, 4.05, z), (1.25, 1.75, 1.95),
                             GRAZER_HIDE, 14, 7), hide)
            paint(tube_path(f"formed upper leg {side} {z}", [
                (side * 2.60, 3.88, z), (side * 3.55, 2.57, knee_z),
                (side * 3.93, 1.37, knee_z + 0.45),
            ], [1.12, 0.84, 0.50], GRAZER_HIDE, 14), hide)
            paint(smooth_orb(f"knuckled knee {side} {z}",
                             (side * 3.93, 1.40, knee_z + 0.50), (0.60, 0.56, 0.66),
                             GRAZER_FACE, 10, 5), hide)
            paint(tube_path(f"angled lower leg {side} {z}", [
                (side * 3.93, 1.37, knee_z + 0.45),
                (side * 4.35, 0.60, knee_z - 0.25),
                (side * 4.43, 0.37, knee_z - 0.71),
            ], [0.53, 0.42, 0.47], GRAZER_FACE, 12), hide)
            for split in (-0.36, 0.36):
                paint(smooth_orb(f"split ivory hoof {side} {z} {split}",
                                 (side * 4.50 + split, 0.28, knee_z - 1.0),
                                 (0.40, 0.26, 0.80), GRAZER_SEAM, 10, 5),
                      lambda x, y, z, i: _mix((0.42, 0.36, 0.30), (1, 1, 1), _smooth(0.12, 0.34, y)))
        base = (side * 1.15, 6.13, -12.2)
        paint(tube_path(f"outward curled browsing horn {side}", [
            base, (side * 1.85, 6.96, -13.2),
            (side * 2.69, 7.52, -14.5), (side * 2.80, 7.28, -16.0),
            (side * 2.33, 7.05, -17.0),
        ], [0.44, 0.42, 0.31, 0.19, 0.025], GRAZER_HORN, 10, 7,
            lambda t: 1.0 + 0.11 * math.sin(t * math.tau * 9.0) * (1.0 - t)),
            lambda x, y, z, i, base=base: tuple(
                c * (1.0 - 0.20 * _smooth(0.3, 0.9, math.sin(
                    math.dist((x, y, z), base) * 11.0)))
                for c in _mix((0.40, 0.33, 0.27), (1, 1, 1),
                              _smooth(0.0, 4.6, math.dist((x, y, z), base)))))
        paint(smooth_orb(f"heavy brow {side}", (side * 1.12, 6.12, -13.7),
                         (0.52, 0.30, 0.86), GRAZER_HIDE, 10, 5), hide)
        paint(smooth_orb(f"swept ear {side}", (side * 1.82, 6.22, -11.75),
                         (0.17, 0.50, 0.80), GRAZER_HIDE, 10, 5), hide)
        paint(smooth_orb(f"black eye socket {side}",
                         (side * 1.30, 5.73, -14.04), (0.40, 0.35, 0.51),
                         GRAZER_FACE, 10, 5), _plain((0.45, 0.45, 0.45)))
        paint(smooth_orb(f"bright amber grazer eye {side}",
                         (side * 1.53, 5.77, -14.14), (0.25, 0.23, 0.29),
                         EYE, 10, 5), _plain((1, 1, 1)))
        paint(smooth_orb(f"dark nostril {side}", (side * 0.40, 4.98, -17.02),
                         (0.17, 0.12, 0.22), GRAZER_FACE, 8, 4),
              _plain((0.35, 0.35, 0.35)))
    paint(tube_path("short flexible tail", [
        (0, 3.70, 9.9), (0, 3.38, 10.9), (0.30, 3.00, 11.6),
    ], [0.62, 0.40, 0.16], GRAZER_HIDE, 12), hide)
    paint(smooth_orb("tail tuft", (0.34, 2.82, 11.72), (0.28, 0.46, 0.48),
                     GRAZER_FACE, 10, 5), _plain((0.6, 0.6, 0.6)))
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
grazer_v5()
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
    model = OUT / f"thaw_{name}.glb"
    if name == "stalker" and not LEGACY_STALKER and not model.exists():
        model = ROOT / "thaw-viewer" / "assets" / "mesh" / model.name
    bpy.ops.import_scene.gltf(filepath=str(model))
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
