"""Export all six registration cards from the saved study."""
from pathlib import Path
import bpy

if not bpy.app.background or not bpy.data.filepath:
    raise RuntimeError("Load the theater file in background mode")
root = Path(bpy.data.filepath).parent / "renders"
root.mkdir(exist_ok=True)
for section in "ABCDEF":
    scene = bpy.data.scenes["Panel "+section]
    bpy.context.window.scene = scene
    scene.render.filepath = str(root / (section + ".png"))
    scene.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(scene=scene.name, write_still=True)
    print(section,scene.render.resolution_x,scene.render.resolution_y)
