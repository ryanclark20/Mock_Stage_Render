"""Render the still cue through the same screen meshes used for the animated show."""
from pathlib import Path
import bpy

folder = Path(__file__).resolve().parents[1]/'Christmas_Carol/Bedchamber/Ghost'
house = next(s for s in bpy.data.scenes if 'Screen D' in s.objects)
bpy.context.window.scene = house
for sec in 'ABCDEF':
    tree = house.objects['Screen '+sec].active_material.node_tree
    tex = next(n for n in tree.nodes if n.type == 'TEX_IMAGE')
    tex.image = bpy.data.images.load(str(folder/'full'/f'{sec}.png'))
pref = bpy.context.preferences.addons['cycles'].preferences
pref.refresh_devices()
if any(d.type == 'OPTIX' for d in pref.devices):
    pref.compute_device_type = 'OPTIX'
    for d in pref.devices:
        d.use = d.type == 'OPTIX'
    house.cycles.device = 'GPU'
house.cycles.samples = 18
house.render.filepath = str(folder/'Audience.png')
bpy.ops.render.render(write_still=True, scene=house.name)
house.camera = bpy.data.objects['House | from center']
house.camera.data.lens = 12.4
house.render.resolution_x, house.render.resolution_y = 2280, 810
house.render.filepath = str(folder/'Stage_center.png')
bpy.ops.render.render(write_still=True, scene=house.name)
