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
    crop={'B':.262,'D':.242,'F':.236}.get(sc.name[-1],.227)
    shift.expression=f"({shift.expression})-{crop}"
    sc.cycles.max_bounces = 3
    sc.cycles.diffuse_bounces = 2
    sc.cycles.samples = 24
    sc.cycles.volume_step_rate=2
    sc.cycles.use_denoising = True
    sc.cycles.sample_clamp_indirect = 4
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - High Contrast"
    sc.view_settings.exposure = -.34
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


from scenic_look import masonry as brickwork, weather, window_light, pane_uvs
from town_plan import STREETS, LAMPS, TREES, grade, route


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
                 for c in [(.178,.223,.24),(.054,.084,.119),(.118,.121,.104),(.039,.05,.065)]]
window_light(window_mats)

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
    light('Lamplight | amber pool',(x,y+1,z+.44),(1,.387,.092),146,1.65,
              (x*.72,y+22,6.25),radians(64))
    light('Gaslight',(x+.62,y+.62,z+.51),(1,.416,.131),258,.59)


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
def cottage(x,y,wind,wall,trim,w,side):
    idx=palettes.index((wall,trim))
    i=side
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
        return_windows(x+s*w/2,z,s)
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


redstone=paint('Rubbed brick',(.34,.145,.07))
plaster=paint('Lime and horsehair',(.628,.517,.399))
linen=paint('Sailcloth',(.67,.57,.39))
clockface=material('Opal clock face',(.93,.638,.291),glow=.4 if day else 3)
cobble=brickwork('Wet granite paving',(.19,.178,.157),paving=True)


setts=[material('Wet sett',col,rough=r,texture=True) for col,r in
       [((.088,.081,.076),.219),((.13,.128,.124),.32),((.068,.069,.072),.188),
        ((.109,.11,.112),.26),((.137,.112,.09),.27)]]
for m in setts:
    m.node_tree.nodes.get('Bump').inputs['Distance'].default_value=.009


def casement(x,z,w,h,lit,y=0):
    # Deep reveals, individual panes, a projecting wet sill and gauged brick lintel.
    box(timber,x,y-.071,z,w+.42,.29,h+.47,.043)
    box(window_mats[lit],x,y-.243,z,w,.098,h)
    for side in (-1,1):
        box(dress,x+side*(w/2+.159),y-.198,z,.19,.21,h+.33,.031)
        for level in (0,h/2):
            box(timber,x,y-.339,z+level*side,w+.12,.133,.094 if level else .152)
        box(timber,x+side*w/6,y-.325,z,.055,.078,h)
        box(timber,x,y-.327,z+side*h/4,w,.086,.059)
    box(dress,x,y-.37,z-h/2-.196,w+.69,.73,.284,.037)
    box(snow,x,y-.518,z-h/2-.036,w+.59,.41,.085,.024)
    for j in range(-4,5):
        xx=x+j*(w+.55)/9
        box(dress if not j else redstone,xx,y-.164,z+h/2+.37-.142*(j/4)**2,
            (w+.52)/9,.37,.61 if not j else .51,.015)
    if lit!=3 and not day:
        light('Parlour',(x,y-.99,z-.71),(1,.32,.066),13,.79)


def return_windows(x,z,side):
    for y in (4.21,11.73):
        for h in [5,13.61] if z>16 else [5]:
            box(timber,x,y,h,.26,2.84,4.77)
            box(window_mats[rng.choice([2,3,3])],x+.16*side,y,h,.067,2.45,4.33)
            box(dress,x+.23*side,y,h-2.34,.68,3.39,.28,.023)
            for i in (-1,0,1):
                box(timber,x+.22*side,y+i*.76,h,.067,.071,4.33)
                box(timber,x+.22*side,y,h+i*1.08,.068,2.48,.071)


