"""Blender render of the four scientist suit GLBs as HUD portraits.

A three-quarter bust of each role (surveyor, engineer, biologist, cartographer) from its
suit GLB, framed on the helmet and shoulders, lit by a near-white key from
the upper left, a cool fill, a warm rim and a visor glint, on a dark glass
disk for the HUD's round portrait frames.
Writes
thaw-viewer/assets/ui/portrait_<role>.png (256 px square).

Curie and Dewar speak from the station and have no suit GLB. The crew order
gives them the surveyor's and engineer's suits and the fifth and sixth identity
colors, so each is that suit with its cloth dyed.

Usage:
    blender --background --python tools/viewer/render_scientist_portraits.py
    blender --background --python tools/viewer/render_scientist_portraits.py -- curie dewar
"""

from pathlib import Path

import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
ROLES = ["surveyor", "engineer", "biologist", "cartographer", "curie", "dewar"]
# Portraits made from another role's suit: the suit, and the sRGB color its warm
# cloth takes. The colors are the fifth and sixth entries of AGENTS_ART in
# thaw-viewer/src/palette.rs, as muted as the other suits' cloth. Dewar's is a
# little bluer, to stay apart from Margulis's green.
DYED = {"curie": ("surveyor", (0.44, 0.52, 0.80)), "dewar": ("engineer", (0.44, 0.68, 0.70))}
SIZE = 256


def dyed(rgb, color):
    """The sRGB colors `rgb` (n by 3) with their red turned to `color`, each
    keeping its painted shading. Other colors come back unchanged."""
    import numpy as np

    top, low = rgb.max(1), rgb.min(1)
    red = (rgb[:, 0] >= top) & (top > 0.02)
    strength = np.where(red, (top - low) / np.maximum(top, 1e-4), 0.0)
    mix = np.clip((strength - 0.3) / 0.2, 0.0, 1.0)[:, None]
    full = mix[:, 0] > 0.9
    if not full.any():
        return rgb
    # The brightest red maps to `color`.
    shade = np.clip(top / np.percentile(top[full], 90), 0.0, 1.1)[:, None]
    new = np.clip(np.array(color, dtype=np.float32) * shade, 0.0, 1.0)
    return rgb * (1.0 - mix) + new * mix


def dye(color: tuple[float, float, float]) -> None:
    """Turn the suit's red cloth and helmet shell to `color`. The off-white
    bands, the grey harness and the visor stay as they are."""
    import numpy as np

    for img in bpy.data.images:
        if img.colorspace_settings.name != "sRGB":
            continue
        px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)
        px[:, :3] = dyed(px[:, :3], color)
        img.pixels[:] = px.ravel()
        img.update()
    for mesh in bpy.data.meshes:
        for colors in mesh.color_attributes:
            px = np.empty(len(colors.data) * 4, dtype=np.float32)
            colors.data.foreach_get("color_srgb", px)
            px = px.reshape(-1, 4)
            px[:, :3] = dyed(px[:, :3], color)
            colors.data.foreach_set("color_srgb", px.ravel())


def render(role: str) -> None:
    suit, color = DYED.get(role, (role, None))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(
        filepath=str(ROOT / f"thaw-viewer/assets/mesh/thaw_scientist_{suit}.glb")
    )
    if color is not None:
        dye(color)
    # Frame on the body and keep all attached equipment visible.
    # The suit's baked emission (its glow in the game's lighting) would
    # flatten the bust; the portrait is shaded by its own lights alone.
    for m in bpy.data.materials:
        node = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if node is not None:
            node.inputs["Emission Strength"].default_value = 0.0
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    body = [o for o in meshes if "suit" in o.name.lower()]
    for o in meshes:
        if o.name.lower().startswith("icosphere"):
            o.hide_render = True
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for o in body:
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


for role in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ROLES):
    render(role)
