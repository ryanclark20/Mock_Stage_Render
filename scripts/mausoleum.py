"""Build the six-sided memorial gallery in a background copy of the theater."""
import bpy
import sys
import random
from math import pi, sin, cos, atan2, radians, sqrt, tan
from mathutils import Vector, Matrix
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Christmas_Carol"
FT = .3048
TAU = 2*pi
rng = random.Random(1843)
if not bpy.app.background or Path(bpy.data.filepath).name != "Mock_Stage.blend":
    raise RuntimeError("Run on the saved Mock_Stage.blend in a background process")
house = bpy.context.scene
scenes = [bpy.data.scenes["Panel "+s] for s in "ABCDEF"]
cards = next(c for c in house.collection.children if c.name.startswith("04 "))
land = next(c for c in house.collection.children if c.name.startswith("06 "))
land.name = "Stave I  |  Memorial gallery"
house.collection.children.unlink(land)
for sc in scenes:
    sc.collection.children.unlink(cards)
    sc.cycles.max_bounces = 4
    sc.cycles.diffuse_bounces = 2
    sc.cycles.samples = 32
    sc.cycles.use_denoising = True
    sc.cycles.sample_clamp_indirect = 4
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = .08
    sc.render.filepath = "//full/" + sc.name[-1] + ".png"
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '8'
    sc.world = bpy.data.worlds.new("Winter night")
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.021,.021,.021,1)
    nt = bpy.data.node_groups.new("Candle diffusion "+sc.name,'CompositorNodeTree')
    sc.compositing_node_group = nt
    nt.interface.new_socket(name="Image",in_out='OUTPUT',socket_type='NodeSocketColor')
    src = nt.nodes.new('CompositorNodeRLayers')
    src.scene = sc
    src.location = (-360,0)
    glow = nt.nodes.new('CompositorNodeGlare')
    glow.inputs['Type'].default_value = 'Fog Glow'
    glow.inputs['Threshold'].default_value = 1.75
    glow.inputs['Strength'].default_value = .73
    glow.inputs['Size'].default_value = .59
    final = nt.nodes.new('NodeGroupOutput')
    final.location = (360,0)
    nt.links.new(src.outputs['Image'],glow.inputs['Image'])
    nt.links.new(glow.outputs['Image'],final.inputs['Image'])


def material(name,color,metal=0,rough=.58,texture=False,glow=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color,1)
    nodes, link = m.node_tree.nodes,m.node_tree.links.new
    shader = nodes.get("Principled BSDF")
    shader.inputs['Base Color'].default_value = (*color,1)
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Roughness'].default_value = rough
    if glow:
        emit = nodes.new('ShaderNodeEmission')
        emit.inputs[0].default_value = (*color,1)
        emit.inputs[1].default_value = glow
        link(emit.outputs[0],nodes.get('Material Output').inputs[0])
    if texture:
        coord = nodes.new('ShaderNodeTexCoord')
        coord.location = (-1050,0)
        noise = nodes.new('ShaderNodeTexNoise')
        noise.location = (-860,0)
        noise.inputs['Scale'].default_value = 1.45
        noise.inputs['Detail'].default_value = 6
        noise.inputs['Roughness'].default_value = .72
        link(coord.outputs['Object'],noise.inputs[0])
        ramp = nodes.new('ShaderNodeValToRGB')
        ramp.location = (-575,100)
        for stop,level,mul in zip(ramp.color_ramp.elements,[.29,.73],[.35,1.42]):
            stop.position = level
            stop.color = (*[c*mul for c in color],1)
        link(noise.outputs['Fac'],ramp.inputs[0])
        if glow:
            noise.inputs['Scale'].default_value = .52
            link(ramp.outputs[0],emit.inputs[0])
        else:
            link(ramp.outputs[0],shader.inputs['Base Color'])
        bump = nodes.new('ShaderNodeBump')
        bump.location = (-360,-270)
        bump.inputs['Strength'].default_value = .36
        bump.inputs['Distance'].default_value = .043
        link(noise.outputs['Fac'],bump.inputs['Height'])
        link(bump.outputs[0],shader.inputs['Normal'])
    return m


