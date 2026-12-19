"""Build a snowbound London square and its six audience projections."""
import bpy
import sys
import random
from math import pi, sin, cos, radians, sqrt
from mathutils import Vector
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Christmas_Carol" / "London"
day = '--day' in sys.argv
if day:
    OUT = OUT / "Day"
FT = .3048
TAU = 2*pi
rng = random.Random(1843)
if not bpy.app.background or Path(bpy.data.filepath).name != "Mock_Stage.blend":
    raise RuntimeError("Run on the saved Mock_Stage.blend in a background process")
house = bpy.context.scene
scenes = [bpy.data.scenes["Panel "+s] for s in "ABCDEF"]
cards = next(c for c in house.collection.children if c.name.startswith("04 "))
land = next(c for c in house.collection.children if c.name.startswith("06 "))
land.name = "London  |  Cottage square"
house.collection.children.unlink(land)
calibration={}
for sc in scenes:
    sc.collection.children.unlink(cards)
    # Lower the framing to include first-floor windows as well as roof smoke.
    shift=next(d.driver for d in sc.camera.data.animation_data.drivers if d.data_path=='shift_y')
    calibration[sc.name]=shift.expression
    shift.expression=f"({shift.expression})-.201"
    sc.cycles.max_bounces = 3
    sc.cycles.diffuse_bounces = 2
    sc.cycles.samples = 16
    sc.cycles.volume_step_rate=2
    sc.cycles.use_denoising = True
    sc.cycles.sample_clamp_indirect = 4
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = -.35
    sc.render.filepath = "//full/" + sc.name[-1] + ".png"
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '8'
    nt = bpy.data.node_groups.new("Candle diffusion "+sc.name,'CompositorNodeTree')
    sc.compositing_node_group = nt
    nt.interface.new_socket(name="Image",in_out='OUTPUT',socket_type='NodeSocketColor')
    src = nt.nodes.new('CompositorNodeRLayers')
    src.scene = sc
    src.location = (-360,0)
    glow = nt.nodes.new('CompositorNodeGlare')
    glow.inputs['Type'].default_value = 'Fog Glow'
    glow.inputs['Threshold'].default_value = 1.75
    glow.inputs['Strength'].default_value = .39
    glow.inputs['Size'].default_value = .59
    final = nt.nodes.new('NodeGroupOutput')
    final.location = (360,0)
    nt.links.new(src.outputs['Image'],glow.inputs['Image'])
    nt.links.new(glow.outputs['Image'],final.inputs['Image'])


sys.path.insert(0,str(ROOT/'scripts'))
import scenic_parts as parts
from scenic_parts import (start, finish, put, instance, add, material, box, prism,
                          line, ring, disc, arch, lathe, cyl, light)

def paint(name,rgb):
    return material(name,rgb,texture=True)


def brickwork(name,col,tile=False):
    m=paint(name,col)
    nodes,link=m.node_tree.nodes,m.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    b=nodes.new("ShaderNodeTexBrick")
    b.location=(-650,680)
    b.inputs['Color1'].default_value=(*col,1)
    b.inputs['Color2'].default_value=(*(v*.48 for v in col),1)
    b.inputs['Mortar'].default_value=(.077,.042,.033,1) if tile else (.33,.285,.232,1)
    b.inputs['Scale'].default_value=1.0
    b.inputs['Mortar Size'].default_value=.022
    b.inputs['Mortar Smooth'].default_value=.7
    b.inputs['Brick Width'].default_value=.82
    b.inputs['Row Height'].default_value=.352 if tile else .295
    sep=nodes.new("ShaderNodeSeparateXYZ")
    link(nodes.get("Texture Coordinate").outputs['Object'],sep.inputs[0])
    comb=nodes.new("ShaderNodeCombineXYZ")
    sep.location=(-1080,600)
    comb.location=(-880,600)
    for i,j in enumerate([0,2,1]):
        link(sep.outputs[j],comb.inputs[i])
    link(comb.outputs[0],b.inputs[0])
    mix=nodes.new('ShaderNodeMixRGB')
    mix.blend_type='MULTIPLY'
    mix.location=(-260,430)
    mix.inputs[0].default_value=.86
    link(b.outputs[0],mix.inputs[1])
    link(nodes.get('Noise Texture').outputs[0],mix.inputs[2])
    link(mix.outputs[0],bs.inputs[0])
    bump=nodes.new('ShaderNodeBump')
    bump.location=(-190,-420)
    bump.invert=True
    bump.inputs['Distance'].default_value=.016
    bump.inputs['Strength'].default_value=.6
    link(b.outputs['Fac'],bump.inputs['Height'])
    link(nodes.get('Bump').outputs[0],bump.inputs['Normal'])
    link(bump.outputs[0],bs.inputs['Normal'])
    return m


