"""Compare the packed artwork from the same oblique theater seat."""
from pathlib import Path
import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Run from a fresh background Blender process")
base=Path(__file__).resolve().parents[1]/'Christmas_Carol'
for folder in [base,base/'Vault']:
    bpy.ops.wm.open_mainfile(filepath=str(folder/'Mausoleum.blend'))
    sc=bpy.context.scene
    sc.camera.location=bpy.data.objects['D D 13'].location+Vector((0,0,4*.3048))
    target=bpy.data.objects['Screen E'].location+Vector((-3.6*.3048,0,0))
    sc.camera.rotation_euler=(target-sc.camera.location).to_track_quat('-Z','Y').to_euler()
    sc.camera.data.lens=47
    sc.render.resolution_x,sc.render.resolution_y=1920,946
    sc.render.filepath=str(folder/'Side_seat.png')
    sc.cycles.samples=8
    bpy.ops.render.render(write_still=True,scene=sc.name)
