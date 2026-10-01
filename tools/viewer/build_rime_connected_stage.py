"""Offline Rime/Glass connected-landform blockout at the native cameras.

Run with Blender 5.2 in background mode. This produces review images only;
it does not alter viewer assets or public terrain. A native integration must
replace the corresponding ground/shelf triangles with this shared topology.
"""

from __future__ import annotations

import math
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector


ROOT = Path(__file__).resolve().parents[2]
OUT = Path("/tmp/rime_connected_stage")
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)


def smooth(a: float, b: float, x: float) -> float:
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3.0 - 2.0 * t)


def material(name: str, color: tuple[float, float, float], roughness: float):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    shader = nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1.0)
    shader.inputs["Roughness"].default_value = roughness
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 23.0
    noise.inputs["Detail"].default_value = 3.0
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.14
    bump.inputs["Distance"].default_value = 0.12
    mat.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    mat.node_tree.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return mat


materials = [
    material("weathered glacial rock", (0.17, 0.21, 0.21), 0.96),
    material("blue mineral ice", (0.31, 0.43, 0.45), 0.72),
    material("wind-packed snow", (0.48, 0.54, 0.53), 0.94),
    material("moraine transition", (0.26, 0.28, 0.25), 0.98),
]

# Textured scan material is a CC0 Poly Haven derivative already shipped by
# the viewer. It is projected along the face instead of becoming a mesh slab.
texture = bpy.data.images.load(
    str(ROOT / "thaw-viewer/assets/materials/rock_face_04_albedo_neutral_512.png")
)
rock_nodes = materials[0].node_tree.nodes
rock_shader = rock_nodes.get("Principled BSDF")
rock_tex = rock_nodes.new("ShaderNodeTexImage")
rock_tex.image = texture
rock_tex.extension = "REPEAT"
rock_mix = rock_nodes.new("ShaderNodeMixRGB")
rock_mix.blend_type = "MULTIPLY"
rock_mix.inputs[0].default_value = 0.83
rock_mix.inputs[2].default_value = (0.26, 0.34, 0.34, 1.0)
materials[0].node_tree.links.new(rock_tex.outputs["Color"], rock_mix.inputs[1])
materials[0].node_tree.links.new(rock_mix.outputs["Color"], rock_shader.inputs["Base Color"])

# An explicit section carries the buried bank, steep exposed face, cap and
# rear slope in one strip. Adjacent rows share vertices, including every
# break along the crest; there is no separate sidewall or floating overlay.
section = [
    (24.0, 0.0), (32.0, 0.4), (40.0, 2.0), (47.0, 4.5),
    (54.0, 8.2), (63.0, 13.1), (72.0, 16.3), (86.0, 17.4),
    (105.0, 15.6), (125.0, 10.0), (145.0, 3.0), (160.0, 0.0),
]
xs = [73.0 + i * 2.4 for i in range(75)]
verts = []
for row, (bank, base_height) in enumerate(section):
    for x in xs:
        along = x - 90.0
        wander = 6.0 * math.sin(along * 0.043) + 2.0 * math.sin(along * 0.103 + 0.7)
        y = 30.0 - bank - wander
        envelope = smooth(73.0, 91.0, x) * (1.0 - smooth(230.0, 251.0, x))
        crest = 1.0 + 0.11 * math.sin(along * 0.047) + 0.06 * math.sin(along * 0.129)
        channel = 0.0
        for center, width, depth in [(22.0, 10.0, 5.0), (82.0, 13.0, 6.1), (139.0, 11.0, 4.5)]:
            meander = center + 0.11 * bank + 2.5 * math.sin(bank * 0.06 + center)
            channel += depth * math.exp(-((along - meander) / width) ** 2)
        channel *= smooth(33.0, 69.0, bank) * (1.0 - smooth(139.0, 175.0, bank))
        rubble = (0.55 * math.sin(along * 0.43 + row * 1.7)
                  + 0.35 * math.cos(along * 0.76 - row * 0.8))
        rubble *= smooth(20.0, 39.0, bank) * (1.0 - smooth(66.0, 85.0, bank))
        z = max(0.0, (base_height * crest - channel + rubble) * envelope)
        verts.append((x, -y, z))
