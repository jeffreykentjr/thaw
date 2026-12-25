"""Draw Kepler's sketch of the ice, the closing picture of One more reading.

    blender -b --factory-startup -t 4 --python-exit-code 1 \
        --python tools/viewer/draw_kepler_sketch.py -- OUTPUT.webp

The scene says the sketch has a low shape in the corner that Kepler took for
part of the bank. This models the ice face and the bank at its foot, lays the
game's own stalker along the bank, and turns the shading and the surface
directions into pencil on a field notebook page. The seed is fixed.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
import sys
import tempfile

import bpy
from mathutils import Vector
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
STALKER = ROOT / "thaw-viewer/assets/mesh/thaw_stalker.glb"
WIDTH, HEIGHT = 960, 540
# Drawn at twice the size, then halved, so the strokes stay fine.
SCALE = 2
SEED = 616


def grid(name: str, points: np.ndarray) -> bpy.types.Object:
    """A mesh from rows and columns of points."""
    rows, columns, _ = points.shape
    i = np.arange(rows * columns).reshape(rows, columns)
    faces = np.stack((i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]), -1).reshape(-1, 4)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points.reshape(-1, 3).tolist(), [], faces.tolist())
    thing = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(thing)
    return thing


def ice_face(rng: np.random.Generator) -> None:
    """Broken slabs above and below one boundary that slants across the face."""
    x, z = np.meshgrid(np.linspace(-26, 26, 1500), np.linspace(-1, 17, 560))
    boundary = 7.4 + 0.10 * x + 0.35 * np.sin(x * 0.55) + 0.18 * np.sin(x * 1.7 + 1)
    above = z > boundary
    depth = np.zeros_like(x)
    # Tall slabs above the line, squat ones below it.
    for part, count, tall in ((above, 46, 0.34), (~above, 80, 0.85)):
        seeds = np.column_stack((rng.uniform(-27, 27, count), rng.uniform(-1, 18, count)))
        reach = np.stack([(x - a) ** 2 + ((z - b) * tall) ** 2 for a, b in seeds])
        nearest = reach.argmin(axis=0)
        face = rng.uniform(-1, 1, (count, 3)) * (0.75, 0.16, 0.10)
        flat = face[nearest]
        slab = flat[..., 0] + flat[..., 1] * (x - seeds[nearest, 0]) + flat[..., 2] * (z - seeds[nearest, 1])
        depth = np.where(part, slab, depth)
    depth += np.where(above, 0.0, -0.9)
    top = 12.1 + 1.0 * np.sin(x * 0.31 + 0.6) + 0.5 * np.sin(x * 0.93)
    grid("ice face", np.stack((x, depth, np.minimum(z, top)), -1))


def bank() -> None:
    """Snow drifted in low humps along the foot of the ice."""
    x, y = np.meshgrid(np.linspace(-26, 26, 420), np.linspace(-20, 0.6, 180))
    z = 0.10 * np.sin(x * 0.7 + y * 0.4) + 0.07 * np.sin(x * 1.3 - y)
    humps = ((-19, -2.6, 2.3, 4.2), (-11, -2.2, 1.5, 3.4), (-3.5, -2.4, 1.9, 4.0), (4.5, -2.0, 1.3, 3.0),
             (20.5, -3.6, 2.5, 4.2), (14.5, -6.2, 0.95, 5.0), (3.6, -3.4, 1.1, 2.2))
    for at, near, tall, wide in humps:
        z += tall * np.exp(-(((x - at) / wide) ** 2) - ((y - near) / 1.9) ** 2)
    z += 0.9 * np.exp(-((y - 0.2) / 1.2) ** 2)
    grid("bank", np.stack((x, y, z), -1))


def stalker(at: tuple[float, float, float], size: float, turn: float) -> None:
    """The animal, crouched, in the pose the game gives it."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(STALKER))
    new = [o for o in bpy.data.objects if o not in before]
    rig = next(o for o in new if o.type == "ARMATURE")
    clip = bpy.data.actions["Threat"]
    for track in rig.animation_data.nla_tracks:
        track.mute = True
    rig.animation_data.action = clip
    rig.animation_data.action_slot = clip.slots[0]
    first, last = clip.frame_range
    bpy.context.scene.frame_set(round(first + (last - first) * 0.55))
    root = bpy.data.objects.new("stalker", None)
    bpy.context.collection.objects.link(root)
    for thing in new:
        if thing.name.startswith("Icosphere"):
            thing.hide_render = True
        if thing.parent is None:
            thing.parent = root
    root.location, root.scale, root.rotation_euler = at, (size,) * 3, (0, 0, turn)


