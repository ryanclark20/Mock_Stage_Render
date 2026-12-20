"""Scrooge's bedchamber. Build in a background copy of Mock_Stage.blend."""
from pathlib import Path
from math import pi, sin, cos, radians, exp, sqrt, tan
import bpy
import sys
import random
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
if not bpy.app.background or Path(bpy.data.filepath).name!='Mock_Stage.blend':
    raise RuntimeError('Run on Mock_Stage.blend in background mode')
sys.path.insert(0,str(ROOT/'scripts'))
import scenic_parts as parts
import scenic_look
import interior_output as rig
from scenic_parts import (start,finish,instance,put,add,material,box,prism,line,ring,
                          lathe,cyl,arch,disc,light,FT,TAU)

OUT=ROOT/'Christmas_Carol'/'Bedchamber'
house=bpy.context.scene
scenes=[bpy.data.scenes['Panel '+s] for s in 'ABCDEF']
cards=next(c for c in house.collection.children if c.name.startswith('04 '))
land=next(c for c in house.collection.children if c.name.startswith('06 '))
house.collection.children.unlink(land)
land.name='Stave I | Scrooge’s bedchamber'
R=23.5
W=2*R*tan(pi/6)
rng=random.Random(1843)


def surface(name,base,kind='wood',cross=False):
    m=material(name,base)
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    node,feed,calc,noise,ramp,tint,relief=scenic_look.build(nt)
    pos=node('TexCoord',-2250,400,'Local feet').outputs['Object']
    stretch=node('VectorMath',-2030,400,'Direction')
    stretch.operation='MULTIPLY'
    feed(stretch.inputs[0],pos)
    stretch.inputs[1].default_value=(.42,4,5.7) if cross else (5.7,4,.42)
    figure=noise(stretch.outputs[0],.85,4,-1790,460,'Figure')
    pores=noise(stretch.outputs[0],7.2,3,-1790,-120,'Open pores')
    wear=noise(pos,3.7,4,-1760,-510,'Wear')
    def c(k):
        return tuple(v*k for v in base)
    if kind=='wood':
        albedo=ramp(figure,[(.24,c(.3)),(.4,c(.55)),(.49,base),(.54,c(.69)),(.64,c(1.56)),(.75,c(.79))],
                    -1450,410,'Walnut figure')
        fibres=ramp(pores,[(.33,.32),(.44,.73),(.54,1.18),(.68,.67)],-1450,33,'Fine grain')
        feed(bs.inputs[0],tint(albedo,fibres,.74,-980,365,'Heartwood'))
        feed(bs.inputs['Roughness'],ramp(wear,[(.28,.22),(.68,.49)],-1000,-54,'Wax'))
        feed(bs.inputs['Normal'],relief(pores,-650,-364,.0012,.34,'Raised grain'))
        bs.inputs['Coat Weight'].default_value=.19
        bs.inputs['Coat Roughness'].default_value=.29
    elif kind=='brass':
        bs.inputs['Metallic'].default_value=.94
        feed(bs.inputs['Roughness'],ramp(wear,[(.29,.13),(.65,.275)],-900,-40,'Hand polished'))
        feed(bs.inputs['Base Color'],ramp(wear,[(.32,c(.59)),(.55,base),(.74,c(1.2))],-840,360,'Tarnish'))
        feed(bs.inputs['Normal'],relief(pores,-550,-310,.00032,.17,'Burnishing'))
    else:
        nap=noise(pos,110,2,-1450,-810,'Short pile')
        bs.inputs['Sheen Weight'].default_value=.42 if kind=='velvet' else .18
        bs.inputs['Sheen Roughness'].default_value=.48
        bs.inputs['Sheen Tint'].default_value=(*c(2.1),1)
        bs.inputs['Roughness'].default_value=.79
        feed(bs.inputs['Base Color'],ramp(wear,[(.26,c(.76)),(.67,c(1.13))],-840,360,'Dye'))
        feed(bs.inputs['Normal'],relief(nap,-550,-310,.00066,.28,'Weave'))
    return m


