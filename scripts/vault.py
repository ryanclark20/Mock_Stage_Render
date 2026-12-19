"""Steep scenic lenses and a close gallery for the Stave I crypt."""
import bpy
from math import radians, sin, cos, tan, pi
from mathutils import Vector, Matrix
import random
import scenic_parts as parts
from scenic_parts import (start, finish, put, instance, material, box, prism, line,
                          ring, disc, lathe, cyl, arch, light, FT, TAU)
from scenic_look import weather

views={
    'Set_overview': ((0,-38,182),(0,0,19),45,106),
    'Set_inside': ((0,-16,4.6),(0,26,13),19,0),
    'Set_gallery': ((-10.1,-23.72,22.45),(8.7,15,9),15,0)
}


def build(land,scenes,features,chain,stone,ivory,gray,dark,void,bronze,gold,iron,root):
    # Eighteen tangent bays turn through 20 degrees each. The deeper back
    # wall leaves room to walk behind the memorials and projecting balcony.
    def width(y):
        return 2*y*tan(pi/18)+.04

    def tablet(x,y,z,w,h):
        box(gray,x,y,z,w,.22,h,.039)
        for s in [-1,1]:
            box(stone,x+s*(w/2-.07),y-.145,z,.135,.16,h,.02)
            box(stone,x,y-.145,z+s*(h/2-.07),w-.24,.16,.135,.02)
        box(dark,x,y-.132,z,w-.32,.074,h-.32,.023)
        box(stone,x,y-.185,z,w-.45,.077,h-.45,.028)

    start('Vault | projecting parapet and lower tombs')
    # Closely spaced courses with a deep, shadowed undercut.
    box(dark,0,29.75,14.64,width(33),7.57,1.12)
    for z,y,d,h,m in [
            (13.59,26.7,1.48,.22,gray),(13.79,26.7,1.63,.18,stone),
            (14.02,26.7,1.31,.3,dark),(14.32,26.4,1.61,.29,stone),
            (14.61,26.37,1.76,.26,ivory),(14.86,26.54,1.41,.26,gray),
            (15.11,26.42,1.85,.25,stone),(16.45,26.59,1.09,2.52,gray),
            (17.68,26.58,1.36,.21,stone),(17.89,26.53,1.49,.22,ivory),
            (18.06,26.55,1.63,.13,gray)]:
        box(m,0,y,z,width(y),d,h,.025)
    for i in range(-9,10):
        box(ivory,i*.467,25.91,14.01,.247,.389,.334,.023)
    for j in [-1,0,1]:
        x=j*2.68
        tablet(x,25.97,16.44,2.52,2.12)
        # Low-relief lozenges and a studded circular boss, no floral motifs.
        line(gray,[(x+u,25.712,16.44+v) for u,v in
                   [(-.92,0),(0,.73),(.92,0),(0,-.73)]],.065,8,True)
        disc(gray,x,25.68,16.44,.512,.126,32)
        ring(ivory,x,25.58,16.44,.45,.45,.052)
        ring(gray,x,25.58,16.44,.302,.302,.068)
        disc(stone,x,25.53,16.44,.225,.13,24)
        for s in [-1,1]:
            for t in [-1,1]:
                disc(gray,x+s*.79,25.68,16.44+t*.53,.088,.077,10)
    # The arch behind each column recedes into barred niches.
    box(dark,0,30.75,6.4,width(31),1.29,16.42)
    box(void,0,29.96,4,8,.27,9.7)
    disc(void,0,29.96,8.75,4,.27)
    for j in range(-8,9):
        x=j*.443
        cyl(iron,x,29.4,-1,.064,9.75+(16-x*x)**.5,9)
    for h in [1,6.6,8.73,11.07]:
        box(bronze,0,29.38,h,7.95,.21,.16)
    for m,r,d,y in [(stone,3.98,.53,29.41),(ivory,4.51,.16,29.24),(gray,4.67,.43,29.51)]:
        arch(m,0,y,8.75,r,r,d,.88,23 if d>.3 else 1,.012)
        for s in [-1,1]:
            box(m,s*(r+d/2),y,3.66,d,.88,10.18,.026)
    box(stone,0,29.5,13.76,width(30),1.24,.3,.041)
    bay=finish()

    start('Vault | engaged column and suspended corbel')
    box(gray,0,27.89,6.27,1.98,4.06,15.62,.064)
    for h,w,d in [(-.84,2.68,1.37),(.04,2.39,.41),(12.48,2.22,.26),
                  (12.81,2.48,.4),(13.18,2.74,.38),(13.43,2.91,.17)]:
        box(stone,0,25.85,h,w,w,d,.042)
    lathe(stone,0,25.21,.2,[(0,.96),(.32,1.02),(.52,.86),(.73,.79),
                            (11.22,.695),(11.43,.82),(11.55,.74)],100,.092)
    lathe(ivory,0,25.21,11.7,[(0,.75),(.11,.85),(.22,.77),(.58,1.03),
                              (.68,1.05),(.72,.86),(.86,1.08)],40)
    box(gray,0,26.38,15.52,1.35,2.18,4.62,.06)
    tablet(0,25.22,16.46,1.09,2.34)
    for z,w in [(14.14,1.58),(14.42,1.76),(14.62,1.87),(14.96,1.53),
                (17.72,1.57),(17.96,1.7),(18.18,1.77)]:
        box(stone,0,25.82,z,w,1.73,.206,.026)
    for s in [-1,1]:
        box(ivory,s*.55,25.06,16.38,.145,.29,2.41,.03)
    ring(bronze,0,24.76,16.55,.391,.465,.075)
    disc(gold,0,24.89,17,.132,.38)
    # Upper walls rise well above the field of view.
    box(gray,0,32.29,27.76,2.12,1.87,25.4,.056)
    lathe(stone,0,31.22,15.17,[(0,1.36),(.84,1.36),(1.12,1.2),(1.33,1.03),
                               (1.79,.89),(15.83,.78),(16.53,1.18)],112,.092)
    for z,r,h in [(16.23,1.33,.17),(16.78,1.06,.14),(30.85,.92,.16),(31.57,1.18,.2)]:
        cyl(ivory,0,31.22,z,r,h,48)
    box(stone,0,31.76,32.03,2.67,2.65,.59,.04)
    pier=finish()

    start('Vault | recessed limestone wall')
    box(gray,0,33.68,26.96,width(34.5),1.04,26.95,.03)
    tablet(0,33,24.22,9.75,16.49)
    for x in [-4.35,4.35]:
        tablet(x,32.62,24.41,.83,14.8)
    for z,h,d in [(31.89,.46,2.8),(32.42,.62,3.37),(33.1,.77,3.63),
                  (38.68,.54,2.97),(39.31,.7,3.42),(40.13,.97,4.02)]:
        box(stone,0,33.37,z,width(34),d,h,.052)
    for j in range(-4,5):
        box(gray,j*1.25,32.21,35.77,1.01,1.69,4.48,.07)
    wall=finish()

    start('Vault | radiating stone oculus')
    disc(dark,0,32.61,23.62,3.48,.32)
    for r,d,m in [(3.58,.17,gray),(3.35,.11,ivory),(3.12,.12,stone),
                  (2.7,.17,gray),(.98,.13,ivory),(.79,.083,gray),(.57,.12,stone)]:
        ring(m,0,32.31,23.62,r,r,d,72)
    for j in range(32):
        a=j*TAU/32
        line(stone,[(r*sin(a),32.29,23.62+r*cos(a)) for r in [1.07,2.65]],.087,8)
        disc(stone,2.91*sin(a),32.29,23.62+2.91*cos(a),.112,.18,12)
    disc(gray,0,32.24,23.62,.41,.31)
    oculus=finish()

    start('Vault | tall blind arcade')
    for x in [-1.83,1.83]:
        tablet(x,32.58,22.6,3.26,12.2)
        box(gray,x,32.33,22.55,.154,.16,8.88,.033)
        box(gray,x,32.33,24.71,1.88,.16,.162,.032)
    arch(stone,0,32.49,26.91,3.59,3.58,.36,.67,19,.018)
    blind=finish()

    def spot(name,location,target,watts,degrees):
        data=bpy.data.lights.new(name,'SPOT')
        data.energy=watts
        data.color=(.94,.97,1)
        data.spot_size=radians(degrees)
        data.spot_blend=.57
        data.shadow_soft_size=.078
        ob=put(data,name,location)
        ob.rotation_euler=(Vector(target)-Vector(location)).to_track_quat('-Z','Y').to_euler()

        return ob

    # Each sector has a different gap in the roof. Aim across the gallery,
    # catching the dust as well as the front edge of the balcony.
    for i,sec in enumerate('ABCDEF'):
        angle=radians(-120-60*i)
        start('Vault | '+sec)
        for j in [-1,0,1]:
            a=radians(j*20)
            instance(bay,theta=a)
            instance(wall,theta=a)
            instance(pier,theta=a+radians(10))
            if j:
                use_oculus=(i==1 or i==4) if j==1 else (i==2 or i==5)
                instance(oculus if use_oculus else blind,theta=a)
        instance(features[sec],0,-30,.17)
        if sec in 'ACF':
            chain(0,24.61,16.63,9.05,2.25 if sec=='A' else 1.3)
        if sec in 'AD':
            chain(0,24.66,16.61,9.05,1.82 if sec=='A' else 2)
        # Roots suspended from the inner lip of the parapet.
        rng=random.Random(1843+i)
        def vine(x,y,z,heading,length,r,depth):
            pts=[(x,y,z)]
            for j in range(8):
                heading+=rng.uniform(-.56,.56)
                x+=length*sin(heading)/8
                z-=length*cos(heading)/8
                y+=rng.uniform(-.052,.052)
                pts.append((x,y,z))
                if j in [1,4,6] and depth:
                    vine(x,y,z,heading+rng.uniform(-1.1,1.1),length*.45,r*.57,depth-1)
            line(root,pts,r,6)
        for x in (-4.34,4.34):
            if rng.random()<.28:
                continue
            for j in range(rng.randint(3,7)):
                vine(x+rng.uniform(-.53,.53),24.72,14.61,rng.uniform(-1,1),
                     rng.uniform(.6,3.1),rng.uniform(.021,.042),2)
        sign=1 if sec in 'AEF' else -1
        spot('Clerestory | '+sec,(-17*sign,15,34),(-6*sign,26,16),[1550,1950,1330,1780,2350,1470][i],34)
        spot('High slit | '+sec,(-13*sign,19,36),(-2*sign,32,21),620,23)
        light('Raking limestone',(-11*sign,16,24),(.95,.975,1),52,2.34,(0,26,16),radians(85))
        light('Under gallery',(8*sign,17,9),(1,.982,.93),21,5.3,(0,26,12),radians(85))
        light('Distant return',(12*sign,24,27),(.94,.98,1),18,2.36,(5*sign,32,20),radians(75))
        # Light paths passing above the eye. Limit the shafts to scattering
        # so that the footprint does not add a second stage light.
        for j in range(3):
            shaft=spot('Dust shaft '+sec,(-20*sign,24,30+j*.24),
                       ((-.5+j*2.87+[-1.6,2,1.4,-1.2,0,3.4][i])*sign,15,10),
                       [20100,10900,16700][j]*[.67,.87,.48,.62,1,.66][i],[7.5,3.1,4.6][j])
            shaft.visible_diffuse=shaft.visible_glossy=shaft.visible_transmission=False
            shaft.data.spot_blend=.69
        if sec in 'ACDF':
            light('Memorial edge',(-3.9*sign,26.8,24.4),(.99,.968,.92),
                  26 if sec in 'AC' else 12,1.14,(0,30,22.6),radians(57))
        group=finish()
        parts.group=land
        instance(group,theta=angle)

    mist=bpy.data.materials.new('Dry dust | scattered skylight')
    nt=mist.node_tree
    nt.nodes.remove(nt.nodes.get('Principled BSDF'))
    scatter=nt.nodes.new('ShaderNodeVolumeScatter')
    scatter.inputs['Color'].default_value=(.88,.93,1,1)
    scatter.inputs['Density'].default_value=.031
    scatter.inputs['Anisotropy'].default_value=.41
    nt.links.new(scatter.outputs[0],nt.nodes.get('Material Output').inputs['Volume'])
    start('Vault | suspended dust')
    box(mist,0,0,19,69,69,44)
    fog=finish()
    for obj in fog.objects:
        obj.display_type='WIRE'
    matte=material('Depth override',(.1,.1,.1),glow=.01)
    physical={}
    for sc in scenes:
        sec=sc.name[-1]
        calibrated=sc.camera
        physical[sec]=calibrated
        # A second lens on the same eye. Keep calibrated cameras untouched.
        cam=bpy.data.objects.new('Vault lens '+sec,bpy.data.cameras.new('Vault '+sec))
        cam.parent=calibrated.parent
        sc.collection.objects.link(cam)
        cam.rotation_euler=(calibrated.rotation_euler.to_matrix() @
                            Matrix.Rotation(radians(25.95),3,'X')).to_euler()
        cam.data.lens=33.5
        cam.data.sensor_fit='HORIZONTAL'
        cam.data.sensor_width=36
        sc.camera=cam
        sc.collection.children.link(fog)
        sc.cycles.volume_bounces=1
        sc.cycles.volume_step_rate=1.5
        sc.view_settings.look='AgX - High Contrast'
        sc.view_settings.exposure=.05
        weather(sc,False,fog,matte,ft_range=46)
        for n in sc.compositing_node_group.nodes:
            if n.label=='Airlight':
                n.inputs[7].default_value=(.055,.059,.066,1)
            elif n.label=='Distance haze':
                n.inputs[1].default_value=.22
    return fog,physical