def townhouse(kind,w,wall,trim,wind):
    gable=kind=='gable'
    eaves=rng.uniform(12.35,13.31) if gable else rng.uniform(15.25,17.87)
    rise=rng.uniform(6.61,8.1) if gable else rng.uniform(4.71,6.22)
    half=w/2
    box(wall,0,8,(eaves-3)/2,w,16,eaves+3,.032)
    # Return the projecting plinth into the two jambs. Leave the whole leaf clear.
    door_x=0 if gable or w>20 else -w*.255
    for left,right in [(-half,door_x-1.90),(door_x+1.90,half)]:
        mid=(left+right)/2
        box(soot,mid,-.185,-.9,right-left,.53,3.45)
        box(dress,mid,-.26,.95,right-left,.62,.31,.04)
    for s in (-1,1):
        return_windows(s*half,eaves,s)
        x=s*(half-.39)
        cyl(iron,x,-.47,0,.124,eaves-.24,9)
        for k in range(2,round(eaves),4):
            box(iron,x,-.43,k,.448,.189,.124)
    if gable:
        # Jettied upper storey, lime infill and pegged dark braces.
        box(plaster,0,-.55,10.45,w+.38,1.38,5.12)
        prism(plaster,[(-half-.16,12.74),(half+.16,12.74),(0,eaves+rise)],7.38,17.33)
        roof(0,7.14,eaves-.08,w+1.77,18.54,rise+.58,True)
        for h in (7.97,8.44,12.74,16.67):
            box(timber,0,-1.29,h,w+.5 if h<15 else w*.53,.39,.275,.025)
        for j in range(-5,6):
            x=j*(w-.19)/10
            top=eaves+rise-.4-rise*abs(x)/half
            box(timber,x,-1.315,(top+8.3)/2,.224,.315,top-8.3)
            box(timber,x,-.738,7.71,.285,1.53,.47,.033)
        for side in (-1,1):
            for l,r in [(0,half*.48),(half*.5,half*.986)]:
                line(timber,[(side*l,-1.48,12.91),(side*r,-1.48,16.27 if not l else 8.43)],.162)
            leaded(side*w*.23,-1.42,10.58,3.41,3.47,rng.choice([0,2,3]),2)
        leaded(0,-1.42,15.31,2.28,2.54,2,2)
    else:
        roof(0,8,eaves,w+1,17.84,rise)
        for side in (-1,1):
            a=side*half
            add(wall,[(a,0,eaves-.23),(a,16,eaves-.23),(a,8,eaves+rise)],
                [(0,1,2) if side>0 else (2,1,0)])
        for z,d,h in [(8.84,.4,.32),(eaves-.44,.72,.21),(eaves-.17,1,.286)]:
            box(dress,0,-.17,z,w+.17,d,h,.033)
        for k in range(round(w)):
            box(timber,k-(round(w)-1)/2,-.37,eaves-.78,.32,.42,.43,.015)
        front=[-w*.30,0,w*.30] if w>19 else [-w*.23,w*.23]
        for x in front:
            casement(x,12.52,3.07,4.68,rng.choice([0,1,2,3,3]))
    box(trim,door_x,-.22,3.59,3.58,.44,6.72,.036)
    for s in (-1,1):
        box(dress,door_x+1.9*s,-.32,3.56,.24,.58,6.87,.023)
        for z,h in ((1.99,2.28),(5.13,2.76)):
            box(trim,door_x+s*.78,-.463,z,1.36,.12,h,.027)
            box(trim,door_x+s*.78,-.535,z,1.14,.08,h-.22,.026)
    box(dress,door_x,-.33,7.12,4.61,1.09,.38,.046)
    box(stone,door_x,-.76,.11,4.46,1.58,.33,.034)
    disc(brass,door_x+1.39,-.47,3.43,.19,.08)
    ball(brass,door_x+1.39,-.58,3.43,.14,14)
    for side in ([-1,1] if not door_x else [1]):
        win=side*w*.288 if not door_x else w*.183
        if gable:
            leaded(win,0,4.05,4.08,4.55,rng.choice([0,0,1,3]),3)
        else:
            casement(win,4.33,4.05 if not door_x else w*.325,5.17,rng.choice([0,1,3]))
    cx=(-.31 if gable else .32)*w
    stack(cx,6.76,eaves-1.5,rise+2.71,wind,soot if wall==brick else brick)


