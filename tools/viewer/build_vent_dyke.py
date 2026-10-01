"""Build an original Vent basalt dyke and inspectable Blender source.

Run with Blender 5.2.1:
  blender -b -t 4 --python tools/viewer/build_vent_dyke.py

This is a DCC rock volume, not a terrain-height overlay. Interlocking fracture
blocks and talus are voxel-welded into one parent before a small inset heat
seam is added. The stage ground and route are not exported.
"""

from pathlib import Path
import math
import random

import bpy
import bmesh
import numpy as np
from mathutils import Vector


ROOT = Path(__file__).resolve().parents[2]
GLB = ROOT / "thaw-viewer/assets/mesh/thaw_vent_dyke.glb"
SOURCE = ROOT / "tools/viewer/source/thaw_vent_dyke.blend"
STAGE = ROOT / "docs/reboot/art_shots/vent_dcc_family_2026_09_27"
SEED = 270927
random.seed(SEED)


def mesh_object(name, vertices, faces):
    mesh = bpy.data.meshes.new(name)
    # Authoring arguments use game axes (X, height, lateral Z). Blender uses
    # Z up and exports it back to glTF Y up.
    mesh.from_pydata([(x, -z, y) for x, y, z in vertices], [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return obj


def select_only(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def surface(u, v):
    # The end feathers are sunk into public ground. A steep road-facing face
    # rises from a talus toe; the back is buried. This is one open dyke, not a
    # symmetric crater or an added second ground plane.
    fade = max(0.0, 1.0 - (abs(u) / 39.0) ** 2) ** 0.72
    points = ((0, -4.1), (5, -3.9), (9, -3.1), (12, -1.5),
              (15, 1.6), (17, 8.4), (20, 11.0), (24, 7.9),
              (29, 2.9), (35, -4.1))
    for (a, z0), (b, z1) in zip(points, points[1:]):
        if v <= b:
            t = max(0.0, min(1.0, (v-a) / (b-a)))
            profile = z0 + (z1-z0)*t
            break
    else:
        profile = -4.1
    large = math.sin(u*0.22 + 0.5)*1.0 + math.sin(u*0.49 - 0.7)*0.48
    cross = math.sin(v*0.61 + u*0.13)*0.44
    return -4.1 + fade * (profile + 4.1 + large + cross)


def parent_volume():
    nu, nv = 86, 40
    us = [-39 + 78*i/nu for i in range(nu+1)]
    vs = [35*j/nv for j in range(nv+1)]
    verts = []
    for v in vs:
        for u in us:
            x = u + 0.45*math.sin(v*0.30+u*0.17)
            z = v + 0.55*math.sin(u*0.23+v*0.11)
            verts.append((x, surface(u,v), z))
    n = len(verts)
    verts.extend((x,-7.5,z) for x,y,z in verts[:n])
    ix = lambda i,j: j*(nu+1)+i
    faces=[]
    for j in range(nv):
        for i in range(nu):
            a,b,c,d=ix(i,j),ix(i+1,j),ix(i+1,j+1),ix(i,j+1)
            faces.append((a,b,c,d))
            faces.append((n+d,n+c,n+b,n+a))
    for i in range(nu):
        for j in (0,nv):
            a,b=ix(i,j),ix(i+1,j)
            faces.append((a,n+a,n+b,b) if j==0 else (b,n+b,n+a,a))
    for j in range(nv):
        for i in (0,nu):
            a,b=ix(i,j),ix(i,j+1)
            faces.append((b,n+b,n+a,a) if i==0 else (a,n+a,n+b,b))
    return mesh_object("Dyke / buried parent volume", verts, faces)


def fracture_block(index, u, width, top, lean):
    # Four broad, interpenetrating lithic beds interrupt the parent's crest.
    # Sloped, irregular edges avoid the row of upright prisms in the first
    # stage, and the voxel weld removes each bed's separate silhouette.
    rng = random.Random(SEED + index*4099)
    ring = []
    for j in range(13):
        a = math.tau*j/13
        x = u + math.cos(a)*width*(0.73+rng.random()*0.32)
        z = 17.6 + math.sin(a)*5.2*(0.72+rng.random()*0.38)
        ring.append((x,z))
    verts = [(x,-3.5,z) for x,z in ring]
    verts += [(x+lean*(0.6+rng.random()*0.4),
               top + rng.uniform(-2.2,1.6) - abs(x-u)*0.13
               + (z-17.6)*0.26 + math.sin(x*0.43+index)*0.8,
               z+rng.uniform(-1.4,1.3)) for x,z in ring]
    faces=[tuple(reversed(range(13))),tuple(range(13,26))]
    faces += [(j,(j+1)%13,(j+1)%13+13,j+13) for j in range(13)]
    return mesh_object(f"Dyke / shear block {index:02d}",verts,faces)


def talus_piece(index, x, z, radius):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1,
                                          location=(x,-z,-0.75))
    obj = bpy.context.object
    obj.name = f"Dyke / embedded talus {index:02d}"
    obj.scale=(radius*random.uniform(0.8,1.45),
               radius*random.uniform(0.58,1.2),
               radius*random.uniform(0.45,0.92))
    obj.rotation_euler=(random.uniform(-0.3,0.3),
                        random.uniform(-0.3,0.3),
                        random.uniform(0,math.tau))
    select_only([obj])
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    return obj


def make_basalt_image():
    # Original compact albedo: broad mineral mottling and restrained
    # longitudinal striae. Geometry, rather than this image, carries the
    # exposed face and erosion silhouette.
    n=512
    rng=np.random.default_rng(SEED)
    fy=np.fft.fftfreq(n)[:,None]
    fx=np.fft.fftfreq(n)[None,:]
    spectrum=np.fft.fft2(rng.normal(size=(n,n)))
    radius=np.sqrt(fx*fx+fy*fy)
    field=np.fft.ifft2(spectrum / np.maximum(radius,0.008)**1.28).real
    field=(field-field.mean())/(field.std()+1e-6)
    yy,xx=np.mgrid[0:n,0:n]
    striae=np.sin(yy*0.12 + field*0.65)*0.025
    warm=np.clip(field*0.015 + np.sin(xx*0.018+yy*0.009)*0.009,-0.03,0.03)
    value=np.clip(0.19+field*0.027+striae*0.6,0.12,0.29)
    rgba=np.stack((np.clip(value+warm*0.15,0,1),
                   np.clip(value*0.98,0,1),
                   np.clip(value*0.96-warm*0.07,0,1),
                   np.ones_like(value)),axis=-1).astype('float32')
    image=bpy.data.images.new("Original basalt albedo",width=n,height=n,alpha=True)
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def material(name,color,roughness=0.9,emission=0.0,image=None):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    bsdf=mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value=(*color,1)
    bsdf.inputs["Roughness"].default_value=roughness
    if image:
        tex=mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image=image
        mat.node_tree.links.new(tex.outputs["Color"],bsdf.inputs["Base Color"])
    if emission:
        bsdf.inputs["Emission Color"].default_value=(*color,1)
        bsdf.inputs["Emission Strength"].default_value=emission
    return mat


bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

parent=parent_volume()
blocks=[fracture_block(i,u,w,h,lean) for i,(u,w,h,lean) in enumerate([
    (-24,12.0,9.2,-3.0),(-7,16.0,15.8,1.7),
    (12,14.3,13.0,-2.3),(29,10.0,7.0,1.3),
])]
talus=[]
for i in range(38):
    u=random.uniform(-32,33)
    # Each fragment intersects the wall/ground toe before the voxel weld.
    z=random.triangular(10.4,18.0,13.8)
    radius=random.uniform(1.4,3.0)
    talus.append(talus_piece(i,u,z,radius))

select_only([parent,*blocks,*talus])
bpy.ops.object.join()
dyke=bpy.context.object
dyke.name="Vent basalt / welded exposed face and talus"
dyke.data.remesh_voxel_size=0.36
bpy.ops.object.voxel_remesh()
tex=bpy.data.textures.new("Original erosion grain",type="CLOUDS")
tex.noise_scale=1.9
tex.noise_depth=3
mod=dyke.modifiers.new("Cut rock surface","DISPLACE")
mod.texture=tex
mod.strength=0.95
mod.mid_level=0.5
bpy.ops.object.modifier_apply(modifier=mod.name)
tex2=bpy.data.textures.new("Original tectonic fracture grain",type="VORONOI")
tex2.noise_scale=2.2
mod=dyke.modifiers.new("Break exposed facets","DISPLACE")
mod.texture=tex2
mod.strength=0.8
mod.mid_level=0.5
bpy.ops.object.modifier_apply(modifier=mod.name)
mod=dyke.modifiers.new("Game mesh reduction","DECIMATE")
mod.ratio=min(1.0,42000/max(1,len(dyke.data.polygons)*2))
bpy.ops.object.modifier_apply(modifier=mod.name)
# The authoring coordinates are transformed into Blender's Z-up frame. Keep
# the welded solid outward-facing before the Boolean carves its heat opening.
bm=bmesh.new()
bm.from_mesh(dyke.data)
print("DYKE_PRE_BOOL",bm.calc_volume(signed=True),
      sum(not edge.is_manifold for edge in bm.edges))
if bm.calc_volume(signed=True) < 0:
    bmesh.ops.reverse_faces(bm,faces=bm.faces)
bm.to_mesh(dyke.data)
bm.free()
# A shallow elliptical gash cuts the high face from above. Unlike the deep
# front-facing slot, its inner heat stays visible at the game's camera angle.
bpy.ops.mesh.primitive_cylinder_add(vertices=11,radius=1,depth=16,
                                    location=(0,-20,18))
notch=bpy.context.object
notch.name="CUTTER / elliptical geothermal gash"
notch.scale=(3.7,1.65,1)
notch.rotation_euler.z=0.17
select_only([notch])
bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
select_only([dyke])
mod=dyke.modifiers.new("Recess geothermal mouth","BOOLEAN")
mod.operation="DIFFERENCE"
mod.solver="MANIFOLD"
mod.object=notch
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.data.objects.remove(notch,do_unlink=True)
dyke.data.validate(clean_customdata=False)
dyke.data.update()
select_only([dyke])
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(island_margin=0.007)
bpy.ops.object.mode_set(mode="OBJECT")
dyke.data.materials.clear()
dyke.data.materials.append(material("Basalt / cold fractured mineral",
                                    (0.19,0.19,0.18),image=make_basalt_image()))
for poly in dyke.data.polygons:
    poly.material_index=0
    poly.use_smooth=True

# Dark and amber volumes sit inside the carved gash, surrounded by basalt.
bpy.ops.mesh.primitive_cylinder_add(vertices=11,radius=1,depth=0.18,
                                    location=(0,-20,10.16))
dark=bpy.context.object
dark.name="Vent / recessed gash floor"
dark.scale=(3.25,1.34,1)
select_only([dark])
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
dark.data.materials.append(material("Basalt / inner charcoal",(0.035,0.035,0.031)))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,
                                      location=(0,-20,10.42))
heat=bpy.context.object
heat.name="Vent / bounded geothermal seam"
heat.scale=(1.9,0.73,0.14)
select_only([heat])
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
heat.data.materials.append(material("Vent / bounded hot aperture",(0.74,0.22,0.037),
                                    roughness=0.6,emission=2.4))

asset=[dyke,dark,heat]
select_only(asset)
GLB.parent.mkdir(parents=True,exist_ok=True)
SOURCE.parent.mkdir(parents=True,exist_ok=True)
STAGE.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(GLB),export_format="GLB",use_selection=True,
                          export_apply=True,export_image_format="AUTO")
