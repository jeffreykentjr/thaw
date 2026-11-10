"""Shared helpers for authoring landform sections in Blender.

Noise and cell patterns for heightfields, a clay scene built from a
THAW_LANDFORM_EXPORT directory, and renders at the exact game cameras. Used by
tools/viewer/build_rime_glass_section.py and build_vent_pass_section.py.
Everything here runs under Blender's Python (NumPy 2).
"""

from __future__ import annotations

import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

from bake_landform_patch import smooth  # noqa: F401  (re-exported for sections)


def value_noise(x, y, scale, seed):
    """Smooth, deterministic 2D value noise on a lattice of `scale` meters."""
    gx, gy = x / scale, y / scale
    ix, iy = np.floor(gx), np.floor(gy)
    fx, fy = gx - ix, gy - iy

    def h(i, j):
        v = np.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
        return v - np.floor(v)

    u = fx * fx * (3 - 2 * fx)
    v = fy * fy * (3 - 2 * fy)
    a = h(ix, iy) + (h(ix + 1, iy) - h(ix, iy)) * u
    b = h(ix, iy + 1) + (h(ix + 1, iy + 1) - h(ix, iy + 1)) * u
    return a + (b - a) * v


def fbm(x, y, scale, seed, octaves=4):
    total, amp, norm = 0.0, 1.0, 0.0
    for o in range(octaves):
        total = total + amp * value_noise(x, y, scale / 2**o, seed + o * 13)
        norm += amp
        amp *= 0.5
    return total / norm


# The cliff foot, map coordinates, west to east and then bending south
# around the back of Glass Basin. The cliff lies on the right of travel.
def segment_distance(x, y, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0.0, 1.0)
    return np.hypot(x - ax - t * dx, y - ay - t * dy), t


def voronoi(x, y, size, seed):
    """F1 and F2 distances to jittered cell points, and a per-cell random."""
    gx, gy = np.floor(x / size), np.floor(y / size)
    f1 = np.full(x.shape, 1e9)
    f2 = np.full(x.shape, 1e9)
    cell = np.zeros(x.shape)
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            cx, cy = gx + ox, gy + oy
            r1 = np.sin(cx * 127.1 + cy * 311.7 + seed) * 43758.5453
            r2 = np.sin(cx * 269.5 + cy * 183.3 + seed) * 43758.5453
            px = (cx + r1 - np.floor(r1)) * size
            py = (cy + r2 - np.floor(r2)) * size
            d = np.hypot(x - px, y - py)
            nearer = d < f1
            f2 = np.where(nearer, f1, np.minimum(f2, d))
            cell = np.where(nearer, r1 - np.floor(r1), cell)
            f1 = np.where(nearer, d, f1)
    return f1, f2, cell


def terrace(h, spacing, tilt, sharp):
    t = (h - tilt) / spacing
    f = t - np.floor(t)
    return (np.floor(t) + f**sharp) * spacing + tilt


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, color, roughness=0.9):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def vertex_color_material(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.92
    attr = nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "clay"
    mat.node_tree.links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def heightfield_object(name, ex, height, colors):
    """A grid mesh in Blender coordinates: map (x, y), height h -> (x, -y, h)."""
    ny, nx = height.shape
    verts = np.empty((ny * nx, 3), dtype=np.float32)
    verts[:, 0] = ex["x"].ravel()
    verts[:, 1] = -ex["y"].ravel()
    verts[:, 2] = height.ravel()
    ii, jj = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1))
    a = (jj * nx + ii).ravel()
    quads = np.stack([a, a + 1, a + nx + 1, a + nx], axis=1)
    mesh = bpy.data.meshes.new(name)
    mesh.vertices.add(len(verts))
    mesh.vertices.foreach_set("co", verts.ravel())
    mesh.loops.add(quads.size)
    mesh.loops.foreach_set("vertex_index", quads.ravel().astype(np.int32))
    mesh.polygons.add(len(quads))
    mesh.polygons.foreach_set("loop_start", np.arange(0, quads.size, 4, dtype=np.int32))
    mesh.polygons.foreach_set("loop_total", np.full(len(quads), 4, dtype=np.int32))
    mesh.update(calc_edges=True)
    mesh.validate()
    layer = mesh.color_attributes.new("clay", "FLOAT_COLOR", "POINT")
    rgba = np.concatenate([colors.reshape(-1, 3), np.ones((ny * nx, 1))], axis=1)
    layer.data.foreach_set("color", rgba.astype(np.float32).ravel())
    mesh.polygons.foreach_set("use_smooth", np.ones(len(quads), dtype=bool))
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(vertex_color_material(name + " clay"))
    return obj