oak=surface('Dark walnut | stiles',(.105,.040,.017))
burl=surface('Bookmatched walnut',(.158,.061,.025))
rail=surface('Walnut | rail',(.129,.046,.017),cross=True)
edge=surface('Polished bead',(.208,.087,.032))
ebony=surface('Ebonised moulding',(.028,.012,.007))
brass=surface('Polished brass',(.93,.562,.185),'brass')
gilt=surface('Aged golden braid',(.442,.235,.055),'linen')
ruby=surface('Oxblood velvet',(.268,.004,.009),'velvet')
wine=surface('Shadow velvet',(.114,.0038,.008),'velvet')
linen=surface('Unbleached linen',(.382,.299,.226),'linen')
quilt=surface('Quilted wool',(.114,.072,.049),'linen')
iron=material('Cast iron',(.017,.015,.013),.52,.41,True)
void=material('Cold recess',(.004,.003,.002))
wax=material('Tallow',(.81,.65,.41),rough=.49)
flame=material('Candle core',(1,.53,.176),glow=38)
blue=material('Frosted inner glass',(.264,.435,.774),texture=True,glow=.372)
coal=material('Banked coals',(1,.137,.012),texture=True,glow=1.74)
slate=material('Veined black marble',(.062,.051,.041),.08,.29,True)
mirror=material('Foxed silver',(.145,.131,.111),.84,.39,True)
parts.contact_shadows([oak,burl,rail,edge,ebony,ruby,wine,quilt,slate],1.06,.77)


