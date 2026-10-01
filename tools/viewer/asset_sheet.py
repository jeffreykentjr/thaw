#!/usr/bin/env python3
"""Render a review contact sheet for one or more GLB world assets.

One command per sheet, run with the repository Python (it starts Blender):

    .venv/bin/python tools/viewer/asset_sheet.py thaw-viewer/assets/mesh/thaw_station.glb \
        --out /tmp/sheets [--game-scale 1.0] [--label station]

Each sheet has five views (front, side, three-quarter, top and the viewer's
game camera) framed to the asset, then two strips rendered at the pixel size
the asset has in a 900 px wide viewer: the follow camera and the full map.
A role scientist stands beside the asset in both strips. The stats panel gives
triangles, materials, textures, bounds in GLB meters and in scientist heights,
and the file size. A JSON file with the same stats is written next to the PNG.

The game camera matches `fit_iso_camera` in thaw-viewer/src/camera.rs: an
orthographic view with yaw ISO_ANGLE (45 degrees) and ground squash
ISO_SQUASH (0.56), so the camera looks down asin(0.56), about 34 degrees.
`--game-scale` is the uniform scale the viewer spawns the GLB with (the
station uses 1.0; each scientist shell is 7.3 * 1.4). The strip pixel sizes
are calibrated from viewer captures at 900 by 740 (see PX_PER_UNIT).

Rendering uses EEVEE with a sun and a flat grey world, AgX view transform.
Set THAW_BLENDER to override the Blender executable (blender_path.py
lists the other places it looks).
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from blender_path import find_blender  # noqa: E402

BLENDER = find_blender()
ISO_ANGLE = math.pi / 4
ISO_SQUASH = 0.56
# Screen pixels per viewer world unit at 900 x 740, measured by overriding
# the station with a 40-unit bar lying along screen x and capturing
# tests/art_fixtures/art_fauna.thawrec at tick 2000: the follow camera
# (--camera follow --follow 0 --zoom 2.3) and the full map (--camera full).
PX_PER_UNIT = {"follow": 3.46, "full": 1.51}
SCIENTIST = ROOT / "thaw-viewer/assets/mesh/thaw_scientist_engineer.glb"
SCIENTIST_SCALE = 7.3 * 1.4  # agent scale * SCIENTIST_SHELL_SCALE in iso_world.rs
TILE = 360
STRIP = (900, 300)


# --------------------------------------------------------------------------
# Blender side
# --------------------------------------------------------------------------


def _blender_main(job: dict) -> None:
    import bpy
    from mathutils import Matrix, Vector

    out = Path(job["tiles"])
    out.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    def import_glb(path: str, scale: float, name: str):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=path)
        # The importer's bone display shapes are hidden meshes; drop them.
        for o in [o for o in bpy.data.objects if o not in before]:
            if o.type == "MESH" and not o.visible_get():
                bpy.data.objects.remove(o)
        new = [o for o in bpy.data.objects if o not in before]
        root = bpy.data.objects.new(name, None)
        scene.collection.objects.link(root)
        for o in new:
            if o.parent is None:
                o.parent = root
        root.scale = (scale, scale, scale)
        bpy.context.view_layer.update()
        return root, new

    def bounds(objects):
        lo = Vector((1e9, 1e9, 1e9))
        hi = Vector((-1e9, -1e9, -1e9))
        depsgraph = bpy.context.evaluated_depsgraph_get()
        for o in objects:
            if o.type != "MESH":
                continue
            ev = o.evaluated_get(depsgraph)
            mesh = ev.to_mesh()
            mw = o.matrix_world
            for v in mesh.vertices:
                p = mw @ v.co
                lo = Vector(map(min, lo, p))
                hi = Vector(map(max, hi, p))
            ev.to_mesh_clear()
        return lo, hi

    asset_root, asset_objs = import_glb(job["glb"], 1.0, "asset")
    # Stats in GLB meters, before any viewer scale.
    depsgraph = bpy.context.evaluated_depsgraph_get()
    tris = 0
    materials = set()
    for o in asset_objs:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(depsgraph)
        m = ev.to_mesh()
        m.calc_loop_triangles()
        tris += len(m.loop_triangles)
        ev.to_mesh_clear()
        for slot in o.material_slots:
            if slot.material:
                materials.add(slot.material.name)
    images = sorted(
        {(i.name, i.size[0], i.size[1]) for i in bpy.data.images if i.size[0] > 0}
    )
    lo, hi = bounds(asset_objs)
    size = hi - lo
    stats = {
        "triangles": tris,
        "materials": sorted(materials),
        "textures": [{"name": n, "w": w, "h": h} for n, w, h in images],
        "bounds_m": [round(size.x, 3), round(size.y, 3), round(size.z, 3)],
        "min_m": [round(lo.x, 3), round(lo.y, 3), round(lo.z, 3)],
        "animations": len(bpy.data.actions),
        "meshes": sum(1 for o in asset_objs if o.type == "MESH"),
    }

    # Look: EEVEE, AgX, one sun and a flat cool-grey world.
    scene.render.engine = "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 16
    scene.view_settings.view_transform = "AgX"
    scene.render.film_transparent = True
    world = bpy.data.worlds.new("sheet")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.45, 0.5, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    scene.world = world
    sun_data = bpy.data.lights.new("sun", "SUN")
    sun_data.energy = 3.2
    sun_data.angle = math.radians(4)
    sun = bpy.data.objects.new("sun", sun_data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(50), 0, math.radians(-35))

    cam_data = bpy.data.cameras.new("cam")
    cam_data.type = "ORTHO"
    cam_data.clip_start = 0.01
    cam_data.clip_end = 100000
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam

    def aim(direction: Vector, center: Vector, extent_objs, pad=1.12):
        """Point the ortho camera along -direction at center and fit bounds."""
        d = direction.normalized()
        cam.location = center + d * 5000.0
        # Straight down, keep +Y (the asset's back) at the top of the tile.
        rot = Vector((0, 0, 1)).rotation_difference(d) if d.z > 0.999 else d.to_track_quat("Z", "Y")
        cam.rotation_euler = rot.to_euler()
        bpy.context.view_layer.update()
        if extent_objs is None:
            return
        blo, bhi = bounds(extent_objs)
        inv = cam.matrix_world.inverted()
        xs, ys = [], []
        for x in (blo.x, bhi.x):
            for y in (blo.y, bhi.y):
                for z in (blo.z, bhi.z):
                    p = inv @ Vector((x, y, z))
                    xs.append(p.x)
                    ys.append(p.y)
        w = max(xs) - min(xs)
        h = max(ys) - min(ys)
        shift = cam.matrix_world.to_3x3() @ Vector(
            ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, 0)
        )
        cam.location += shift
        aspect = scene.render.resolution_x / scene.render.resolution_y
        cam_data.ortho_scale = max(w, h * aspect) * pad
        bpy.context.view_layer.update()

    def render(name: str):
        scene.render.filepath = str(out / f"{name}.png")
        bpy.ops.render.render(write_still=True)

    s = math.sin(ISO_ANGLE)
    h = math.sqrt(1 - ISO_SQUASH**2)
    # Bevy's camera offset (-s*h, squash, s*h) in glTF Y-up is this in
    # Blender's Z-up frame (x, -z, y).
    game_dir = Vector((-s * h, -s * h, ISO_SQUASH))
    center = (lo + hi) / 2
    views = {
        "front": Vector((0, -1, 0)),
        "side": Vector((1, 0, 0)),
        "three_quarter": Vector((0.7, -0.7, 0.55)),
        "top": Vector((0, 0, 1)),
        "game": game_dir,
    }
    scene.render.resolution_x = TILE
    scene.render.resolution_y = TILE
    for name, d in views.items():
        aim(d, center, asset_objs)
        render(name)

    # Game-size strips in viewer world units: asset at its spawn scale beside
    # a scientist shell, on a neutral ground plane that takes the shadow.
    asset_root.scale = (job["game_scale"],) * 3
    bpy.context.view_layer.update()
    glo, ghi = bounds(asset_objs)
    sci_root, sci_objs = import_glb(job["scientist"], SCIENTIST_SCALE, "scientist")
    slo, shi = bounds(sci_objs)
    # Stand the scientist on the asset's ground line, just right of the asset
    # as seen by the game camera (screen right is Blender (+1, -1, 0)).
    right = Vector((s, -s, 0))
    reach = max((Vector((x, y, 0)).dot(right)) for x in (glo.x, ghi.x) for y in (glo.y, ghi.y))
    sci_center = (slo + shi) / 2
    target = right * (reach + (shi.x - slo.x) * 0.9)
    sci_root.location = Vector((target.x - sci_center.x, target.y - sci_center.y, glo.z - slo.z))
    bpy.context.view_layer.update()
    slo, shi = bounds(sci_objs)
    stats["scientist_height_units"] = round(shi.z - slo.z, 3)
    stats["height_in_scientists"] = round((ghi.z - glo.z) / (shi.z - slo.z), 3)
    stats["game_scale"] = job["game_scale"]
    plane = bpy.data.meshes.new("ground")
    extent = 30 * max(ghi.x - glo.x, ghi.y - glo.y, 40)
    plane.from_pydata(
        [(-extent, -extent, 0), (extent, -extent, 0), (extent, extent, 0), (-extent, extent, 0)],
        [],
        [(0, 1, 2, 3)],
    )
    ground = bpy.data.objects.new("ground", plane)
    ground_mat = bpy.data.materials.new("ground")
    ground_mat.use_nodes = True
    ground_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
        0.33, 0.35, 0.37, 1)
    ground_mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    plane.materials.append(ground_mat)
    scene.collection.objects.link(ground)
    ground.location.z = glo.z
    scene.render.film_transparent = False
    mid = ((glo + ghi) / 2 + (slo + shi) / 2) / 2
    scene.render.resolution_x, scene.render.resolution_y = STRIP
    for name, px in job["px_per_unit"].items():
        aim(game_dir, mid, None)
        cam_data.ortho_scale = STRIP[0] / px
        bpy.context.view_layer.update()
        render(f"strip_{name}")
    (out / "stats.json").write_text(json.dumps(stats, indent=2))


# --------------------------------------------------------------------------
# Compositing side (repository Python with Pillow)
# --------------------------------------------------------------------------


def _compose(tiles: Path, glb: Path, label: str, dest: Path) -> dict:
    from PIL import Image, ImageDraw, ImageFont

    stats = json.loads((tiles / "stats.json").read_text())
    stats["file_bytes"] = glb.stat().st_size
    stats["glb"] = str(glb)
    names = ["front", "side", "three_quarter", "top", "game"]
    pad = 8
    width = len(names) * (TILE + pad) + pad
    height = pad + 22 + TILE + pad + 22 + STRIP[1] * 2 + pad * 3
    sheet = Image.new("RGB", (width, height), (38, 41, 46))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/usr/share/fonts/dejavu-sans-mono-fonts/DejaVuSansMono.ttf", 14)
    except OSError:
        font = ImageFont.load_default()
    checker = Image.new("RGB", (TILE, TILE), (92, 97, 104))
    y = pad
    for i, n in enumerate(names):
        x = pad + i * (TILE + pad)
        draw.text((x, y), n.replace("_", " "), fill=(220, 224, 230), font=font)
        tile = Image.open(tiles / f"{n}.png").convert("RGBA")
        base = checker.copy()
        base.paste(tile, (0, 0), tile)
        sheet.paste(base, (x, y + 20))
    y += 22 + TILE + pad
    for n in ("follow", "full"):
        draw.text((pad, y), f"{n} camera at 900 px (1:1 pixels)", fill=(220, 224, 230), font=font)
        strip = Image.open(tiles / f"strip_{n}.png").convert("RGB")
        sheet.paste(strip, (pad, y + 20))
        y += STRIP[1] + pad + 12
    tex = ", ".join(f"{t['w']}x{t['h']}" for t in stats["textures"]) or "none"
    b = stats["bounds_m"]
    lines = [
        label,
        f"file {stats['file_bytes'] / 1024:.0f} KiB",
        f"triangles {stats['triangles']:,}",
        f"mesh objects {stats['meshes']}",
        f"materials {len(stats['materials'])}",
        f"textures {len(stats['textures'])}: {tex}"[:60],
        f"bounds (m) {b[0]:.2f} x {b[1]:.2f} x {b[2]:.2f}",
        f"game scale x{stats['game_scale']:g}",
        f"height {stats['height_in_scientists']:.2f} scientists",
        f"animations {stats['animations']}",
    ]
    x = pad * 2 + STRIP[0] + 16
    ty = pad + 22 + TILE + pad + 20
    for line in lines:
        draw.text((x, ty), line, fill=(230, 232, 236), font=font)
        ty += 22
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest)
    dest.with_suffix(".json").write_text(json.dumps(stats, indent=2))
    return stats


def sheet(glb: Path, out_dir: Path, game_scale: float = 1.0, label: str | None = None,
          scientist: Path = SCIENTIST) -> dict:
    import tempfile

    label = label or glb.stem
    with tempfile.TemporaryDirectory(prefix="asset_sheet_") as tmp:
        job = {
            "glb": str(glb.resolve()),
            "tiles": tmp,
            "game_scale": game_scale,
            "scientist": str(scientist.resolve()),
            "px_per_unit": PX_PER_UNIT,
        }
        result = subprocess.run(
            [BLENDER, "-b", "--factory-startup", "--python", str(Path(__file__).resolve()),
             "--", "--job", json.dumps(job)],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0 or not (Path(tmp) / "stats.json").exists():
            sys.stderr.write(result.stdout[-4000:] + result.stderr[-4000:])
            raise RuntimeError(f"Blender render failed for {glb}")
        return _compose(Path(tmp), glb, label, out_dir / f"{label}.png")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("glb", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--game-scale", type=float, default=1.0,
                        help="uniform scale the viewer spawns this GLB with")
    parser.add_argument("--label", help="sheet name (default: GLB file stem)")
    args = parser.parse_args()
    for glb in args.glb:
        stats = sheet(glb, args.out, args.game_scale, args.label if len(args.glb) == 1 else None)
        print(f"{glb.name}: {stats['triangles']:,} tris, {len(stats['materials'])} materials, "
              f"bounds {stats['bounds_m']} m, {stats['height_in_scientists']} scientists, "
              f"{stats['file_bytes'] / 1024:.0f} KiB -> {args.out}")


if __name__ == "__main__":
    if "--job" in sys.argv:
        _blender_main(json.loads(sys.argv[sys.argv.index("--job") + 1]))
    else:
        main()
