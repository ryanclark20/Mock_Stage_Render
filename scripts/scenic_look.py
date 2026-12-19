"""Surface and aerial perspective utilities for the scenic models.

Shader coordinates are object-local feet. World distances use meters.
"""
import bpy
from scenic_parts import material, FT


def build(tree):
    def node(kind,x,y,name):
        n=tree.nodes.new('ShaderNode'+kind)
        n.location=(x,y)
        n.label=name
        return n

    def feed(socket,value):
        if hasattr(value,'is_output'):
            tree.links.new(value,socket)
        else:
            socket.default_value=value

    def calc(op,a,b,x,y,name):
        n=node('Math',x,y,name)
        n.operation=op
        feed(n.inputs[0],a)
        feed(n.inputs[1],b)
        return n.outputs[0]

    def noise(pos,scale,detail,x,y,name):
        n=node('TexNoise',x,y,name)
        n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.69
        feed(n.inputs[0],pos)
        return n.outputs[0]

    def ramp(signal,values,x,y,name):
        n=node('ValToRGB',x,y,name)
        for k,(p,c) in enumerate(values):
            e=n.color_ramp.elements[k] if k<2 else n.color_ramp.elements.new(p)
            e.position=p
            e.color=(*((c,c,c) if isinstance(c,(float,int)) else c),1)
        feed(n.inputs[0],signal)
        return n.outputs[0]

    def tint(a,b,amount,x,y,name,blend='MULTIPLY'):
        n=node('MixRGB',x,y,name)
        n.blend_type=blend
        for i,v in enumerate([amount,a,b]):
            feed(n.inputs[i],v)
        return n.outputs[0]

    def relief(source,x,y,scale,strength,label,normal=None):
        n=node('Bump',x,y,label)
        n.inputs['Distance'].default_value=scale
        n.inputs['Strength'].default_value=strength
        feed(n.inputs['Height'],source)
        if normal is not None:
            feed(n.inputs['Normal'],normal)
        return n.outputs[0]
    return node,feed,calc,noise,ramp,tint,relief


def masonry(name,col,tile=False,paving=False):
    """Three frequencies of weathering over a bonded brick or stone height map."""
    m=material(name,col)
    nt=m.node_tree
    node,feed,calc,noise,ramp,tint,relief=build(nt)
    bs=nt.nodes.get('Principled BSDF')
    uv=node('TexCoord',-2370,260,'Feet').outputs['Object']
    sep=node('SeparateXYZ',-2140,680,'Facade axes')
    feed(sep.inputs[0],uv)
    x,y,z=sep.outputs
    # Carry the courses around returns. X+Y advances a foot on either wall.
    u=calc('ADD',x,y,-1910,730,'Continuous bond') if not paving else x
    v=y if paving else z
    eros=noise(uv,3.6,5,-2120,155,'Eroded arrises')
    warp=calc('MULTIPLY',eros,.15 if paving else .058,-1880,176,'Uneven joints')
    coords=node('CombineXYZ',-1440,640,'Courses')
    feed(coords.inputs[0],calc('ADD',u,warp,-1650,738,'Drift'))
    feed(coords.inputs[1],calc('ADD',v,warp,-1650,523,'Settlement'))
    b=node('TexBrick',-1230,604,'Stone setts' if paving else 'Running bond')
    feed(b.inputs[0],coords.outputs[0])
    b.inputs['Color1'].default_value=(*col,1)
    b.inputs['Color2'].default_value=(*(c*.39 for c in col),1)
    b.inputs['Mortar'].default_value=(.021,.018,.016,1) if paving or tile else (.268,.223,.18,1)
    b.inputs['Scale'].default_value=1
    b.inputs['Mortar Size'].default_value=.043 if paving else .018
    b.inputs['Mortar Smooth'].default_value=.97
    b.inputs['Brick Width'].default_value=1.04 if paving else (.625 if tile else .81)
    b.inputs['Row Height'].default_value=.55 if paving else (.373 if tile else .279)
    rain=node('VectorMath',-2100,-190,'Runoff')
    rain.operation='MULTIPLY'
    feed(rain.inputs[0],uv)
    rain.inputs[1].default_value=(1.32,1.32,.143)
    stains=noise(rain.outputs[0],1.25,6,-1870,-188,'Rain traces')
    mineral=noise(uv,.26,6,-1880,-552,'Oxidation')
    grit=noise(uv,22,4,-1640,-750,'Clay and sand')
    values=ramp(mineral,[(.265,.22),(.46,.67),(.65,1.23)],-1400,-250,'Patina')
    streaks=ramp(stains,[(.285,.21),(.505,.83),(.69,1.05)],-1410,104,'Soot')
    tone=tint(values,streaks,.32 if paving or tile else .68,-970,144,'Weather')
    face=tint(b.outputs[0],tone,.9,-749,594,'Weathered albedo')
    detail=ramp(grit,[(.35,.44),(.63,1.28)],-1020,-211,'Grit')
    color=tint(face,detail,.55,-494,477,'Broken surfaces')
    feed(bs.inputs[0],color)
    joints=calc('SUBTRACT',1,b.outputs['Fac'],-751,56,'Recessed mortar')
    rough=ramp(mineral,[(.34,.12),(.56,.35),(.71,.63)] if paving else
               [(.32,.43),(.66,.86)],-426,-642,'Dampness')
    feed(bs.inputs['Roughness'],rough)
    micro=relief(grit,-942,-519,.0024,.37,'Aggregate')
    dents=relief(eros,-681,-294,.009,.41,'Chips',micro)
    bump=relief(joints,-402,-96,.027 if paving else .009,.79,'Masonry relief',dents)
    feed(bs.inputs['Normal'],bump)
    return m