def limestone(name,tint):
    # World coordinates vary surface decay across instances and continue stains
    # down adjacent stone courses. Distances here are in Blender meters.
    m=material(name,tint,rough=.91)
    nodes,link=m.node_tree.nodes,m.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    bs.inputs['Specular IOR Level'].default_value=.095
    def node(kind,x,y,label):
        n=nodes.new("ShaderNode"+kind)
        n.location=(x,y)
        n.label=label
        return n
    pos=node('NewGeometry',-2190,240,'Position in the rotunda').outputs['Position']
    def noise(vec,scale,x,y,tag):
        n=node('TexNoise',x,y,tag)
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=5
        n.inputs['Roughness'].default_value=.76
        link(vec,n.inputs[0])
        return n.outputs['Fac']
    def calc(op,a,b,x,y):
        n=node("Math",x,y,op.title())
        n.operation=op
        link(a,n.inputs[0])
        if isinstance(b,(int,float)):
            n.inputs[1].default_value=b
        else:
            link(b,n.inputs[1])
        return n.outputs[0]
    def curve(f,values,x,y,name):
        n=node('ValToRGB',x,y,name)
        stops=n.color_ramp.elements
        for i,(p,c) in enumerate(values):
            e=stops[i] if i<2 else stops.new(p)
            e.position=p
            e.color=(*([c]*3 if isinstance(c,(float,int)) else c),1)
        link(f,n.inputs[0])
        return n.outputs[0]
    def multiply(a,b,x,y):
        n=node('MixRGB',x,y,'Surface loss')
        n.blend_type='MULTIPLY'
        n.inputs[0].default_value=1
        link(a,n.inputs[1])
        link(b,n.inputs[2])
        return n.outputs[0]
    n=node('VectorMath',-1970,690,'Rain streaks')
    n.operation='MULTIPLY'
    link(pos,n.inputs[0])
    n.inputs[1].default_value=(5.8,5.8,.51)
    drips=noise(n.outputs[0],1.6,-1720,930,'Mineral leaching')
    age=noise(pos,1.74,-1720,500,'Soot and damp')
    grain=noise(pos,26,-1720,73,'Spalling')
    sand=noise(pos,112,-1720,-323,'Fine grit')
    water=calc('ADD',calc('MULTIPLY',drips,.4,-1510,840),calc('MULTIPLY',age,.6,-1510,635),-1320,710)
    colors=curve(water,[(.32,(.045,.044,.042)),(.436,(.145,.142,.136)),
                 (.497,tuple(v*.76 for v in tint)),(.58,tint),(.68,tuple(v*1.17 for v in tint))],
                 -1080,750,'Bare limestone')
    pores=curve(grain,[(.33,.1),(.42,.55),(.48,.83),(.63,1.08)],-1350,290,'Pitted surface')
    grit=curve(sand,[(.31,.43),(.59,1.03)],-1350,-14,'Granules')
    distortion=node('VectorMath',-1480,-580,'Broken fissures')
    distortion.operation='SCALE'
    link(grain,distortion.inputs[0])
    distortion.inputs['Scale'].default_value=.097
    warped=node('VectorMath',-1270,-550,'Fracture path')
    warped.operation='ADD'
    link(pos,warped.inputs[0])
    link(distortion.outputs[0],warped.inputs[1])
    fiss=node('TexVoronoi',-1050,-530,'Faults')
    fiss.feature='DISTANCE_TO_EDGE'
    fiss.inputs['Scale'].default_value=1.15
    link(warped.outputs[0],fiss.inputs[0])
    mask=curve(age,[(.45,0),(.6,.11)],-1050,-240,'Broken segments')
    cracks=curve(calc('ADD',fiss.outputs['Distance'],mask,-800,-304),
                 [(.002,.06),(.014,.57),(.027,1)],-598,-320,'Cracks')
    surface=multiply(pores,grit,-945,170)
    worn=multiply(surface,cracks,-597,130)
    link(multiply(colors,worn,-316,475),bs.inputs['Base Color'])
    bump=node('Bump',-284,-24,'Eroded face')
    bump.inputs['Strength'].default_value=.52
    bump.inputs['Distance'].default_value=.025
    link(worn,bump.inputs['Height'])
    link(bump.outputs[0],bs.inputs['Normal'])
    return m


stone = limestone("Unpainted chalk limestone",(.52,.509,.487))
ivory = limestone("Exposed chalk edges",(.63,.617,.592))
gray = limestone("Weathered ashlar",(.36,.353,.336))
dark = limestone("Soot-darkened stone",(.153,.15,.144))
void = material("Deep recess",(.009,.009,.009))
bronze = material("Oxidised iron",(.065,.055,.044),.39,.7,True)
gold = material("Corroded relief",(.196,.166,.125),.27,.81,True)
iron = material("Lead came",(.03,.032,.032),.48,.63)
glass = material("Dusty glazing",(.72,.719,.701),glow=.68,texture=True)
fire = material("Remnant flame",(1,.52,.18),glow=26)
ember = material("Clock | tarnished dial",(.72,.629,.429),glow=.9,texture=True)
wax = material("Spent wax",(.33,.305,.247),texture=True)
font = Path("C:/Windows/Fonts/timesbd.ttf")
serif = bpy.data.fonts.load(str(font)) if font.exists() else None

# Each detail is built in local feet. Batches share bevel settings and surface.
def start(name):
    global group, batches
    group = bpy.data.collections.new(name)
    batches = defaultdict(lambda: ([],[]))
    return group


def put(data,name,loc=(0,0,0)):
    obj = bpy.data.objects.new(name,data)
    group.objects.link(obj)
    obj.location = Vector(loc)*FT
    return obj


def finish():
    for (mat,b), (vs,fs) in batches.items():
        me = bpy.data.meshes.new(mat.name)
        me.from_pydata(vs,[],fs)
        me.materials.append(mat)
        me.update()
        ob = put(me,group.name+" • "+mat.name)
        ob.scale = (FT,)*3
        if b:
            mod = ob.modifiers.new('Chiselled edges','BEVEL')
            mod.width,mod.segments,mod.use_clamp_overlap = b,2,False
            mod.harden_normals = True
            mod.angle_limit = .55
    return group


def add(mat,verts,faces,b=0):
    vs,fs = batches[mat,b]
    idx = len(vs)
    vs.extend(verts)
    fs.extend(tuple(i+idx for i in face) for face in faces)


def instance(template,x=0,y=0,z=0,theta=0):
    obj = put(None,template.name,(x,y,z))
    obj.instance_type,obj.instance_collection = 'COLLECTION',template
    obj.rotation_euler.z = theta
    obj.empty_display_size = .08
    return obj


