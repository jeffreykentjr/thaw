"""Export the retired TRELLIS.2 Leviathan rig from its packed Blender source.

The bundled leviathan is now authored by `tools/viewer/build_leviathan.py`.
This script is kept for comparison: pass an output path after ``--`` so it
does not overwrite the bundled GLB.

Run with Blender 5.2.1:
  blender -b tools/viewer/source/thaw_leviathan_hover.blend \
    --python tools/viewer/export_leviathan_rig.py

An optional path after ``--`` sends the GLB to a review directory.
"""

from pathlib import Path
import sys

import bpy


root = Path(__file__).resolve().parents[2]
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
out = Path(args[0]) if args else root / "thaw-viewer/assets/mesh/thaw_leviathan.glb"
out.parent.mkdir(parents=True, exist_ok=True)

mesh = bpy.data.objects["Leviathan_Hull"]
armature = bpy.data.objects["LeviathanRig"]
assert mesh.type == "MESH" and armature.type == "ARMATURE"
assert mesh.parent == armature
assert all(image.packed_file for image in bpy.data.images if image.name.startswith("Image_"))

bpy.ops.object.select_all(action="DESELECT")
mesh.select_set(True)
armature.select_set(True)
bpy.context.view_layer.objects.active = armature
bpy.context.scene.frame_start = 1
bpy.context.scene.frame_end = 49
bpy.ops.export_scene.gltf(
    filepath=str(out),
    export_format="GLB",
    use_selection=True,
    export_animations=True,
    export_animation_mode="ACTIVE_ACTIONS",
    export_bake_animation=True,
    export_force_sampling=True,
    export_frame_range=True,
    export_anim_slide_to_zero=True,
    export_yup=True,
    export_skins=True,
)
print(f"Exported {out}: {len(mesh.data.polygons)} triangles, {out.stat().st_size} bytes")
