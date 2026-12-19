"""Regenerate the round-house study in a clean Blender background process."""
import json
import math
import sys
from math import cos, sin, pi, radians
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[1]
cfg = json.loads((ROOT / "theater.json").read_text())
FT = 0.3048
Z = Vector((0, 0, 1))
R = cfg["stage_diameter"] / 2
floor = -cfg["stage_above_auditorium"]
rise = cfg["floor_rise_per_row"]
if not bpy.app.background or bpy.data.filepath:
    raise RuntimeError("Use a fresh background process to protect your working scene")
bpy.ops.wm.read_factory_settings(use_empty=True)
house = bpy.context.scene
house.name = "00  •  House"
house.unit_settings.system = "IMPERIAL"
house.unit_settings.length_unit = "FEET"
house.render.engine = 'CYCLES'
house.cycles.samples = 8
house.cycles.use_denoising = True
house.render.resolution_x, house.render.resolution_y = 1600, 1080
house.render.resolution_percentage = 100
house.world = bpy.data.worlds.new("Studio")
house.world.color = (.035, .05, .08)
house.render.film_transparent = False


def group(name):
    g = bpy.data.collections.new(name)
    house.collection.children.link(g)
    return g


deck = group("01  Stage and lift")
bowl = group("02  House and VOM")
rig = group("03  Shared viewpoint")
cards = group("04  Screen test cards")
studio = group("05  Study cameras and lighting")
land = group("06  Scenery | add environment here")


def mat(name, rgb, emissive=False):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*rgb,1)
    bsdf.inputs['Roughness'].default_value = .68
    if emissive:
        node = m.node_tree.nodes.new('ShaderNodeEmission')
        node.inputs['Color'].default_value = (*rgb, 1)
        node.inputs['Strength'].default_value = 1.3
        output = m.node_tree.nodes.get('Material Output')
        m.node_tree.links.new(node.outputs[0],output.inputs['Surface'])
    return m


charcoal = mat("Auditorium | graphite", (.048,.066,.089))
aisle = mat("Aisles | slate", (.097,.132,.157))
velvet = mat("Upholstery | lagoon", (.034,.235,.264))
upper = mat("Upholstery | deep teal", (.027,.144,.193))
wood = mat("Stage | oak", (.55,.293,.125))
brass = mat("Edge | brass", (.82,.46,.13))
steel = mat("Frame | midnight", (.013,.022,.034))
screen = mat("Target | navy", (.017,.06,.109), True)
grid = mat("Grid | cyan", (.066,.37,.46), True)
paper = mat("Type | ivory", (.92,.91,.75), True)
amber = mat("Registration | amber", (1,.48,.07), True)


def radial(deg):
    a = radians(deg)
    return Vector((cos(a), sin(a), 0))


def axes(right, up, normal):
    return Matrix((right, up, normal)).transposed().to_euler()


def place(g, name, data, p=(0,0,0), rot=(0,0,0)):
    obj = bpy.data.objects.new(name, data)
    g.objects.link(obj)
    obj.location, obj.rotation_euler = Vector(p)*FT, rot
    return obj


def mesh(name, verts, faces, material):
    data = bpy.data.meshes.new(name)
    data.from_pydata([Vector(v)*FT for v in verts], [], faces)
    data.materials.append(material)
    data.update()
    return data


def arc(g, name, a, b, ri, ro, z, depth, material):
    count = max(2, math.ceil((b-a)/2))
    vs, fs = [], []
    for i in range(count+1):
        n = radial(a + (b-a)*i/count)
        vs.extend([r*n + h*Z for r,h in [(ri,z),(ro,z),(ro,z-depth),(ri,z-depth)]])
        if i:
            j = 4*i-4
            for u in range(4):
                v = (u+1)%4
                fs.append((j+u,j+v,j+4+v,j+4+u))
    fs += [(3,2,1,0), tuple(range(count*4,count*4+4))]
    return place(g,name,mesh(name,vs,fs,material))


