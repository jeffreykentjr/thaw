"""Export the editable organic engineer source with its five runtime clips.

Run with Blender 5.2.1:
    blender -b --python tools/viewer/export_scientist_engineer_organic.py -- \
        thaw-viewer/assets/mesh/thaw_scientist_engineer_organic.blend \
        thaw-viewer/assets/mesh/thaw_scientist_engineer.glb
"""

import sys
from pathlib import Path

import bpy


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
    if len(args) != 2:
        raise SystemExit("expected SOURCE.blend OUTPUT.glb after --")
    source, output = map(Path, args)
    bpy.ops.wm.open_mainfile(filepath=str(source.resolve()))

    rig = bpy.data.objects["CharacterArmature"]
    suit = bpy.data.objects["S1 generated suit skinned trial"]
    expected = {
        "CharacterArmature|Idle_Neutral",
        "CharacterArmature|Interact",
        "CharacterArmature|Punch_Right",
        "CharacterArmature|Walk",
        "CharacterArmature|Wave",
    }
    if not expected.issubset(bpy.data.actions.keys()):
        raise RuntimeError("the engineer source is missing a runtime animation")
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    suit.select_set(True)
    bpy.context.view_layer.objects.active = rig
    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(output.resolve()),
        export_format="GLB",
        use_selection=True,
        export_animations=True,
        export_materials="EXPORT",
    )


if __name__ == "__main__":
    main()
