"""Bake clean plates, light response and projected wick positions from the approved set."""
from pathlib import Path
import json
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
for mode in ['clean', 'dark']:
    if mode == 'dark':
        for lamp in lamps:
            lamp.energy = 0
    for sec in 'DABCEF':
        scene = bpy.data.scenes['Panel '+sec]
        bpy.context.window.scene = scene
        scene.render.resolution_percentage = 100
        scene.cycles.samples = 14
        scene.cycles.device = 'GPU' if gpu else 'CPU'
        scene.render.filepath = str(work/(mode+sec+'.png'))
        bpy.ops.render.render(write_still=True, scene=scene.name)