brick=brickwork('Fired clay',(.42,.136,.062))
buff=brickwork('London stock',(.53,.344,.17))
soot=brickwork('Soot-blackened brick',(.175,.094,.073))
ash=brickwork('Ash stock',(.51,.444,.342))
dress=paint('Sandstone',(.58,.444,.29))
lead=material('Window leads',(.021,.019,.014),rough=.89)
tiles=[brickwork('Plain clay tile',rgb,True) for rgb in [
    (.44,.154,.068),(.225,.106,.075),(.36,.137,.056),(.157,.124,.11)]]
slate=paint('Welsh slate',(.052,.067,.09))
iron=material('Cast iron',(.021,.024,.028),metal=.56,rough=.42)
pine=paint('Bottle green',(.024,.105,.078))
claret=paint('Wine red',(.247,.024,.02))
navy=paint('Indigo',(.038,.065,.11))
timber=paint('Dark oak',(.072,.039,.022))
snow=material('Fresh snow',(.815,.868,.96),rough=.88)
terra=paint('Terracotta',(.375,.096,.037))
brass=material('Old gilding',(.73,.414,.088),.39,.43)
stone=paint('Granite',(.21,.203,.191))
wreath=paint('Fir',(.021,.098,.041))
berry=material('Holly berries',(.58,.01,.01))
window_mats=[material('Firelit window',(1,.335,.078),glow=2.8,texture=True),
             material('Lamplit window',(1,.517,.153),glow=1.66,texture=True),
             material('Banked hearth',(1,.23,.032),glow=.91,texture=True),
             material('Unlit room',(.051,.088,.136),glow=.21)]
flame=material('Gas mantle',(1,.53,.152),glow=18)
bark=paint('Elm bark',(.072,.045,.027))
if day:
    # The glass picks up the surroundings once the gas mantles are off.
    flame=material('Lantern glass',(.201,.24,.272),metal=.39,rough=.21)
    window_mats=[material('Winter reflection',c,metal=.32,rough=.18,texture=True)
                 for c in [(.178,.223,.24),(.084,.12,.16),(.118,.121,.104),(.039,.05,.065)]]
star=material('Winter stars',(.7,.815,1),glow=3)
frost=material('Distant flakes',(.643,.765,.91),glow=1.34)

# Mesh volumes taper at the mouth and disperse in a common world-space wind.
def vapor():
    m=bpy.data.materials.new('Coal smoke | billowing falloff')
    nodes,link=m.node_tree.nodes,m.node_tree.links.new
    out=nodes.get('Material Output')
    nodes.remove(nodes.get('Principled BSDF'))
    def new(kind,x,y):
        ob=nodes.new('ShaderNode'+kind)
        ob.location=(x,y)
        return ob
    def op(kind,x,y,a,b):
        node=new('Math',x,y)
        node.operation=kind
        for i,v in enumerate((a,b)):
            if isinstance(v,(int,float)):
                node.inputs[i].default_value=v
            else:
                link(v,node.inputs[i])
        return node.outputs[0]
    v=new('VolumePrincipled',-270,290)
    v.inputs['Color'].default_value=(.155,.167,.184,1) if day else (.54,.59,.63,1)
    v.inputs['Anisotropy'].default_value=.12
    v.inputs['Emission Color'].default_value=(.56,.63,.72,1)
    link(v.outputs['Volume'],out.inputs['Volume'])
    coord=new('TexCoord',-1650,300)
    y=new('SeparateXYZ',-1380,145)
    link(coord.outputs['Generated'],y.inputs[0])
    n=new('TexNoise',-1390,580)
    link(coord.outputs['Object'],n.inputs[0])
    n.inputs['Scale'].default_value=.82
    n.inputs['Detail'].default_value=4.5
    n.inputs['Roughness'].default_value=.69
    n.inputs['Distortion'].default_value=.43
    turbulence=op('MAXIMUM',-952,600,0,op('SUBTRACT',-1170,600,n.outputs[0],.361))
    fade=op('POWER',-950,145,op('SUBTRACT',-1180,145,1,y.outputs[2]),1.65)
    plume=op('MULTIPLY',-748,350,turbulence,fade)
    link(op('MULTIPLY',-540,450,plume,12 if day else 9),v.inputs['Density'])
    link(op('MULTIPLY',-540,150,plume,.28 if day else 7),v.inputs['Emission Strength'])
    return m


