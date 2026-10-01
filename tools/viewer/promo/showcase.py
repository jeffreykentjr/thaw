"""Headless Blender showcase renderer for the shipped Thaw GLBs.

Usage:
    blender -b --python showcase.py -- SPEC.json ['{"key": value}' ...]

SPEC.json fields (all optional except out and subjects):
    out           output PNG path
    res           [w, h] pixels
    samples       Cycles samples
    subjects      list of {glb, loc [x,y,z], rot_z (deg), scale, action
                  (substring of an action name), frame, hide (list of
                  object-name substrings), drop (stand the posed mesh on
                  z=0), lift, emission (multiplier on
                  authored emission strength, default 1)}
    yaw           camera azimuth around the subjects, degrees; 0 looks at
                  the glTF front (Blender -Y side), positive orbits to the
                  subject's left
    pitch         camera elevation in degrees
    lens          focal length in mm (36 mm sensor)
    margin        fraction of frame left empty around the subject bounds
    frame_bias    [x, y] shift of the subject inside the frame, fraction
    key_az        key light azimuth relative to the camera, degrees; 90 is
                  screen left
    key_el        key light elevation, degrees
    key_power     key irradiance scale
    fill_ratio    fill power / key power
    rim_power     rim power scale
    key_size      key area size as a fraction of the subject size
    exposure      view exposure
    ground        backdrop albedo [r,g,b] (linear)
    sky           world color [r,g,b] (linear) and sky_strength
"""

import json
import math
import os
import sys

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

MESH_DIR = os.environ.get(
    "THAW_MESH_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../thaw-viewer/assets/mesh/"),
)

spec = {}
for arg in sys.argv[sys.argv.index("--") + 1 :]:
    # Each argument is a spec file or an inline JSON object; later ones win.
    spec.update(json.loads(arg) if arg.lstrip().startswith("{") else json.load(open(arg)))
G = spec.get

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
visible = []
SCENE_FRAME = 1000


def find_action(name):
    for a in bpy.data.actions:
        if name.lower() in a.name.lower():
            return a
    raise SystemExit("no action matching %r in %s" % (name, [a.name for a in bpy.data.actions]))


for sub in spec["subjects"]:
    before = set(bpy.data.objects)
    acts_before = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=MESH_DIR + sub["glb"])
    new = [o for o in bpy.data.objects if o not in before]
    new_acts = [a for a in bpy.data.actions if a not in acts_before]
    roots = [o for o in new if o.parent is None]
    holder = bpy.data.objects.new("holder_" + sub["glb"], None)
    sc.collection.objects.link(holder)
    for r in roots:
        r.parent = holder
    holder.location = Vector(sub.get("loc", [0, 0, 0]))
    holder.rotation_euler = (0, 0, math.radians(sub.get("rot_z", 0)))
    holder.scale = (sub.get("scale", 1),) * 3
    hide = ["icosphere"] + [h.lower() for h in sub.get("hide", [])]
    for o in new:
        if o.type == "MESH":
            if any(h in o.name.lower() for h in hide):
                o.hide_render = True
                o.hide_viewport = True
            else:
                visible.append(o)
        if o.type == "LIGHT" and not sub.get("keep_lights", True):
            o.hide_render = True
    arm = [o for o in new if o.type == "ARMATURE"]
    for a in arm:
        ad = a.animation_data_create()
        ad.action = None
        for b in a.pose.bones:
            b.matrix_basis.identity()
        if sub.get("action"):
            act = None
            for x in new_acts:
                if sub["action"].lower() in x.name.lower():
                    act = x
            if act is None:
                raise SystemExit("no action %r in %s" % (sub["action"], [x.name for x in new_acts]))
            # One NLA strip per subject, offset so the shared scene frame
            # samples this subject's own clip frame.
            track = ad.nla_tracks.new()
            strip = track.strips.new(act.name, int(SCENE_FRAME + act.frame_range[0] - sub.get("frame", 0)), act)
            if hasattr(strip, "action_slot") and len(act.slots):
                strip.action_slot = act.slots[0]
            strip.extrapolation = "HOLD"
    sub["_objs"] = [o for o in new if o.type == "MESH" and o in visible]
    sub["_holder"] = holder
    em = sub.get("emission", 1.0)
    if em != 1.0:
        for o in new:
            for s in o.material_slots:
                m = s.material
                if m is None or m.get("_emscaled"):
                    continue
                m["_emscaled"] = 1
                n = m.node_tree.nodes.get("Principled BSDF") if m.node_tree else None
                if n is not None:
                    n.inputs["Emission Strength"].default_value *= em
    sub["_frame"] = sub.get("frame", 0)

sc.frame_set(SCENE_FRAME)
bpy.context.view_layer.update()