def flat(name: str, color: tuple[float, float, float]) -> bpy.types.Material:
    """One color however the light falls, to tell the parts of the scene apart."""
    paint = bpy.data.materials.new(name)
    paint.use_nodes = True
    nodes = paint.node_tree.nodes
    nodes.clear()
    shader = nodes.new("ShaderNodeEmission")
    shader.inputs["Color"].default_value = (*color, 1)
    paint.node_tree.links.new(shader.outputs[0], nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    return paint


def material(kind: str) -> bpy.types.Material:
    """Plain chalk for the light, or the surface direction as a color."""
    paint = bpy.data.materials.new(kind)
    paint.use_nodes = True
    nodes, links = paint.node_tree.nodes, paint.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    if kind == "light":
        shader = nodes.new("ShaderNodeBsdfDiffuse")
        shader.inputs["Color"].default_value = (0.8, 0.8, 0.8, 1)
    else:
        shader = nodes.new("ShaderNodeEmission")
        half = nodes.new("ShaderNodeVectorMath")
        half.operation = "MULTIPLY_ADD"
        half.inputs[1].default_value = half.inputs[2].default_value = (0.5, 0.5, 0.5)
        links.new(nodes.new("ShaderNodeNewGeometry").outputs["Normal"], half.inputs[0])
        links.new(half.outputs[0], shader.inputs["Color"])
    links.new(shader.outputs[0], out.inputs["Surface"])
    return paint


def render(kind: str, folder: Path) -> np.ndarray:
    scene = bpy.context.scene
    paint = None if kind == "parts" else material(kind)
    for thing in bpy.data.objects:
        if thing.type == "MESH":
            part = {"ice face": (1, 0, 0), "bank": (0, 1, 0)}.get(thing.name, (0, 0, 1))
            thing.data.materials.clear()
            thing.data.materials.append(paint or flat(f"part {thing.name}", part))
    scene.cycles.samples = 48 if kind == "light" else 8
    scene.render.filepath = str(folder / f"{kind}.png")
    bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(scene.render.filepath)
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(pixels)
    pixels = pixels.reshape(HEIGHT * SCALE, WIDTH * SCALE, 4)[::-1].astype(float)
    # The sky is bare paper.
    return pixels[..., :3] * pixels[..., 3:] + 1 - pixels[..., 3:]


def blur(a: np.ndarray, down: float, across: float, turn: float = 0.0) -> np.ndarray:
    """A Gaussian stretched along one direction, by Fourier transform."""
    v, u = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None]
    c, s = math.cos(turn), math.sin(turn)
    along, over = u * c + v * s, v * c - u * s
    keep = np.exp(-2 * math.pi**2 * ((along * across) ** 2 + (over * down) ** 2))
    return np.fft.irfft2(np.fft.rfft2(a) * keep, a.shape)


def unit_noise(rng: np.random.Generator, shape: tuple[int, int], *size: float) -> np.ndarray:
    n = blur(rng.standard_normal(shape), *size)
    return (n - n.mean()) / n.std()


def moved(a: np.ndarray, rng: np.random.Generator, far: float) -> np.ndarray:
    """The same lines again from an unsteady hand."""
    shape = a.shape[:2]
    dy, dx = (unit_noise(rng, shape, 55, 55) * far for _ in range(2))
    y, x = np.indices(shape)
    return a[np.clip(y + dy, 0, shape[0] - 1).astype(int), np.clip(x + dx, 0, shape[1] - 1).astype(int)]