faces = []
for j in range(len(section) - 1):
    for i in range(len(xs) - 1):
        a = j * len(xs) + i
        faces.append((a, a + 1, a + len(xs) + 1, a + len(xs)))
mesh = bpy.data.meshes.new("one connected Rime cap face bank and toe")
mesh.from_pydata(verts, [], faces)
mesh.update()
obj = bpy.data.objects.new(mesh.name, mesh)
bpy.context.collection.objects.link(obj)
for mat in materials:
    mesh.materials.append(mat)
uv = mesh.uv_layers.new(name="face projection")
for j in range(len(section) - 1):
    for i in range(len(xs) - 1):
        poly = mesh.polygons[j * (len(xs) - 1) + i]
        if j <= 2:
            poly.material_index = 3
        elif j <= 6:
            poly.material_index = 0
        elif j <= 8:
            poly.material_index = 1
        else:
            poly.material_index = 2
        poly.use_smooth = j < 3 or j > 8
        for loop_index in poly.loop_indices:
            v = verts[mesh.loops[loop_index].vertex_index]
            uv.data[loop_index].uv = ((v[0] - 73.0) / 41.0, -v[1] / 31.0)

world = bpy.data.worlds.new("overcast cold daylight")
bpy.context.scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.46, 0.52, 0.52, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.48
sun = bpy.data.lights.new("soft north light", "SUN")
sun.energy = 1.1
sun.angle = math.radians(9.0)
sun_obj = bpy.data.objects.new(sun.name, sun)
bpy.context.collection.objects.link(sun_obj)
sun_obj.rotation_euler = (math.radians(31), math.radians(-28), math.radians(24))

camera_data = bpy.data.cameras.new("Bevy isometric review camera")
camera_data.type = "ORTHO"
camera = bpy.data.objects.new(camera_data.name, camera_data)
bpy.context.collection.objects.link(camera)
bpy.context.scene.camera = camera
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast"

for name, center, squash, scale in [
    ("full", (47.8, -9.0), 0.56, 0.253),
    ("seat", (87.8, 40.2), 0.43, 0.094),
]:
    rise = math.sqrt(1.0 - squash * squash)
    root_two = math.sqrt(2.0)
    right = Vector((1.0 / root_two, -1.0 / root_two, 0.0))
    up = Vector((squash / root_two, squash / root_two, rise))
    back = right.cross(up)
    target = Vector((center[0], -center[1], 0.0))
    camera.location = target + back * 640.0
    # Convert Bevy's world x/z ground axes into Blender x/-y before setting
    # the orthographic basis. Blender's default tracking up rolls this view.
    camera.rotation_euler = Matrix((right, up, back)).transposed().to_euler()
    if name == "full":
        basis = camera.rotation_euler.to_matrix()
        print("camera basis", tuple(round(v, 3) for v in basis @ Vector((1, 0, 0))),
              tuple(round(v, 3) for v in basis @ Vector((0, 1, 0))))
    # Blender's orthographic scale is the image width; Bevy rig.scale is
    # world units per pixel. Using image height here magnifies by 16:9.
    camera_data.ortho_scale = 1920.0 * scale
    bpy.context.view_layer.update()
    for label, point in [("Rime", (90.0, 30.0)), ("Glass", (180.0, 30.0))]:
        projected = world_to_camera_view(scene, camera, Vector((point[0], -point[1], 0.0)))
        print(f"{name} {label} ground: ({projected.x * 1920:.1f}, {(1-projected.y)*1080:.1f})")
    scene.render.filepath = str(OUT / f"{name}_patch.png")
    bpy.ops.render.render(write_still=True)

print(f"Wrote {OUT}; one mesh, {len(verts)} shared vertices, {len(faces)} quads")
