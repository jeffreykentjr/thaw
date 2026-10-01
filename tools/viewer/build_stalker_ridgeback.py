"""Transfer original ridgeback skin onto the committed CC0 wolf motion rig."""
import bpy
from mathutils.kdtree import KDTree
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
DONOR=ROOT/'thaw-viewer/art-src/fauna/quaternius_wolf_2021_cc0.glb'
SOURCE=ROOT/'thaw-viewer/art-src/fauna/ridgeback_raw_2026_09_29.glb'
OUT=ROOT/'thaw-viewer/assets/mesh/thaw_stalker.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(DONOR))
wolf=bpy.data.objects['Wolf'];rig=bpy.data.objects['AnimalArmature']
for ob in list(bpy.data.objects):
 if ob not in (wolf,rig):bpy.data.objects.remove(ob,do_unlink=True)
scene=bpy.context.scene;scene.frame_set(0);rig.animation_data_clear()
# Donor weights are indexed at its rest pose and transferred in world space.
kd=KDTree(len(wolf.data.vertices))
for v in wolf.data.vertices:kd.insert(wolf.matrix_world@v.co,v.index)
kd.balance()
weights=[]
for v in wolf.data.vertices:
 weights.append(sorted([(wolf.vertex_groups[g.group].name,g.weight) for g in v.groups if g.weight>1e-4],key=lambda x:-x[1])[:4])
bpy.ops.import_scene.gltf(filepath=str(SOURCE))
body=bpy.data.objects['Mesh_0']
for ob in list(bpy.data.objects):
 if ob not in (wolf,rig,body):bpy.data.objects.remove(ob,do_unlink=True)
# The generated head points -Y like the donor. Size the skin to the donor,
# then size the complete rig to the current game's stalker world role.
minz=min(v.co.z for v in body.data.vertices)
for v in body.data.vertices:
 v.co.x*=2.2;v.co.y*=5.5;v.co.z=(v.co.z-minz)*5.5
body.data.update()
bpy.context.view_layer.objects.active=body
mod=body.modifiers.new('bounded WebGL2 skin','DECIMATE');mod.ratio=.23
bpy.ops.object.modifier_apply(modifier=mod.name)
print('SKIN_FACES',len(body.data.polygons))
for name in wolf.vertex_groups.keys():body.vertex_groups.new(name=name)
for v in body.data.vertices:
 _,idx,_=kd.find(body.matrix_world@v.co)
 w=weights[idx];total=sum(q for _,q in w)
 if total>0:
  for name,q in w:body.vertex_groups[name].add([v.index],q/total,'REPLACE')
body.parent=rig;body.matrix_parent_inverse=rig.matrix_world.inverted()
arm=body.modifiers.new('CC0 quadruped skeleton','ARMATURE');arm.object=rig
bpy.data.objects.remove(wolf,do_unlink=True)
body.name='Thaw original glacial ridgeback skin';rig.name='Thaw ridgeback quadruped rig'
rig.scale*=3.5
root=bpy.data.objects.new('bounded flanking presentation',None)
bpy.context.collection.objects.link(root)
rig.parent=root
rig.matrix_parent_inverse=root.matrix_world.inverted()
root.scale=(1.2,1.2,1.2)
keep={'AnimalArmature|Idle','AnimalArmature|Walk','AnimalArmature|Attack'}
for a in list(bpy.data.actions):
 if a.name not in keep:bpy.data.actions.remove(a,do_unlink=True)
for a in bpy.data.actions:a.use_fake_user=True
rig.animation_data_create();rig.animation_data.action=bpy.data.actions['AnimalArmature|Idle']
rig.animation_data.action_slot=rig.animation_data.action.slots[0]
for img in bpy.data.images:
 if img.source=='FILE':
  if max(img.size)>512:img.scale(512,512)
  img.pack()
scene.frame_set(0)
bpy.ops.object.select_all(action='DESELECT');body.select_set(True);rig.select_set(True);root.select_set(True);bpy.context.view_layer.objects.active=root
bpy.ops.export_scene.gltf(filepath=str(OUT),export_format='GLB',use_selection=True,export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True)
print('RIG_OUTPUT',OUT,OUT.stat().st_size,[a.name for a in bpy.data.actions])
