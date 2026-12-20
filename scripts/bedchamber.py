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
        growth=node('TexWave',-1700,1070,'Cut through growth rings')
        growth.wave_type='BANDS'
        growth.bands_direction='Z' if cross else 'X'
        feed(growth.inputs[0],stretch.outputs[0])
        for key,value in [('Scale',.715),('Distortion',5.6),('Detail',3.8),('Detail Scale',.64)]:
            growth.inputs[key].default_value=value
        rings=ramp(growth.outputs['Fac'],[(.09,.51),(.21,.807),(.78,1.124),(.95,1.18)],
                   -1390,881,'Latewood')
        grain=tint(albedo,fibres,.84,-1090,370,'Heartwood')
        feed(bs.inputs[0],tint(grain,rings,.66,-796,478,'Rift cut'))
        polish=calc('ADD',calc('MULTIPLY',wear,.61,-1480,-452,'Wax'),
                    calc('MULTIPLY',figure,.39,-1480,-654,'Oil'),-1255,-450,'Polish')
        feed(bs.inputs['Roughness'],ramp(polish,[(.32,.246),(.53,.387),(.7,.545)],-1000,-54,'Wear'))
        micro=relief(pores,-907,-457,.00177,.43,'Open grain')
        feed(bs.inputs['Normal'],relief(rings,-599,-377,.00146,.38,'Annual rings',micro))
        bs.inputs['Coat Weight'].default_value=.127
        bs.inputs['Coat Roughness'].default_value=.32
    elif kind=='brass':
        bs.inputs['Metallic'].default_value=.94
        feed(bs.inputs['Roughness'],ramp(wear,[(.29,.113),(.56,.231),(.68,.378)],-900,-40,'Hand polished'))
        feed(bs.inputs['Base Color'],ramp(wear,[(.295,c(.29)),(.443,c(.8)),(.568,base),(.74,c(1.2))],-840,360,'Tarnish'))
        feed(bs.inputs['Normal'],relief(pores,-550,-310,.00032,.17,'Burnishing'))
    else:
        nap=noise(pos,84,3,-1450,-810,'Short pile')
        bs.inputs['Sheen Weight'].default_value=.43 if kind=='velvet' else .18
        bs.inputs['Sheen Roughness'].default_value=.34
        bs.inputs['Sheen Tint'].default_value=(.362,.033,.024,1) if kind=='velvet' else (*c(1.63),1)
        bs.inputs['Roughness'].default_value=.79
        feed(bs.inputs['Base Color'],ramp(wear,[(.28,c(.784)),(.51,base),(.68,c(1.155))],-840,360,'Dye'))
        feed(bs.inputs['Normal'],relief(nap,-550,-310,.00089,.39,'Weave'))
    return m


oak=surface('Dark walnut | stiles',(.105,.040,.017))
burl=surface('Bookmatched walnut',(.145,.057,.024))
rail=surface('Walnut | rail',(.129,.046,.017),cross=True)
edge=surface('Polished bead',(.208,.087,.032))
ebony=surface('Ebonised moulding',(.028,.012,.007))
brass=surface('Polished brass',(.93,.562,.185),'brass')
gilt=surface('Aged golden braid',(.442,.235,.055),'linen')
ruby=surface('Oxblood velvet',(.176,.0041,.0065),'velvet')
wine=surface('Shadow velvet',(.114,.0038,.008),'velvet')
iron=material('Cast iron',(.017,.015,.013),.52,.41,True)
void=material('Cold recess',(.004,.003,.002))
wax=material('Tallow',(.81,.65,.41),rough=.49)
flame=material('Candle core',(1,.53,.176),glow=38)
def frost():
    m=material('Frost | obscured glass',(.32,.54,.85),glow=.74)
    nt=m.node_tree
    node,feed,calc,noise,ramp,tint,_=scenic_look.build(nt)
    p=node('TexCoord',-1810,300,'Sash').outputs['Object']
    axes=node('SeparateXYZ',-1630,660,'Height')
    feed(axes.inputs[0],p)
    height=calc('MULTIPLY',axes.outputs['Z'],.11,-1390,736,'Height fraction')
    lightfall=ramp(height,[(0,(.033,.065,.113)),(.49,(.145,.278,.467)),(.85,(.58,.735,.987)),
        (1,(.291,.435,.593))],-1080,787,'Moonlit upper pane')
    frost=noise(p,2.67,6,-1550,250,'Condensation')
    ice=ramp(frost,[(.26,.305),(.432,.718),(.607,1.03),(.75,1.39)],-1230,259,'Frost')
    fine=noise(p,54,3,-1550,-217,'Crystals')
    film=tint(ice,fine,.382,-894,232,'Uneven film')
    # Condensation collects near the timber muntins, with granular edges.
    uv=node('TexCoord',-1650,-725,'One pane').outputs['UV']
    dist=node('VectorMath',-1380,-728,'Distance to pane centre')
    dist.operation='DISTANCE'
    feed(dist.inputs[0],uv)
    dist.inputs[1].default_value=(.5,.5,0)
    crystal=calc('MULTIPLY',frost,.197,-1330,-457,'Clouded edges')
    border=calc('ADD',dist.outputs['Value'],crystal,-1070,-605,'Ice line')
    rim=ramp(border,[(.33,1.18),(.54,.94),(.565,1.25),(.624,.72),(.71,.41)],-875,-538,'Frozen perimeter')
    pane=tint(lightfall,film,.86,-572,480,'Opaque glass')
    feed(nt.nodes.get('Emission').inputs[0],tint(pane,rim,.75,-313,377,'Edge diffusion'))
    return m