def passage(w):
    # The coach entrance is hollow from front to back.
    radius=5.14
    for s in (-1,1):
        box(soot,s*(radius+w/2)/2,7,2.13,w/2-radius,14,10.26)
    for i in range(26):
        pts=[(radius*cos(k*pi/26),7.25+radius*sin(k*pi/26)) for k in (i+1,i)]
        prism(soot,pts+[(pts[1][0],13),(pts[0][0],13)],7,14)
    arch(dress,0,-.13,7.25,radius,radius,.94,.83,17,.019)
    for s in (-1,1):
        for j in range(8):
            box(dress,s*5.62,-.18,.453+j*.906,1,.81,.881,.029)
    box(buff,0,7,15.83,w,14,5.7)
    for x in (-3.41,3.41):
        casement(x,15.87,2.68,3.34,2)
    roof(0,7,18.65,w+.8,16,4.86)
    for s in (-1,1):
        box(soot,s*7.86,7.42,6.41,1.99,12.54,16.22)
        box(dress,s*7.86,7.42,14.62,2.09,12.67,.31)
    if not day:
        light('Passage lamp',(2.7,4.3,8),(1,.39,.104),75,.48)


def landmark(kind,w):
    clock=kind=='clock'
    box(soot,0,7,11,w,14,30)
    for x in (-w*.32,0,w*.32):
        casement(x,13,2.42,7.73,3)
    for z in (4,20,21,25.5,26.3):
        box(dress,0,7,z,w+.8,15,.51,.056)
    box(ash,0,7,30,w*.86,13,9)
    for x in (-1,1):
        for y in (1,13):
            box(dress,x*(w*.43-.41),y,29.86,1.23,1.6,10.1,.072)
            lathe(slate,x*(w*.43-.41),y,35,[(0,.89),(3.44,.036)],6)
    for z in (34.31,34.95):
        box(dress,0,7,z,w*.93,14.3,.5,.06)
    if clock:
        # Compensate the facade scale to keep the dial round.
        for mat,y,r in [(iron,.15,3.11),(clockface,-.15,2.82)]:
            prism(mat,[(r*cos(k*TAU/64),30.41+r*sin(k*TAU/64)/.751) for k in range(64)],y,.28)
        ring(brass,0,-.32,30.41,2.89,3.85,.119)
        for j in range(12):
            a=j*pi/6
            line(iron,[(r*sin(a),-.382,30.41+r*cos(a)/.751) for r in (2.15,2.65)],.122)
        for a,r in [(-1.23,1.63),(.91,2.35)]:
            line(iron,[(0,-.5,30.41),(r*sin(a),-.5,30.41+r*cos(a)/.751)],.149)
        ball(brass,0,-.56,30.41,.289)
    else:
        for j in (-1,0,1):
            box(timber,j*2.97,.33,30.46,2.25,.54,6.32)
            for k in range(9):
                box(slate,j*2.97,.04,27.93+k*.63,2.2,.35,.24)
    h=42.38 if clock else 48
    lathe(slate,0,7,35,[(0,w*.571),(2,w*.48),(h-35,.23)],8)
    lathe(brass,0,7,h,[(0,.33),(3,.071)],8)
    ball(brass,0,7,h+.4,.6)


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
    ramp.elements.new(.26).color=(.136,.157,.234,1)
    ramp.elements.new(.59).color=(.038,.065,.146,1)
    link(elev.outputs[0],grad.inputs[0])
    path=nodes.new('ShaderNodeLightPath')
    mix=nodes.new('ShaderNodeMixRGB')
    link(path.outputs['Is Camera Ray'],mix.inputs[0])
    mix.inputs[1].default_value=(.019,.031,.071,1)
    if day:
        mix.inputs[1].default_value=(.309,.404,.621,1)
        for stop,color in zip(ramp.elements,[(1.8,1.61,1.31),(.888,1.125,1.58),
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


def roadbed(sec):
    # The plaza and its roads share a terrain surface. Curbs meet raised snowy verges.
    def cross(y):
        half=y/sqrt(3)
        x,w=route(sec,y)
        left=max(-half+2,min(half-w-2,x-w/2))
        right=left+w
        return [-half,left-1,left-.15,left,right,right+.15,right+1,half]
    for i in range(76):
        y1,y2=60+i*2.35,60+(i+1)*2.35
        first,second=cross(y1),cross(y2)
        for j,mat in enumerate([snow,stone,iron,cobble,iron,stone,snow]):
            offset=[.36,.46,.074,.11,.074,.46,.36][j]
            pts=[(x,y,grade(sec,x,y)+offset) for x,y in
                 [(first[j],y1),(first[j+1],y1),(second[j+1],y2),(second[j],y2)]]
            if j in [1,5]:
                add(mat,[(x,y,z-.46) for x,y,z in pts]+pts,
                    [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],.046)
            else:
                add(mat,pts,[(0,1,2,3)])
    # Individually pitched granite setts near the mouth catch moving highlights.
    stones=random.Random(9876+ord(sec))
    for i in range(99):
        y=60+i*.64
        for j in range(-14,15):
            left=(j-.5*(i%2))*1.137
            pts=[]
            for u,v in [(0,0),(1,0),(1,1),(0,1)]:
                yy=y+.012+v*.615
                center,width=route(sec,yy)
                center=max(-yy/sqrt(3)+2+width/2,min(yy/sqrt(3)-2-width/2,center))
                xx=center+max(-width/2+.018,min(width/2-.018,left+.013+u*1.11))
                pts.append((xx,yy,grade(sec,xx,yy)+.142+stones.uniform(-.009,.018)))
            if min(pts[1][0]-pts[0][0],pts[2][0]-pts[3][0])>.19:
                mat=stones.choice(setts)
                add(mat,[(x,y,z-.133) for x,y,z in pts]+pts,[(0,3,2,1),(4,5,6,7),
                    (0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],.028)
    # Flagged apron where the road spills into the square.
    for i in range(24):
        pts=[(x,y,grade(sec,x,y)+v)
             for y,v in [(60,.109),(52,.106)] for x in
             [(i/12-1)*y/sqrt(3),((i+1)/12-1)*y/sqrt(3)]]
        add(cobble,pts,[(0,2,3,1)])


def barrel(x,y,z):
    lathe(timber,x,y,z,[(0,.866),(.6,.99),(1.51,1.04),(2.51,.98),(3.12,.862)],16)
    for h,r in [(.24,.95),(.85,1.04),(2.36,1.04),(2.96,.94)]:
        cyl(iron,x,y,z+h,r,.119,16)
    cyl(snow,x,y,z+3.12,.836,.062,16)


def handcart():
    for x in (-2,2):
        for j in range(12):
            a=j*pi/6
            line(timber,[(x,0,1.91),(x,1.73*cos(a),1.91+1.73*sin(a))],.075)
        for r,mat in [(1.7,timber),(1.841,iron)]:
            line(mat,[(x,r*cos(a*pi/22),1.91+r*sin(a*pi/22)) for a in range(44)],
                 .12 if mat==timber else .066,6,True)
        line(timber,[(x*.74,2.41,2.25),(x*.74,-7.2,1.36)],.142)
        for j in range(4):
            box(timber,x*.79,0,2.47+.417*j,.14,5.2,.37,.022)
        box(snow,x*.79,0,3.96,.19,5.2,.12,.054)
    box(timber,0,0,2.22,3.4,5.1,.23)
    box(iron,0,0,1.9,4.74,.36,.36)
    barrel(.26,.66,2.32)


def market():
    # A striped canvas awning, with crates of winter apples below.
    for s in (-1,1):
        for t in (-1,1):
            box(timber,s*5.3,t*2.14,3.39,.218,.218,7.05)
        for k in range(13):
            x=-6.5+k
            pts=[(x+j,s*d,8.7-d*.59+.12*sin(j*pi)) for j,d in [(0,0),(1,0),(1,3),(0,3)]]
            add(claret if k%2 else linen,pts,[(0,1,2,3)])
            box(claret if k%2 else linen,x+.5,s*3,6.65,1,.06,.61)
    box(timber,0,0,1.56,10.95,4.25,3.26,.051)
    for j in range(4):
        x=-3.96+j*2.62
        box(redstone,x,-.51,3.43,2.47,2.35,.46)
        for k in range(6):
            for p in range(5):
                ball(berry if j%2 else brass,x+(k-2.5)*.39,-.54+(p-2)*.4,
                     3.78+rng.random()*.18,.215)
    if not day:
        light('Market stall',(0,-1,6.2),(1,.425,.127),68,.55)


def street(sec):
    label,_,_,lots=STREETS[sec]
    a=radians(-120-60*'ABCDEF'.index(sec))
    buildings=[]
    for index,(kind,x,y,turn,w,palette) in enumerate(lots):
        angle=radians(turn)
        wall,trim=palettes[palette]
        wind=(cos(a+angle-.17),-sin(a+angle-.17))
        start(f'{sec}{index+1}  |  {kind}')
        if kind=='cottage':
            cottage(0,0,wind,wall,trim,w,-1 if sec in 'AEC' else 1)
        elif kind in ('row','gable'):
            townhouse(kind,w,wall,trim,wind)
        elif kind=='arch':
            passage(w)
        else:
            landmark(kind,w)
        if kind not in ('arch','clock','spire'):
            # Stepped stone footing, threshold and drain against the changing grade.
            box(stone,0,6,-.98,w+.42,15.88,2.08,.065)
            box(stone,0,-1.77,-.63,w+.42,2,1.45,.06)
            if kind=='cottage':
                box(stone,0,-5.24,-.53,w+1,5.5,1.27,.06)
            for j in range(3):
                box(stone,0,-(7.88 if kind=='cottage' else 2.86)-j*.52,
                    -.92-j*.28,w-.22,.92,1.77,.051)
        group=finish()
        pane_uvs(group,window_mats)
        buildings.append((group,x,y,grade(sec,x,y)+(.08 if kind=='arch' else .85),angle))
    start(sec+'  |  '+label)
    for group,x,y,z,angle in buildings:
        instance(group,x,y,z,angle).scale.z=.833 if y<170 else .751
    roadbed(sec)
    for y,x,h in LAMPS[sec]:
        instance(lamppost,x,y,grade(sec,x,y)+.16).scale.z=h/10
    for x,y,h in TREES[sec]:
        instance(elm,x,y,grade(sec,x,y),rng.uniform(-.46,.46)).scale.z=h/28
    if sec in 'CF':
        x,y=(-7,76) if sec=='C' else (0,79)
        instance(stall,x,y,grade(sec,x,y)+.32,.23 if sec=='C' else -.29)
    if sec in 'ADE':
        x,y,rot={'A':(11,69,-.41),'D':(-12,77,.57),'E':(16,78,-.56)}[sec]
        instance(cart,x,y,grade(sec,x,y)+.32,rot)
    if sec in 'BEF':
        x,y={'B':(-5,86),'E':(-14,113),'F':(27,83)}[sec]
        for j in range(3):
            barrel(x+j*2.23,y+sin(j*4),grade(sec,x,y)+.29)
    # Winter runoff gathers at the curbs. A low parapet edges the sloping lanes.
    for side,lo,hi in {'A':[(-1,77,91)],'B':[(1,85,99)],'C':[(1,84,96)],
                       'D':[(-1,82,99)],'E':[(-1,81,90),(1,110,125)],
                       'F':[(1,91,106)]}[sec]:
        run=hi-lo
        for i in range(run+1):
            y=lo+i
            x,w=route(sec,y)
            x+=side*(w/2+2.1)
            z=grade(sec,x,y)
            if i in (0,run):
                box(soot,x,y,z+1.61,1.48,1.43,3.22,.048)
                box(dress,x,y,z+3.31,1.68,1.62,.25,.046)
                box(snow,x,y,z+3.49,1.62,1.55,.164,.053)
            else:
                box(soot,x,y,z+.882,.959,1.12,1.76,.032)
                box(dress,x,y,z+1.83,1.22,1.075,.21,.036)
                box(snow,x,y,z+1.98,1.23,1.083,.129,.041)
                lathe(iron,x,y,z,[(1.92,.055),(2.99,.055),(3.1,.104),(3.38,.01)],6)
        path=[]
        for i in range(run+1):
            y=lo+i
            x,w=route(sec,y)
            x+=side*(w/2+2.1)
            path.append((x,y,grade(sec,x,y)+2.82))
        line(iron,path,.066)
    # Roofs beyond the first two turns prevent an artificial flat horizon.
    for k in range(-4,5):
        xx=k*24+3.5
        zz=rng.uniform(14,25)+grade(sec,xx,223)
        box(soot,xx,228,zz/2,23.86,15,zz)
        prism(slate,[(xx-12,zz-.25),(xx+12,zz-.25),(xx+4,zz+8)],228,16)
        box(soot,xx-5,222,zz+3,2.69,2.47,10)
    if not day:
        light('Moon | grazing edge',(-59,76,49),(.398,.60,1),1390,2.8,(5,102,11),radians(54))
        light('Moon | chimney rim',(49,133,38),(.49,.69,1),1640,3.5,(-11,94,16),radians(54))
        light('Back lane',(-24,183,34),(.426,.621,1),930,4,(6,139,16),radians(64))
    else:
        light('Snow bounce',(26,77,7),(1,.849,.657),457,24,(3,102,12),radians(116))
    return finish()


parts.contact_shadows([brick,buff,ash,soot,dress,timber,stone,plaster,redstone,*tiles],2.61,.89)
parts.contact_shadows([cobble,snow,*setts],1.34,.71)
start('London | hand cart')
handcart()
cart=finish()
start('London | greengrocer')
market()
stall=finish()
start('London | gas lantern')
gaslight(0,0,10)
lamppost=finish()
start('London | winter elm')
tree(0,0,28)
elm=finish()
streets=[street(s) for s in 'ABCDEF']
parts.group=land
if day:
    sun=bpy.data.lights.new('Low winter sun','SUN')
    sun.color=(1,.757,.484)
    sun.energy=8.4
    sun.angle=radians(.86)
    key=put(sun,sun.name,(-63,-39,38))
    key.rotation_euler=Vector((.75,.53,-.57)).to_track_quat('-Z','Y').to_euler()
for i,c in enumerate(streets):
    # Keep the other five streets out of the panel BVH. The complete set
    # still uses these same six collections in the three walkaround scenes.
    zone=bpy.data.collections.new('Plot '+scenes[i].name[-1])
    parts.group=zone
    instance(c,theta=radians(-120-60*i))
    land.children.link(zone)
    scenes[i].collection.children.unlink(land)
    scenes[i].collection.children.link(zone)
    if day:
        scenes[i].collection.objects.link(key)


def air():
    # A shallow participating medium scatters actual lamp and sunlight.
    m=bpy.data.materials.new('Cold air | street mist')
    nt=m.node_tree
    nt.nodes.remove(nt.nodes.get('Principled BSDF'))
    scatter=nt.nodes.new('ShaderNodeVolumeScatter')
    scatter.inputs['Color'].default_value=(.758,.855,1,1)
    scatter.inputs['Density'].default_value=.00245 if day else .0051
    scatter.inputs['Anisotropy'].default_value=.38
    nt.links.new(scatter.outputs[0],nt.nodes.get('Material Output').inputs['Volume'])
    start('Town | suspended mist')
    box(m,0,0,12,495,495,38)
    fog=finish()
    for ob in fog.objects:
        ob.display_type='WIRE'
    return fog


fog=air()
# The smoke volumes follow the local lot transforms but reside with the fog
# so the geometric depth pass measures the surfaces behind them.
for i,street_group in enumerate(streets):
    a=radians(-120-60*i)
    for lot in street_group.objects:
        if lot.instance_type!='COLLECTION':
            continue
        for ob in list(lot.instance_collection.objects):
            if not ob.name.startswith('Smoke |'):
                continue
            pos=lot.location + lot.rotation_euler.to_matrix() @ (lot.scale*ob.location)
            ob.location=(pos.x*cos(a)-pos.y*sin(a),pos.x*sin(a)+pos.y*cos(a),pos.z)
            ob.rotation_euler.z=a+lot.rotation_euler.z
            ob.scale.z*=lot.scale.z
            fog.objects.link(ob)
            lot.instance_collection.objects.unlink(ob)
def back_lanes():
    """Dress the spaces between projection angles for the set study cameras."""
    from math import atan2
    def elevation(x,y):
        # Transform a world point back into the nearest terrain plot.
        u=round((-atan2(y,x)-pi/6)/(pi/3))
        angle=radians(-120-60*u)
        return grade('ABCDEF'[u%6],x*cos(angle)+y*sin(angle),y*cos(angle)-x*sin(angle))

    def strip(path,width,wall=False):
        # Project the path and its crossfall onto the surrounding grade.
        prev=None
        for i,(x,y) in enumerate(path):
            p=path[max(i-1,0)]
            q=path[min(i+1,len(path)-1)]
            dx,dy=q[0]-p[0],q[1]-p[1]
            off=width*.5/sqrt(dx*dx+dy*dy)
            pair=[]
            for s in (-1,1):
                xx,yy=x+s*dy*off,y-s*dx*off
                pair.append((xx,yy,elevation(xx,yy)+.47))
            if prev:
                points=prev+pair[::-1]
                if wall:
                    v=[(xx,yy,zz+h) for h in (-.54,2.67) for xx,yy,zz in points]
                    add(soot,v,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)])
                    add(snow,v[4:],[(0,3,2,1)])
                else:
                    add(cobble,points,[(0,3,2,1)])
            prev=pair

    start('Town | linking lanes and courts')
    options=[('A2','E3'),('C3','D2'),('B5','C5'),('B1','A2'),('D3','E5'),('E6','C6')]
    for i,(left,right) in enumerate(options):
        a=radians(-150-60*i)
        def at(x,y):
            return (x*cos(a)-y*sin(a),y*cos(a)+x*sin(a))
        def place(group,x,y,z,turn,scale):
            u,v=at(x,y)
            ob=instance(group,u,v,elevation(u,v)+z,a+radians(turn))
            ob.scale=scale
        def template(code):
            return next(c for c in bpy.data.collections if c.name.startswith(code+'  |'))
        bend=[-5,4,1,-4,6,2][i]
        shift=[-7,9,1,11,-3,7][i]
        if i in (0,2,3,4):
            strip([at(bend+3*sin(y/17),y) for y in range(60,181,2)],6.8)
            strip([at(x,72+shift*.35+.12*x) for x in range(-22,23,2)],4.3)
        else:
            strip([at(x,118+shift+5*sin(x*.07)) for x in range(-30,32,2)],6.2)
        place(template(left),-18+bend*.45,145+shift,.81,26-shift,(.94,1,.81))
        place(template(right),20+bend*.72,166-shift,.87,-33-shift,(1,1,.87))
        place(template('D4' if i%2 else 'C5'),-2*shift,198,.89,shift,(1.13,1,.891))
        place(elm,13,108+shift,.12,shift*8,(1,1,.92))
        place(elm,-12,121-shift,.12,-shift*7,(.75,.75,.71))
        place(lamppost,-8+bend,90+shift,.22,-8,(1,1,.84))
        if i in (1,3,4):
            place(elm,-7,83,.14,12,(.67,.67,.72))
        for s in (-1,1):
            strip([at(bend+s*(10+.24*k),104+shift+k) for k in range(18)],1.26,True)
            strip([at(bend+s*(14+.98*k),121+shift) for k in range(12)],1.26,True)
    return finish()


land.children.link(back_lanes())
start('Square | paving')
cyl(cobble,0,0,-1.53,60.17,1.406,6)
cyl(stone,0,0,-4.71,264,1.1,6)
finish()
land.children.link(parts.group)
study=start("Square | stage cutaway")
for name in ("Circular stage","Apron trim","Center inlay"):
    study.objects.link(bpy.data.objects[name])
cyl(stone,0,0,-.65,20.53,.603,128)
light("Stage pool",(-8,-3,40),(1,.75,.53),421,27,(0,0,0))
finish()

matte=material('Depth override',(.1,.1,.1),glow=.01)
for sc in scenes:
    sc.collection.children.link(fog)
    weather(sc,day,fog,matte)
    sc.cycles.volume_bounces=1
    sc.cycles.use_light_tree=True

studies=[]
for label,loc,target,lens,ortho,size in [
    ("Set_overview",(0,-358,476),(0,0,4),45,641,(2000,1600)),
    ("Set_inside",(0,-67,13.5),(0,94,10),21,0,(2160,990)),
    ("Set_street",(-5.5,45,5.75),(4,128,13.6),32,0,(2112,1070))]:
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
    if not ortho:
        sc.collection.children.link(fog)
    sc.render.engine='CYCLES'
    sc.unit_settings.system='IMPERIAL'
    sc.cycles.max_bounces=3
    sc.cycles.samples=20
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
    cam.data.clip_end=340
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


def render(sc,path,percent=100,samples=24):
    bpy.context.window.scene=sc
    sc.render.resolution_percentage=percent
    sc.cycles.samples=samples
    sc.render.filepath=str(path)
    if sc in scenes and sc.compositing_node_group:
        dest=next(n for n in sc.compositing_node_group.nodes if n.type=='OUTPUT_FILE')
        dest.directory=str(path.parent.parent/'depth' if percent==100 else ROOT/'.local'/'depth')
    bpy.ops.render.render(write_still=True,scene=sc.name)


gpu()
if '--survey' in sys.argv:
    for sc in scenes:
        render(sc,ROOT/'.local'/('Town_'+sc.name[-1]+'.png'),45,5)
elif '--full-only' in sys.argv:
    for sc in scenes:
        render(sc,OUT/'full'/(sc.name[-1]+'.png'),samples=24)
elif '--views' in sys.argv:
    for sc in studies:
        render(sc,ROOT/'.local'/(sc.name+'.png'),40,5)
elif '--test' in sys.argv:
    render(scenes[4], ROOT/'.local'/('day.png' if day else 'study.png'),65,8)
    if '--reverse' in sys.argv:
        render(scenes[1], ROOT/'.local'/'reverse.png',65,8)
else:
    if '--reuse' not in sys.argv:
        for sc in scenes:
            render(sc,OUT/'full'/(sc.name[-1]+'.png'),samples=24)

    # Preserve the six calibration meshes and their measured UVs in the house.
    bpy.context.window.scene = house
    for sc in scenes:
        next(n for n in sc.compositing_node_group.nodes if n.type=='OUTPUT_FILE').directory='//depth/'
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
        sc.cycles.samples=24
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
        sc.view_layers.remove(sc.view_layers['Solid depth'])
        sc.collection.children.unlink(bpy.data.collections['Plot '+sec])
        if day:
            sc.collection.objects.unlink(key)
        sc.collection.children.unlink(fog)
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
