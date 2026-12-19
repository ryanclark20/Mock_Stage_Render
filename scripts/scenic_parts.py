"""Shared modeling operations in local feet for the theater studies."""
import bpy
from pathlib import Path
from collections import defaultdict
from math import sin, cos, pi
from mathutils import Vector

TAU=2*pi
FT=.3048
house=bpy.context.scene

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


serif = None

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


def contact_shadows(materials,distance,strength):
    """Modulate diffuse reflectance near joints. Distance is in local feet."""
    for m in materials:
        nodes,link=m.node_tree.nodes,m.node_tree.links.new
        base=nodes.get('Principled BSDF').inputs['Base Color']
        ao=nodes.new('ShaderNodeAmbientOcclusion')
        ao.label='Contact shadow | scene geometry'
        ao.location=(-390,880)
        ao.samples=3
        ao.inputs['Distance'].default_value=distance*FT
        mult=nodes.new('ShaderNodeMixRGB')
        mult.location=(-168,716)
        mult.label='Occlusion strength'
        mult.blend_type='MULTIPLY'
        mult.inputs[0].default_value=strength
        if base.is_linked:
            link(base.links[0].from_socket,mult.inputs[1])
        else:
            mult.inputs[1].default_value=base.default_value
        link(ao.outputs['AO'],mult.inputs[2])
        link(mult.outputs[0],base)


def light(name,pos,color,energy,size,target=None,spread=pi):
    lamp = bpy.data.lights.new(name,'AREA' if target else 'POINT')
    lamp.energy,lamp.color = energy,color
    ob = put(lamp,name,pos)
    if target:
        lamp.shape,lamp.size = 'DISK',size*FT
        lamp.spread=spread
        ob.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    else:
        lamp.shadow_soft_size = size*FT


def letters(body,x,y,z,size,mat):
    global serif
    font = Path("C:/Windows/Fonts/timesbd.ttf")
    if serif is None and font.exists():
        serif = bpy.data.fonts.load(str(font))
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
