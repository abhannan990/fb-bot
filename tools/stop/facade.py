# Assemble Poly Haven modular_urban_apartments_facade (CC0) kit into townhouse fronts.
import bpy,math,random
import os
KIT=os.environ.get('PHA','/home/user/ph/a/')+'modular_urban_apartments_facade/modular_urban_apartments_facade.gltf'
P={}
def load():
    if P:return
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=KIT)
    for o in [o for o in bpy.data.objects if o not in before]:
        if o.type=='MESH':
            P[o.name]=o;o.hide_render=True;o.hide_viewport=True
        else:o.hide_render=True
def put(name,col,mw,z,tint=None):
    s=P[name];o=s.copy();o.parent=None;o.hide_render=False;o.hide_viewport=False
    bpy.context.scene.collection.objects.link(o)
    import mathutils
    o.matrix_world=mw@mathutils.Matrix.Translation((0,0,z))@mathutils.Matrix.Diagonal((1,1,1,1))
    if tint:
        o.data=o.data.copy()
        for i,m in enumerate(o.data.materials):
            if m and tint.get(m.name):o.data.materials[i]=tint[m.name]
    return o
def tinted(base,col):
    m=base.copy();m.name=base.name+'_t';nt=m.node_tree;b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0];src=b.inputs['Base Color']
    if src.links:
        mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs['Factor'].default_value=1
        nt.links.new(src.links[0].from_socket,mx.inputs['A']);mx.inputs['B'].default_value=col;nt.links.new(mx.outputs['Result'],src)
    return m
UP={'large':'centered_large','small':'centered_small','double':'centered_double'}
def building(x0,y0,nbays,floors,kinds=None,tintcol=None,rot=-math.pi/2):
    """front faces -x when rot=-pi/2; bays run along -y from y0... returns width"""
    import mathutils
    load();kinds=kinds or random.choice(['large','small','double'])
    tint=None
    if tintcol:
        tint={}
        for o in P.values():
            for m in o.data.materials:
                if m and m.name not in tint:
                    if m.name.endswith('plaster'):tint[m.name]=tinted(m,tintcol[0])
                    elif m.name.endswith('trim_01') or m.name.endswith('trim_02') or m.name.endswith('objects'):tint[m.name]=tinted(m,tintcol[1])
    R=mathutils.Matrix.Rotation(rot,4,'Z')
    door=random.randrange(nbays)
    for b in range(nbays):
        mw=mathutils.Matrix.Translation((x0,y0,0))@R@mathutils.Matrix.Translation((b*3.0,0,0))
        g=UP[kinds]
        if b==door:put('wall_door_centered_small_01',None,mw,0,tint);put('door_centered_small_01',None,mw,0,tint);put('dado_door_centered_small_01',None,mw,0)
        else:put(f'wall_window_{g}_01',None,mw,0,tint);put(f'window_{g}_01',None,mw,0,tint);put('dado_standard_standard_01',None,mw,0,tint)
        put('base_standard_01',None,mw,0,tint)
        for f in range(1,floors):
            k='02' if f<floors-1 else '03'
            put(f'wall_window_{g}_{k}',None,mw,3*f,tint);put(f'window_{g}_{k}',None,mw,3*f,tint)
        put('cornice_standard_standard_01',None,mw,3*floors,tint);put('crown_standard_standard_01',None,mw,3*floors,tint)
    return nbays*3.0