def window_light(mats):
    """Soften the square edges of the hearth using gradients and hints of drapery."""
    for i,m in enumerate(mats[:3]):
        nt=m.node_tree
        node,feed,calc,noise,ramp,tint,relief=build(nt)
        emit=nt.nodes.get('Emission')
        if emit is None:
            continue
        uv=node('TexCoord',-1700,840,'Individual casements').outputs['UV']
        split=node('SeparateXYZ',-1490,830,'Pane')
        feed(split.inputs[0],uv)
        x,y,_=split.outputs
        a=calc('SUBTRACT',x,.38+i*.097,-1250,790,'Fire position')
        b=calc('SUBTRACT',y,.36,-1250,550,'Hearth height')
        dx=calc('MULTIPLY',a,a,-1050,800,'Lintel')
        dy=calc('MULTIPLY',b,b,-1050,565,'Jamb')
        radius=calc('ADD',dx,dy,-850,687,'Falloff')
        grad=ramp(radius,[(0,1.81),(.12,1.03),(.27,.31),(.45,.064)],-602,800,'Glow')
        scale=node('VectorMath',-1230,1200,'Folds')
        scale.operation='MULTIPLY'
        feed(scale.inputs[0],uv)
        scale.inputs[1].default_value=(15,1.15,1)
        fold=noise(scale.outputs[0],1,3,-1020,1300,'Muslin')
        shear=ramp(fold,[(.36,.15),(.69,1.04)],-795,1225,'Weave')
        value=tint(grad,shear,.53,-332,1090,'Curtains')
        color=tint(emit.inputs[0].links[0].from_socket,value,1,-95,642,'Lit glass')
        feed(emit.inputs[0],color)


def pane_uvs(group,mats):
    """Unwrap every glass box separately, even in batched meshes."""
    for obj in group.objects:
        if obj.type!='MESH' or obj.data.materials[0] not in mats:
            continue
        mesh=obj.data
        layer=mesh.uv_layers.new(name='Pane')
        for p in mesh.polygons:
            if len(p.loop_indices)==4:
                for i,uv in zip(p.loop_indices,[(0,0),(1,0),(1,1),(0,1)]):
                    layer.data[i].uv=uv


def weather(sc,day,fog,matte,ft_range=250):
    """Normalize linear Cycles camera depth, independent of volume samples."""
    # A separate, unlit geometry pass keeps stochastic fog samples out of Z.
    plane=sc.view_layers.new('Solid depth')
    plane.layer_collection.children[fog.name].exclude=True
    plane.material_override=matte
    plane.samples=1
    plane.use_pass_z=True
    plane.update_render_passes()
    nt=sc.compositing_node_group
    src=next(n for n in nt.nodes if n.type=='R_LAYERS')
    glare=next(n for n in nt.nodes if n.type=='GLARE')
    src.location=(-1280,170)
    node,feed,calc,_,_,_,_=build(nt)
    geom=nt.nodes.new('CompositorNodeRLayers')
    geom.scene=sc
    geom.layer=plane.name
    geom.location=(-1290,-250)
    z=calc('DIVIDE',geom.outputs['Depth'],ft_range*FT,-1060,0,'Normalize Z')
    z.node.use_clamp=True
    # Aerial perspective increases along the streets, leaving foreground detail.
    falloff=calc('POWER',z,2.55,-847,-3,'Depth falloff')
    factor=calc('MULTIPLY',falloff,.229 if day else .406,-629,-3,'Distance haze')
    blend=node('Mix',-346,245,'Airlight')
    blend.data_type='RGBA'
    feed(blend.inputs[0],factor)
    feed(blend.inputs[6],src.outputs['Image'])
    blend.inputs[7].default_value=(.79,.889,.96,1) if day else (.084,.127,.184,1)
    feed(glare.inputs['Image'],blend.outputs[2])
    dest=nt.nodes.new('CompositorNodeOutputFile')
    dest.location=(-806,-320)
    dest.directory='//depth/'
    dest.file_name=''
    dest.label='Camera Z | near black to far white'
    dest.format.media_type='IMAGE'
    dest.format.file_format='PNG'
    dest.format.color_mode='BW'
    dest.format.color_depth='16'
    dest.save_as_render=False
    item=dest.file_output_items.new('FLOAT',sc.name[-1])
    item.save_as_render=False
    feed(dest.inputs[0],z)
    return dest