smoke=vapor()
def chimney_smoke(x,y,z,wind):
    h=rng.uniform(7.75,11.5)
    verts,faces=[],[]
    phase=rng.random()*TAU
    for k in range(24):
        t=k/23
        f=phase+t*12
        r=.164+t*1.79+.32*sin(t*pi*4)**2
        drift=(5.4+1.7*sin(phase))*t**1.6
        for j in range(20):
            a=TAU*j/20
            rr=r*(1+.2*sin(3*a+f)+.1*sin(5*a+2*f))
            verts.append((rr*cos(a)+drift*wind[0]+.32*sin(f)*t,
                          rr*sin(a)+drift*wind[1]+.28*cos(f)*t,h*t))
            if k:
                p,q=(k-1)*20+j,(k-1)*20+(j+1)%20
                faces.append((p,q,q+20,p+20))
    faces.extend([tuple(reversed(range(20))),tuple(range(460,480))])
    me=bpy.data.meshes.new('Smoke column')
    me.from_pydata(verts,[],faces)
    me.materials.append(smoke)
    me.update()
    ob=put(me,'Smoke | chimney pot',(x,y,z))
    ob.scale=(FT,)*3
    ob.display_type='WIRE'


def ball(mat,x,y,z,r,n=7):
    lathe(mat,x,y,z,[(r*sin(a*pi/6),max(.001,r*cos(a*pi/6))) for a in range(-3,4)],n)


def leaded(x,y,z,w,h,lit,panes=2):
    # Each lead came is clipped to the inside of the oak casement.
    box(timber,x,y-.06,z,w+.39,.24,h+.37,.028)
    box(window_mats[lit],x,y-.2,z,w,.08,h)
    for k in range(panes+1):
        box(timber,x-w/2+k*w/panes,y-.29,z,.136,.18,h+.23,.018)
    for side in [-1,1]:
        box(timber,x,y-.28,z+side*h/2,w+.21,.22,.15,.022)
        box(dress,x,y-.176,z+side*(h/2+.26),w+.76,.54,.29,.032)
        box(dress,x+side*(w/2+.225),y-.145,z,.23,.28,h+.28,.024)
    box(snow,x,y-.369,z-h/2-.075,w+.61,.32,.091,.026)
    step=w/(2*panes)
    dz=h/round(h/.99)
    for s in (-1,1):
        for j in range(-2*panes,round(h/dz)+2*panes+1):
            a,b=sorted((-s*j,s*(h/dz-j)))
            a,b=max(0,a),min(2*panes,b)
            if b>a+.01:
                line(lead,[(x-w/2+u*step,y-.252,z-h/2+(j+s*u)*dz) for u in (a,b)],.033,5)
    if lit!=3 and not day:
        light('Hearth spill',(x,y-1.87,z-.52),(1,.349,.083),[97,83,46][lit],1.12)


def roof(x,y,z,w,depth,rise,front=False):
    mat=rng.choice(tiles)
    for side in (-1,1):
        length = w/2 if front else depth/2
        span = depth if front else w
        def pt(t,u,offset):
            dx,dy=side*length*t,span*u
            return (x+(dx if front else dy),y+(dy if front else dx),z+rise*(1-t)+offset)
        # Staggered rows of overlapping plain clay tiles. Only the crests hold snow.
        rows=max(5,round(sqrt(length**2+rise**2)/.53))
        for j in range(rows):
            t0,t1=j/rows,(j+1)/rows
            points=[pt(t,u,h) for h in [-.215,0] for t,u in [(t0,-.5),(t1,-.5),(t1,.5),(t0,.5)]]
            points[5]=pt(t1,-.5,.077)
            points[6]=pt(t1,.5,.077)
            faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
            if (side<0)==front:
                faces=[tuple(reversed(f)) for f in faces]
            add(mat,points,faces)
            if rng.random()<.46:
                u=rng.uniform(-.49,.34)
                length_u=min(rng.uniform(.038,.194),.5-u)
                for k in range(8):
                    f=k/8
                    line(snow,[pt(t1,u+length_u*f,.077),pt(t1,u+length_u*(f+.125),.081)],
                         .082*sin(pi*(f+.065))**2+.009,5)
        line(timber,[pt(1,-.5,-.17),pt(1,.5,-.17)],.17)
        line(snow,[pt(1,-.5,.122),pt(1,.5,.122)],.091,9)
        if front:
            line(timber,[pt(0,-.501,-.19),pt(1,-.501,-.19)],.233,8)
            line(dress,[pt(0,-.503,.04),pt(1,-.503,.04)],.074)
            line(snow,[pt(0,-.5,.139),pt(1,-.5,.139)],.072)
            for i in range(1,rows):
                a,b,c=pt(i/rows,-.5,-.38)
                ring(timber,a,b,c,.158,.163,.055,9)
        elif side==-1:
            for _ in range(round(span*1.3)):
                a,b,c=pt(1,rng.uniform(-.48,.48),.088)
                lathe(snow,a,b,c,[(-rng.uniform(.1,.53),.008),(0,.053)],5)
    line(terra,[pt(0,-.5,.09),pt(0,.5,.09)],.16)
    line(snow,[pt(0,-.5,.212),pt(0,.5,.212)],.093)
    if front:
        lathe(timber,x,y-depth/2,z+rise-.27,[(0,.12),(.76,.094),(.84,.163),(1.46,.011)],9)


