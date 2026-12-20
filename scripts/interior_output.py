"""Render an interior through scenic lenses, then mask with the theater cameras."""
import bpy
import sys
from math import radians
from mathutils import Vector, Matrix
import scenic_parts as parts
from scenic_parts import FT, material, light
from scenic_look import weather


def interior(sc, fog, matte, lens, tilt, distance):
    physical=sc.camera
    cam=bpy.data.objects.new('Interior lens '+sc.name[-1],bpy.data.cameras.new(sc.name))
    cam.parent=physical.parent
    sc.collection.objects.link(cam)
    cam.rotation_euler=(physical.rotation_euler.to_matrix() @
                        Matrix.Rotation(radians(tilt),3,'X')).to_euler()
    cam.data.lens=lens
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.sensor_width=36
    sc.camera=cam
    sc.collection.children.link(fog)
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='8'
    sc.render.filepath='//full/'+sc.name[-1]+'.png'
    nt=bpy.data.node_groups.new('Light in dust | '+sc.name,'CompositorNodeTree')
    sc.compositing_node_group=nt
    nt.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    src=nt.nodes.new('CompositorNodeRLayers')
    src.scene=sc
    glow=nt.nodes.new('CompositorNodeGlare')
    for key,value in [('Type','Fog Glow'),('Threshold',1.21),('Strength',.63),('Size',.56)]:
        glow.inputs[key].default_value=value
    final=nt.nodes.new('NodeGroupOutput')
    final.location=(360,0)
    nt.links.new(src.outputs['Image'],glow.inputs['Image'])
    nt.links.new(glow.outputs['Image'],final.inputs['Image'])
    weather(sc,False,fog,matte,ft_range=distance)
    for n in nt.nodes:
        if n.label=='Airlight':
            n.inputs[7].default_value=(.037,.042,.061,1)
        elif n.label=='Distance haze':
            n.inputs[1].default_value=.106
    return physical


def study(label,loc,target,lens,ortho,size,groups):
    sc=bpy.data.scenes.new(label)
    for group in groups:
        sc.collection.children.link(group)
    sc.render.engine='CYCLES'
    sc.unit_settings.system='IMPERIAL'
    sc.render.resolution_x,sc.render.resolution_y=size
    sc.render.resolution_percentage=100
    sc.render.filepath='//'+label+'.png'
    cam=bpy.data.objects.new(label,bpy.data.cameras.new(label))
    sc.collection.objects.link(cam)
    cam.location=Vector(loc)*FT
    cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    cam.data.clip_end=200
    if ortho:
        cam.data.type='ORTHO'
        cam.data.ortho_scale=ortho*FT
    sc.camera=cam
    return sc


def settings(sc,exposure):
    sc.cycles.max_bounces=4
    sc.cycles.diffuse_bounces=2
    sc.cycles.volume_bounces=1
    sc.cycles.use_denoising=True
    sc.cycles.sample_clamp_indirect=4
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.view_settings.exposure=exposure
    sc.world=bpy.data.worlds.new('After nightfall')
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.013,.018,.029,1)