def cylinder(name, at, height, radius, color):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=16, radius=radius, depth=height, location=(at[0], -at[1], at[2] + height / 2)
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.data.materials.append(material(name, color))
    return obj


def game_camera(camera_json: dict, name: str):
    cam_data = bpy.data.cameras.new(name)
    cam_data.type = "ORTHO"
    x0, y0, x1, y1 = camera_json["ortho_area"]
    width, height = x1 - x0, y1 - y0
    cam_data.ortho_scale = max(width, height)
    cam_data.sensor_fit = "HORIZONTAL" if width >= height else "VERTICAL"
    cam_data.clip_start = 1.0
    cam_data.clip_end = 3000.0
    cam = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam)
    qx, qy, qz, qw = camera_json["rotation_xyzw"]
    bevy = Matrix.Translation(Vector(camera_json["translation"])) @ Quaternion(
        (qw, qx, qy, qz)
    ).to_matrix().to_4x4()
    # Bevy is Y up; Blender is Z up. Map (x, y_up, z) -> (x, -z, y_up).
    cam.matrix_world = Matrix.Rotation(math.radians(90.0), 4, "X") @ bevy
    return cam, int(round(camera_json["window"][0])), int(round(camera_json["window"][1]))


def lights():
    world = bpy.data.worlds.new("sky")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.62, 0.68, 0.74, 1)
    bg.inputs["Strength"].default_value = 0.35
    bpy.context.scene.world = world
    # The game sun: from (-115, 185, 85) toward the origin, Bevy coordinates.
    sun_data = bpy.data.lights.new("sun", "SUN")
    sun_data.energy = 4.5
    sun_data.angle = math.radians(3.0)
    sun = bpy.data.objects.new("sun", sun_data)
    bpy.context.scene.collection.objects.link(sun)
    source = Vector((-115.0, -85.0, 185.0))
    sun.rotation_euler = (-source).to_track_quat("-Z", "Y").to_euler()


def render(cam, width, height, path):
    scene = bpy.context.scene
    scene.camera = cam
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(path)
    scene.view_settings.view_transform = "AgX"
    scene.eevee.taa_render_samples = 16
    bpy.ops.render.render(write_still=True)


def clay_colors(masks, shape):
    c = np.broadcast_to(np.array([0.40, 0.41, 0.42]), shape + (3,)).copy()

    def paint(mask, color):
        nonlocal c
        m = np.clip(mask, 0, 1)[..., None]
        c = c * (1 - m) + np.array(color) * m

    paint(masks["talus"], (0.47, 0.47, 0.46))
    paint(masks["bed"], (0.30, 0.33, 0.36))
    paint(masks["face"], (0.20, 0.21, 0.23))
    paint(masks["ice"], (0.45, 0.66, 0.78))
    paint(masks["mineral"] * 0.8, (0.16, 0.17, 0.19))
    paint(masks["snow"], (0.88, 0.90, 0.93))
    return c


def relax(values, passes=2):
    """Two 3 x 3 box passes: soften one-sample seams from cell patterns."""
    for _ in range(passes):
        pad = np.pad(values, 1, mode="edge")
        values = sum(
            pad[1 + oy : 1 + oy + values.shape[0], 1 + ox : 1 + ox + values.shape[1]]
            for oy in (-1, 0, 1)
            for ox in (-1, 0, 1)
        ) / 9.0
    return values


def voronoi_cells(x, y, size, seed):
    """As `voronoi`, plus the nearest cell point: (f1, f2, random, cx, cy)."""
    gx, gy = np.floor(x / size), np.floor(y / size)
    f1 = np.full(x.shape, 1e9)
    f2 = np.full(x.shape, 1e9)
    cell = np.zeros(x.shape)
    cx = np.zeros(x.shape)
    cy = np.zeros(x.shape)
    for ox in (-1, 0, 1):
        for oy in (-1, 0, 1):
            gx1, gy1 = gx + ox, gy + oy
            r1 = np.sin(gx1 * 127.1 + gy1 * 311.7 + seed) * 43758.5453
            r2 = np.sin(gx1 * 269.5 + gy1 * 183.3 + seed) * 43758.5453
            r3 = np.sin(gx1 * 419.2 + gy1 * 371.9 + seed) * 43758.5453
            px = (gx1 + r1 - np.floor(r1)) * size
            py = (gy1 + r2 - np.floor(r2)) * size
            d = np.hypot(x - px, y - py)
            nearer = d < f1
            f2 = np.where(nearer, f1, np.minimum(f2, d))
            cell = np.where(nearer, r3 - np.floor(r3), cell)
            cx = np.where(nearer, px, cx)
            cy = np.where(nearer, py, cy)
            f1 = np.where(nearer, d, f1)
    return f1, f2, cell, cx, cy