blue=frost()
coal=material('Banked coals',(1,.137,.012),texture=True,glow=1.74)
slate=material('Veined black marble',(.062,.051,.041),.08,.29,True)
mirror=material('Foxed silver',(.145,.131,.111),.84,.39,True)
parts.contact_shadows([oak,burl,rail,edge,ebony,ruby,wine,slate],.84,.69)


def cloth(mat,point,nu,nv):
    """Smooth fitted surfaces. Parametric edges also trace the sewn braid."""
    verts=[point(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]
    faces=[(a,a+1,a+nu+2,a+nu+1) for j in range(nv) for i in range(nu)
           for a in [j*(nu+1)+i]]
    add(mat,verts,faces)


def smooth(group):
    for obj in group.objects:
        if obj.type=='MESH' and obj.data.materials[0] in (ruby,wine):
            obj.data.polygons.foreach_set('use_smooth',[True]*len(obj.data.polygons))
            if obj.data.materials[0]==ruby:
                hem=obj.modifiers.new('Lined edges','SOLIDIFY')
                hem.thickness=.017
                hem.offset=0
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
        # A stepped, sloping field catches the light inside the flat rails.
        if w>2.09 and h>2.08:
            corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
            profile=[(.42,.065),(.48,.083),(.515,.112),(.68,.158),(.727,.171)]
            vs=[(x+s*(w/2-inset),y-depth,z+t*(h/2-inset))
                for inset,depth in profile for s,t in corners]
            fs=[(j*4+k,j*4+(k+1)%4,j*4+(k+1)%4+4,j*4+k+4)
                for j in range(len(profile)-1) for k in range(4)]
            add(burl,vs,fs+[(16,17,18,19)])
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
    light('Tallow | warm falloff',(x,y-.052,z+h+.197),(1,.445,.161),8.67,.192)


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


def drape(x,y,top,w,side,gather,seed):
    """Loft irregular rolled folds between individual brass rings and the hem."""
    r=random.Random(seed)
    count=max(5,round(w*2.42))
    widths=[r.uniform(.43,1.53) for _ in range(count)]
    spans=[w*d/sum(widths) for d in widths]
    waist=r.uniform(.545,.64)
    pulled=gather>.38
    # Each hanging point has a different take-up. A high ridge can divide
    # into two lower ones or flatten as the bolt opens toward the hem.
    knots=[]
    offset=0
    for i,dx in enumerate(spans):
        depth=r.uniform(.233,.531)
        lean=r.uniform(-.095,.115)
        apex=r.uniform(.18,.77)
        elbow=r.uniform(-.099,.194)
        toe=r.uniform(-.114,.134)
        if i%3==0:
            depth*=.59
        peak=apex*dx
        profile=[(0,.022),(.16*peak,-.29),(.63*peak,-.921),(peak,-1),
                 (peak+.19*(dx-peak),-.90),(peak+.59*(dx-peak),-.34),
                 (dx*.85,-.27),(dx*.934,-.14)]
        for k,(a,d) in enumerate(profile):
            notch=[0,.04,.31,1,.72,.286,.14,0][k]
            knots.append((offset+a,d*depth,lean,elbow,toe,notch,dx))
        offset+=dx
    knots.append((w,-.198,0,0,.026,0,.22))
    # Interpolate curved surfaces through the pinch, face and return.
    def spline(k,t):
        a,b,c,d=[knots[max(0,min(len(knots)-1,j))] for j in [k-1,k,k+1,k+2]]
        return tuple(bi+.5*t*((ci-ai)+t*((2*ai-5*bi+4*ci-di)+
               t*(3*(bi-ci)+di-ai))) for ai,bi,ci,di in zip(a,b,c,d))
    def point(k,t,v):
        u,d,lean,elbow,toe,notch,dx=spline(k,t)
        f=u/w
        # The cord is a local constraint. Below it the drop is almost vertical.
        if pulled:
            lower=max(0,(v-waist)/(1-waist))
            lift=min(1,v/waist)
            ease=lift**3.44 if v<waist else 1-.235*lower**.41
            compression=exp(-((v-waist)/.046)**2)
            gather_at_v=gather*ease
            tip=.05*f*ease+.128*lower**2
            draw=f**1.52*(1-lift)*lift
            tension=v-waist+.18*f
            wrinkle=(.089*exp(-(tension/.016)**2)-.135*exp(-((tension+.041)/.03)**2)
                     +.083*exp(-((tension+.141)/.043)**2))*f**.84
        else:
            ease=0
            compression=0
            gather_at_v=gather*v**.79
            tip=.082*v*v
            draw=wrinkle=0
        slack=4*v*(1-v)
        fullness=.89-.54*compression+.34*v-.41*slack*notch*elbow
        pos=u*(1-gather_at_v)-tip+lean*slack+toe*v*v
        pos+=v**12*(toe+.038)*2.33+notch*dx*.121*exp(-v*17)
        pos+=.215*elbow*exp(-((v-.84)/.118)**2)
        front=d*fullness-.55*draw+.045*compression-wrinkle
        front+=.082*notch*exp(-v*13)
        front-=elbow*exp(-((v-.285-.248*f)/.196)**2)
        front+=lean*notch*exp(-((v-.391+.132*f)/.153)**2)
        front-=v**8*(.18+toe)
        drop=top*(1-v)+v**9*(.058+toe*.31)-1.086*draw
        drop-=notch*(.056+dx*.063)*exp(-v*12)
        return (x+side*pos,y+front,drop)
    # Sewn hem, narrow double braid down the leading edge, rounded lining.
    nu,nv=(len(knots)-1)*3,114
    def shape(u,v):
        idx=min(nu,round(u*nu))
        return point(idx//3,(idx%3)/3,v)
    cloth(ruby,shape,nu,nv)
    for idx,rad,m in [(nu,.027,wine),(nu-1,.014,gilt),(0,.029,wine)]:
        line(m,[shape(idx/nu,j/nv) for j in range(nv+1)],rad,8)
    line(wine,[shape(j/nu,1) for j in range(nu+1)],.028,8)
    for i in range(count+1):
        a=x+side*knots[8*i][0]
        line(brass,[(a,y+.119*cos(j*TAU/28),top+.122+.129*sin(j*TAU/28)) for j in range(28)],.021,8,True)
        cyl(brass,a,y,top-.076,.033,.131,12)
    if not pulled:
        return
    # Rope follows the bundle width, with a separate tasseled drop.
    pts=[shape(i/nu,waist) for i in range(nu+1)]
    mid=Vector([(min(p[j] for p in pts)+max(p[j] for p in pts))/2 for j in range(3)])
    a=(max(p[0] for p in pts)-min(p[0] for p in pts))/2+.065
    b=(max(p[1] for p in pts)-min(p[1] for p in pts))/2+.118
    def cord(t,h):
        return (mid.x+a*cos(t),mid.y+b*sin(t),mid.z+.116*sin(t)+.083*side*cos(t)+h)
    for h in [-.042,.035]:
        line(gilt,[cord(TAU*j/72,h) for j in range(72)],.042,10,True)
    tx,ty,tz=cord(-pi/2,0)
    for i in [-1,1]:
        ax=tx+side*i*.095
        bz=tz-.46-.115*i
        line(gilt,[(tx,ty,tz),(ax,ty-.052,tz-.16),(ax,ty-.084,bz+.081)],.026)
        lathe(gilt,ax,ty-.084,bz,[(-.47,.117),(-.39,.12),(-.073,.067),(0,.087),
                                    (.046,.108),(.097,.06),(.131,.039)],32,.136)
        cyl(brass,ax,ty-.084,bz-.05,.098,.066)


def pole(x,y,z,w):
    line(brass,[(x-w/2-.42,y,z),(x+w/2+.42,y,z)],.047,20)
    for side in [-1,1]:
        a=x+side*w/2
        disc(brass,a+.439*side,y,z,.116,.189)
        line(brass,[(a+.211*side,y,z),(a+.211*side,y+.976,z-.096)],.048,12)


def window(x,y,w,left,right,opening,top):
    # A closed sash with opaque, unevenly frosted glazing.
    z=5.36
    box(ebony,x,y-.32,z,w+.72,.457,7.729,.046)
    for i in range(4):
        for j in range(4):
            box(blue,x+(i-1.5)*w/4,y-.566,z+(j-1.5)*1.834,w/4,.064,1.834)
    frame(x,y-.654,z,w+.24,7.53,.13,oak,.187)
    for i in [-1,0,1]:
        box(ebony,x+i*w/4,y-.685,z,.062 if i else .134,.119,7.302,.012)
        box(oak,x,y-.691,z+i*1.834,w,.133,.082 if i else .171,.014)
    box(rail,x,y-.605,1.572,w+.884,.838,.23,.041)
    box(edge,x,y-.613,1.746,w+.994,.92,.103,.018)
    # The left and right drops have independent widths, gathers and seeds.
    rod=y-1.186
    width=w+1.37
    pole(x,rod,top+.122,width)
    shift=.068 if x>0 else -.178
    for side,pull in [(-1,left),(1,right)]:
        extent=width/2-opening/2+shift*side
        drape(x+side*width/2,rod,top,extent,-side,pull,round((x+10)*100)+side)
    cool=(.392,.524,.909)
    light('Through the frost',(x,rod+.229,6.315),cool,29,2.72,(x+1,y-10,4))
    for s in [-1,1]:
        light('Silvery edge',(x+s*.218,rod-1.866,6.73),cool,1.64,2.84,
              (x+s*w*.36,rod,5.08),radians(116))


def recess():
    # Leave the center entirely clear for the real prop. The returns frame
    # the acting area with low-key walnut panels, no duplicate silhouette.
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
    pole(0,23.31,9.53,8.82)
    for side in [-1,1]:
        drape(4.41*side,23.31,9.408,2.515 if side<0 else 2.26,-side,.602,118+side)
    light('Velvet | side graze',(-5.41,20.48,8.79),(1,.59,.258),8,1.46,
          (1.5,23.57,4.742),radians(53))
    light('Recess | reflected candle',(-3.42,23.73,6.78),(1,.43,.146),15,2.12,
          (.58,27,5.031),radians(91))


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
    for j in range(9):
        for k in range(-3,4):
            a=.771*k+.381*(j%2)
            if abs(a)<1.836:
                box(iron,x+a,y-2.047,1.399+j*.296,.742,.069,.266,.016)
    for sign in [-1,1]:
        a=x+2.201*sign
        box(iron,a,y-2.196,1.924,.304,.587,3.405,.052)
        lathe(iron,a,y-2.538,.245,[(0,.145),(.217,.137),(.273,.112),
              (2.33,.104),(2.418,.127),(2.56,.139),(2.863,.119)],24,.069)
        for z in [1.314,3.122]:
            cyl(brass,a,y-2.538,z,.134,.034)
    box(iron,x,y-2.22,3.502,4.819,.608,.435,.052)
    for j in range(-12,13):
        disc(iron,x+.173*j,y-2.56,3.526,.058,.071)
    for j in range(35):
        r=.05+.041*cos(34*j)
        disc(coal,x+1.76*sin(j*3.736),y-2.392,1.021+.064*cos(j*2.6),r,.04,9)
    for j in [-1,1]:
        line(iron,[(x+.76*j,y-2.311,1.01),(x+1.71*j,y-2.328,1.316)],.129,12)
    for i in range(269):
        a=x+rng.uniform(-1.7,1.7)
        b=y-rng.uniform(2.32,2.46)
        z=rng.uniform(.473,1.172)
        r=rng.uniform(.038,.148)
        prism(coal if i%4==1 else iron,[(a+r*rng.uniform(.83,1.28)*cos(j*TAU/7),
              z+r*rng.uniform(.41,.89)*sin(j*TAU/7)) for j in range(7)],b,.114,.011)
    for j in range(-7,8):
        cyl(iron,x+j*.26,y-2.667,.36,.042,1.091,9)
    for h in [.45,.86,1.25]:
        box(iron,x,y-2.709,h,4.217,.13,.123,.025)
    for i in range(3):
        light('Embers',(x+(i-1)*1.04,y-2.592,1.213),(1,.186,.018),[9,16,7][i],.41)
    light('Hearth spill',(x,y-2.99,.74),(1,.191,.028),18,1.93,
          (x,y-6.471,.018),radians(121))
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
    lamp.color=(.359,.548,.927)
    lamp.energy=power
    lamp.spot_size=radians(29)
    lamp.spot_blend=.74
    lamp.shadow_soft_size=.029
    lamp.volume_factor=.19
    ob=put(lamp,lamp.name,origin)
    ob.visible_volume_scatter=False
    ob.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
    block=instance(flag,*(source+direction*5.46))
    block.rotation_euler=direction.to_track_quat('Y','Z').to_euler()


# Angles match sections A–F. All objects stay in one continuous room.
for i,sec in enumerate('ABCDEF'):
    start('Chamber | '+sec)
    if sec=='E':
        recess()
    else:
        wall(-W/2,W/2)
        for x in [-11.462,11.462]:
            pilaster(x,R-.272)
    if sec=='A':
        window(-2.51,R,6.82,.682,.558,.395,9.114)
        pilaster(4.479,R-.292)
        sconce(4.479,R-.786,5.348)
    if sec=='B':
        door(.766,R)
        sconce(-4.646,R-.326,5.572)
        sconce(6.159,R-.326,5.572)
    if sec=='C':
        press(-3.83,R)
        window(5.646,R,4.963,.483,.059,.51,9.01)
        sconce(1.339,R-.352,5.631)
    if sec=='D':
        fireplace(-1.399,R)
        window(7.165,R,4.854,.106,.524,.846,8.94)
    if sec=='F':
        window(1.316,R,7.312,.032,.16,.287,9.19)
        pilaster(-5.843,R-.264)
        sconce(-5.843,R-.749,5.74)
    pilaster(-W/2+.396,R-.414)
    # Grazing accents reveal the raised joinery without filling the room.
    warm=(1,.481,.198)
    cool=(.423,.61,1)
    light('Candle bounce',(-6.843,16.32,8.326),warm,19,3.86,(1.437,R,5.03),radians(98))
    light('Moon | rake',(10.303,18.27,9.71),cool,29,2.55,(.12,R,4.183),radians(88))
    light('Bounce from below',(4.55,16.67,1.861),warm,5,4.76,(-.82,22.37,6.3))
    if sec in 'ACDF':
        # A narrow strip of moonlight cuts across the haze beside the glass.
        x={'A':-2.51,'C':5.646,'D':7.165,'F':1.316}[sec]
        lamp=bpy.data.lights.new('Sash light '+sec,'SPOT')
        lamp.color=cool
        lamp.energy=210 if sec=='A' else 74
        lamp.spot_size=radians(24)
        lamp.spot_blend=.755
        lamp.shadow_soft_size=.36
        location=(x,R-.918,7.46)
        obj=put(lamp,lamp.name,location)
        target=(x+(8 if sec=='A' else -8),9.7,1.76)
        obj.rotation_euler=(Vector(target)-Vector(location)).to_track_quat('-Z','Y').to_euler()
    # Break up the frontal planes with the last light through the curtains.
    if sec=='E':
        moon(sec,(8.35,11.13,10.07),(-1.56,26.66,4.77),3090)
    if sec=='B':
        moon(sec,(-13.6,12.7,10.57),(3.61,22.86,3.4),3500)
    if sec=='D':
        moon(sec,(11.3,15.91,8.775),(-5.214,22.2,3.443),1580)
    if sec=='A':
        moon(sec,(-10.51,15.1,8.39),(7.877,22.84,4.31),2680)
    group=smooth(finish())
    scenic_look.pane_uvs(group,[blue])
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
    rig.settings(sc,-.365)
    sec=sc.name[-1]
    sc.view_settings.look='AgX - High Contrast'
    physical[sec]=rig.interior(sc,fog,matte,{'D':28.86,'E':29.77}.get(sec,31.37),
                               {'D':-2.05,'E':1.7,'C':1.95,'F':3.44}.get(sec,2.21),34)

studies=[]
for name,loc,target,lens,ortho,size in [
        ('Set_overview',(0,-42,143),(0,0,4.8),45,76,(2048,1590)),
        ('Set_inside',(0,-9,4.9),(0,22,5.42),16.9,0,(2140,920)),
        ('Set_drapery',(3.08,-3.15,5.16),(18.57,-13.85,5.075),31.8,0,(1880,1120))]:
    sc=rig.study(name,loc,target,lens,ortho,size,[land] if ortho else [land,fog])
    if not ortho:
        sc.collection.children.link(ceiling)
    rig.settings(sc,-.18)
    parts.group=sc.collection
    if ortho:
        light('Cutaway wash',(0,-4,44),(1,.735,.531),896,31,(0,0,2))
    else:
        light('Bare stage',(-2,-3,10.76),(1,.609,.307),29,10,(0,2,0))
    studies.append(sc)

rig.output(OUT,house,land,cards,scenes,studies,physical,fog,samples=56)