def output(out,house,land,cards,scenes,studies,physical,fog,samples=36):
    local=out.parents[1]/'.local'
    local.mkdir(exist_ok=True)
    pref=bpy.context.preferences.addons['cycles'].preferences
    pref.refresh_devices()
    gpu=any(d.type=='OPTIX' for d in pref.devices)
    if gpu:
        pref.compute_device_type='OPTIX'
        for d in pref.devices:
            d.use=d.type=='OPTIX'

    def render(sc,path,count,scale=100):
        bpy.context.window.scene=sc
        sc.cycles.device='GPU' if gpu else 'CPU'
        sc.render.resolution_percentage=scale
        sc.cycles.samples=count
        sc.render.filepath=str(path)
        if sc in scenes and sc.compositing_node_group:
            dest=next(n for n in sc.compositing_node_group.nodes if n.type=='OUTPUT_FILE')
            dest.directory=str((out if scale==100 else local)/'depth')
        bpy.ops.render.render(write_still=True,scene=sc.name)

    if '--test' in sys.argv or '--survey' in sys.argv:
        single='--test' in sys.argv
        for sc in scenes:
            if not single or sc.name[-1]=='E':
                render(sc,local/(out.name+'_'+sc.name[-1]+'.png'),12 if single else 7,72 if single else 50)
        return
    if '--views' in sys.argv:
        for sc in studies:
            render(sc,local/(out.name+'_'+sc.name+'.png'),7,44)
        return
    selected=sys.argv[sys.argv.index('--refresh')+1] if '--refresh' in sys.argv else 'ABCDEF'
    if not selected or not set(selected)<=set('ABCDEF'):
        raise ValueError('Use --refresh with a sequence of section letters A to F')
    if '--reuse' not in sys.argv:
        for sc in scenes:
            if sc.name[-1] in selected:
                render(sc,out/'full'/(sc.name[-1]+'.png'),samples)
    bpy.context.window.scene=house
    cards.name='04  Projection surfaces | packed renders'
    for obj in list(cards.objects):
        if obj.name.startswith('Screen '):
            sec=obj.name[-1]
            image=bpy.data.images.load(str(out/'full'/(sec+'.png')))
            image.pack()
            image.filepath='//full/'+sec+'.png'
            m=material('Image | '+sec,(1,1,1),glow=1)
            nt=m.node_tree
            tex=nt.nodes.new('ShaderNodeTexImage')
            tex.location=(-435,240)
            tex.image=image
            tex.extension='EXTEND'
            nt.links.new(tex.outputs['Color'],nt.nodes.get('Emission').inputs[0])
            obj.data.materials[0]=m
        elif not obj.name.startswith('Backing '):
            cards.objects.unlink(obj)
    for obj in house.objects:
        if obj.type=='LIGHT':
            obj.data.energy*=.022
            obj.data.color=(1,1,1)
        elif obj.name.startswith('Section '):
            obj.hide_render=True
    parts.group=next(c for c in house.collection.children if c.name.startswith('05 '))
    light('Stage pool',(0,0,28),(1,1,1),185,17,(0,0,0))
    house.world.node_tree.nodes['Background'].inputs[0].default_value=(.003,.003,.003,1)
    house.camera=bpy.data.objects['House | across stage']
    house.camera.data.lens=18
    house.camera.rotation_euler=(Vector((0,45,9.9))*FT-house.camera.location).to_track_quat('-Z','Y').to_euler()
    house.render.resolution_x,house.render.resolution_y=2000,850
    house.view_settings.view_transform='Standard'
    house.view_settings.look='None'
    house.render.filepath='//Audience.png'
    side=house.camera.copy()
    side.data=house.camera.data.copy()
    side.name='House | section D, row D, seat 13'
    house.collection.objects.link(side)
    side.location=bpy.data.objects['D D 13'].location+Vector((0,0,4*FT))
    target=bpy.data.objects['Screen E'].location+Vector((-3.6*FT,0,0))
    side.rotation_euler=(target-side.location).to_track_quat('-Z','Y').to_euler()
    side.data.lens=47
    for sc in scenes+studies+[house]:
        sc.cycles.device='CPU'
        sc.cycles.samples=samples if sc in scenes else 24
        if sc in scenes:
            next(n for n in sc.compositing_node_group.nodes if n.type=='OUTPUT_FILE').directory='//depth/'
            sc.render.filepath='//full/'+sc.name[-1]+'.png'
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.color_type='TEXTURE'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(out.name+'.blend')),compress=True,relative_remap=False)
    for sc in studies:
        render(sc,out/(sc.name+'.png'),24)
    render(house,out/'Audience.png',18)
    house.camera=side
    house.render.resolution_x,house.render.resolution_y=1920,946
    render(house,out/'Side_seat.png',12)
    house.camera=bpy.data.objects['House | from center']
    house.camera.data.lens=12.4
    house.render.resolution_x,house.render.resolution_y=2280,810
    render(house,out/'Stage_center.png',18)
    for sc in scenes:
        sec=sc.name[-1]
        sc.compositing_node_group=None
        sc.view_layers.remove(sc.view_layers['Solid depth'])
        sc.collection.children.unlink(fog)
        sc.collection.children.unlink(land)
        sc.camera=physical[sec]
        sc.collection.objects.link(bpy.data.objects['Screen '+sec])
        sc.world=None
        sc.view_settings.view_transform='Standard'
        sc.view_settings.look='None'
        sc.view_settings.exposure=0
        sc.cycles.use_denoising=False
        sc.cycles.max_bounces=0
        sc.render.dither_intensity=0
        sc.render.filter_size=.65
        render(sc,out/'masked'/(sec+'.png'),8)