def pencil(light: np.ndarray, normal: np.ndarray, parts: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    shape = light.shape
    soft = np.stack([blur(normal[..., i], 1.6, 1.6) for i in range(3)], -1)
    edge = sum(np.abs(np.gradient(soft, axis=k)).sum(-1) for k in (0, 1))
    edge = np.clip((edge - 0.035) / 0.20, 0, 1) ** 0.8
    press = np.clip(0.72 + 0.22 * unit_noise(rng, shape, 40, 40), 0.25, 1)
    lines = np.maximum(moved(edge, rng, 1.6), 0.55 * moved(edge, rng, 4.5)) * press
    # The snow is left bare. The animal is a few broken lines of the bank.
    ice, animal = blur(parts[..., 0] * (parts[..., 1] < 0.5), 6, 6), parts[..., 2] * (parts[..., 1] < 0.5)
    animal = blur(animal, 4, 4)
    broken = np.clip(0.62 + 0.45 * unit_noise(rng, shape, 22, 22), 0.15, 1)
    lines *= 1 - animal * (1 - 0.95 * broken)
    # A slab is shaded along its own slope.
    lean = np.digitize(blur(normal[..., 0], 5, 5), (0.44, 0.56))
    # Three directions of hatching, each laid only where it is darker.
    tone = blur(light, 5, 5)
    dark, bright = np.percentile(tone[light < 0.995], (2, 97))
    tone = (tone - dark) / (bright - dark)
    hatch = np.zeros(shape)
    for turn, below, weight in ((-1.05, 0.78, 0.50), (-0.75, 0.46, 0.50), (0.55, 0.22, 0.45)):
        ways = [unit_noise(rng, shape, 1.5, 60, turn + tilt) for tilt in (-0.35, 0.0, 0.40)]
        stroke = np.clip(0.5 + 0.75 * np.choose(lean, ways), 0, 1)
        hatch += weight * stroke * np.clip((below - tone) / 0.22, 0, 1)
    hatch *= np.clip(ice + 0.6 * animal + 0.12, 0, 1)
    tooth = np.clip(0.80 + 0.22 * unit_noise(rng, shape, 0.9, 0.9), 0.3, 1.15)
    return np.clip((0.95 * lines + 0.85 * hatch) * tooth, 0, 0.93)


def page(marks: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Graphite on a ruled page, left open at the edges of the drawing."""
    y, x = np.indices(marks.shape)
    h, w = marks.shape
    ragged = 26 * unit_noise(rng, marks.shape, 30, 30)
    inside = np.minimum.reduce([x - 0.05 * w, 0.95 * w - x, y - 0.15 * h, 0.85 * h - y]) + ragged
    marks = marks * np.clip(inside / 60, 0, 1)
    paper = 0.86 + 0.008 * unit_noise(rng, marks.shape, 1.2, 1.2) + 0.012 * unit_noise(rng, marks.shape, 160, 160)
    paper = paper[..., None] * np.array([1.0, 0.985, 0.945])
    rule = np.clip(1 - np.abs((y % 72) - 36) / 1.3, 0, 1)[..., None] * 0.10
    paper = paper * (1 - rule * np.array([1.0, 0.6, 0.25]))
    ink = np.array([0.17, 0.18, 0.21])
    return paper * (1 - marks[..., None]) + ink * marks[..., None]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--quality", type=int, default=88)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    rng = np.random.default_rng(SEED)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.render.resolution_x, scene.render.resolution_y = WIDTH * SCALE, HEIGHT * SCALE
    scene.view_settings.view_transform = "Raw"
    scene.render.film_transparent = True
    ice_face(rng)
    bank()
    stalker((12.0, -4.4, -0.5), 0.44, math.radians(-90))
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle = 2.6, 0.05
    sun.rotation_euler = Vector((0.75, 0.62, -0.80)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(sun)
    scene.world = bpy.data.worlds.new("sky")
    scene.world.color = (0.16, 0.16, 0.16)
    lens = bpy.data.cameras.new("eye")
    # The scene crops a picture to the middle two thirds of its height.
    lens.lens = 27
    eye = bpy.data.objects.new("eye", lens)
    eye.location = (0, -31, 6.4)
    eye.rotation_euler = Vector((0, 31, -0.2)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(eye)
    scene.camera = eye
    with tempfile.TemporaryDirectory(prefix="thaw-sketch-") as scratch:
        light = render("light", Path(scratch))[..., 0]
        normal = render("normal", Path(scratch))
        parts = render("parts", Path(scratch))
    drawn = page(pencil(light, normal, parts, rng), rng)
    drawn = drawn.reshape(HEIGHT, SCALE, WIDTH, SCALE, 3).mean(axis=(1, 3))
    image = bpy.data.images.new("sketch", WIDTH, HEIGHT)
    rgba = np.concatenate((np.clip(drawn, 0, 1), np.ones((HEIGHT, WIDTH, 1))), -1)[::-1]
    image.pixels.foreach_set(rgba.astype(np.float32).ravel())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    image.file_format = "WEBP"
    image.save(filepath=str(args.output.resolve()), quality=args.quality)


if __name__ == "__main__":
    main()
