"""Blender render of the three scientist suit GLBs as HUD portraits.

A three-quarter bust of each role (surveyor, engineer, biologist) from its
suit GLB, framed on the helmet and shoulders, lit by a near-white key from
the upper left, a cool fill, a warm rim and a visor glint, on a dark glass
disk for the HUD's round portrait frames.
Writes
thaw-viewer/assets/ui/portrait_<role>.png (256 px square).

Usage:
    blender --background --python tools/viewer/render_scientist_portraits.py
"""

from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
ROLES = ["surveyor", "engineer", "biologist"]
SIZE = 256


def render(role: str) -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(
        filepath=str(ROOT / f"thaw-viewer/assets/mesh/thaw_scientist_{role}.glb")
    )
    # The suit is the one mesh at figure scale; the bone-parented role
    # parts come in at centimeter bounds in the rest pose and the icosphere
    # is a hidden helper, so they are left out of the render.
    # The suit's baked emission (its glow in the game's lighting) would
    # flatten the bust; the portrait is shaded by its own lights alone.
    for m in bpy.data.materials:
        node = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if node is not None:
            node.inputs["Emission Strength"].default_value = 0.0
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    suit = [o for o in meshes if "suit" in o.name.lower()]
    for o in meshes:
        if o not in suit:
            o.hide_render = True
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for o in suit:
        for corner in o.bound_box:
            w = o.matrix_world @ Vector(corner)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    height = hi.z - lo.z
    # The bust: helmet and shoulders, the top third of the figure.
    target = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, hi.z - height * 0.17))

    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 32
    sc.render.resolution_x = SIZE
    sc.render.resolution_y = SIZE
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    # Brighter than the first cut, so each suit's lit side reads at its
    # role color (lemon, pink, mint) rather than olive or mauve.
    sc.view_settings.exposure = 0.6

    world = bpy.data.worlds.new("cold studio")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.05, 0.07, 0.09, 1)
    # A dark cool ambient: the shadow side reads 20-30 L* under the lit, and
    # the visor reflects dark glass, not a grey studio.
    bg.inputs["Strength"].default_value = 1.0

    reach = height * 2.2
    # The camera looks from (0.55, -0.85); its screen left is (-0.85, -0.55).
    # A near-white three-quarter key from the upper left, a cool fill low
    # from the right, a warm rim behind, and a small hard glint light near
    # the lens so the visor shows one highlight.
    for offset, power, size, color in [
        ((-0.35, -0.95, 0.9), 170, 1.0, (1.0, 0.97, 0.93)),
        ((1.05, 0.07, 0.1), 90, 1.6, (0.78, 0.88, 1.0)),
        ((-0.9, 1.0, 0.9), 90, 1.0, (1.0, 0.80, 0.60)),
        ((0.2, -1.0, 0.55), 25, 0.04, (1.0, 1.0, 1.0)),
    ]:
        light = bpy.data.lights.new("softbox", "AREA")
        light.energy = power
        light.shape = "DISK"
        light.size = size * height
        light.color = color
        ob = bpy.data.objects.new("softbox", light)
        sc.collection.objects.link(ob)
        ob.location = target + Vector(offset) * reach
        ob.rotation_euler = (target - ob.location).to_track_quat("-Z", "Y").to_euler()

    cam_data = bpy.data.cameras.new("portrait")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = height * 0.44
    cam = bpy.data.objects.new("portrait", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    # Three quarters from the front (glTF +Z forward becomes Blender -Y),
    # a little above the visor.
    cam.location = target + Vector((0.55, -0.85, 0.22)).normalized() * reach
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()

    sc.frame_set(0)
    out = ROOT / f"thaw-viewer/assets/ui/portrait_{role}.png"
    sc.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    circle_mask(out)


# The panel glass, rgba(10,18,28): the bust sits on dark glass in its disk.
BACKDROP = (10 / 255, 18 / 255, 28 / 255)


def circle_mask(path: Path) -> None:
    """Lay the render on a dark glass backdrop and cut it to a disk with a
    soft 1.5 px edge: bevy_ui clips to rectangles, so the HUD's round
    portrait frame needs round art."""
    import numpy as np

    img = bpy.data.images.load(str(path))
    w, h = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    yy, xx = np.mgrid[0:h, 0:w]
    r = min(w, h) / 2.0
    d = np.sqrt((xx + 0.5 - w / 2.0) ** 2 + (yy + 0.5 - h / 2.0) ** 2)
    a = px[..., 3:4]
    px[..., :3] = px[..., :3] * a + np.array(BACKDROP, dtype=np.float32) * (1.0 - a)
    px[..., 3] = np.clip((r - d) / 1.5, 0.0, 1.0)
    img.pixels[:] = px.ravel()
    img.filepath_raw = str(path)
    img.file_format = "PNG"
    img.save()


for role in ROLES:
    render(role)