def gaslight(x,y,z):
    lathe(iron,x,y,0,[(0,.47),(.35,.45),(.55,.33),(1,.26),(2.14,.23),(2.45,.144),
                    (z-1.13,.101),(z-.96,.243),(z-.77,.18),(z-.39,.174),(z-.18,.39),(z,.47)],12)
    lathe(flame,x,y,z,[(0,.425),(1.38,.63)],4)
    lathe(iron,x,y,z,[(1.36,.716),(1.52,.78),(1.92,.22),(2.32,.076)],4)
    lathe(snow,x,y,z,[(1.51,.788),(1.665,.71),(2.05,.142)],4)
    for j in range(4):
        a=j*pi/2
        line(iron,[(x+.44*cos(a),y+.44*sin(a),z),(x+.65*cos(a),y+.65*sin(a),z+1.41)],.063)
    box(iron,x,y,z-1.26,2.7,.148,.141)
    box(snow,x,y,z-1.16,2.61,.147,.086)
    ring(wreath,x,y-.3,z-1.68,.82,.82,.165,26)
    for j in range(18):
        a=j*pi/9
        ball(wreath,x+.82*cos(a),y-.33,z-1.68+.82*sin(a),rng.uniform(.15,.21))
        if j%3==1:
            ball(berry,x+.82*cos(a),y-.54,z-1.68+.82*sin(a),.089)
    if day:
        return
    if y>60:
        light('Lamplight | amber pool',(x,y+1,z+.44),(1,.387,.092),146,1.65,
              (x*.72,y+22,6.25),radians(64))
    light('Gaslight',(x+.62,y+.62,z+.51),(1,.416,.131),355,.61)


def stack(x,y,base,h,wind,mat):
    box(mat,x,y,base+h/2,2.22,1.83,h,.024)
    for i in range(3):
        box(mat,x,y,base+h+i*.195,2.32+i*.16,1.93+i*.15,.202,.025)
    box(snow,x,y,base+h+.63,2.82,2.36,.18,.057)
    for i in (-1,1):
        xx=x+i*.51
        height=rng.uniform(1.05,1.61)
        lathe(terra,xx,y,base+h+.7,[(0,.37),(.22,.33),(height-.25,.239),
              (height-.21,.31),(height,.322)],12)
        cyl(iron,xx,y,base+h+.7+height,.219,.024,12)
        if i==1:
            chimney_smoke(xx,y,base+h+.71+height,wind)


