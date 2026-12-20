"""Bake clean plates, light response and projected wick positions from the approved set."""
from pathlib import Path
import json
import sys
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

work = Path(__file__).resolve().parents[1] / '.local/motion'
work.mkdir(parents=True, exist_ok=True)
pref = bpy.context.preferences.addons['cycles'].preferences
pref.refresh_devices()
gpu = any(d.type == 'OPTIX' for d in pref.devices)
if gpu:
    pref.compute_device_type = 'OPTIX'
    for d in pref.devices:
        d.use = d.type == 'OPTIX'


def project(scene, point):
    p = world_to_camera_view(scene, scene.camera, point)
    return [p.x * scene.render.resolution_x, (1-p.y) * scene.render.resolution_y, p.z/.3048]


coords = {}
for sec in 'DABCEF':
    scene = bpy.data.scenes['Panel '+sec]
    bpy.context.window.scene = scene
    bpy.context.view_layer.update()
    coords[sec] = []
    graph = bpy.context.evaluated_depsgraph_get()
    for instance in graph.object_instances:
        obj = instance.object
        if obj.type != 'MESH' or not obj.active_material or obj.active_material.name != 'Candle core':
            continue
        pts = [project(scene, instance.matrix_world @ v.co) for v in obj.data.vertices]
        # Mesh batches contain all the flame cores for one wall.
        group = []
        for point in sorted(p for p in pts if p[2] > 0 and 0 < p[0] < 1920 and 0 < p[1] < 581) + [None]:
            if group and (point is None or point[0]-group[-1][0] > 12):
                x, y, z = zip(*group)
                coords[sec].append([(max(x)+min(x))/2, max(y), max(y)-min(y), max(x)-min(x)])
                group = []
            group.append(point)
    coords[sec].sort()
    print(sec, coords[sec], flush=True)
    nodes = scene.compositing_node_group.nodes
    nodes.remove(next(n for n in nodes if n.type == 'OUTPUT_FILE'))
    scene.view_layers['Solid depth'].use = False

house = next(s for s in bpy.data.scenes if 'Screen D' in s.objects)
bpy.context.window.scene = house
bpy.context.view_layer.update()
for sec in 'ABCDEF':
    screen = bpy.data.objects['Screen '+sec]
    mesh = screen.data
    coords['house'+sec] = [[*uv.uv, *project(house, screen.matrix_world @ mesh.vertices[loop.vertex_index].co)]
                           for loop, uv in zip(mesh.loops, mesh.uv_layers.active.data)]
(work/'lights.json').write_text(json.dumps(coords, indent=2))
for ob in bpy.data.objects:
    if ob.type == 'MESH' and ob.active_material and ob.active_material.name == 'Candle core':
        ob.hide_render = True
lamps = [ob.data for ob in bpy.data.objects if ob.type == 'LIGHT'
         and ob.name.startswith(('Tallow', 'Embers', 'Hearth spill', 'Grate reflection'))]
assert lamps and all(coords.values())
ghost = '--ghost' in sys.argv
if ghost:
    work = work.parent / 'ghost'
    work.mkdir(exist_ok=True)
    for ob in bpy.data.objects:
        if ob.type != 'LIGHT':
            continue
        lamp = ob.data
        if ob.name.startswith(('Tallow', 'Recess | reflected candle')):
            lamp.energy = 0
        elif ob.name.startswith(('Candle bounce', 'Bounce from below')):
            lamp.energy *= .68
            lamp.color = (.16, .48, .91)
            ob.name = 'Moon | reflected fill'
        elif ob.name.startswith(('Embers', 'Hearth spill', 'Grate reflection')):
            lamp.energy *= .052
            lamp.color = (1, .091, .016)
        elif ob.name.startswith('Raking sash'):
            lamp.energy *= 1.32
            lamp.color = (.207, .548, .91)
            lamp.volume_factor = .33
            ob.visible_volume_scatter = False
        elif ob.name.startswith(('Moon |', 'Silvery', 'Through the frost', 'Sash light')):
            lamp.color = (.245, .55, .96)
            lamp.energy *= 1.38 if ob.name.startswith('Sash light') else .86
        elif ob.name.startswith(('Velvet |', 'Bare stage', 'Cutaway wash', 'Stage pool')):
            lamp.color = (.27, .53, .87)
            lamp.energy *= .56
    nodes = bpy.data.materials['Banked coals'].node_tree.nodes
    emission = next(n for n in nodes if n.type == 'EMISSION')
    emission.inputs[0].default_value = (1, .083, .008, 1)
    emission.inputs[1].default_value = .48
    dust = bpy.data.materials['Dust | bedchamber'].node_tree.nodes
    scatter = next(n for n in dust if n.type == 'VOLUME_SCATTER')
    scatter.inputs['Density'].default_value = .018
    scatter.inputs['Anisotropy'].default_value = .48
    for scene in bpy.data.scenes:
        if scene.name.startswith('Panel '):
            scene.view_settings.exposure = -.67
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(work/'Cold.blend'), compress=True, relative_remap=False)

for mode in (['cold'] if ghost else ['clean', 'dark']):
    if mode == 'dark':
        for lamp in lamps:
            lamp.energy = 0
    for sec in 'DEABCF':
        scene = bpy.data.scenes['Panel '+sec]
        bpy.context.window.scene = scene
        scene.render.resolution_percentage = 100
        scene.cycles.samples = 44 if ghost else 14
        scene.cycles.device = 'GPU' if gpu else 'CPU'
        scene.render.filepath = str(work/(mode+sec+'.png'))
        bpy.ops.render.render(write_still=True, scene=scene.name)
