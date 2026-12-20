"""Render six labeled projection surfaces together using the exported masked files."""
from pathlib import Path
import bpy
import sys
from math import pi

base=Path(__file__).resolve().parents[1]/"Christmas_Carol"
if '--bedchamber' in sys.argv:
    base=base/'Bedchamber'
if '--vault' in sys.argv:
    base=base/'Vault'
if '--london' in sys.argv:
    base=base/'London'
    if '--day' in sys.argv:
        base=base/'Day'
if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Use a fresh background Blender process")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=3
sc.cycles.use_denoising=False
sc.cycles.max_bounces=0
sc.view_settings.view_transform='Standard'
sc.world=None
sc.render.resolution_x,sc.render.resolution_y=2460,1344
sc.render.resolution_percentage=100
sc.render.filepath=str(base/"Six_projections.png")


def surface(ob, image=None):
    m=bpy.data.materials.new(ob.name)
    nodes=m.node_tree.nodes
    shader=nodes.new('ShaderNodeEmission')
    shader.inputs[0].default_value=(.64,.62,.58,1)
    link=m.node_tree.links.new
    if image:
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=image
        tex.extension='EXTEND'
        link(tex.outputs[0],shader.inputs[0])
    link(shader.outputs[0],nodes.get("Material Output").inputs[0])
    ob.data.materials.append(m)


cam=bpy.data.cameras.new('Overview')
cam.type='ORTHO'
cam.ortho_scale=24.6
sc.camera=bpy.data.objects.new('View',cam)
sc.collection.objects.link(sc.camera)
sc.camera.location=(0,0,25)
for i,sec in enumerate('ABCDEF'):
    x=(i%2-.5)*12.15
    y=4.42*(1-i//2)-.26
    image=bpy.data.images.load(str(base/'masked'/(sec+'.png')))
    bpy.ops.mesh.primitive_plane_add(size=1,location=(x,y,0))
    ob=bpy.context.object
    ob.name='Screen '+sec
    ob.scale=(11.74,11.74*image.size[1]/image.size[0],1)
    surface(ob,image)
    bpy.ops.object.text_add(location=(x,y+1.96,0))
    label=bpy.context.object
    label.data.body='S E C T I O N    '+sec
    label.data.align_x='CENTER'
    label.data.align_y='CENTER'
    label.data.size=.21
    surface(label)
bpy.ops.render.render(write_still=True)