def cloth(mat,point,nu,nv):
    """Smooth fitted surfaces. Parametric edges also trace the sewn braid."""
    verts=[point(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
    faces=[(a,a+1,a+nu+2,a+nu+1) for j in range(nv) for i in range(nu)
           for a in [j*(nu+1)+i]]
    add(mat,verts,faces)


def smooth(group):
    for obj in group.objects:
        if obj.type=='MESH' and obj.data.materials[0] in (ruby,wine,quilt,linen):
            obj.data.polygons.foreach_set('use_smooth',[True]*len(obj.data.polygons))
    return group


def frame(x,y,z,w,h,t,mat,depth=.095):
    for s in [-1,1]:
        box(mat,x+s*(w-t)/2,y,z,t,depth,h,.014)
        box(rail if mat==oak else mat,x,y,z+s*(h-t)/2,w-2*t,depth,t,.014)


def panel(x,y,z,w,h,ornate=False):
    box(burl,x,y,z,w,.139,h,.025)
    frame(x,y-.085,z,w,h,.135,ebony,.12)
    frame(x,y-.132,z,w-.21,h-.21,.096,edge,.124)
    frame(x,y-.112,z,w-.39,h-.39,.108,oak)
    frame(x,y-.09,z,w-.68,h-.68,.045,edge,.076)
    if ornate and w>1.65:
        a,b=w/2-.465,h/2-.465
        for s in [-1,1]:
            for t in [-1,1]:
                path=[(x+s*(a-.304*cos(i*pi/28)),y-.114,z+t*(b-.304*sin(i*pi/28))) for i in range(15)]
                line(edge,path,.029)
                disc(edge,x+s*(a-.106),y-.108,z+t*(b-.106),.062,.08,14)
        for s in [-1,1]:
            line(oak,[(x+s*a,y-.112,z-b+.3),(x+s*a,y-.112,z+b-.3)],.029)
            line(oak,[(x-a+.3,y-.112,z+s*b),(x+a-.3,y-.112,z+s*b)],.029)


def pilaster(x,y):
    box(oak,x,y,5.49,.88,.63,11,.036)
    box(ebony,x,y-.317,6.1,.692,.136,6.84,.024)
    for k in range(-3,4):
        cyl(edge if abs(k)==3 else oak,x+.094*k,y-.389,2.91,.041,6.51,12)
    for z,w,h,mat in [(.58,1.15,1.15,rail),(1.24,1.04,.17,edge),(2.47,1.09,.27,rail),
                      (2.68,1.15,.15,edge),(2.84,.958,.145,oak),(9.48,.97,.15,edge),
                      (9.7,1.08,.32,rail),(9.95,1.27,.189,edge),(10.2,1.42,.31,oak)]:
        box(mat,x,y-.059,z,w,.37+w*.49,h,.031)
    for z in [2.72,9.425]:
        box(brass,x,y-.44,z,.875,.082,.039,.01)


def wall(a,b,y=R):
    width=b-a
    mid=(a+b)/2
    box(oak,mid,y+.215,5.74,width+.028,.48,11.6,.018)
    n=max(1,round(width/3.03))
    pitch=width/n
    for j in range(n):
        x=a+pitch*(j+.5)
        panel(x,y-.065,6.08,pitch-.19,6.39,True)
        panel(x,y-.065,1.49,pitch-.19,1.69)
        panel(x,y-.065,9.976,pitch-.19,1.049)
    for z,h,d,mat in [(.279,.57,.39,rail),(.59,.138,.43,edge),(2.42,.151,.31,ebony),
                      (2.539,.131,.445,edge),(2.677,.152,.603,rail),(2.79,.074,.54,edge),
                      (9.36,.11,.41,edge),(9.462,.11,.51,rail),(10.62,.22,.42,rail),
                      (10.87,.28,.63,oak),(11.09,.17,.95,edge),(11.33,.29,1.17,rail)]:
        box(mat,mid,y-d/2,z,width,d,h,.019)
    for j in range(round(width*3)):
        box(edge,a+(j+.5)*width/round(width*3),y-.57,10.845,.17,.23,.205,.021)


def candle(x,y,z,h):
    cyl(wax,x,y,z,.084,h,24)
    cyl(iron,x,y,z+h,.012,.089,10)
    lathe(flame,x,y,z+h+.042,[(0,.021),(.06,.058),(.13,.037),(.229,.004)],18)
    light('Tallow | warm falloff',(x,y-.052,z+h+.197),(1,.416,.117),7.4,.176)


def sconce(x,y,z):
    # Ribbed backplate, curved twin arms and two drip pans.
    for rx,rz,t,m in [(.347,.705,.054,brass),(.237,.552,.036,brass)]:
        ring(m,x,y-.041,z,rx,rz,t)
    plate=[(x+.345*cos(i*TAU/40),z+.699*sin(i*TAU/40)) for i in range(40)]
    prism(brass,plate,y,.08,.017)
    for s in [-1,1]:
        lathe(brass,x,y-.112,z+s*.713-.12,[(0,.057),(.095,.108),(.16,.079),(.28,.018)],20)
        pts=[]
        for j in range(32):
            u=j/31
            pts.append((x+s*.375*sin(pi*u/2),y-.132-.719*u,z-.16-.284*sin(pi*u)+.31*u**3))
        line(brass,pts,.049,12)
        a=x+s*.375
        b=y-.851
        lathe(brass,a,b,z+.11,[(0,.066),(.095,.101),(.16,.2),(.197,.208),(.207,.114),
                               (.26,.086),(.344,.115),(.393,.129)],28)
        candle(a,b,z+.495,.48+.088*s)
    disc(brass,x,y-.147,z-.06,.146,.183,24)


def curtain(x,y,top,bottom,w,side,pulled=.68):
    # Coordinates run from outer edge to the opening. Compress the folds
    # into a tied waist and let them fan back out at the hem.
    def p(u,v):
        tie=exp(-((v-.61)/.222)**2)
        t=1-pulled*tie-.04*sin(pi*u)*sin(pi*v*2+side)
        phase=TAU*(6.52*u+.128*sin(12*u+6*v)+.098*cos(5*v)+.143*sin(17*u-2*v+side))
        xx=x+side*w*(u*t+.032*sin(6*v+.1)-.059*tie+.016*side*sin(v*8))
        yy=y-(.162*sin(phase)+.045*cos(phase*2)+.037*sin(16*u+v*5))*(.65+.67*t)-.171*sin(pi*v)-.044*sin(77*u+4*v)-.046*sin(21*u+11*v)
        if w<1.5:
            # Gather the inner bed hanging clear of the footboard.
            xx-=side*.762*max(0,(v-.583)/.417)**.731*u
            yy-=.267*max(0,(v-.44)/.56)
        zz=top-(top-bottom)*v+.073*(v**8)*sin(phase+1.04)-.103*sin(pi*u)*sin(pi*v)
        return xx,yy,zz
    cloth(ruby,p,126,63)
    for u in [.96,.99]:
        line(gilt,[p(u,j/88) for j in range(89)],.014)
    if pulled<.36:
        return
    z=top-.61*(top-bottom)
    a=p(0,.61)[0]
    b=p(1,.61)[0]
    tx=.32*a+.68*b
    ty=y-.515
    for h in [0,.062,.124]:
        path=[]
        for j in range(64):
            f=j*TAU/64
            path.append(((a+b)/2+side*(abs(b-a)/2+.036)*cos(f),
                         y-.18-.349*sin(f),z+h-.107*sin(f)))
        line(gilt,path,.033,9,True)
    z-=.056
    line(gilt,[(tx,ty,z),(tx+.114*side,ty-.08,z-.31),(tx+.086*side,ty-.11,z-.57)],.029)
    lathe(gilt,tx+.086*side,ty-.11,z-1.01,[(0,.124),(.31,.069),(.345,.087),(.4,.095),(.47,.04)],24)
    cyl(brass,tx+.086*side,ty-.11,z-.71,.093,.054)


def swag(x,y,z,w,drop):
    def p(u,v):
        sag=sin(pi*u)**.81
        return (x+w*(u-.5),y-.22*sag-.084*sin(5.5*pi*v+.3)*(.32+.68*sag),
                z-.057*v-(.14+v*(drop-.14))*sag)
    cloth(ruby,p,98,45)
    for v in [.88,1]:
        line(gilt,[p(j/100,v) for j in range(101)],.022)
    for j in range(1,56):
        a,b,c=p(j/56,1)
        cyl(gilt,a,b,c-.082,.012,.088,6)


def window(x,y,w,pulled=.68):
    # Opaque emissive frost behind a closed sash. No exterior is modeled.
    box(ebony,x,y-.32,5.85,w+.587,.413,8.87,.04)
    box(blue,x,y-.543,5.83,w,.064,8.37,.021)
    frame(x,y-.585,5.83,w+.24,8.55,.13,oak,.18)
    for i in [-1,0,1]:
        box(ebony,x+i*w/4,y-.628,5.8,.071 if i else .175,.113,8.3,.012)
        box(oak,x,y-.628,5.8+i*2.06,w,.111,.097 if i else .206,.013)
    box(rail,x,y-.595,1.56,w+.85,.779,.222,.03)
    rod=y-1.062
    line(brass,[(x-w*.5-.842,rod,10.08),(x+w*.5+.842,rod,10.08)],.06,16)
    for s in [-1,1]:
        disc(brass,x+s*(w*.5+.857),rod,10.08,.148,.24,24)
        curtain(x+s*(w/2+.56),rod-.07,10.06,.152,w/2+(.58 if pulled<.1 else .5),-s,pulled)
        swag(x+s*w*.24,rod-.43,10.15,w*.553,1.485)
    light('Winter glass',(x,y-1.84,6.47),(.284,.533,1),51,3.39,(x+1,y-11,4))
    for s in [-1,1]:
        light('Blue selvedge',(x+s*.428,y-2.55,6.95),(.314,.556,1),2.5,.93,(x+s*w*.49,y-1,5.04))


def bedding():
    # A draped coverlet with a turned-back sheet and two independently
    # stuffed pillows. The front fold drops past the edge of the mattress.
    def cover(u,v):
        a=2*u-1
        b=2*v-1
        turn=max(0,abs(a)-.86)/.14
        fall=max(0,.14-v)/.14
        ripple=.056*sin(28*u+2.3*sin(v*7))+.027*sin(61*u+9*v)+.024*cos(v*37+9*u)
        return (3.29*(a-.115*turn**1.7*(1 if a>0 else -1)),
                19.01+7.576*(v+.107*fall**1.7),
                3.04-1.14*turn**1.57-1.044*fall**1.72+.119*(1-b*b)+ripple)
    cloth(quilt,cover,105,92)
    for v in [.06,.08]:
        line(gilt,[cover(j/101,v) for j in range(102)],.018)
    def fold(u,v):
        x,y,z=cover(u,.558+.188*v+.036*sin(6*u)+.018*cos(12*u))
        return x,y,z+.013+.061*sin(pi*v)+.024*cos(u*23+2*v)*sin(pi*v)
    cloth(linen,fold,106,37)
    for s in [-1,1]:
        # The front and back skins meet along the same stitched seam.
        def pillow(u,v,face=1):
            a=2*u-1
            b=2*v-1
            p=max(0,(1-a*a)*(1-b*b))
            pleat=.037*sin(a*21+b*5+s)*abs(a)**3+.018*sin(21*b-a*3)*abs(b)**3
            loft=face*.434*p**.47+pleat
            return (s*1.189+1.167*a*(1-.125*b*b),
                    25.16+.678*b+.213*a*s-.814*loft,
                    3.478+.612*b+.51*loft-.11*a*s+.049*cos(5*a)*b+.073*s)
        for face in [-1,1]:
            cloth(linen,lambda u,v:pillow(u,v,face),54,32)
        for edgepath in [lambda t:pillow(t,1),lambda t:pillow(0,t),lambda t:pillow(1,t)]:
            line(linen,[edgepath(j/56) for j in range(57)],.019)


def bed():
    wall(-W/2,-4.96)
    wall(4.96,W/2)
    wall(-5.07,5.07,27.22)
    for s in [-1,1]:
        box(oak,s*5.04,25.32,5.75,.25,3.94,11.54,.028)
        pilaster(s*5.057,R-.281)
        sconce(s*5.057,R-.771,5.515)
    box(ebony,0,23.23,10.83,10.58,.71,1.51,.043)
    for z,h,d,m in [(10.1,.2,.84,edge),(10.32,.16,.92,rail),(10.99,.23,1.04,edge)]:
        box(m,0,23.25,z,10.5,d,h,.025)
    # Turned posts and polished collars sit beyond the deck perimeter.
    for s in [-1,1]:
        for y in [19.8,26.46]:
            x=s*3.096
            lathe(oak,x,y,0,[(0,.23),(.15,.301),(.31,.22),(.58,.17),(1,.246),
                    (1.3,.24),(1.47,.28),(2.49,.204),(2.62,.229),(2.69,.245),
                    (2.83,.182),(3.16,.287),(3.37,.257),(3.57,.147),(3.61,.176),
                    (3.72,.17),(3.84,.124),(5.99,.111),(6.056,.151),(6.23,.139),
                    (6.49,.216),(6.74,.181),(6.87,.14),(7.21,.236),(7.42,.253),
                    (7.69,.271),(8.32,.275),(8.48,.146),(8.53,.113),(8.67,.19),
                    (8.821,.121),(8.937,.019)],48,.047)
            for h,r in [(2.67,.253),(3.62,.189),(6.055,.161),(6.86,.161),(7.37,.267),(8.4,.207)]:
                cyl(brass,x,y,h,r,.062,32)
            cyl(brass,x,y,8.87,.077,.067,24)
        box(oak,s*3.04,23.12,1.74,.33,6.86,.824,.04)
        box(rail,s*3.16,23.1,8.11,.38,7.24,.55,.052)
        curtain(s*3.021,20.041,7.924,.162,1.26,-s,.735)
        curtain(s*3.031,26.134,7.925,.19,1.36,-s,.58)
    box(wine,0,23.125,8.18,6.46,6.68,.198)
    for z,h,w,d,m in [(1.65,1.29,5.936,.35,oak),(2.25,.172,6.04,.44,edge),
                      (7.86,.241,6.847,.38,ebony),(8.09,.319,6.89,.468,rail),
                      (8.24,.048,6.97,.53,brass),(8.39,.202,7.08,.663,edge)]:
        box(m,0,19.748,z,w,d,h,.021)
    box(linen,0,23.236,2.571,5.803,6.56,.742,.205)
    for s in [-1,1]:
        panel(s*1.439,19.53,1.61,2.76,1.01)
    # Shaped crown and raised concentric borders of the walnut bed head.
    for j,(m,y) in enumerate([(edge,26.66),(ebony,26.5),(burl,26.36)]):
        w=3.04-.141*j
        top=[(w*cos(i*pi/68),5.021+1.216*sin(i*pi/68)**4-.134*j) for i in range(69)]
        prism(m,[(-w,1.3),(w,1.3)]+top,y,.19,.038)
        line(brass if j==1 else rail,[(x,y-.119,z) for x,z in top],.032 if j==1 else .059)
    for x in [-2.25,-1.74,1.74,2.25]:
        box(oak,x,26.227,3.848,.186,.18,1.744,.05)
    for r,t,m in [(1.01,.079,oak),(.863,.049,edge),(.72,.021,brass)]:
        ring(m,0,26.188,5.031,r,.713*r,t)
    for j in range(19):
        a=TAU*j/19
        line(oak,[(r*cos(a),26.174,5.031+.713*r*sin(a)) for r in [.207,.61]],.031,8)
    disc(brass,0,26.146,5.031,.145,.081,32)
    for s in [-1,1]:
        swag(s*1.58,19.57,7.942,3.28,1.079)
    for j in range(39):
        box(edge,(j-19)*.17,19.487,8.065,.088,.135,.191,.014)
    bedding()
    light('Moon | folded linen',(-4.34,21.29,6.3),(.318,.563,1),9,1.74,(.8,25.73,3.94),radians(76))
    light('Bed head | amber bounce',(1.68,21.6,6.54),(1,.491,.205),6.8,2.02,(0,26.47,4.636))


def door(x,y):
    box(ebony,x,y-.252,4.3,5.15,.63,8.686,.02)
    box(oak,x,y-.61,4.171,4.59,.146,8.29,.041)
    for s in [-1,1]:
        for z,h in [(1.551,2.25),(3.927,1.72),(6.541,2.739)]:
            panel(x+s*1.038,y-.731,z,1.863,h,True)
        pilaster(x+s*2.746,y-.372)
    for z,h,w,m in [(8.442,.293,5.311,rail),(8.78,.44,5.91,oak),(9.035,.123,6.26,edge),(9.235,.296,6.57,rail)]:
        box(m,x,y-.443,z,w,1.084,h,.021)
    for z in [1.144,4.43,7.516]:
        cyl(brass,x-2.299,y-.702,z,.074,.422)
    # Escutcheon and round knob, both clear of the door panels.
    a=x+2.081
    box(brass,a,y-.737,3.417,.26,.184,.976,.047)
    disc(brass,a,y-.889,3.63,.145,.29)
    lathe(brass,a,y-1.089,3.63,[(.16*sin(pi*i/20),.165*cos(pi*i/20)) for i in range(-9,10)],28)
    disc(iron,a,y-.844,3.195,.048)
    box(iron,a,y-.848,3.119,.05,.068,.119)
    for r,t,m in [(.502,.07,ebony),(.378,.049,brass)]:
        ring(m,x,y-.936,5.46,r,r*1.144,t)
    disc(brass,x,y-.91,5.46,.334,.19)
    ring(brass,x,y-1.089,5.196,.292,.371,.061)
    disc(brass,x,y-1.033,5.56,.119,.159)


def fireplace(x,y):
    box(ebony,x,y-.78,2.281,7.86,1.815,4.656,.061)
    box(slate,x,y-1.729,2.262,6.02,.328,4.055,.026)
    box(iron,x,y-1.91,1.97,4.872,.112,3.74,.072)
    box(void,x,y-1.979,1.698,4.21,.108,3.07)
    for s in [-1,1]:
        a=x+s*3.26
        box(oak,a,y-1.812,2.35,1.016,.426,4.6,.043)
        for j in range(-2,3):
            cyl(edge,a+.133*j,y-2.032,.611,.056,3.134,12)
        for z,h,w in [(.36,.68,1.236),(3.84,.184,1.101),(4.228,.63,1.237)]:
            box(rail,a,y-1.917,z,w,.685,h,.042)
    for z,h,w,d,m in [(.124,.246,8.124,3.264,slate),(4.122,.201,5.61,2.03,edge),
                      (4.41,.415,7.781,2.087,rail),(4.683,.12,8.12,2.448,brass),
                      (4.826,.20,8.56,2.73,rail)]:
        box(m,x,y-d*.5,z,w,d,h,.041)
    for j in range(7):
        for k in range(-3,4):
            a=.771*k+.381*(j%2)
            if abs(a)<1.836:
                box(iron,x+a,y-2.047,1.99+j*.296,.742,.069,.266,.016)
    for j in range(35):
        r=.05+.041*cos(34*j)
        disc(coal,x+1.76*sin(j*3.736),y-2.392,1.021+.064*cos(j*2.6),r,.04,9)
    for j in [-1,1]:
        line(iron,[(x+.76*j,y-2.311,1.01),(x+1.71*j,y-2.328,1.316)],.129,12)
    for i in range(143):
        a=x+rng.uniform(-1.7,1.7)
        b=y-rng.uniform(2.32,2.46)
        z=rng.uniform(.473,1.172)
        r=rng.uniform(.069,.161)
        prism(coal if i%4==1 else iron,[(a+r*rng.uniform(.83,1.28)*cos(j*TAU/7),
              z+r*rng.uniform(.41,.89)*sin(j*TAU/7)) for j in range(7)],b,.114,.011)
    for j in range(-7,8):
        cyl(iron,x+j*.26,y-2.667,.36,.042,1.091,9)
    for h in [.45,.86,1.25]:
        box(iron,x,y-2.709,h,4.217,.13,.123,.025)
    light('Last coal',(x,y-2.59,1.186),(1,.155,.021),22,.77)
    light('Grate reflection',(x-.17,y-2.66,1.535),(1,.22,.042),3.4,1.268,(x+.61,y-1.89,2.8))
    # Smoky oval looking glass with a plain metal slip.
    for r,b,m in [(1.602,.136,ebony),(1.448,.108,edge),(1.34,.04,brass)]:
        ring(m,x,y-.615,6.827,r,1.018*r,b,84)
    prism(mirror,[(x+1.354*cos(j*TAU/90),6.827+1.383*sin(j*TAU/90)) for j in range(90)],y-.515,.124)
    for side in [-1,1]:
        a=x+side*2.73
        lathe(brass,a,y-1.94,4.93,[(0,.273),(.086,.225),(.214,.079),(.623,.061),(.811,.182),(.935,.11)],32)
        candle(a,y-1.94,5.856,.741)


def press(x,y):
    box(oak,x,y-.955,4.364,6.86,2.1,8.701,.045)
    for s in [-1,1]:
        a=x+s*1.541
        box(rail,a,y-2.042,4.65,2.993,.196,7.334,.038)
        panel(a,y-2.172,5.778,2.6,4.606,True)
        panel(a,y-2.172,2.243,2.6,1.828)
        disc(brass,x+s*.282,y-2.349,4.041,.117,.189)
        ring(brass,x+s*.282,y-2.465,3.923,.103,.139,.029)
    for z,h,w in [(.402,.81,7.21),(.92,.173,7.087),(8.363,.197,7.11),(8.648,.388,7.367),(8.933,.184,7.65)]:
        box(rail,x,y-1.169,z,w,2.46,h,.037)


# A lighting flag throws the sash shadow across a neighboring wall.
# Only shadow rays see the flag. The glass itself stays opaque.
start('Light control | sash')
for j in [-1,0,1]:
    box(iron,j*.592,0,0,.064 if j else .101,.059,3.71)
    box(iron,0,0,j*.694,3.65,.059,.072)
flag=finish()
for ob in flag.objects:
    ob.visible_camera=ob.visible_diffuse=ob.visible_glossy=False
    ob.visible_transmission=ob.visible_volume_scatter=False


def moon(sec,origin,aim,power):
    source=Vector(origin)
    direction=(Vector(aim)-source).normalized()
    lamp=bpy.data.lights.new('Raking sash light '+sec,'SPOT')
    lamp.color=(.337,.571,1)
    lamp.energy=power
    lamp.spot_size=radians(29)
    lamp.spot_blend=.52
    lamp.shadow_soft_size=.012
    ob=put(lamp,lamp.name,origin)
    ob.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
    block=instance(flag,*(source+direction*4.4))
    block.rotation_euler=direction.to_track_quat('Y','Z').to_euler()


# Angles match sections A–F. All objects stay in one continuous room.
for i,sec in enumerate('ABCDEF'):
    start('Chamber | '+sec)
    if sec=='E':
        bed()
    else:
        wall(-W/2,W/2)
        for x in [-11.462,11.462]:
            pilaster(x,R-.272)
    if sec=='A':
        window(-2.51,R,6.82,.571)
        pilaster(4.479,R-.292)
        sconce(4.479,R-.786,5.348)
    if sec=='B':
        door(.766,R)
        sconce(-4.646,R-.326,5.572)
        sconce(6.159,R-.326,5.572)
    if sec=='C':
        press(-3.83,R)
        window(5.646,R,4.963,.175)
        sconce(1.339,R-.352,5.631)
    if sec=='D':
        fireplace(-1.399,R)
        window(7.165,R,4.854,.331)
    if sec=='F':
        window(1.316,R,7.312,.057)
        pilaster(-5.843,R-.264)
        sconce(-5.843,R-.749,5.74)
    pilaster(-W/2+.396,R-.414)
    # Grazing accents reveal the raised joinery without filling the room.
    warm=(1,.481,.198)
    cool=(.32,.533,1)
    light('Candle bounce',(-6.843,16.32,8.326),warm,23,2.62,(1.437,R,5.03),radians(98))
    light('Moon | rake',(10.303,18.27,9.71),cool,25,1.958,(.12,R,4.183),radians(88))
    light('Bounce from below',(4.55,16.67,1.861),warm,6,4.76,(-.82,22.37,6.3))
    if sec in 'ACDF':
        # A narrow strip of moonlight cuts across the haze beside the glass.
        x={'A':-2.51,'C':5.646,'D':7.165,'F':1.316}[sec]
        lamp=bpy.data.lights.new('Sash light '+sec,'SPOT')
        lamp.color=cool
        lamp.energy=401 if sec=='A' else 289
        lamp.spot_size=radians(24)
        lamp.spot_blend=.755
        lamp.shadow_soft_size=.18
        location=(x,R-2.104,7.773)
        obj=put(lamp,lamp.name,location)
        target=(x+(8 if sec=='A' else -8),9.7,1.76)
        obj.rotation_euler=(Vector(target)-Vector(location)).to_track_quat('-Z','Y').to_euler()
    # Break up the frontal planes with the last light through the curtains.
    if sec=='E':
        moon(sec,(13.5,12.7,10.8),(-6.82,22.9,4.01),3820)
    if sec=='B':
        moon(sec,(-13.6,12.7,10.57),(3.61,22.86,3.4),3500)
    if sec=='D':
        moon(sec,(11.3,15.91,8.775),(-5.214,22.2,3.443),1580)
    if sec=='A':
        moon(sec,(-10.51,15.1,8.39),(7.877,22.84,4.31),2680)
    group=smooth(finish())
    parts.group=land
    instance(group,theta=radians(-120-60*i))

start('Chamber | floor and stage')
for name in ['Circular stage','Apron trim','Center inlay']:
    parts.group.objects.link(bpy.data.objects[name])
for k in range(-33,34):
    y=k*.702
    w=2*(W/2+(R-abs(y))/sqrt(3))
    box(rail,0,y,-.139,w,.693,.24,.014)
box(oak,0,25.64,-.136,10.35,4.67,.242,.022)
# Continuous subfloor stops rays that run lengthwise down a board joint.
cyl(ebony,0,0,-.48,2*R/sqrt(3)+.25,.447,6)
floor=finish()
land.children.link(floor)
# Keep the roof out of the overhead study. A dark return above the cornice
# closes the room in the two wide interior views.
start('Chamber | coffered ceiling')
cyl(ebony,0,0,11.49,32,.36,96)
for i in range(-5,6):
    for y in range(-5,6):
        box(oak,5.17*i,5.17*y,11.465,4.93,4.93,.192,.056)
        box(rail,5.17*i,5.17*y,11.334,4.64,4.64,.103,.022)
ceiling=finish()
mist=bpy.data.materials.new('Dust | bedchamber')
nt=mist.node_tree
nt.nodes.remove(nt.nodes.get('Principled BSDF'))
scatter=nt.nodes.new('ShaderNodeVolumeScatter')
scatter.inputs['Color'].default_value=(.908,.931,1,1)
scatter.inputs['Density'].default_value=.009
scatter.inputs['Anisotropy'].default_value=.39
nt.links.new(scatter.outputs[0],nt.nodes.get('Material Output').inputs['Volume'])
start('Chamber | fine dust')
box(mist,0,0,5.25,57,57,13.5)
fog=finish()
for ob in fog.objects:
    ob.display_type='WIRE'
matte=material('Depth override',(.1,.1,.1),glow=.01)
physical={}
for sc in scenes:
    sc.collection.children.unlink(cards)
    rig.settings(sc,-.46)
    sec=sc.name[-1]
    sc.view_settings.look='AgX - High Contrast'
    physical[sec]=rig.interior(sc,fog,matte,{'D':28.86,'E':29.77}.get(sec,31.37),
                               {'D':-2.05,'E':1.7,'C':1.95,'F':3.44}.get(sec,2.21),34)

studies=[]
for name,loc,target,lens,ortho,size in [
        ('Set_overview',(0,-42,143),(0,0,4.8),45,76,(2048,1590)),
        ('Set_inside',(0,-9,4.9),(0,22,5.42),16.9,0,(2140,920)),
        ('Set_bed',(-9,7.53,4.72),(0,22.36,4.65),28.9,0,(1880,1120))]:
    sc=rig.study(name,loc,target,lens,ortho,size,[land] if ortho else [land,fog])
    if not ortho:
        sc.collection.children.link(ceiling)
    rig.settings(sc,-.16)
    parts.group=sc.collection
    if ortho:
        light('Cutaway wash',(0,-4,44),(1,.735,.531),896,31,(0,0,2))
    else:
        light('Bare stage',(-2,-3,10.76),(1,.609,.307),29,10,(0,2,0))
    studies.append(sc)

rig.output(OUT,house,land,cards,scenes,studies,physical,fog)