def porch(x,y,col):
    for i in range(2):
        box(stone,x,y-2.34,.16+i*.36,5.5-i*.35,5.14-i*.75,.36,.054)
    box(col,x,y-.12,4,3.58,.24,6.8,.055)
    for s in (-1,1):
        box(timber,x+1.9*s,y-.213,4.26,.27,.4,7.48,.021)
        for z in (1.81,4.6):
            box(timber,x+.734*s,y-.27,z,1.22,.12,1.68,.021)
            box(col,x+.734*s,y-.35,z,1.06,.12,1.49,.022)
        xx=x+2.44*s
        box(buff,xx,y-2.04,1.27,.83,4.07,2.7,.048)
        box(dress,xx,y-2.07,2.72,.93,4.32,.29,.044)
        for yy in [y-3.76,y-.54]:
            box(timber,xx,yy,4.8,.46,.49,4.39,.039)
            line(timber,[(xx,yy,6.63),(x,yy,10.64)],.14)
    ball(brass,x+1.28,y-.46,3.63,.157)
    arch(timber,x,y-3.75,5.61,2.22,1.7,.31,.48)
    prism(timber,[(x-2.82,7.2),(x+2.82,7.2),(x,10.89)],y-3.76,.27)
    roof(x,y-2.12,6.87,6.47,4.91,4.25,True)
    for s in (-1,1):
        line(dress,[(x+2.71*s,y-4.02,7.23),(x,y-4.02,10.81)],.072)
        for j in range(1,6):
            disc(iron,x+s*j*.318,y-3.922,9.59-j*.368,.092,.046,10)
    ring(wreath,x,y-.55,5.53,.795,.795,.17)
    for u in range(10):
        a=u*TAU/10
        ball(berry,x+.75*sin(a),y-.72,5.53+.75*cos(a),.076)
    if not day:
        light('Porch lantern',(x+1.56,y-2.28,6.13),(1,.427,.132),49,.37)
    ball(flame,x+1.56,y-2.28,6.13,.198)
    cyl(iron,x+1.56,y-2.28,6.32,.052,1.34)


def bay(x,y,wall,w,lit):
    box(wall,x,y-1.19,4.08,w,2.54,8.19,.042)
    for d in (1.18,7.56):
        box(dress,x,y-1.32,d,w+.35,2.71,.28,.036)
    leaded(x,y-2.48,4.68,w-1.02,4.61,lit,3)
    roof(x,y-.086,7.83,w+1.05,5.97,2.13)


palettes=[(buff,pine),(brick,navy),(ash,claret),(soot,pine),(buff,claret),(ash,navy)]
def cottage(sec,i,x,y,wind):
    idx='ABCDEF'.index(sec)
    wall,trim=palettes[(idx+i*5+4)%len(palettes)]
    side=1 if (i+idx)%2 else -1
    w=rng.uniform(27.9,31.46)
    z=rng.uniform(10.27,12.51)
    rise=rng.uniform(7.13,8.38)
    box(wall,x,y+8,z/2-.63,w,16,z+1.32,.035)
    box(soot,x,y-.136,.48,w,.41,1.1,.021)
    box(dress,x,y-.137,1.22,w,.37,.25,.021)
    roof(x,y+8,z,w+1.28,18.46,rise)
    for s in (-1,1):
        p=x+s*(w/2-.32)
        cyl(iron,p,y-.29,.5,.105,z-.42,10)
        for t in range(2,11,4):
            box(iron,p,y-.29,t,.339,.28,.16)
        verts=[(x+s*w/2,yy,zz) for yy,zz in [(y,z-.28),(y+16,z-.28),(y+8,z+rise-.47)]]
        add(wall,verts,[(0,1,2) if s==1 else (2,1,0)])
    # A deep cross wing, an asymmetric entrance and a smaller parlour.
    wing=x+side*(w/2-6.43)
    wy=y-rng.uniform(2.45,4.33)
    gw=rng.uniform(10.92,12.58)
    peak=z+rise+rng.uniform(-1.65,.22)
    box(wall,wing,wy+5.91,z/2-.63,gw,11.82,z+1.32)
    prism(wall,[(wing-gw/2,z-.19),(wing+gw/2,z-.19),(wing,peak)],wy+5.91,11.82)
    roof(wing,wy+5.84,z-.32,gw+1.34,13.64,peak-z+.71,True)
    bay(wing,wy,wall,gw*.755,rng.choice([0,1,1,2]))
    leaded(wing,wy,13.39,3.08,4.07,rng.choice([1,2,2,3]),2)
    porch(x-.94*side,y,trim)
    parlour=x-9.12*side
    if (idx+i)%3==1:
        bay(parlour,y,wall,7.22,1)
    else:
        leaded(parlour,y,4.78,5.14,4.61,rng.choice([0,1,3]),3)
    if (idx+i)%3!=2:
        b=z+.36
        box(wall,parlour,y+2.6,b+1.06,4.35,5.38,3.15)
        prism(wall,[(parlour-2.17,b+2.46),(parlour+2.17,b+2.46),(parlour,b+5.36)],y+2.6,5.38)
        roof(parlour,y+2.6,b+2.44,5.27,6.42,3.13,True)
        leaded(parlour,y-.11,b+1.12,2.54,2.26,rng.choice([1,2,3]),2)
    stack(x-side*rng.uniform(3.22,6.91),y+rng.uniform(3.35,5.03),z-.25,
          rise+rng.uniform(1.66,2.84),wind,brick if wall!=brick else buff)
    for s in (-1,1):
        for j in range(3):
            xx=x+s*(11+j)
            ball(wreath,xx,y-4.26,1,rng.uniform(.77,1.46))
            ball(snow,xx,y-4.26,1.64,.64)
        # Keep an open path to the door between low garden railings.
        post=x-.94*side+3.24*s
        fy=y-10.63
        run=w/2-3.24
        for xx in [post,post+s*run]:
            box(wall,xx,fy,1.68,.96,.94,3.41,.028)
            box(dress,xx,fy,3.41,1.17,1.17,.26,.043)
            box(snow,xx,fy,3.59,1.12,1.11,.16,.052)
        for zz in [.53,2.57]:
            box(iron,post+s*run*.5,fy,zz,run,.089,.109)
        for j in range(1,18):
            xx=post+s*run*j/18
            lathe(iron,xx,fy,0,[(0,.045),(2.82,.045),(2.94,.124),(3.27,.008)],6)


