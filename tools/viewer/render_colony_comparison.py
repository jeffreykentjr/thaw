"""Render complete reference/candidate colonies together under neutral light.

Blender --python ... -- --reference OLD.glb --candidate NEW.glb --out DIRECTORY
uses Cycles CPU only. The left colony is the reference, the right the candidate.
These offline shape comparisons do not establish installed-terrain acceptance.
"""

import argparse
import json
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def load(path, label):
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(path), import_pack_images=True)
    objects = set(bpy.context.scene.objects) - before
    points = [obj.matrix_world @ vertex.co for obj in objects if obj.type == 'MESH' for vertex in obj.data.vertices]
    if not points:
        raise ValueError('comparison requires actual mesh geometry in both inputs')
    stage = bpy.data.objects.new(label, None)
    bpy.context.scene.collection.objects.link(stage)
    for obj in objects:
        if obj.parent is None:
            transform = obj.matrix_world.copy()
            obj.parent = stage
            obj.matrix_world = transform
    return stage, points, objects


def render(reference, candidate, out):
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for name, direction in [('front', (0, -1, .25)), ('oblique', (1, -1, .65)), ('overhead', (.2, -.2, 1))]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.render.engine = 'CYCLES'
        scene.cycles.device = 'CPU'
        scene.cycles.samples = 16
        scene.render.threads_mode = 'FIXED'
        scene.render.threads = 8
        assert scene.cycles.device == 'CPU'
        print('COMPARISON Cycles device=CPU threads=8 samples=16', flush=True)
        scene.render.resolution_x, scene.render.resolution_y = 1280, 720
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = 'PNG'
        scene.view_settings.view_transform = 'AgX'
        scene.world = bpy.data.worlds.new('neutral comparison world')
        scene.world.use_nodes = True
        scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.28, .28, .28, 1)
        scene.world.node_tree.nodes['Background'].inputs[1].default_value = .8
        left, old_points, old_objects = load(reference, 'reference display stage')
        right_stage, new_points, new_objects = load(candidate, 'candidate display stage')
        points = old_points + new_points
        low = Vector(tuple(min(p[i] for p in points) for i in range(3)))
        high = Vector(tuple(max(p[i] for p in points) for i in range(3)))
        center = (low + high) / 2
        back = Vector(direction).normalized()
        rotation = (-back).to_track_quat('-Z', 'Y')
        right = rotation @ Vector((1, 0, 0))
        up = rotation @ Vector((0, 1, 0))
        width = max(right.dot(p-center) for p in points) - min(right.dot(p-center) for p in points)
        height = max(up.dot(p-center) for p in points) - min(up.dot(p-center) for p in points)
        gap = width * .15
        left.location = -center - right * (width + gap) / 2
        right_stage.location = -center + right * (width + gap) / 2
        camera_data = bpy.data.cameras.new('matched orthographic comparison')
        camera_data.type = 'ORTHO'
        # Blender's landscape AUTO sensor fit uses horizontal ortho scale.
        # Verify the real camera projection below rather than assuming the
        # scale is vertical and dividing the required width by aspect ratio.
        camera_data.ortho_scale = max(height*(1280/720), 2*width+gap) * 1.15
        camera_data.clip_end = 1000
        camera = bpy.data.objects.new('comparison camera', camera_data)
        scene.collection.objects.link(camera)
        staged = ([p+left.location for p in old_points] + [p+right_stage.location for p in new_points])
        center_x = (min(right.dot(p) for p in staged)+max(right.dot(p) for p in staged))/2
        center_y = (min(up.dot(p) for p in staged)+max(up.dot(p) for p in staged))/2
        target = right*center_x + up*center_y
        camera.location = target + back * max(high-low) * 5
        camera.rotation_euler = rotation.to_euler()
        scene.camera = camera
        bpy.context.view_layer.update()
        projected = [world_to_camera_view(scene, camera, obj.matrix_world @ vertex.co)
                     for obj in old_objects | new_objects if obj.type == 'MESH' for vertex in obj.data.vertices]
        assert all(.02 < p.x < .98 and .02 < p.y < .98 and p.z > 0 for p in projected), 'comparison crops a body'
        bpy.ops.mesh.primitive_plane_add(size=max(high-low)*20, location=(0, 0, low.z-center.z-.02))
        floor = bpy.context.object
        material = bpy.data.materials.new('neutral matte comparison floor')
        material.diffuse_color = (.24, .24, .24, 1)
        material.use_nodes = True
        bsdf = material.node_tree.nodes['Principled BSDF']
        bsdf.inputs['Base Color'].default_value = material.diffuse_color
        bsdf.inputs['Roughness'].default_value = 1
        floor.data.materials.append(material)
        # A sun has the same direction and intensity at both display stages.
        # The world fills the throat without adding habitat context.
        light_data = bpy.data.lights.new('neutral uniform key', 'SUN')
        light_data.energy = 2
        light_data.angle = .12
        light = bpy.data.objects.new('neutral broad key', light_data)
        scene.collection.objects.link(light)
        light.location = Vector((0, -max(high-low), max(high-low)*2))
        light.rotation_euler = (-light.location).to_track_quat('-Z', 'Y').to_euler()
        path = out / f'{name}.png'
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        results.append({'view':name, 'image':path.name, 'orthographic_scale':camera_data.ortho_scale,
                        'device':scene.cycles.device, 'samples':scene.cycles.samples,
                        'actual_projected_bounds':[[min(p[i] for p in projected), max(p[i] for p in projected)]
                                                   for i in range(2)]})
    (out/'comparison.json').write_text(json.dumps({'reference':str(reference), 'candidate':str(candidate),
                                                  'left':'reference', 'right':'candidate', 'views':results,
                                                  'limits':'offline neutral shape comparison; no installed terrain or asset acceptance'}, indent=2)+'\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    bundle = Path(__file__).resolve().parents[2] / 'thaw-viewer/assets'
    if args.out.resolve().is_relative_to(bundle):
        raise ValueError('offline comparisons must stay outside installed assets')
    render(args.reference.resolve(), args.candidate.resolve(), args.out)