def blur(values, radius_samples):
    """A separable box blur, `radius_samples` on each side, edges clamped."""
    k = int(radius_samples)
    if k < 1:
        return values
    out = values
    for axis in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[axis] = (k, k)
        padded = np.pad(out, pad, mode="edge")
        c = np.cumsum(padded, axis=axis)
        c = np.concatenate([np.zeros_like(np.take(c, [0], axis=axis)), c], axis=axis)
        n = out.shape[axis]
        hi = np.take(c, np.arange(2 * k + 1, 2 * k + 1 + n), axis=axis)
        lo = np.take(c, np.arange(0, n), axis=axis)
        out = (hi - lo) / (2 * k + 1)
    return out


def gullies(height, x, y, cell, depth, seed, area=(25.0, 320.0), side=0.9, stride=2, rough=0.5):
    """How far runoff would cut into a heightfield: gullies down the fall
    lines, in meters, on the grid of `height`. Pass the smooth mass, before
    facets and creases, or every crease traps the water in a pit.

    Water is routed from every sample to its steepest lower neighbor over a
    slightly roughened copy of the surface (`rough` meters of noise), so the
    channels gather the way rills do instead of running in parallel. A channel starts where it
    drains `area[0]` square meters and reaches `depth` at `area[1]`, so it
    is a nick below the crest and deepest low on the face. Each cut is a V
    with walls of slope `side`. The ribs left between gullies are the
    ridges; the crest keeps notches where two gully heads meet.
    """
    h = height[::stride, ::stride]
    step = cell * stride
    rough = h + (fbm(x[::stride, ::stride], y[::stride, ::stride], 7.0, seed, 3) - 0.5) * 2.0 * rough
    ny, nx = rough.shape
    pad = np.pad(rough, 1, mode="edge")
    best = np.zeros_like(rough)
    receiver = np.arange(ny * nx).reshape(ny, nx)
    jj, ii = np.mgrid[0:ny, 0:nx]
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            if ox == 0 and oy == 0:
                continue
            drop = (rough - pad[1 + oy : 1 + oy + ny, 1 + ox : 1 + ox + nx]) / np.hypot(ox, oy)
            take = drop > best
            best = np.where(take, drop, best)
            target = np.clip(jj + oy, 0, ny - 1) * nx + np.clip(ii + ox, 0, nx - 1)
            receiver = np.where(take, target, receiver)
    drained = np.full(ny * nx, step * step)
    flat_receiver = receiver.ravel()
    for i in np.argsort(-rough.ravel(), kind="stable"):
        r = flat_receiver[i]
        if r != i:
            drained[r] += drained[i]
    flow = np.log(drained.reshape(ny, nx))
    cut = depth * smooth(np.log(area[0]), np.log(area[1]), flow)
    # Open each channel into a V: a sample is cut as deep as its deepest
    # neighbor less the wall's rise over the distance between them.
    for _ in range(int(np.ceil(depth / (side * step)))):
        pad = np.pad(cut, 1, mode="edge")
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                if ox or oy:
                    cut = np.maximum(
                        cut,
                        pad[1 + oy : 1 + oy + ny, 1 + ox : 1 + ox + nx] - side * step * np.hypot(ox, oy),
                    )
    cut = np.repeat(np.repeat(cut, stride, axis=0), stride, axis=1)[: height.shape[0], : height.shape[1]]
    if cut.shape != height.shape:
        cut = np.pad(cut, ((0, height.shape[0] - cut.shape[0]), (0, height.shape[1] - cut.shape[1])), mode="edge")
    return relax(cut, stride)


def sharpen(height, cell, radius, amount):
    """Unsharp relief: crests rise and hollows deepen by `amount` of their
    difference from the surface blurred over `radius` meters, so rounded
    masses gain ridge lines without changing their footprint."""
    return height + (height - blur(blur(height, radius / cell), radius / cell)) * amount