# The rest of the scene is a neutral review stage and is absent from the GLB.
stage_ground=material("STAGE / soil",(0.34,0.32,0.28))
stage_route=material("STAGE / route",(0.47,0.40,0.31))
stage_figure=material("STAGE / figure",(0.81,0.70,0.17))
bpy.ops.mesh.primitive_plane_add(size=175)
bpy.context.object.name="STAGE / ground, not exported"
bpy.context.object.data.materials.append(stage_ground)
road=mesh_object("STAGE / route clearance, not exported",
                 [(-50,0.03,-15),(50,0.03,-15),(50,0.03,-7),(-50,0.03,-7)],
                 [(0,1,2,3)])
road.data.materials.append(stage_route)
bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=1,
                                     location=(0,11,1.8))
bpy.context.object.name="STAGE / two-meter figure, not exported"
bpy.context.object.scale=(0.6,0.6,1.8)
bpy.context.object.data.materials.append(stage_figure)

world=bpy.data.worlds.new("STAGE / neutral overcast")
bpy.context.scene.world=world
world.use_nodes=True
world.node_tree.nodes.get("Background").inputs["Color"].default_value=(0.48,0.52,0.54,1)
world.node_tree.nodes.get("Background").inputs["Strength"].default_value=0.8
for name,position,power,size in [
    ("STAGE / large key",(25,40,80),26000,115),
    ("STAGE / rear fill",(-45,-25,65),17000,100),
]:
    data=bpy.data.lights.new(name,"AREA")
    data.energy=power
    data.shape="DISK"
    data.size=size
    obj=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    obj.location=position
    obj.rotation_euler=(Vector((0,0,0))-obj.location).to_track_quat("-Z","Y").to_euler()

data=bpy.data.cameras.new("STAGE / camera")
camera=bpy.data.objects.new("STAGE / camera",data)
bpy.context.collection.objects.link(camera)
bpy.context.scene.camera=camera
data.type="ORTHO"
scene=bpy.context.scene
scene.render.engine="CYCLES"
scene.cycles.device="CPU"
scene.cycles.samples=10
scene.render.resolution_x=900
scene.render.resolution_y=620
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
for name,position,aim,scale in [
    ("01_approach",(75,92,67),(0,-10,5),122),
    ("02_frontal",(0,83,38),(0,-14,5),109),
    ("03_low_contact",(43,53,25),(2,-7,4),86),
    ("04_side",(-91,15,46),(0,-12,5),130),
    ("05_plan",(0,0,170),(0,-10,0),123),
]:
    camera.location=position
    camera.rotation_euler=(Vector(aim)-camera.location).to_track_quat("-Z","Y").to_euler()
    data.ortho_scale=scale
    scene.render.filepath=str(STAGE / f"{name}.png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE))
print("VENT_DYKE",GLB.stat().st_size,"bytes",len(dyke.data.polygons),"faces")