def background():
    world=bpy.data.worlds.new('London | winter sun' if day else 'London | twilight')
    nodes,link=world.node_tree.nodes,world.node_tree.links.new
    skycoord=nodes.new('ShaderNodeTexCoord')
    split=nodes.new('ShaderNodeSeparateXYZ')
    link(skycoord.outputs['Normal'],split.inputs[0])
    elev=nodes.new('ShaderNodeMath')
    elev.operation='MULTIPLY'
    elev.inputs[1].default_value=-2.54
    link(split.outputs[2],elev.inputs[0])
    grad=nodes.new('ShaderNodeValToRGB')
    ramp=grad.color_ramp
    ramp.elements[0].color=(.47,.263,.231,1)
    ramp.elements[1].color=(.016,.044,.132,1)
    ramp.elements.new(.26).color=(.082,.103,.194,1)
    ramp.elements.new(.59).color=(.021,.058,.142,1)
    link(elev.outputs[0],grad.inputs[0])
    path=nodes.new('ShaderNodeLightPath')
    mix=nodes.new('ShaderNodeMixRGB')
    link(path.outputs['Is Camera Ray'],mix.inputs[0])
    mix.inputs[1].default_value=(.049,.072,.152,1)
    if day:
        mix.inputs[1].default_value=(.51,.647,.875,1)
        for stop,color in zip(ramp.elements,[(1.8,1.61,1.31),(.96,1.186,1.45),
                                             (.272,.575,1.035),(.12,.291,.625)]):
            stop.color=(*color,1)
        cloud=nodes.new('ShaderNodeTexNoise')
        cloud.location=(-989,-417)
        cloud.inputs['Scale'].default_value=5.4
        cloud.inputs['Detail'].default_value=6
        link(skycoord.outputs['Normal'],cloud.inputs[0])
        veil=nodes.new('ShaderNodeMapRange')
        veil.location=(-734,-440)
        veil.inputs['From Min'].default_value=.465
        veil.inputs['From Max'].default_value=.671
        veil.inputs['To Max'].default_value=.84
        link(cloud.outputs[0],veil.inputs[0])
        scatter=nodes.new('ShaderNodeMixRGB')
        scatter.location=(-502,-244)
        scatter.inputs[2].default_value=(1.46,1.48,1.51,1)
        link(veil.outputs[0],scatter.inputs[0])
        link(grad.outputs[0],scatter.inputs[1])
        link(scatter.outputs[0],mix.inputs[2])
    else:
        link(grad.outputs[0],mix.inputs[2])
    link(mix.outputs[0],nodes.get('Background').inputs[0])
    for i,n in enumerate([skycoord,split,elev,grad,path,mix]):
        n.location=(-1360+i*200,260 if n==path else 0)
    return world


sky=background()
for sc in scenes:
    sc.world=sky


def tree(x,y,h):
    def split(x,y,z,a,length,r,depth):
        pts=[(x,y,z)]
        for i in range(5):
            a+=rng.uniform(-.264,.264)
            x+=sin(a)*length/5
            z+=cos(a)*length/5
            y+=rng.uniform(-.59,.59)*length/9
            pts.append((x,y,z))
            if depth and i in [1,3,4]:
                split(x,y,z,a+rng.choice([-1,1])*rng.uniform(.27,.91),
                      length*rng.uniform(.42,.69),r*.528,depth-1)
        line(bark,pts,r,6)
        if depth>1:
            line(snow,[(u,v,w+r*.79) for u,v,w in pts],r*.37,6)
    lathe(bark,x,y,0,[(0,.67),(.76,.46),(h*.34,.304)],9)
    for angle in [-.86,-.37,.35,.84]:
        split(x,y,h*.327,angle,h*rng.uniform(.24,.37),.18,4)