def boxes(name, parts, material):
    vs, fs = [], []
    for x,y,z,w,d,h in parts:
        j = len(vs)
        vs.extend([(x+i*w/2,y+k*d/2,z+l*h/2) for l in [-1,1]
                   for i,k in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        fs.extend(tuple(j+t for t in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),
                                                   (1,2,6,5),(2,3,7,6),(3,0,4,7)])
    return mesh(name,vs,fs,material)


def text(g, name, body, p, rot, size, color):
    data = bpy.data.curves.new(name,'FONT')
    data.body, data.size = body, size*FT
    data.align_x = data.align_y = 'CENTER'
    data.materials.append(color)
    return place(g,name,data,p,rot)


# Diagram radii in pixels, with 93 px interpreted as the outer edge of the stage.
scale = R/93
outer = 370*scale
pit = 125*scale
low = floor-cfg["pit_drop_below_auditorium"]
arc(deck,'Circular stage',0,360,.001,R,0,abs(low)+1,wood)
arc(deck,'Apron trim',0,360,R-.32,R,.01,.035,brass)
arc(deck,'Center inlay',0,360,R*.84,R*.846,.012,.03,brass)
arc(bowl,'House foundation',0,360,R,outer,low-.1,1,charcoal)
arc(bowl,'Surround',-6,246,R,pit,floor,floor-low,aisle)
lift = arc(deck,'Lift | set top Z in feet',-114,-6,R,pit,0,.55,steel)
lift.location.z = FT*{'pit':low,'auditorium':floor,'stage':0}[cfg['lift_position']]
lift['levels_ft'] = [low, floor, 0]
arc(deck,'Pit edge',-114,-6,pit,pit+.32,floor+.04,.1,brass)
arc(bowl,'Outer fascia',0,360,outer-.35,outer,floor+15*rise+.7,16*rise+2,charcoal)
# Inner blocks and separated rear blocks are approximations of the seating diagrams.
rows = "ABCDEFGHJKLMNOP"
patterns = {
    "A":[0,13,15,17,18,21,0,0,0,17,17,17,17,18,0],
    "B":[0,13,15,17,18,21,22,24,21,22,22,23,0,0,0],
    "C":[9,10,15,16,18,20,22,24,21,23,24,25,25,0,0],
    "D":[6,9,12,14,16,18,20,22,14,18,21,16,16,0,0],
    "E":[9,10,15,16,18,20,22,24,21,23,24,25,26,28,25],
    "F":[9,10,15,16,18,20,22,24,21,23,24,25,26,28,25]
}
chairs = [boxes('Seat',[(0,0,1.26,1.49,1.48,.32),(0,-.71,2.01,1.5,.27,1.8)],m)
          for m in (velvet,upper)]
stands = boxes('Pedestal',[(0,0,.55,.42,.52,1.1),
                           (-.79,0,1.65,.12,1.45,.18),(.79,0,1.65,.12,1.45,.18)],steel)
for sec,counts in patterns.items():
    mid =  -30-60*"ABCDEF".index(sec)
    seats = group("Seating  /  "+sec)
    for j,count in enumerate(counts):
        radius = (121+16*j)*scale
        level = floor+j*rise
        first = max(R if sec not in "AB" else pit, radius-8*scale)
        last = radius+8*scale if j<14 else outer-.35
        if j==0 and sec not in "AB":
            first = pit
        parts = [(-27.8,-9),(-1,27.8)] if sec=='D' else [(-27.8,27.8)]
        if last>first:
            for l,u in parts:
                arc(seats,'Tier '+rows[j],mid+l,mid+u,first,last,level,level-low,charcoal)
        if sec=='D' and first<last:
            arc(seats,'Entry clear',mid-9,mid-1,first,last,floor,floor-low,aisle)
        if j>=8:
            parts=[(-27,-17),(-13,13),(17,27)]
            if sec=='A':
                parts=parts[1:]
            if sec=='D':
                parts=[(-27,-17),(-13,-9),(-1,13),(17,27)]
        lengths = [u-l for l,u in parts]
        for k in range(count):
            x = (k+.5)*sum(lengths)/count
            for l,u in parts:
                if x<=u-l:
                    break
                x-=u-l
            a = mid+l+x
            pos = radius*radial(a)+level*Z
            rot = (0,0,radians(a+90))
            place(seats,f"{sec} {rows[j]} {k+1:02}",chairs[int(j>=8)],pos,rot)
            place(seats,'Frame',stands,pos,rot)
    for j in range(15):
        ri = (113+16*j)*scale if j else pit
        ro = (129+16*j)*scale if j<14 else outer-.35
        arc(bowl,'Radial aisle',mid+27.8,mid+32.2,ri,ro,floor+j*rise,4.5+j*rise,aisle)
    text(bowl,'Section '+sec,sec,(outer-2.3)*radial(mid)+Z*(floor+14*rise+.05),
         (0,0,0),3.1,paper)

eye = place(rig,'EYE | move to reframe all panels',None,cfg["eye_xyz_above_stage"])
eye.empty_display_type = 'SPHERE'
eye.empty_display_size = .18
outputs = []


def drive(cam_data, key, formula):
    driver = cam_data.driver_add(key).driver
    for i, var in enumerate("xyz"):
        v = driver.variables.new()
        v.name, v.type = var, 'SINGLE_PROP'
        v.targets[0].id = eye
        v.targets[0].data_path = f"location[{i}]"
    driver.expression = formula


def panel(sec, spec):
    s = cfg['screen_defaults'] | spec
    n = radial(s['azimuth'])
    right = n.cross(Z)
    d,h = s['radius'],s['height']
    w = s.get('width', 2*d*math.tan(pi/6)*s['section_width_fraction'])
    center = d*n + (s['bottom_above_stage']+h/2)*Z
    turn = axes(right,Z,-n)
    shape = s['outline_uv']
    if s['mirror']:
        shape = [(1-u,v) for u,v in reversed(shape)]
    poly = [Vector(((u-.5)*w,(v-.5)*h,0)) for u,v in shape]
    face = mesh('Outline '+sec,poly,[list(range(len(poly)))],screen)
    uv = face.uv_layers.new()
    for i,coord in enumerate(shape):
        uv.data[i].uv = coord
    obj = place(cards,'Screen '+sec,face,center,turn)
    obj['width_ft'],obj['height_ft'],obj['mirrored'] = w,h,s['mirror']
    back = face.copy()
    back.materials[0] = steel
    place(cards,'Backing '+sec,back,center+.05*n,turn)
    # Local test pattern clipped to the convex outline.
    edges = list(zip(poly,poly[1:]+poly[:1]))
    for dim,steps in [(0,16),(1,5)]:
        strokes = []
        for i in range(1,steps):
            p = (i/steps-.5)*(w,h)[dim]
            hits = [a.lerp(b,(p-a[dim])/(b[dim]-a[dim]))[1-dim] for a,b in edges
                    if min(a[dim],b[dim])<=p<max(a[dim],b[dim])]
            if len(hits)!=2:
                continue
            length, q = abs(hits[0]-hits[1])-.12,sum(hits)/2
            if length>0:
                strokes.append((p,q,.02,.028,length,.01) if dim==0 else (q,p,.02,length,.028,.01))
        place(cards,'Grid '+sec,boxes('Grid',strokes,grid),center,turn)
    for a,b in edges:
        v = b-a
        mid = (a+b)/2
        angle = math.atan2(v.y,v.x)
        rotation = turn.to_matrix() @ Matrix.Rotation(angle,3,'Z')
        place(cards,'Border '+sec,boxes('Trim',[(0,0,0,v.length,.112,.03)],amber),
              center+right*mid.x+Z*mid.y-.04*n,rotation.to_euler())
    text(cards,'ID '+sec,sec,center-.085*n,turn,h*.5,paper)
    text(cards,'Label '+sec,'S E C T I O N',center-.08*n+Z*h*.29,turn,h*.068,amber)
    text(cards,'Mark '+sec,'L      +      R',center-.08*n-Z*h*.31,turn,h*.071,paper)

    cam = place(rig,'Output '+sec,bpy.data.cameras.new('Window '+sec),rot=turn)
    cam.parent = eye
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.sensor_width = 36
    cam.data.display_size = .25
    # Blender lens shift on both axes is normalized to the horizontal sensor.
    drive(cam.data,'lens',f"36*({d*FT}-x*({n.x})-y*({n.y}))/{w*FT}")
    drive(cam.data,'shift_x',f"(-x*({right.x})-y*({right.y}))/{w*FT}")
    drive(cam.data,'shift_y',f"({center.z*FT}-z)/{w*FT}")
    sc = bpy.data.scenes.new('Panel '+sec)
    for collection in (rig,cards,land):
        sc.collection.children.link(collection)
    sc.camera = cam
    sc.unit_settings.system = 'IMPERIAL'
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = 16
    sc.cycles.use_denoising = False
    sc.render.resolution_x = 1920
    sc.render.resolution_y = round(1920*h/w)
    sc.render.resolution_percentage = 100
    ratio = w/h*sc.render.resolution_y/1920
    sc.render.pixel_aspect_x = max(1,ratio)
    sc.render.pixel_aspect_y = max(1,1/ratio)
    sc.render.filepath = '//renders/'+sec+'.png'
    sc.cycles.max_bounces = 0
    sc.view_settings.view_transform = 'Standard'
    outputs.append((sc,obj,shape))


for sec,spec in cfg['sections'].items():
    panel(sec,spec)


def verify():
    err = 0
    for sc,obj,shape in outputs:
        bpy.context.window.scene = sc
        bpy.context.view_layer.update()
        for vert,(u,v) in zip(obj.data.vertices,shape):
            q = world_to_camera_view(sc,sc.camera,obj.matrix_world @ vert.co)
            assert q.z>0
            err = max(err,abs(q.x-u)*sc.render.resolution_x,abs(q.y-v)*sc.render.resolution_y)
    print("Max vertex error (pixels)",err)
    assert err<.02,err
    bpy.context.window.scene = house


verify()
original_eye = eye.location.copy()
eye.location += Vector((1.2,-.6,.45))
verify()
eye.location = original_eye
verify()


def viewer(name,loc,target,width=None,lens=32):
    cam = place(studio,name,bpy.data.cameras.new(name),loc,
                (Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler())
    cam.data.lens = lens
    cam.data.clip_end = 300
    if width:
        cam.data.type = 'ORTHO'
        cam.data.ortho_scale = width*FT
    return cam


house.camera = viewer("House | overview",(0,-160,149),(0,0,5),187)
viewer("House | plan",(0,0,190),(0,0,0),232)
viewer("House | across stage",(0,-35,4),(0,45,11),lens=22)
viewer("House | from center",(0,0,5),(0,45,14),lens=18)
for name,power,loc,size,tint in [
    ("Softbox",36000,(0,-18,92),72,(1,.91,.79)),
    ("Fill",18000,(-55,35,61),58,(.69,.85,1)),
    ("Rim",15000,(64,32,54),46,(.92,.75,.58))]:
    lamp = bpy.data.lights.new(name,'AREA')
    lamp.energy,lamp.shape,lamp.size,lamp.color = power*.36,'DISK',size*FT,tint
    place(studio,name,lamp,loc,(-Vector(loc)).to_track_quat('-Z','Y').to_euler())

house.render.filepath = '//preview/house.png'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        space = area.spaces.active
        space.overlay.show_overlays = False
        space.shading.color_type = 'MATERIAL'
        space.region_3d.view_distance = 36
        space.region_3d.view_perspective = 'CAMERA'
        space.region_3d.view_camera_zoom = 9
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Mock_Stage.blend'),compress=True)
if '--preview' in sys.argv:
    bpy.ops.render.render(write_still=True)
    house.camera = bpy.data.objects['House | across stage']
    house.render.filepath = '//preview/audience.png'
    bpy.ops.render.render(write_still=True)