def eval_points(objs):
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in objs:
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        mw = e.matrix_world
        vs = list(m.vertices)
        step = max(1, len(vs) // 4000)
        out += [mw @ v.co for v in vs[::step]]
        e.to_mesh_clear()
    return out


# Animated subjects stand on z=0 by their lowest posed point; static props
# keep their authored ground plane (their buried bases stay buried).
for sub in spec["subjects"]:
    if sub.get("drop", False) and sub["_objs"]:
        z = min(p.z for p in eval_points(sub["_objs"]))
        sub["_holder"].location.z -= z
    sub["_holder"].location.z += sub.get("lift", 0)
bpy.context.view_layer.update()
pts = eval_points(visible)
# Framing ignores geometry under the floor.
pts = [p for p in pts if p.z >= -0.001] or pts
lo = Vector([min(p[i] for p in pts) for i in range(3)])
hi = Vector([max(p[i] for p in pts) for i in range(3)])
size = (hi - lo).length
center = (lo + hi) / 2
print("BOUNDS", tuple(lo), tuple(hi))

# Camera.
yaw = math.radians(G("yaw", 35))
pitch = math.radians(G("pitch", 12))
cam_d = bpy.data.cameras.new("cam")
cam_d.lens = G("lens", 85)
cam_d.sensor_width = 36
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
w, h = G("res", [3000, 3000])
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.resolution_percentage = 100
fwd = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch)))
aim = center.copy() + Vector(G("aim_offset", [0, 0, 0])) * size
margin = G("margin", 0.12)
bias = G("frame_bias", [0, 0])
dist = size * 2
for _ in range(40):
    cam.location = aim + fwd * dist
    cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    ps = [world_to_camera_view(sc, cam, p) for p in pts[:: max(1, len(pts) // 3000)]]
    xs = [p.x for p in ps]
    ys = [p.y for p in ps]
    ex = max(max(xs) - min(xs), max(ys) - min(ys) * 1.0)
    span_x = max(xs) - min(xs)
    span_y = max(ys) - min(ys)
    fill = max(span_x / (1 - 2 * margin), span_y / (1 - 2 * margin))
    # Recenter the projected bounds.
    cx = (max(xs) + min(xs)) / 2 - 0.5 - bias[0]
    cy = (max(ys) + min(ys)) / 2 - 0.5 - bias[1]
    right = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    up = cam.matrix_world.to_3x3() @ Vector((0, 1, 0))
    fov_w = 2 * dist * math.tan(cam_d.angle_x / 2)
    fov_h = fov_w * h / w
    aim += right * cx * fov_w * 0.8 + up * cy * fov_h * 0.8
    dist *= fill ** 0.8
print("PROJ", min(xs), max(xs), min(ys), max(ys))
cam_d.clip_start = dist * 0.01
cam_d.clip_end = dist * 50
print("CAM dist", dist, "size", size)

# Backdrop: a floor that sweeps up into a wall behind the subjects.
import bmesh

bm = bmesh.new()
R = size * 0.9
depth = size * G("sweep_depth", 2.5)
front = size * 6
wall = size * 6
width = size * 14
prof = [(-front, 0)]
n = 24
for i in range(n + 1):
    a = i / n * math.pi / 2
    prof.append((depth + math.sin(a) * R, R - math.cos(a) * R))
prof.append((depth + R, R + wall))
verts = []
for x in (-width / 2, width / 2):
    verts.append([bm.verts.new((x, y, z)) for y, z in prof])
for i in range(len(prof) - 1):
    bm.faces.new((verts[0][i], verts[0][i + 1], verts[1][i + 1], verts[1][i]))
me = bpy.data.meshes.new("sweep")
bm.to_mesh(me)
for p in me.polygons:
    p.use_smooth = True
sweep = bpy.data.objects.new("sweep", me)
sc.collection.objects.link(sweep)
# Turn the sweep so its wall sits behind the subject as seen from the camera.
sweep.rotation_euler = (0, 0, yaw)
sweep.location = Vector((center.x, center.y, 0))
mat = bpy.data.materials.new("snow backdrop")
mat.use_nodes = True
bsdf = mat.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (*G("ground", [0.80, 0.82, 0.85]), 1)
bsdf.inputs["Roughness"].default_value = 0.75
me.materials.append(mat)
if G("shadow_catcher", False):
    sweep.is_shadow_catcher = True

# World: a cool sky gives blue shadow and a cool ambient.
world = bpy.data.worlds.new("sky")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (*G("sky", [0.42, 0.55, 0.78]), 1)
bg.inputs["Strength"].default_value = G("sky_strength", 0.35)

# Lights, placed relative to the camera so the key lands upper left on screen.
cam_az = math.atan2(fwd.y, fwd.x)  # direction from subject to camera


def place(name, az_rel, el, power, color, sz, dist_mul=2.2):
    # Positive az_rel swings the light to screen left.
    a = cam_az - math.radians(az_rel)
    e = math.radians(el)
    d = size * dist_mul
    direction = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
    L = bpy.data.lights.new(name, "AREA")
    L.shape = "DISK"
    L.size = sz * size
    L.energy = power * d * d
    L.color = color
    ob = bpy.data.objects.new(name, L)
    sc.collection.objects.link(ob)
    tgt = center + Vector((0, 0, size * 0.05))
    ob.location = tgt + direction * d
    ob.rotation_euler = (tgt - ob.location).to_track_quat("-Z", "Y").to_euler()
    return ob


kp = G("key_power", 60)
place("key", G("key_az", 70), G("key_el", 40), kp, (1.0, 0.92, 0.80), G("key_size", 0.35))
place("fill", G("fill_az", -75), G("fill_el", 15), kp * G("fill_ratio", 0.18), (0.66, 0.78, 0.94), 1.2)
place("rim", G("rim_az", -150), G("rim_el", 35), kp * G("rim_power", 0.35), (0.85, 0.92, 1.0), 0.5)

# Render settings.
sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "HIP"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == "HIP"
    sc.cycles.device = "GPU" if G("gpu", True) else "CPU"
except Exception:
    sc.cycles.device = "CPU"
sc.cycles.samples = G("samples", 256)
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = G("look", "AgX - Medium High Contrast")
except TypeError:
    pass
sc.view_settings.exposure = G("exposure", 0.0)
sc.render.film_transparent = False
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGB"
sc.render.image_settings.color_depth = "8"
out_path = spec["out"]
if not os.path.isabs(out_path):
    out_path = os.path.join(os.environ.get("THAW_PROMO_OUT", "."), out_path)
sc.render.filepath = out_path
bpy.ops.render.render(write_still=True)
print("WROTE", out_path)