def street(sec):
    idx='ABCDEF'.index(sec)
    start(sec+'  |  Cottages')
    a=radians(-120-60*idx)
    wind=(cos(a-.17),-sin(a-.17))
    for i in range(-1,2):
        x=i*34.52
        y=99+rng.uniform(-2.88,2.88)
        cottage(sec,i,x,y,wind)
    for s in [-1,1]:
        gaslight(s*(11.92+idx%3*1.82),72,10.71)
        tree(s*30.9,86,rng.uniform(19,27))
        for k in range(6):
            xx=s*(10+k*13.37)
            zz=rng.uniform(12,20)
            box(soot,xx,142,zz/2,13.66,17,zz)
            box(slate,xx,142,zz+1,14.21,18,2.1)
            box(brick,xx+3.1,142,zz+1.37,1.47,1.58,4.6)
    if not day:
        light('Moon | rake',(-42,69,39),(.4,.604,1),1420,4.1,(4,95,12),radians(61))
        light('Moon | roof edge',(36,109,34),(.417,.651,1),910,3.8,(-6,91,17),radians(65))
        light('Snow bounce',(31,70,8),(.458,.602,1),144,16,(15,97,14))
    else:
        light('Winter bounce',(19,71,5),(1,.9,.735),1030,19,(0,96,11),radians(117))
    for k in range(240):
        # A sparse flurry between the houses and the square.
        yy=rng.uniform(53,98)
        xx=rng.uniform(-yy*.54,yy*.54)
        zz=rng.uniform(.2,35)
        r=rng.uniform(.018,.048)
        disc(frost,xx,yy,zz,r,.01,6)
    for k in range(130):
        disc(star,rng.uniform(-93,93),168,rng.uniform(34,68),rng.uniform(.019,.077),.015,6)
    street_group=finish()
    if day:
        # Generate the same samples in both cues so all geometry stays registered.
        for ob in street_group.objects:
            if ob.type=='MESH' and ob.data.materials[0] in (frost,star):
                ob.hide_render=True
                ob.hide_viewport=True
    return street_group


parts.contact_shadows([brick,buff,ash,soot,dress,timber,stone,*tiles],2.35,.75)
streets=[street(s) for s in 'ABCDEF']
parts.group=land
if day:
    sun=bpy.data.lights.new('Low winter sun','SUN')
    sun.color=(1,.787,.56)
    sun.energy=5.1
    sun.angle=radians(1.65)
    key=put(sun,sun.name,(-63,-39,38))
    key.rotation_euler=Vector((.75,.53,-.57)).to_track_quat('-Z','Y').to_euler()
for i,c in enumerate(streets):
    instance(c,theta=radians(-120-60*i)).scale.z=.90
# Only the cutaway views include the deck and ground under the audience.
study=start("Square | cobbles and snow")
for name in ("Circular stage","Apron trim","Center inlay"):
    study.objects.link(bpy.data.objects[name])
cyl(snow,0,0,-1.86,138,1.43,6)
cyl(stone,0,0,-1.98,165,1.46,6)
paving=[paint('Frosted sett',rgb) for rgb in
        [(.34,.315,.305),(.41,.367,.34),(.281,.275,.27),(.55,.566,.59)]]
cyl(stone,0,0,-.59,20.25,.51,128)
cyl(stone,0,0,-.54,21.12,.27,128)
for j in range(8):
    r=21.1+j*1.23
    count=round(TAU*r/2.22)
    for k in range(count):
        a=TAU*(k+j*.5)/count
        da=pi/count-.012/r
        vs=[(d*cos(t),d*sin(t),h) for h in [-.49,-.35] for d,t in
             [(r,a-da),(r+1.20,a-da),(r+1.20,a+da),(r,a+da)]]
        add(rng.choice(paving),vs,
            [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],.024)
light("Stage pool",(-8,-3,40),(1,.75,.53),421,27,(0,0,0))
for idx in range(6):
    a=radians(-120-60*idx)
    for s in (-1,1):
        for x,y,r in [(s*(11.92+idx%3*1.82),72,.47),(s*30.9,86,.68)]:
            cyl(iron if y==72 else bark,x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),-.5,r,.52)
finish()


