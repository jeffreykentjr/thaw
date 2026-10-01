"""Turn one locally generated TRELLIS.2 Moss GLB into a viewer LOD.

Run with Blender 5.2.1 after ``--``: raw.glb graded-albedo.png output.glb
triangle-budget height-metres. The output uses standard PNG glTF textures,
which Bevy's WebGL2 renderer can load without EXT_texture_webp.
"""

from __future__ import annotations

import sys
from pathlib import Path

import bpy
from mathutils import Vector

from glb_canonical import optimize_embedded_pngs


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1 :]
    if len(args) != 5:
        raise SystemExit(__doc__)
    source, albedo, output = map(Path, args[:3])
    triangle_budget = int(args[3])
    target_height = float(args[4])

    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    bpy.ops.import_scene.gltf(filepath=str(source))
    objects = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if len(objects) != 1:
        raise ValueError(f"Expected one mesh in {source}, found {len(objects)}")
    mesh = objects[0]
    bpy.context.view_layer.objects.active = mesh
    mesh.select_set(True)

    material = mesh.data.materials[0]
    bsdf = next(node for node in material.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    base_color = bsdf.inputs["Base Color"]
    if not base_color.is_linked:
        raise ValueError("Source has no color atlas")
    texture = base_color.links[0].from_node
    if texture.type != "TEX_IMAGE":
        raise ValueError("Source color is not an atlas image")
    texture.image = bpy.data.images.load(str(albedo), check_existing=False)
    for key, value in (("Roughness", 0.75), ("Metallic", 0.05)):
        socket = bsdf.inputs[key]
        for link in list(socket.links):
            material.node_tree.links.remove(link)
        socket.default_value = value

    faces = sum(len(polygon.vertices) - 2 for polygon in mesh.data.polygons)
    modifier = mesh.modifiers.new("Viewer LOD", "DECIMATE")
    modifier.ratio = min(1.0, triangle_budget / faces)
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    corners = [mesh.matrix_world @ Vector(corner) for corner in mesh.bound_box]
    low = Vector(tuple(min(point[axis] for point in corners) for axis in range(3)))
    high = Vector(tuple(max(point[axis] for point in corners) for axis in range(3)))
    scale = target_height / (high.z - low.z)
    mesh.scale = Vector((scale, scale, scale))
    bpy.context.view_layer.update()
    corners = [mesh.matrix_world @ Vector(corner) for corner in mesh.bound_box]
    mesh.location.z -= min(point.z for point in corners)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for obj in list(bpy.context.scene.objects):
        if obj != mesh:
            bpy.data.objects.remove(obj, do_unlink=True)

    output.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(output),
        export_format="GLB",
        use_selection=True,
        export_image_format="AUTO",
        export_copyright="Original Thaw concept, generated mesh; see docs/reboot/art_shots/trellis2_moss_family/README.md",
    )
    optimize_embedded_pngs(output)
    result_faces = sum(len(polygon.vertices) - 2 for polygon in mesh.data.polygons)
    print(f"Exported {output}: {result_faces} triangles, {output.stat().st_size} bytes")


if __name__ == "__main__":
    main()
