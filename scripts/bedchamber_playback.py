"""Make a separate Blender playback file with cyclic movies on all six screens."""
from pathlib import Path
import sys
import bpy

scene = next(s for s in bpy.data.scenes if 'Screen D' in s.objects)
bpy.context.window.scene = scene
ghost = '--ghost' in sys.argv
folder = (Path(__file__).resolve().parents[1]/'Christmas_Carol/Bedchamber/Ghost/Motion'
          if ghost else Path(bpy.data.filepath).parent / 'Motion')
scene.render.fps = 24
scene.render.fps_base = 1
scene.frame_start, scene.frame_end = 1, 240
scene.sync_mode = 'FRAME_DROP'
scene.render.filepath = '//preview/House_'
for sec in 'ABCDEF':
    screen = bpy.data.objects['Screen '+sec]
    tree = screen.active_material.node_tree
    tex = next(n for n in tree.nodes if n.type == 'TEX_IMAGE')
    clip = bpy.data.images.load(str(folder/f'{sec}.mp4'), check_existing=False)
    clip.source = 'MOVIE'
    print(sec, clip.source, tuple(clip.size), clip.frame_duration, flush=True)
    assert tuple(clip.size) == (1920, 582) and clip.frame_duration == 240
    tex.image = clip
    user = tex.image_user
    user.frame_duration = 240
    user.frame_start = 1
    user.frame_offset = 0
    user.use_auto_refresh = True
    user.use_cyclic = True
    # Exclude the black row required by the review codec at the bottom.
    coords = tree.nodes.new('ShaderNodeTexCoord')
    coords.location = (-1050, 240)
    adjust = tree.nodes.new('ShaderNodeVectorMath')
    adjust.location = (-780, 240)
    adjust.operation = 'MULTIPLY_ADD'
    adjust.inputs[1].default_value = (1, 581/582, 1)
    adjust.inputs[2].default_value = (0, 1/582, 0)
    tree.links.new(coords.outputs['UV'], adjust.inputs[0])
    tree.links.new(adjust.outputs[0], tex.inputs[0])
    clip.filepath = '//' + sec + '.mp4'

scene.frame_set(1)
scene.timeline_markers.new('Start • ghost cue' if ghost else 'Start • hearth and tallow', frame=1)
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        space = area.spaces.active
        space.shading.type = 'SOLID'
        space.shading.color_type = 'TEXTURE'
        space.shading.light = 'FLAT'
        space.overlay.show_overlays = False
        space.region_3d.view_perspective = 'CAMERA'
        space.region_3d.view_camera_zoom = 16
bpy.context.preferences.filepaths.save_version = 0
name = 'Ghost_Loop.blend' if ghost else 'Bedchamber_Loop.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(folder/name),
                          compress=True, relative_remap=False)
