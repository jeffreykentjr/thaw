"""Build the station-to-Moss crawler from traced side and front profiles.

Run with Blender 5.2 or newer:
  blender -b --python tools/viewer/build_traced_crawler.py

The editable contours, track loops, and arm joints are original geometry.
Coordinates are viewer world units, with local +X toward the field-facing cab.
"""

from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector


import sys

# The raw, flat-colored crawler. `paint_surfaces.py` with
# `materials/props_paint.json` paints the shipped GLB from it.
OUT = Path(__file__).resolve().parents[2] / "target/art/raw_transect/thaw_transect_crawler.glb"
if "--" in sys.argv and "--output" in sys.argv:
    OUT = Path(sys.argv[sys.argv.index("--output") + 1])
bpy.ops.wm.read_factory_settings(use_empty=True)


def p(xyz):
    x, y, z = xyz
    return (x, z, y)  # glTF export returns viewer Y-up coordinates.


def material(name, color, metal=0.0, rough=0.78, glow=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    mat.use_backface_culling = False
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    if glow:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = glow
    return mat


STEEL = material("salt worn pressure steel", (0.13, 0.24, 0.24), 0.42, 0.73)
LIT_STEEL = material("raised worn steel edges", (0.36, 0.42, 0.38), 0.56, 0.63)
SHADOW = material("recessed structural steel", (0.085, 0.15, 0.17), 0.29, 0.88)
RUBBER = material("deep charcoal rubber track", (0.065, 0.075, 0.075), 0.0, 0.96)
TREAD = material("mud worn rubber cleat", (0.12, 0.11, 0.095), 0.0, 0.94)
ENAMEL = material("outpost ochre enamel", (0.55, 0.32, 0.17), 0.30, 0.72)
PALE = material("salt faded field panel", (0.62, 0.55, 0.42), 0.14, 0.86)
GLASS = material("smoked field glazing", (0.045, 0.12, 0.15), 0.36, 0.24)
FROST = material("caught roof frost", (0.68, 0.76, 0.73), 0.0, 0.94)
AMBER = material("working heat lamp", (0.90, 0.45, 0.15), 0.0, 0.38, 2.4)


def bake_hull_weathering():
    """One broad 256px image at hull scale, matching the station wear band."""
    size = 256
    image = bpy.data.images.new("crawler salt and cavity wear", width=size, height=size)
    pixels = [0.0] * (size * size * 4)
    for y in range(size):
        v = y / (size - 1)
        for x in range(size):
            u = x / (size - 1)
            salt = math.sin(u * 11.4 + math.sin(v * 5.8) * 0.9) * math.sin(v * 9.0)
            stain = math.sin(u * 20.0 - v * 5.7) * math.sin(v * 13.0 + u * 3.8)
            grain = ((x * 61 + y * 41 + x * y * 13) % 101) / 100.0 - 0.5
            cavity = 0.86 + 0.13 * min(1.0, max(0.0, v * 3.1))
            scuff = max(0.0, salt) * (0.07 + max(0.0, stain) * 0.035)
            tone = cavity * (0.96 + 0.095 * salt + 0.045 * stain + 0.025 * grain + scuff)
            rust = max(0.0, stain * salt) * (1.0 - v) * 0.075
            i = (y * size + x) * 4
            pixels[i:i + 4] = (
                0.43 * tone + rust,
                0.45 * tone + rust * 0.38,
                0.39 * tone,
                1.0,
            )
    image.pixels.foreach_set(pixels)
    image.pack()
    texture = STEEL.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = image
    texture.interpolation = "Linear"
    STEEL.node_tree.links.new(
        texture.outputs["Color"],
        STEEL.node_tree.nodes.get("Principled BSDF").inputs["Base Color"],
    )


bake_hull_weathering()


def mesh_object(name, vertices, faces, mat):
    data = bpy.data.meshes.new(name)
    data.from_pydata([p(v) for v in vertices], [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    if mat == STEEL:
        uv = data.uv_layers.new(name="hull scale")
        for polygon in data.polygons:
            normal = polygon.normal
            for loop_index in polygon.loop_indices:
                point = data.vertices[data.loops[loop_index].vertex_index].co
                if abs(normal.y) > 0.55:
                    uv.data[loop_index].uv = ((point.x + 9.5) / 19.0, (point.z - 2.5) / 5.0)
                elif abs(normal.z) > 0.55:
                    uv.data[loop_index].uv = ((point.x + 9.5) / 19.0, (point.y + 5.3) / 10.6)
                else:
                    uv.data[loop_index].uv = ((point.y + 5.3) / 10.6, (point.z - 2.5) / 5.0)
    return obj


def side_prism(name, outline, z0, z1, mat):
    """Extrude an authored X/Y silhouette across Z without a box primitive."""
    n = len(outline)
    verts = [(x, y, z0) for x, y in outline] + [(x, y, z1) for x, y in outline]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    return mesh_object(name, verts, faces, mat)


def strip(name, points, width, mat):
    """A shaped roof or side plate following its own 3D four-point contour."""
    front = points
    back = [(x, y + width, z) for x, y, z in points]
    return mesh_object(name, front + back, [
        (0, 1, 2, 3), (7, 6, 5, 4),
        (0, 4, 5, 1), (1, 5, 6, 2),
        (2, 6, 7, 3), (3, 7, 4, 0),
    ], mat)


def cylinder_z(name, x, y, z, radius, depth, mat, segments=14):
    """Viewer Z axis cylinder for exposed bogies and arm bearings."""
    verts = []
    for zz in (z - depth / 2, z + depth / 2):
        for i in range(segments):
            a = 2 * math.pi * i / segments
            verts.append((x + radius * math.cos(a), y + radius * math.sin(a), zz))
    faces = [tuple(range(segments - 1, -1, -1)), tuple(range(segments, 2 * segments))]
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((i, j, j + segments, i + segments))
    return mesh_object(name, verts, faces, mat)


def tapered_link(name, start, end, start_width, end_width, depth, mat):
    """A plate-girder arm between visible joints, tapered in side silhouette."""
    x0, y0, z0 = start
    x1, y1, z1 = end
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    nx, ny = -dy / length, dx / length
    outline = [
        (x0 + nx * start_width / 2, y0 + ny * start_width / 2),
        (x1 + nx * end_width / 2, y1 + ny * end_width / 2),
        (x1 - nx * end_width / 2, y1 - ny * end_width / 2),
        (x0 - nx * start_width / 2, y0 - ny * start_width / 2),
    ]
    side_prism(name, outline, (z0 + z1) / 2 - depth / 2, (z0 + z1) / 2 + depth / 2, mat)


def block(name, x0, x1, y0, y1, z0, z1, mat):
    """A closed box with outward normals, for raised plates, bars and bolts'
    backing. Bounds may come in either order."""
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    z0, z1 = sorted((z0, z1))
    return closed(side_prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, mat))


def closed(obj):
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def raised_plate(name, outline, z_face, s, mat, thick=0.09, bolts=True):
    """A hull plate standing proud of the shell on a dark gasket, bolted at
    its corners: the relief the flat painted panels lacked."""
    cx = sum(x for x, _ in outline) / len(outline)
    cy = sum(y for _, y in outline) / len(outline)
    grown = [(x + (0.09 if x > cx else -0.09), y + (0.09 if y > cy else -0.09)) for x, y in outline]
    closed(side_prism(name + " gasket", grown, *sorted((z_face - s * 0.06, z_face + s * 0.03)), SHADOW))
    closed(side_prism(name, outline, *sorted((z_face - s * 0.02, z_face + s * thick)), mat))
    if bolts:
        for x, y in outline:
            bx = x + (-0.17 if x > cx else 0.17)
            by = y + (-0.15 if y > cy else 0.15)
            cylinder_z(name + " bolt", bx, by, z_face + s * (thick + 0.02), 0.065, 0.06, SHADOW, 8)


def hull():
    # Ten-sided sections join into one pressure shell. The abrupt cab shoulder,
    # canted front, tapered rear, and broad side bevels define the silhouette.
    stations = [
        (-8.35, 4.80, 2.55),
        (-7.65, 5.22, 3.10),
        (-3.70, 5.30, 3.25),
        (0.95, 5.31, 3.25),
        (2.35, 6.25, 3.22),
        (4.25, 6.73, 3.15),
        (6.70, 6.64, 3.02),
        (9.20, 3.70, 2.38),
    ]
    vertices = []
    for x, roof, w in stations:
        shoulder = min(roof - 0.48, 4.75)
        side_top = min(shoulder - 0.22, 4.30)
        profile = [
            (2.57, -w * 0.83), (2.73, -w), (side_top, -w),
            (shoulder, -w * 0.91), (roof, -w * 0.74),
            (roof, w * 0.74), (shoulder, w * 0.91),
            (side_top, w), (2.73, w), (2.57, w * 0.83),
        ]
        vertices.extend((x, y, z) for y, z in profile)
    ring = 10
    faces = [tuple(range(ring - 1, -1, -1))]
    for k in range(len(stations) - 1):
        for j in range(ring):
            nxt = (j + 1) % ring
            faces.append((k * ring + j, (k + 1) * ring + j,
                          (k + 1) * ring + nxt, k * ring + nxt))
    faces.append(tuple((len(stations) - 1) * ring + j for j in range(ring)))
    mesh_object("continuous stepped pressure hull", vertices, faces, STEEL)

    # The front and both side windows follow the sloping shell rather than
    # being box faces placed on top of it.
    mesh_object("wide canted windshield", [
        (6.82, 6.30, -2.23), (6.82, 6.30, 2.23),
        (9.07, 3.73, 1.58), (9.07, 3.73, -1.58),
    ], [(0, 1, 2, 3)], GLASS)
    tapered_link("windshield center guard", (6.89, 6.30, 0), (9.11, 3.76, 0),
                 0.13, 0.19, 0.13, LIT_STEEL)
    for side in (-1, 1):
        s = float(side)
        mesh_object("cab angled side glass", [
            (2.91, 4.61, s * 3.24), (3.57, 5.78, s * 2.98),
            (6.45, 5.87, s * 2.88), (6.53, 4.61, s * 3.09),
        ], [(0, 1, 2, 3)], GLASS)
        raised_plate("field panel with clipped corners", [
            (-6.62, 3.12), (-6.31, 4.15), (-3.11, 4.15), (-2.81, 3.12),
        ], s * 3.30, s, PALE)
        raised_plate("ochre equipment access panel", [
            (-1.62, 3.12), (-1.40, 4.11), (0.73, 4.11), (0.99, 3.12),
        ], s * 3.30, s, ENAMEL)
        # Latch bar and hinge knuckles on the access panel.
        block("access panel latch", -0.55, -0.05, 3.52, 3.62, s * 3.39, s * 3.47, SHADOW)
        for hy in (3.35, 3.88):
            block("access panel hinge", -1.52, -1.36, hy, hy + 0.2, s * 3.39, s * 3.46, LIT_STEEL)
        # Plate seams down the shell, and a grab rail on stanchions.
        for x in (-7.05, -2.2, 1.55):
            block("hull plate seam", x - 0.04, x + 0.04, 2.8, 4.28, s * 3.05, s * 3.285, SHADOW)
        block("side grab rail", -6.7, 0.5, 4.50, 4.60, s * 3.34, s * 3.44, LIT_STEEL)
        for x in (-6.5, -4.1, -1.7, 0.3):
            block("grab rail stanchion", x - 0.05, x + 0.05, 4.47, 4.57, s * 3.10, s * 3.36, SHADOW)
        # Rivets along the rub rail, which tapers in toward the cab.
        for k in range(18):
            x = -7.0 + k * 0.85
            cylinder_z("rub rail rivet", x, 2.895, s * (3.28 - (x + 7.43) / 16.08 * 0.56 + 0.02),
                       0.055, 0.06, SHADOW, 6)
        # Windshield pillars.
        tapered_link("windshield pillar", (6.80, 6.34, s * 1.95), (9.10, 3.72, s * 1.95),
                     0.16, 0.16, 0.26, LIT_STEEL)
        mesh_object("recessed cab access aperture", [
            (2.26, 3.03, s * 3.28), (2.26, 4.41, s * 3.28),
            (3.32, 4.41, s * 3.28), (3.38, 3.03, s * 3.28),
        ], [(0, 1, 2, 3)], SHADOW)
        mesh_object("cream access surround", [
            (2.20, 4.40, s * 3.30), (3.40, 4.40, s * 3.30),
            (3.40, 4.60, s * 3.28), (2.20, 4.60, s * 3.28),
        ], [(0, 1, 2, 3)], PALE)
        mesh_object("continuous lower rub rail", [
            (-7.43, 2.77, s * 3.28), (8.65, 2.77, s * 2.72),
            (8.37, 3.02, s * 2.75), (-7.47, 3.02, s * 3.28),
        ], [(0, 1, 2, 3)], LIT_STEEL)
        cylinder_z("round field inspection seal", -4.65, 3.50,
                   s * 3.42, 0.53, 0.13, SHADOW, 14)
        cylinder_z("inspection seal center", -4.65, 3.50,
                   s * 3.54, 0.22, 0.12, ENAMEL, 12)
        cylinder_z("heat lamp", 8.75, 3.10, s * 2.55, 0.31, 0.22, AMBER, 12)
    # Low roof flutes share the station's steel/ochre language without
    # restoring the old row of pale shipping boxes.
    for x in (-6.65, -3.85, -1.05, 1.05):
        pale = x in (-6.65, 1.05)
        block("roof hatch coaming", x - 0.1, x + 1.82, 5.28, 5.36, -2.07, 2.07, SHADOW)
        block("roof service hatch", x, x + 1.72, 5.30, 5.47, -1.97, 1.97, PALE if pale else SHADOW)
        if pale:
            # A hinged lid: hinge barrel, two stiffening ribs and a handle.
            block("roof hatch hinge", x - 0.02, x + 0.12, 5.44, 5.56, -1.5, 1.5, LIT_STEEL)
            for z in (-1.0, 1.0):
                block("roof hatch rib", x + 0.3, x + 1.5, 5.46, 5.53, z - 0.07, z + 0.07, PALE)
            block("roof hatch handle", x + 1.38, x + 1.5, 5.46, 5.60, -0.35, 0.35, SHADOW)
        else:
            # A finned radiator tray under a pale frame.
            for k in range(6):
                fx = x + 0.2 + k * 0.265
                block("radiator fin", fx, fx + 0.09, 5.46, 5.56, -1.75, 1.75, LIT_STEEL)
            for z in (-1.9, 1.9):
                block("radiator frame", x + 0.05, x + 1.67, 5.44, 5.58, z - 0.08, z + 0.08, PALE)
    # Cab roof lamp bar, front bumper, exhaust and a whip antenna.
    block("cab lamp bar", 6.15, 6.50, 6.66, 6.92, -1.75, 1.75, SHADOW)
    for z in (-1.35, -0.45, 0.45, 1.35):
        block("cab roof lamp", 6.48, 6.56, 6.70, 6.88, z - 0.26, z + 0.26, AMBER)
    block("front bumper", 9.12, 9.50, 2.42, 2.86, -2.45, 2.45, SHADOW)
    for z in (-1.6, 1.6):
        block("bumper tow eye", 9.48, 9.66, 2.50, 2.78, z - 0.16, z + 0.16, ENAMEL)
    block("exhaust riser", -7.75, -7.35, 5.15, 6.45, 1.55, 1.95, SHADOW)
    block("exhaust cap", -7.82, -7.28, 6.45, 6.60, 1.48, 2.02, ENAMEL)
    block("whip antenna", 0.30, 0.37, 5.30, 7.90, -2.25, -2.18, LIT_STEEL)
    block("antenna base", 0.18, 0.49, 5.30, 5.62, -2.37, -2.06, SHADOW)
    for k in range(5):                                        # rear louvre
        y = 3.05 + k * 0.30
        block("rear louvre slat", -8.50, -8.33, y, y + 0.13, -1.55, 1.55, SHADOW)
    cylinder_z("rear roof signal housing", -5.9, 5.65, -1.20, 0.44, 0.32, FROST, 10)


def capsule(radius):
    """A track loop with straight treads and round drive/idler ends."""
    rear, front, mid = -7.20, 7.05, 1.38
    front_arc = [(-math.pi / 2) + math.pi * i / 8 for i in range(9)]
    rear_arc = [(math.pi / 2) + math.pi * i / 8 for i in range(9)]
    return [(front + radius * math.cos(a), mid + radius * math.sin(a)) for a in front_arc] + [
        (rear + radius * math.cos(a), mid + radius * math.sin(a)) for a in rear_arc
    ]


def track(side):
    outer = capsule(1.29)
    inner = capsule(0.70)
    n = len(outer)
    z_face = side * 5.17
    z_inner = side * 3.28
    verts = [(x, y, z_face) for x, y in outer]
    verts += [(x, y, z_face) for x, y in inner]
    verts += [(x, y, z_inner) for x, y in outer]
    verts += [(x, y, z_inner) for x, y in inner]
    faces = []
    for i in range(n):
        j = (i + 1) % n
        faces.extend((
            (i, j, n + j, n + i),
            (2 * n + j, 2 * n + i, 3 * n + i, 3 * n + j),
            (i, 2 * n + i, 2 * n + j, j),
            (n + j, 3 * n + j, 3 * n + i, n + i),
        ))
    mesh_object("continuous hollow track belt", verts, faces, RUBBER)

    # The bogies sit within the hole. Dark faces and sparse metallic hubs
    # prevent the repeated light-disk appearance of the rejected build.
    for x, radius in [(-7.10, 0.70), (-4.10, 0.63), (-1.00, 0.63),
                      (2.15, 0.63), (5.30, 0.63), (7.15, 0.70)]:
        cylinder_z("inset drive bogie", x, 1.38, side * 5.00, radius, 0.27, SHADOW, 16)
        # A pale rim with a dark dished center and lug bolts: a wheel, not a disk.
        cylinder_z("bogie rim", x, 1.38, side * 5.145, radius * 0.86, 0.05, LIT_STEEL, 16)
        cylinder_z("bogie dish", x, 1.38, side * 5.165, radius * 0.60, 0.05, SHADOW, 14)
        for k in range(5):
            a = 2 * math.pi * k / 5 + x
            cylinder_z("bogie lug", x + math.cos(a) * radius * 0.42, 1.38 + math.sin(a) * radius * 0.42,
                       side * 5.20, 0.055, 0.05, LIT_STEEL, 6)
        cylinder_z("abraded bogie center", x, 1.38, side * 5.17, 0.18, 0.10,
                   ENAMEL if abs(x) > 6 else LIT_STEEL, 10)

    # Raised transverse shoes follow the actual loop, not a repeated row
    # floating below a rectangular chassis.
    for i, a in enumerate(outer):
        b = outer[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        subdivisions = max(1, round(length / 0.63))
        tx, ty = dx / length, dy / length
        nx, ny = -ty, tx
        for k in range(subdivisions):
            f = (k + 0.5) / subdivisions
            cx, cy = a[0] + dx * f, a[1] + dy * f
            half = 0.18
            reach = 0.19
            outline = [
                (cx - tx * half, cy - ty * half),
                (cx + tx * half, cy + ty * half),
                (cx + tx * half + nx * reach, cy + ty * half + ny * reach),
                (cx - tx * half + nx * reach, cy - ty * half + ny * reach),
            ]
            side_prism(f"track shoe {side} {i} {k}", outline,
                       side * 5.28, side * 3.20, TREAD)


def arm():
    # The arm projects outside the near-side track and encloses open space.
    # Broad tapered girders and exposed bearings survive the follow camera.
    mount = (0.85, 5.24, 3.94)
    shoulder = (2.05, 9.24, 4.42)
    elbow = (5.98, 10.85, 4.70)
    wrist = (9.28, 8.08, 5.00)
    tapered_link("raised crane mast", mount, shoulder, 1.07, 0.73, 0.80, LIT_STEEL)
    tapered_link("ochre upper crane", shoulder, elbow, 0.90, 0.68, 0.86, ENAMEL)
    tapered_link("long steel articulated forearm", elbow, wrist, 0.75, 0.46, 0.77, STEEL)
    tapered_link("exposed hydraulic ram", (1.35, 6.15, 4.75),
                 (4.92, 10.30, 4.75), 0.25, 0.18, 0.24, FROST)
    for x, y, z, radius in [(*shoulder, 0.58), (*elbow, 0.66), (*wrist, 0.43)]:
        cylinder_z("crane exposed pivot", x, y, z, radius, 1.02, SHADOW, 14)
        cylinder_z("crane pivot cap", x, y, z + 0.55, radius * 0.45, 0.12, ENAMEL, 12)
    tapered_link("sample probe drop", wrist, (9.38, 4.44, 5.00),
                 0.23, 0.17, 0.23, SHADOW)
    cylinder_z("soil assay tool", 9.38, 4.18, 5.00, 0.47, 0.60, ENAMEL, 10)


hull()
for s in (-1, 1):
    track(s)
arm()

# Collapse hundreds of authored contour pieces into one primitive per material.
for mat in (STEEL, LIT_STEEL, SHADOW, RUBBER, TREAD, ENAMEL, PALE, GLASS, FROST, AMBER):
    same = [obj for obj in bpy.context.scene.objects if obj.type == "MESH" and obj.data.materials[0] == mat]
    if not same:
        continue
    bpy.ops.object.select_all(action="DESELECT")
    for obj in same:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = same[0]
    bpy.ops.object.join()
    same[0].name = f"traced crawler / {mat.name}"

OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_image_format="AUTO")
print(f"Wrote {OUT} from traced hull and track profiles")
