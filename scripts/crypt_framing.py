"""Reframe the six gallery views without changing the house or master file."""
from pathlib import Path
import sys
import bpy

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT/'Christmas_Carol'/'Mausoleum.blend'
if not bpy.app.background or Path(bpy.data.filepath).resolve() != MASTER.resolve():
    raise RuntimeError("Load Christmas_Carol/Mausoleum.blend in background mode")
opts = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
dry = '--test' in opts
offsets = [float(x) for x in opts if not x.startswith('--')] or [4.0, 8.5]
house = bpy.context.scene
panels = [bpy.data.scenes["Panel "+s] for s in "ABCDEF"]
eye = panels[0].camera.parent
eye["Lower framing (ft)"] = 0.0
eye.id_properties_ui("Lower framing (ft)").update(
    description="Downward framing offset at the 57 ft gallery plane",min=0.0,max=12.0)
for sc in panels:
    cam = sc.camera
    assert cam.parent == eye
    screen = bpy.data.objects['Screen '+sc.name[-1]]
    shift = next(f for f in cam.data.animation_data.drivers if f.data_path=='shift_y')
    drv = shift.driver
    v = drv.variables.new()
    v.name='drop'
    v.type='SINGLE_PROP'
    v.targets[0].id=eye
    v.targets[0].data_path='["Lower framing (ft)"]'
    # Horizontal sensor fit. Shift only the crop, preserving parallel verticals.
    width = screen['width_ft']
    radius = screen.location.xy.length / .3048
    drv.expression = f"({drv.expression})-drop*{radius}/(57*{width})"
    print(sc.name,drv.expression)

# Separate low raking lights on the architecture, never in the auditorium.
lamps=[]
for sc in panels:
    sec=sc.name[-1]
    axis=bpy.data.objects['Screen '+sec].location.copy()
    axis.z=0
    axis.normalize()
    side=axis.cross(axis.__class__((0,0,1)))
    for i in (-1,0,1):
        lamp=bpy.data.lights.new('Gate fill '+sec,'AREA')
        lamp.color=(1,.97,.92)
        lamp.shape='DISK'
        lamp.size=.38
        lamp.spread=1.42
        obj=bpy.data.objects.new(lamp.name,lamp)
        sc.collection.objects.link(obj)
        obj.location=(axis*49+side*(13*i-8.1))*.3048
        obj.location.z=4.45
        aim=(axis*57+side*13*i)*.3048
        aim.z=2.65
        obj.rotation_euler=(aim-obj.location).to_track_quat('-Z','Y').to_euler()
        lamps.append((lamp,[38,71,46][i+1]))

prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.refresh_devices()
use_gpu = any(d.type=='OPTIX' for d in prefs.devices)
if use_gpu:
    prefs.compute_device_type='OPTIX'
    for d in prefs.devices:
        d.use=d.type=='OPTIX'


def render(sc,dest,samples,scale=100):
    bpy.context.window.scene=sc
    bpy.context.view_layer.update()
    sc.cycles.device='GPU' if use_gpu else 'CPU'
    sc.cycles.samples=samples
    sc.render.resolution_percentage=scale
    sc.render.filepath=str(dest)
    print(sc.name,sc.camera.data.shift_y,flush=True)
    bpy.ops.render.render(write_still=True,scene=sc.name)


for drop in offsets:
    assert 0 < drop <= 12
    slug = f"Lower_{drop:g}ft"
    out = MASTER.parent/slug
    eye["Lower framing (ft)"] = drop
    eye.update_tag()
    for lamp,power in lamps:
        lamp.energy=power if drop>=7 else 0
    if dry:
        render(panels[4],ROOT/'.local'/(slug+'.png'),8,65)
        continue
    if '--masks-only' not in opts:
        for sc in panels:
            render(sc,out/'full'/(sc.name[-1]+'.png'),32)
    bpy.context.window.scene=house
    for sc in panels:
        sec=sc.name[-1]
        image=bpy.data.images.load(str(out/'full'/(sec+'.png')))
        image.pack()
        image.filepath='//full/'+sec+'.png'
        bpy.data.objects['Screen '+sec].data.materials[0].node_tree.nodes.get('Image Texture').image=image
        sc.render.filepath='//full/'+sec+'.png'
        sc.cycles.device='CPU'
    if '--masks-only' not in opts:
        render(house,out/'Audience.png',24)
        house.cycles.device='CPU'
        house.render.filepath='//Audience.png'
        for sc in bpy.data.scenes:
            if sc.name.startswith('Set_'):
                sc.render.filepath='//'+sc.name+'.png'
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(out/'Mausoleum.blend'),compress=True,relative_remap=False,copy=True)

        # Optical close-up from the exact same seat. Restore for the next pass.
        original_lens=house.camera.data.lens
        original_angle=house.camera.rotation_euler.copy()
        house.camera.data.lens=45
        target=bpy.data.objects["Screen E"].location.copy()
        target.z-=.85
        house.camera.rotation_euler=(target-house.camera.location).to_track_quat('-Z','Y').to_euler()
        render(house,out/'Detail.png',16)
        house.camera.data.lens=original_lens
        house.camera.rotation_euler=original_angle
    # The artwork has already been reframed. Restore the calibrated gate
    # before projecting the physical outlines so the shift is applied once.
    eye["Lower framing (ft)"] = 0.0
    eye.update_tag()
    # A temporary scene renders only the UV-mapped physical screen.
    for sc in panels:
        sec=sc.name[-1]
        tmp=bpy.data.scenes.new('Screen matte '+sec)
        tmp.camera=sc.camera
        tmp.collection.objects.link(sc.camera)
        tmp.collection.objects.link(eye)
        tmp.collection.objects.link(bpy.data.objects['Screen '+sec])
        tmp.render.engine='CYCLES'
        tmp.cycles.use_denoising=False
        tmp.cycles.max_bounces=0
        tmp.world=None
        tmp.view_settings.view_transform='Standard'
        tmp.render.dither_intensity=0
        tmp.render.filter_size=.65
        tmp.render.image_settings.color_mode='RGB'
        for attr in ('resolution_x','resolution_y','pixel_aspect_x','pixel_aspect_y'):
            setattr(tmp.render,attr,getattr(sc.render,attr))
        render(tmp,out/'masked'/(sec+'.png'),8)
        bpy.context.window.scene=house
        bpy.data.scenes.remove(tmp)