def bench(x,y):
    for s in (-1,1):
        for dy in [-.71,.71]:
            cyl(iron,x+s*3,y+dy,-.41,.102,1.74,9)
        line(iron,[(x+s*3,y-.88,1.31),(x+s*3,y+.87,1.31),(x+s*3,y+1.26,3.21)],.11)
    for k in range(5):
        box(timber,x,y-.77+.39*k,1.44,7.54,.337,.124,.033)
    box(snow,x,y,1.57,7.52,1.94,.143,.065)
    for k in range(3):
        box(timber,x,y+1+.096*k,2.13+.455*k,7.54,.158,.38,.03)
    box(snow,x,y+1.21,3.28,7.59,.224,.13,.04)


start('Paved walks and benches')
box(snow,0,102,-.273,96,36.7,.526,.17)
for j in range(46):
    for k in range(-3,4):
        box(rng.choice(paving),k*1.67+(j%2)*.585,31+j*1.14,-.381,1.63,1.09,.136,.025)
for j in range(11):
    for k in range(-22,23):
        box(rng.choice(paving),k*1.99+(j%2)*.6,71.9+j*1.14,-.32,1.95,1.11,.266,.039)
for s in (-1,1):
    bench(s*21.64,70.5)
    bench(s*13.75,35.5)
    gaslight(s*17.92,37.25,9.28)
    cyl(iron,s*17.92,37.25,-.5,.476,.52)
    for k in ([0,1] if s==1 else [1]):
        # Boot prints through fresh snow beyond the cleared path.
        for j in range(15):
            xx=s*(34.5*k+.38*(-1)**j)+.35*sin(j*.63)
            box(rng.choice(paving),xx,84+j*.79,-.008,.32,.71,.037)
walk=finish()
parts.group=study
for i in range(6):
    instance(walk,theta=radians(-120-60*i))

studies=[]
for label,loc,target,lens,ortho,size in [
    ("Set_overview",(0,-240,289),(0,0,4),45,331,(2000,1600)),
    ("Set_inside",(0,-67,13.5),(0,94,10),21,0,(2160,990)),
    ("Set_street",(-6,62,5.4),(-.75,97,11.2),24,0,(2112,1070))]:
    sc=bpy.data.scenes.new(label)
    sc.collection.children.link(study)
    sc.collection.children.link(land)
    sc.world=sky
    if ortho:
        sc.world=sky.copy()
        ramp=next(n.color_ramp for n in sc.world.node_tree.nodes if n.type=='VALTORGB')
        for stop in ramp.elements:
            stop.color=(.008,.014,.032,1)
    sc.view_settings.exposure=-.35
    sc.cycles.volume_step_rate=2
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


def render(sc,path,percent=100,samples=16):
    bpy.context.window.scene=sc
    sc.render.resolution_percentage=percent
    sc.cycles.samples=samples
    sc.render.filepath=str(path)
    bpy.ops.render.render(write_still=True,scene=sc.name)


gpu()
if '--full-only' in sys.argv:
    for sc in scenes:
        render(sc,OUT/'full'/(sc.name[-1]+'.png'),samples=16)
elif '--views' in sys.argv:
    for sc in studies:
        render(sc,ROOT/'.local'/(sc.name+'.png'),40,5)
elif '--test' in sys.argv:
    render(scenes[4], ROOT/'.local'/('day.png' if day else 'study.png'),65,8)
    if day:
        render(scenes[1], ROOT/'.local'/'day_reverse.png',65,8)
else:
    if '--reuse' not in sys.argv:
        for sc in scenes:
            render(sc,OUT/'full'/(sc.name[-1]+'.png'),samples=16)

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
    parts.group = next(c for c in house.collection.children if c.name.startswith("05 "))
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
        sc.cycles.samples=16
        sc.render.filepath='//full/'+sc.name[-1]+'.png'
    for sc in scenes+studies+[house]:
        sc.cycles.device='CPU'  # Portable default on other workstations.
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.color_type='TEXTURE'
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/('London_Day.blend' if day else 'London_Square.blend')),compress=True,relative_remap=False)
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
        sc.world=None
        shift=next(d.driver for d in sc.camera.data.animation_data.drivers if d.data_path=='shift_y')
        shift.expression=calibration[sc.name]
        sc.view_settings.view_transform='Standard'
        sc.view_settings.look='None'
        sc.view_settings.exposure=0
        sc.cycles.use_denoising=False
        sc.cycles.max_bounces=0
        sc.render.dither_intensity=0
        sc.render.filter_size=.65
        render(sc,OUT/'masked'/(sec+'.png'),samples=8)