def prism(mat,outline,y,d,b=0):
    n = len(outline)
    vs = [(x,y+dy,z) for dy in (-d/2,d/2) for x,z in outline]
    faces = [tuple(range(n)),tuple(reversed(range(n,2*n)))]
    faces += [(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    add(mat,vs,faces,b)


def box(mat,x,y,z,w,d,h,b=0):
    prism(mat,[(x-w/2,z-h/2),(x+w/2,z-h/2),(x+w/2,z+h/2),(x-w/2,z+h/2)],y,d,b)


def lathe(mat,x,y,z,profile,n=24,flute=0):
    vs,fs = [],[]
    for j,(h,r) in enumerate(profile):
        for i in range(n):
            a = TAU*i/n
            radius = r*(1-flute*abs(sin(10*a))**.68)
            vs.append((x+radius*cos(a),y+radius*sin(a),z+h))
            p,q = (j-1)*n+i,(j-1)*n+(i+1)%n
            if j:
                fs.append((p,q,q+n,p+n))
    fs += [tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
    add(mat,vs,fs)


def cyl(mat,x,y,z,r,h,n=24):
    lathe(mat,x,y,z,[(0,r),(h,r)],n)


def line(mat,pts,r,n=7,closed=False):
    pts = list(map(Vector,pts))
    vs,fs = [],[]
    for j,p in enumerate(pts):
        a = pts[j-1] if j or closed else p
        c = pts[(j+1)%len(pts)] if j+1<len(pts) or closed else p
        v = (c-a).normalized()
        normal = Vector((0,-1,0)) if abs(v.y)<.95 else Vector((1,0,0))
        u = v.cross(normal).normalized()
        w = v.cross(u)
        for i in range(n):
            ang = TAU*i/n
            vs.append(tuple(p+r*(cos(ang)*u+sin(ang)*w)))
            if j or closed:
                k,l = (j-1)%len(pts)*n,j*n
                t = (i+1)%n
                fs.append((k+i,k+t,l+t,l+i))
    if not closed:
        fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
    add(mat,vs,fs)


def ring(mat,x,y,z,rx,rz,t,count=48):
    line(mat,[(x+rx*cos(i*TAU/count),y,z+rz*sin(i*TAU/count)) for i in range(count)],t,8,True)


def disc(mat,x,y,z,r,d=.08,n=48):
    prism(mat,[(x+r*cos(i*TAU/n),z+r*sin(i*TAU/n)) for i in range(n)],y,d)


def arch(mat,x,y,z,rx,rz,t,d,num=1,b=0):
    for j in range(num):
        pts = []
        m = max(3,48//num)
        for dr,seq in [(t,range(m+1)),(0,reversed(range(m+1)))]:
            for k in seq:
                a = pi*(j+(.035+.93*k/m if num>1 else k/m))/num
                pts.append((x+(rx+dr)*cos(a),z+(rz+dr)*sin(a)))
        prism(mat,pts,y,d,b)


def light(name,pos,color,energy,size,target=None):
    lamp = bpy.data.lights.new(name,'AREA' if target else 'POINT')
    lamp.energy,lamp.color = energy,color
    ob = put(lamp,name,pos)
    if target:
        lamp.shape,lamp.size = 'DISK',size*FT
        ob.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    else:
        lamp.shadow_soft_size = size*FT


def letters(body,x,y,z,size,mat):
    data = bpy.data.curves.new(body,'FONT')
    if serif:
        data.font = serif
    data.body,data.size = body,size*FT
    data.align_x = data.align_y = 'CENTER'
    data.extrude,data.bevel_depth = .004,.0015
    data.materials.append(mat)
    # Bake inscription outlines so the saved file never depends on system fonts.
    temp = bpy.data.objects.new('Typesetting',data)
    house.collection.objects.link(temp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(temp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    house.collection.objects.unlink(temp)
    put(me,body,(x,y,z)).rotation_euler.x = pi/2



def swag(x,y,z,w,h,mat):
    path = [(x+w*(k/20-.5),y,z-h*(1-(k/10-1)**2)) for k in range(21)]
    line(mat,path,.042)
    for i,(a,b,c) in enumerate(path):
        if i%2==0:
            disc(mat,a,b-.025,c,.071,.075,10)

# Carved gallery. Reusable modules keep the entire rotunda editable.
start("01 | Turned limestone baluster")
lathe(stone,0,0,0,[(0,.22),(.11,.22),(.15,.17),(.21,.14),(.29,.18),
                  (.44,.207),(.58,.192),(.85,.115),(1.21,.078),(1.27,.12),
                  (1.32,.125),(1.37,.11),(1.47,.18),(1.55,.19)],16)
baluster = finish()
start("02 | Balcony and modillions")
for z,w,d,h,mat in [(14.52,13.2,1.05,.18,dark),(14.71,13.2,1.25,.2,stone),
                   (15.17,13.2,.93,.76,gray),(15.57,13.2,1.31,.12,ivory),
                   (15.71,13.2,1.6,.18,stone),(15.9,13.2,1.82,.19,gray),
                   (16.12,13.2,1.4,.27,stone),(16.32,13.2,1.15,.16,ivory),
                   (18.02,13.2,1.05,.16,stone),(18.19,13.2,1.36,.2,ivory),
                   (18.35,13.2,1.44,.13,dark)]:
    box(mat,0,0,z,w,d,h,.025)
for i in range(-9,10):
    if i in (-7,3):
        lathe(gray,i*.664,0,16.39,[(0,.22),(.12,.22),(.21,.149),(.29,.17)],12)
        cyl(stone,i*.664,0,17.8,.15,.15,12)
    else:
        instance(baluster,i*.664,0,16.39)
    box(stone,i*.664,-.54,15.21,.265,.27,.48,.028)
    box(ivory,i*.664,-.68,15.38,.34,.15,.14,.017)
for i in range(-4,5):
    x = i*1.32
    box(gray,x,0,14.23,.44,.85,.52,.044)
    box(stone,x,-.37,14.32,.53,.49,.22,.032)

for x in (-3.35,3.35):
    box(gray,x,0,17.16,.63,.75,1.55,.04)
    box(stone,x,-.37,17.16,.48,.15,1.36,.024)
    box(dark,x,-.45,17.16,.32,.055,1.15)

balcony = finish()

start("03 | Fluted shaft and stepped capital")
box(dark,0,0,12.35,2.62,2.6,3.7,.05)
for z,w,h,m in [(14.12,2.82,.18,stone),(14.3,2.98,.2,ivory),(14.49,2.58,.19,gray),
                (14.65,2.4,.14,stone),(21.97,2.45,.18,stone),(22.14,2.7,.14,gray),
                (22.29,2.87,.17,ivory),(22.48,3,.2,stone)]:
    box(m,0,0,z,w,w,h,.033)
lathe(stone,0,0,14.7,[(0,1.14),(.1,1.16),(.18,1.12),(.24,.94),(.3,.89),
                       (.39,.86),(.45,.99),(.54,.99),(.6,.88)],48)
lathe(stone,0,0,15.3,[(0,.86),(1,.865),(4,.79),(5.1,.755)],120,.103)
lathe(ivory,0,0,20.38,[(0,.79),(.07,.86),(.16,.86),(.2,.8),(.4,.85),(.74,.95),
                      (1.18,1.08),(1.35,1.22),(1.48,1.24)],48)
# Plain concentric courses and a heavy square impost.
for z,r,h in [(20.64,.86,.089),(20.91,.98,.11),(21.32,1.07,.12),(21.53,1.15,.16)]:
    cyl(stone,0,0,z,r,h,48)
for h in (14.43,15.04,20.64,21.82,22.36):
    cyl(gold,0,0,h,.912 if h<21 else 1.24,.039,40)
pillar = finish()

start("04 | Archivolt and carved spandrels")
for mat,r,t,d,y in [(dark,5.31,.52,1.36,.23),(ivory,5.26,.105,1.62,0),
                     (stone,5.39,.48,1.55,0),(gray,5.87,.1,1.72,0),
                     (ivory,5.97,.14,1.88,0),(stone,6.11,.27,1.14,.11)]:
    arch(mat,0,y,22.55,r,r-2.32,t,d,23 if t==.48 else 1,.014 if t==.48 else 0)
# Masonry above the arch, sealed to the keystone course.
for side in (-1,1):
    path=[(6.34*cos(i*pi/60),22.55+4.02*sin(i*pi/60)) for i in range(31)]
    path += [(0,31),(6.61,31),(6.61,22.55)]
    if side==1:
        path.reverse()
    prism(gray,[(x*side,z) for x,z in path],.38,.9)
    box(stone,side*5.29,-.115,26.12,1.48,.26,.94,.055)
prism(ivory,[(-.35,25.29),(.35,25.29),(.58,26.83),(-.58,26.83)],-.71,.88,.03)

archway = finish()

start("05 | Caged votive lantern")
line(bronze,[(0,0,0),(0,-.71,0),(0,-.92,.25)],.082)
line(gold,[(0,0,-.59),(0,-.68,-.14)],.038)
ring(gold,0,0,0,.29,.47,.062)
lathe(bronze,0,-.89,.1,[(0,.07),(.15,.19),(.31,.42),(.39,.42),(.48,.32)],8)
lathe(void,0,-.89,.57,[(0,.29),(.93,.39)],8)
lathe(bronze,0,-.89,1.49,[(0,.45),(.09,.46),(.17,.38),(.4,.094),(.55,.04)],8)
for i in range(8):
    a=i*pi/4
    line(bronze,[(.3*cos(a),-.89+.3*sin(a),.57),(.4*cos(a),-.89+.4*sin(a),1.5)],.031)

lantern = finish()

start("06 | Barred clerestory")
# A single arch with iron uprights sunk into a deep stone reveal.
box(dark,0,.63,23.4,15.8,.8,18)
for j in range(13):
    for sign in [-1,1]:
        w=3.9 if j%2 else 2.65
        for l,r in [(4.35,4.35+w*.65),(4.35+w*.65,7.84)]:
            box(gray,sign*(l+r)/2,.12,16+j*1.32,r-l-.025,.42,1.287,.023)
def opening(mat,x,y,z,r,base):
    path = [(x-r,base),(x+r,base)]
    path += [(x+r*cos(i*pi/40),z+r*sin(i*pi/40)) for i in range(41)]
    prism(mat,path,y,.08)
opening(void,0,-.14,24.49,4.42,17)
opening(glass,0,-.24,24.49,3.52,17)
for r,t,m,y in [(3.47,.18,iron,-.43),(3.65,.18,ivory,-.57),(3.83,.44,stone,-.38),
                (4.27,.16,ivory,-.49),(4.43,.17,dark,-.41)]:
    arch(m,0,y,24.49,r,r,t,.64,17 if t==.44 else 1)
    for s in [-1,1]:
        box(m,s*(r+t/2),y,20.73,t,.64,7.52,.02)
for i in range(-5,6):
    x = i*.616
    high=24.49+sqrt(3.49**2-x*x)
    line(iron,[(x,-.53,17),(x,-.53,high)],.053 if i%3 else .077,8)
for z in (19.43,22.6,25.68):
    w=sqrt(3.49**2-max(z-24.49,0)**2)
    box(iron,0,-.58,z,w*2,.12,.128)
    for i in range(-5,6):
        disc(bronze,i*.616,-.656,z,.073,.05,10)
for s in [-1,1]:
    box(stone,s*4.14,-.52,24.45,1.34,.91,.23,.021)
    x=5.88*s
    box(dark,x,-.17,23.68,1.73,.35,8.7,.05)
    box(gray,x,-.42,23.68,1.48,.27,8.45,.04)
    box(stone,x,-.63,23.68,.2,.2,4.32,.023)
    box(stone,x,-.63,24.64,1.26,.2,.2,.023)
light("Winter daylight",(0,-1.17,24.3),(1,1,1),82,3.1,(0,-13,17.8))
window = finish()

chalk=material("Carved lettering",(.62,.57,.49),rough=.87,texture=True)
root=material("Dead roots",(.041,.03,.022),rough=.9,texture=True)
start("07 | Funerary urn")
lathe(dark,0,0,0,[(0,.92),(.22,.92),(.27,.68),(.42,.66),(.53,.81),(.65,.81),
               (.78,.48),(1,.42),(1.28,.73),(1.42,1.11),(1.75,1.35),(2.27,1.47),
               (2.7,1.38),(2.95,1.13),(3.03,.88),(3.29,.86),(3.38,1.03),(3.45,1.04),
               (3.54,.91),(3.7,.77),(3.91,.22),(4.18,.11)],48)
for z,r in [(.49,.83),(1.39,1.12),(2.47,1.47),(2.91,1.24),(3.4,1.09)]:
    cyl(gold,0,0,z,r,.085,48)
for s in (-1,1):
    ring(bronze,1.38*s,0,2.36,.52,.65,.1)
    ring(gold,1.47*s,-.025,2.55,.34,.43,.043)
for i in range(12):
    a=i*pi/6
    line(gold,[(r*cos(a),r*sin(a),h) for r,h in [(.76,1.28),(1.14,1.45),
         (1.37,1.76),(1.48,2.29),(1.48,2.45)]],.022)

urn=finish()

start("08 | Chapel of the dead")
# Forward edge of the gallery is 57 ft from the stage origin.
span = 57*tan(pi/6)*2/5
for i in range(-2,3):
    x=i*span
    instance(balcony,x,57.45)
    instance(archway,x,57.15)
    instance(window,x*68/57,68)
    box(dark,x,62.59,15.5,span+.08,10,.99)
    box(void,x,61.5,6.1,span+.05,.6,17.5)
    box(gray,x,57.53,14.57,span,.99,.78,.03)
    for sign in [-1,1]:
        # Close each haunch and tie the columns into the ground-floor piers.
        pts=[(x+sign*5.47*cos(j*pi/48),10.62+3.54*sin(j*pi/48)) for j in range(25)]
        pts += [(x+sign*span/2,14.18),(x+sign*span/2,10.62)]
        prism(gray,pts,57.62,1.03)
        for j in range(11):
            box(stone if j%3==0 else gray,x+sign*5.79,57.55,-1.08+j*1.11,1.58,1.19,1.08,.035)
        for z,d,h in [(-.96,1.99,.75),(-.31,1.71,.46),(9.91,1.82,.27),(10.33,2.01,.46)]:
            box(stone,x+sign*5.79,57.54,z,d,1.7,h,.047)
    box(stone,x,57.45,-.91,10,1.82,.62,.05)
    for q in [-1,1]:
        box(bronze,x+q*2.43,57.75,3.67,4.78,.16,8.54,.04)
        box(dark,x+q*2.43,57.62,3.67,4.22,.16,7.92,.06)
        for j in range(9):
            box(iron,x+q*(.49+j*.48),57.45,3.68,.37,.19,7.68,.038)
        for z in (.28,3.8,7.16):
            box(bronze,x+q*2.43,57.31,z,4.76,.2,.29,.029)
            for j in range(8):
                disc(gold,x+q*(.45+j*.56),57.18,z,.066,.08,12)
        ring(gold,x+q*.52,57.15,3.35,.235,.31,.047)
    for z,w,h in [(8.02,10.5,.38),(8.31,10.9,.23)]:
        box(stone,x,57.54,z,w,1.8,h,.037)
    box(gray,x,57.5,29.18,span,1.4,4.26,.033)
    for z,h,d in [(27.55,.24,1.95),(28,.42,2.29),(29.45,.37,2.17),(30.71,.41,2.82),(31.15,.36,3.03)]:
        box(stone,x,57.45,z,span,d,h,.039)
    for j in range(-6,7):
        box(gray,x+j,56.48,30.03,.45,.71,.76,.048)
    arch(stone,x,57.6,10.62,4.97,3.04,.58,1.22,21,.012)
    arch(ivory,x,57.6,10.62,4.85,2.92,.12,1.39)
    for j in range(-11,12):
        bar=j*.405
        h=3*sqrt(max(0,1-(bar/4.97)**2))
        cyl(bronze,x+bar,57.88,8.47,.052,2.23+h,8)
    box(bronze,x,57.88,12.65,9,.16,.14)
for i in range(-2,2):
    x=(i+.5)*span
    instance(pillar,x,56.34)
    if i==-2:
        instance(lantern,x,55.51,17.54)
    box(gray,x,57.7,24.85,2.26,1.15,4.95)
    box(dark,x,57.05,24.82,1.38,.24,3.99,.055)

    light("Reflected light",(x-1.84,54.44,15.36),(1,1,1),6,.8,(x,56.55,21.3))
for j in (-1,1):
    light("Raking light",(j*15.8,53.5,25.65),(1,1,1),56 if j<0 else 32,2.5,(j*9,57,20))
    light("Crypt candle",(j*13,59,12.3),(1,1,1),2,.45)
light("Cornice light",(-4.9,53.36,19.4),(1,1,1),35,2.9,(0,57,23.5))
light("Lower fill",(0,48,10),(1,1,1),36,6,(0,57,15))
# Hexagonal returns, corner pilasters and connected gallery floor.
for z,h,d in [(30.42,.5,2.01),(31.18,.8,2.36),(32.1,.92,3.04)]:
    box(stone,0,68,z,79.2,d,h,.06)
box(dark,0,68.95,6.44,80,1.15,17.38)
box(gray,0,68.95,22.64,80,1.15,16.1)
box(stone,0,68.95,-1.03,81,3,1.9,.074)
for j in range(-5,6):
    x=j*7.81
    box(gray,x,69.54,14.64,1.36,1.39,31.21,.063)
    box(stone,x,69.6,15.65,1.73,1.58,.72,.05)
box(gray,0,69.45,15.54,81,.87,.48)
for sign in [-1,1]:
    box(gray,sign*32.51,56.85,14.94,1.8,2.2,32,.034)
    cyl(stone,sign*32,55.8,-1.63,1.3,32.95,12)
    box(gray,sign*35,64.91,15.52,5.39,6.62,1.02)
module = finish()


def candles(x,y,z,n):
    for i in range(n):
        a=x+(i-(n-1)/2)*.36
        b=y+rng.uniform(-.28,.28)
        h=rng.uniform(.07,.39)
        cyl(wax,a,b,z,.112,h,12)
        if z==21.59 and i==1 and x<0:
            lathe(fire,a,b,z+h,[(0,.043),(.079,.072),(.233,.017),(.32,.003)],10)
        else:
            cyl(void,a,b,z+h,.016,.064,7)
    if z==21.59 and x<0:
        light("Last vigil",(x,y-.24,z+.55),(1,.38,.13),4.2,.31)


def chain(x,y,z,w,sag):
    count = int(w/.21)
    for i in range(count+1):
        u=i/count-.5
        angle=atan2(sag*8*u,w)
        link=[]
        for j in range(16):
            a=TAU*j/16
            p=.157*cos(a)
            q=(.044 if i%2 else .09)*sin(a)
            link.append((x+w*u+p*cos(angle)-q*sin(angle),
                         y+(.076 if i%2 else 0)*sin(a),
                         z+sag*(4*u*u-1)+p*sin(angle)+q*cos(angle)))
        line(gold if i%3 else bronze,link,.028,6,True)


def centerpiece(sec):
    start("Memorial "+sec)
    # Broken, dry roots creep through the upper stone joints. Vary by section.
    winter = random.Random(970+ord(sec))
    def tendril(x,y,z,a,length,r,depth):
        path=[(x,y,z)]
        for i in range(9):
            a+=winter.uniform(-.45,.45)
            x+=length*sin(a)/9
            z-=length*cos(a)/9
            path.append((x,y+.041*sin(i),z))
            if depth and i in (2,4,7):
                tendril(x,y-.06,z,a+winter.choice([-1,1])*winter.uniform(.5,1.12),
                        length*winter.uniform(.23,.55),r*.56,depth-1)
        line(root,path,r,5)
    for x in (-19.72,-6.58,6.58,19.72):
        if winter.random()<.27:
            continue
        for i in range(winter.randint(3,6)):
            tendril(x+winter.uniform(-1,1),54.73,22.49,winter.uniform(-1.15,1.15),
                    winter.uniform(1,4.7),winter.uniform(.02,.052),2)
    for side in (-1,1):
        # Silhouettes across a few of the high, clouded panes.
        for i in range(3):
            tendril(15.7*side+winter.choice([-3,3]),66.88,20,winter.uniform(2.43,3.75),
                    winter.uniform(3.8,7),winter.uniform(.032,.082),3)
    for x in [-16,6,12,-3]:
        for _ in range(winter.randint(2,4)):
            tendril(x+winter.uniform(-.5,.5),56.49,15.91,winter.uniform(-.71,.71),
                    winter.uniform(.48,2.18),winter.uniform(.016,.041),2)
    for side in (-1,1):
        x = side*14.54
        if sec in 'BE' or (sec=='F' and side==1) or (sec=='D' and side==-1):
            instance(urn,x,62.9,18.82)
            box(gray,x,62.9,17.37,3.8,3.25,2.88,.09)
            box(stone,x,62.9,18.8,4.02,3.5,.32,.046)
        else:
            box(gray,x,61.6,18.18,2.21,2.07,4.36,.035)
            box(stone,x,61.6,20.36,2.66,2.47,.29,.048)
            if sec in 'DF':
                candles(x,61,20.51,6)
                ring(gold,x,61.67,21.77,1.5,1.5,.074)
            else:
                box(ivory,x,61.6,22.51,.38,.63,4.03,.03)
                box(ivory,x,61.6,23.12,2.35,.63,.38,.03)
                ring(bronze,x,61.52,23.12,.89,.89,.084)

                candles(x,60.65,20.51,5)
        for j in (-1,1):
            swag(side*13.16+j*2.44,56.56,18.19,4.87,1.12,gold)
    for x in [-4.72,4.72]:
        box(gray,x,57.44,17.34,1.0,1.42,2.02,.05)
        box(stone,x,57.44,18.48,1.34,1.61,.24,.03)
        candles(x,57.26,18.6,3 if sec in "BE" else 2)
    if sec in "BE":
        box(dark,0,60,18.53,6,2.5,5.1,.08)
        for h,w,m in [(18.93,6.83,gray),(19.17,6.48,stone),(21.06,6.57,ivory),
                      (21.31,6.88,gray),(21.49,6.52,stone)]:
            box(m,0,60,h,w,2.95,.19,.03)
        for s in [-1,1]:
            box(stone,s*2.78,58.67,20.12,.34,.45,1.68,.025)

        for w,h in [(4.95,1.32),(4.78,1.15)]:
            line(gold,[(-w/2,58.69,20.12-h/2),(w/2,58.69,20.12-h/2),
                       (w/2,58.69,20.12+h/2),(-w/2,58.69,20.12+h/2)],.026,6,True)
        letters("JACOB  MARLEY" if sec=="E" else "TEMPUS  FUGIT",0,58.685,20.11,.609,chalk)
        light("Inscription",(0,56.31,20.95),(1,1,1),8,2.5,(0,59,19.85))
        for side in (-1,1):
            candles(side*2.57,59.36,21.59,4)
        if sec=="E":
            prism(stone,[(-2.3,21.56),(2.3,21.56),(0,22.55)],60,2.66,.025)
            prism(dark,[(-1.76,21.69),(1.76,21.69),(0,22.41)],58.62,.12)

            box(bronze,0,60,23.56,.33,.52,2.8,.037)
            box(bronze,0,60,24.05,1.8,.52,.33,.037)
            box(gold,0,59.72,23.56,.088,.06,2.56)
            box(gold,0,59.72,24.05,1.58,.06,.088)
            ring(gold,0,59.68,24.05,.626,.626,.068)
        else:
            z=23.44
            disc(dark,0,60,z,2.25,.62)
            disc(ember,0,59.65,z,1.72)
            for r,t,m in [(2.12,.13,gold),(1.89,.1,stone),(1.68,.064,bronze),(1.16,.029,bronze)]:
                ring(m,0,59.57,z,r,r,t)
            for j,word in enumerate("XII I II III IV V VI VII VIII IX X XI".split()):
                a=j*pi/6
                letters(word,1.4*sin(a),59.55,z+1.4*cos(a),.39,bronze)
            line(iron,[(-.69,59.49,z+1.195),(0,59.49,z),(-.051,59.49,z+1.01)],.065)
            disc(bronze,0,59.48,z,.129)
    else:
        box(gray,0,61,17.7,3.77,3.4,3.45,.06)
        box(stone,0,61,19.45,4.05,3.75,.31,.055)
        if sec=="A":
            instance(urn,0,61,19.6)
            for sign in (-1,1):
                candles(sign*1.58,60,19.61,2)
                chain(12.85*sign,56.25,24.1,11.9,3.51)
                chain(12.85*sign,56.3,24.1,11.9,2.8)
        elif sec=="C":
            # An hourglass against the barred opening.
            for z in (19.62,19.88,23.84,24.1):
                cyl(bronze,0,61,z,1.66,.25,36)
                cyl(gold,0,61,z+.035,1.7,.062,36)
            for side in (-1,1):
                lathe(gold,side*1.31,60.71,20,[(0,.19),(.35,.1),(1.7,.07),
                        (1.9,.16),(2.1,.07),(3.5,.1),(3.89,.19)])
            lathe(gold,0,61,20,[(0,1.09),(.31,1.09),(1.79,.089),(2.03,.089),
                                (3.55,1.09),(3.93,1.09)],40)
            ring(gold,0,61,21.94,2.48,2.48,.061)
            candles(0,59.41,19.61,5)
        else:
            for sign in (-1,1):
                box(stone,sign*1.5,61,21.02,.25,1.8,2.78,.04)
            box(dark,0,61,20.96,2.83,1.49,2.8,.05)
            arch(stone,0,61,22.34,1.35,1.35,.29,1.82,13)
            disc(dark,0,61,22.34,1.35,1.5)
            if sec=='F':
                box(stone,0,60.14,22.21,.236,.19,2.01,.019)
                box(stone,0,60.14,22.53,1.47,.19,.245,.018)
            else:
                disc(ivory,0,60.14,22.26,.98)
                disc(dark,.31,60.06,22.46,.88)

            swag(0,60.11,21.33,2.6,.64,gold)
            candles(0,59.63,19.61,6)
    for s in (-1,1):
        x = s*(10.02 if sec in 'AFD' else 16.55)
        candles(x,57.37,18.42,rng.randint(2,4))
    return finish()


features = {s:centerpiece(s) for s in "ABCDEF"}
group = land
for i,sec in enumerate("ABCDEF"):
    # Align to original house bearings. Adjusting the eye never moves masonry.
    a = radians(-120-60*i)
    instance(module,theta=a).name = sec+" | Arcade"
    instance(features[sec],theta=a)


# Scenic study only. The actual projection scenes share the architecture,
# but omit the stage, flagstones and the presentation lighting.
study=start("Crypt floor | presentation")
for name in ("Circular stage","Apron trim","Center inlay"):
    study.objects.link(bpy.data.objects[name])
cyl(void,0,0,-2.61,67,1,6)
# Concentric flagstone courses between the stage and the perimeter gates.
for j in range(16):
    r=20.9+j*2.77
    count=round(TAU*r/4.8)
    for k in range(count):
        a=TAU*(k+j*.5)/count
        da=pi/count-.016/r
        vs=[(d*cos(t),d*sin(t),h) for h in [-1.62,-1.50] for d,t in
             [(r,a-da),(r+2.74,a-da),(r+2.74,a+da),(r,a+da)]]
        add([gray,gray,dark,gray,stone,gray][(73*k+13*j+int(42*sin(k*j)))%6],vs,
            [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],.018)
for r,z in [(21.38,-1.05),(20.63,-.56),(19.88,-.14)]:
    cyl(gray,0,0,-1.55,r,1.55+z,128)
    cyl(stone,0,0,z-.16,r+.06,.16,128)
for j in range(6):
    angle=TAU*j/6+pi/6
    v=Vector((cos(angle),sin(angle),0))
    light("Gallery bounce",v*37+Vector((0,0,18)),(1,.99,.96),91,16,
          v*57+Vector((0,0,7)))
    light("Soft spill",v*45+Vector((0,0,39)),(1,1,1),87,17,
          v*58+Vector((0,0,23)))
light("Stage pool",(-8,-3,40),(1,.97,.89),245,23,(0,0,0))
light("Skylight",(0,-32,96),(1,1,1),640,57,(0,0,0))
light("Architectural fill",(-48,-112,73),(1,1,1),3260,64,(0,-67,12))
finish()
studies=[]
for label,loc,target,lens,ortho,size in [
    ("Set_overview",(0,-150,200),(0,0,14),45,193,(2048,1560)),
    ("Set_inside",(0,-51,16),(0,50,4.2),20,0,(2160,1010)),
    ("Set_gallery",(-12.7,-62,21.5),(1,26,9),15,0,(2000,1070))]:
    sc=bpy.data.scenes.new(label)
    sc.collection.children.link(study)
    sc.collection.children.link(land)
    sc.world=bpy.data.worlds.new("Black box")
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=(.006,.006,.006,1)
    sc.render.engine='CYCLES'
    sc.unit_settings.system='IMPERIAL'
    sc.cycles.max_bounces=3
    sc.cycles.samples=24
    sc.cycles.use_denoising=True
    sc.render.resolution_x,sc.render.resolution_y=size
    sc.render.resolution_percentage=100
    sc.render.filepath='//'+label+'.png'
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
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
    studies.append(sc)


def gpu():
    pref=bpy.context.preferences.addons["cycles"].preferences
    pref.refresh_devices()
    if any(dev.type=='OPTIX' for dev in pref.devices):
        pref.compute_device_type='OPTIX'
        for dev in pref.devices:
            dev.use = dev.type=='OPTIX'
        for sc in scenes+studies+[house]:
            sc.cycles.device='GPU'


def render(sc,path,percent=100,samples=32):
    bpy.context.window.scene=sc
    sc.render.resolution_percentage=percent
    sc.cycles.samples=samples
    sc.render.filepath=str(path)
    bpy.ops.render.render(write_still=True,scene=sc.name)


gpu()
if '--views' in sys.argv:
    for sc in studies:
        render(sc,ROOT/'.local'/(sc.name+'.png'),40,5)
elif '--test' in sys.argv:
    render(scenes[4], ROOT/'.local'/'study.png',65,8)
else:
    if '--reuse' not in sys.argv:
        for sc in scenes:
            render(sc,OUT/'full'/(sc.name[-1]+'.png'),samples=48)

    # Preserve the six calibration meshes and their measured UVs in the house.
    bpy.context.window.scene = house
    cards.name = "04  Projection surfaces | packed renders"
    for obj in list(cards.objects):
        if obj.name.startswith("Screen "):
            sec = obj.name[-1]
            image = bpy.data.images.load(str(OUT/'full'/(sec+'.png')))
            image.pack()
            image.filepath = '//full/'+sec+'.png'
            m = material('Image | '+sec,(1,1,1),glow=1)
            nt = m.node_tree
            tex = nt.nodes.new('ShaderNodeTexImage')
            tex.location = (-435,240)
            tex.image = image
            tex.extension = 'EXTEND'
            nt.links.new(tex.outputs['Color'],nt.nodes.get('Emission').inputs[0])
            obj.data.materials[0] = m
        elif not obj.name.startswith('Backing '):
            cards.objects.unlink(obj)
    # Keep the auditorium dim. The packed cards are already display-referred.
    for obj in house.objects:
        if obj.type=='LIGHT':
            obj.data.energy *= .022
            obj.data.color = (1,1,1)
        elif obj.name.startswith('Section '):
            obj.hide_render = True
    group = next(c for c in house.collection.children if c.name.startswith("05 "))
    light("Pool of moonlight",(0,0,28),(1,1,1),185,17,(0,0,0))
    house.world.node_tree.nodes['Background'].inputs[0].default_value=(.003,.003,.003,1)
    house.camera = bpy.data.objects["House | across stage"]
    house.camera.data.lens=18
    house.camera.rotation_euler=(Vector((0,45,9.9))*FT-house.camera.location).to_track_quat('-Z','Y').to_euler()
    house.render.resolution_x,house.render.resolution_y=2000,850
    house.view_settings.view_transform='Standard'
    house.view_settings.look='None'
    house.cycles.samples=24
    house.render.filepath='//Audience.png'
    for sc in scenes:
        sc.cycles.samples=48
        sc.render.filepath='//full/'+sc.name[-1]+'.png'
    for sc in scenes+studies+[house]:
        sc.cycles.device='CPU'  # Portable default on other workstations.
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.color_type='TEXTURE'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Mausoleum.blend'),compress=True,relative_remap=False)
    gpu()
    for sc in studies:
        render(sc,OUT/(sc.name+'.png'),samples=20)
    render(house,OUT/'Audience.png',samples=24)
    house.camera=bpy.data.objects["House | from center"]
    house.camera.data.lens=12.4
    house.render.resolution_x,house.render.resolution_y=2280,810
    render(house,OUT/'Stage_center.png',samples=24)

    # Render the actual polygon screens against black without scenic geometry,
    # illumination, or a second filmic color transform.
    for sc in scenes:
        sec = sc.name[-1]
        sc.compositing_node_group=None
        sc.collection.children.unlink(land)
        surf = bpy.data.objects['Screen '+sec]
        sc.collection.objects.link(surf)
        sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
        sc.view_settings.view_transform='Standard'
        sc.view_settings.look='None'
        sc.view_settings.exposure=0
        sc.cycles.use_denoising=False
        sc.cycles.max_bounces=0
        sc.render.dither_intensity=0
        sc.render.filter_size=.65
        render(sc,OUT/'masked'/(sec+'.png'),samples=8)
