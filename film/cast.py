"""dress the other story people: python cast.py voss|rosa|crane [render]"""
import bpy,sys,math,bmesh,random
import numpy as np
sys.path.insert(0,'/home/user/bl')
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
who=sys.argv[1]
SRC={'mia':'ch/spring/spring/spring/spring.blend','voss':'ch/snow/Snow v4.3/snow_v4.3.blend','rosa':'ch/x/rain.blend','crane':'ch/snow/Snow v4.3/snow_v4.3.blend'}[who];CH={'mia':'CH-spring','voss':'CH-snow','rosa':'CH-rain','crane':'CH-snow'}[who]
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load('/home/user/bl/'+SRC,link=False) as (a,b):b.collections=[CH]
bpy.context.scene.collection.children.link(b.collections[0]);O=bpy.data.objects
from alley import mat
rig=next(o for o in O if o.name.startswith('RIG-') and o.type=='ARMATURE');bpy.context.view_layer.update();dep=bpy.context.evaluated_depsgraph_get()
for o in O:
    if o.name.startswith(('WGT','cs_')):o.hide_render=True
CL=bpy.data.collections.new(who+'-clothes');bpy.context.scene.collection.children.link(CL)
def cloth(n,c,rough=.85,weave=420,folds=.4,scale=(13,9,6),sheen=.1,var=.15):
    m=mat(n,c,rough,var,noise=9);t=m.node_tree;b=t.nodes['Principled BSDF'];N=t.nodes.new;tc=N('ShaderNodeTexCoord')
    w=N('ShaderNodeTexNoise');w.inputs['Scale'].default_value=weave;b1=N('ShaderNodeBump');b1.inputs['Strength'].default_value=.25;b1.inputs['Distance'].default_value=.002;t.links.new(tc.outputs['Object'],w.inputs['Vector']);t.links.new(w.outputs['Fac'],b1.inputs['Height'])
    mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=scale;mp.inputs['Rotation'].default_value=(.3,.5,.4);f=N('ShaderNodeTexNoise');f.inputs['Scale'].default_value=1;f.inputs['Detail'].default_value=2.5;f.inputs['Distortion'].default_value=1.1
    b2=N('ShaderNodeBump');b2.inputs['Strength'].default_value=folds;b2.inputs['Distance'].default_value=.03;t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],f.inputs['Vector']);t.links.new(f.outputs['Fac'],b2.inputs['Height']);t.links.new(b1.outputs['Normal'],b2.inputs['Normal']);t.links.new(b2.outputs['Normal'],b.inputs['Normal']);b.inputs['Sheen Weight'].default_value=sheen;return m
def tint(tree,sat=1,val=1,col=None,f=0,gamma=1,wr=0):
    """grade the colour going into every Principled node of a tree"""
    for b in [n for n in tree.nodes if n.type=='BSDF_PRINCIPLED']:
        for inp in('Base Color','Subsurface Radius'):
            s=b.inputs[inp]
            if inp!='Base Color':continue
            h=tree.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val;g=tree.nodes.new('ShaderNodeGamma');g.inputs[1].default_value=gamma
            if s.is_linked:tree.links.new(s.links[0].from_socket,g.inputs[0])
            else:g.inputs[0].default_value=s.default_value
            tree.links.new(g.outputs[0],h.inputs['Color']);out=h.outputs[0]
            if col:
                x=tree.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.inputs['Factor'].default_value=f;tree.links.new(out,x.inputs['A']);x.inputs['B'].default_value=(*col,1);out=x.outputs['Result']
            tree.links.new(out,s)
        if wr:
            tc=tree.nodes.new('ShaderNodeTexCoord');mp=tree.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(9,9,55);n=tree.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1.6;n.inputs['Detail'].default_value=3;n.inputs['Distortion'].default_value=.7
            bp=tree.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=wr;bp.inputs['Distance'].default_value=.006;s=b.inputs['Normal']
            if s.is_linked:tree.links.new(s.links[0].from_socket,bp.inputs['Normal'])
            tree.links.new(tc.outputs['Object'],mp.inputs[0]);tree.links.new(mp.outputs[0],n.inputs['Vector']);tree.links.new(n.outputs['Fac'],bp.inputs['Height']);tree.links.new(bp.outputs[0],s)
def hue(m,h=.5,sat=1,val=1,types=('BSDF_PRINCIPLED','BSDF_DIFFUSE','BSDF_HAIR','BSDF_HAIR_PRINCIPLED','BSDF_GLOSSY')):
    t=bpy.data.materials[m].node_tree
    for b in [n for n in t.nodes if n.type in types]:
        s=b.inputs.get('Base Color') or b.inputs.get('Color')
        x=t.nodes.new('ShaderNodeHueSaturation');x.inputs['Hue'].default_value=h;x.inputs['Saturation'].default_value=sat;x.inputs['Value'].default_value=val
        if s.is_linked:t.links.new(s.links[0].from_socket,x.inputs['Color'])
        else:x.inputs['Color'].default_value=s.default_value
        t.links.new(x.outputs[0],s)
def shell(src,name,keep,m,off,smooth=5,sub=2,thick=.006,mods=('ARMATURE',)):
    s=O[src];o=s.copy();o.data=s.data.copy();o.name=name;CL.objects.link(o)
    if o.data.shape_keys:o.shape_key_clear()
    o.animation_data_clear()
    for md in list(o.modifiers):
        if md.type not in mods:o.modifiers.remove(md)
    bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update();W=o.matrix_world
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep(W@v.co)],context='VERTS');n={v:v.normal.copy() for v in bm.verts}
    for v in bm.verts:v.co+=n[v]*off(W@v.co)
    for _ in range(smooth):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(o.data);bm.free();o.data.materials.clear();o.data.materials.append(m);o.hide_render=False
    for p in o.data.polygons:p.material_index=0;p.use_smooth=True
    c=o.modifiers.new('cs','CORRECTIVE_SMOOTH');c.iterations=6;c.use_only_smooth=False
    if thick:q=o.modifiers.new('so','SOLIDIFY');q.thickness=thick;q.offset=1
    q=o.modifiers.new('sub','SUBSURF');q.levels=1;q.render_levels=sub;return o
def hide(*N):
    for n in N:
        for o in O:
            if n in o.name:o.hide_render=True;o.hide_viewport=True
def mesh(n,V,F,m,bone,smooth=True,sub=2,thick=0,wt=None):
    me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.materials.append(m);o=O.new(n,me);CL.objects.link(o)
    for p in me.polygons:p.use_smooth=smooth
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    if wt:
        for i,v in enumerate(V):
            for b_,w in wt(v):
                (o.vertex_groups.get(b_) or o.vertex_groups.new(name=b_)).add([i],w,'REPLACE')
    else:o.vertex_groups.new(name=bone).add(list(range(len(V))),1,'REPLACE')
    a=o.modifiers.new('Armature','ARMATURE');a.object=rig;o.parent=rig
    if thick:s=o.modifiers.new('s','SOLIDIFY');s.thickness=thick;s.offset=0
    if sub:s=o.modifiers.new('sub','SUBSURF');s.levels=1;s.render_levels=sub
    return o
def rings(n,R,m,bone,close=False,seg=36,**k):
    V=[];F=[]
    for f in R:
        for i in range(seg):V.append(f(i*math.tau/seg))
    for j in range(len(R)-1):
        for i in range(seg):q=(i+1)%seg;F.append((j*seg+i,j*seg+q,(j+1)*seg+q,(j+1)*seg+i))
    if close:F.append(tuple((len(R)-1)*seg+i for i in range(seg)))
    return mesh(n,V,F,m,bone,**k)
def bvh(*N):
    V=[];F=[]
    for n in N:
        o=O[n];W=o.matrix_world;k=len(V);V+=[W@v.co for v in o.data.vertices];F+=[tuple(i+k for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(V,F)
def tubem(n,P,r,m,bone,k=8,**kw):
    P=[Vector(p) for p in P];V=[];F=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();a=d.cross(Vector((0,0,1)));a=a.normalized() if a.length>.05 else Vector((1,0,0));b=d.cross(a);rr=r(i/(len(P)-1)) if callable(r) else r
        for j in range(k):q=j*math.tau/k;V.append(p+a*rr*math.cos(q)+b*rr*math.sin(q))
    for i in range(len(P)-1):
        for j in range(k):F.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    F+=[tuple(range(k))[::-1],tuple((len(P)-1)*k+j for j in range(k))];return mesh(n,V,F,m,bone,**kw)
D=[b.name for b in rig.data.bones if b.name.startswith('DEF')]
exec(open(f'/home/user/bl/c_{who}.py').read())
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=f'/home/user/bl/chr_{who}.blend',compress=False)
if len(sys.argv)>2:
    r=rig.pose.bones
    if sys.argv[2]=='bones':print('Z',[(n,[round(x,2) for x in rig.data.bones[n].head_local]) for n in D if any(k in n for k in('Spine','Head','Neck','Hips','Thigh','Chest'))]);print('Z',[b.name for b in r if b.name.startswith(('IK','FK','MSTR','ACT','TGT','Prop','ROOT','root'))][:170])
    print('W',[b.name for b in r if any(k in b.name for k in('Wrist','Hand','Foot')) and not b.name.startswith(('DEF','STR','ORG','DSP','PAR','CON'))]);print('W',[(b.name,k,b[k]) for b in r if b.name.startswith('Prop') for k in b.keys() if isinstance(b[k],(int,float))][:60])
    from act import Rig
    WR={'mia':'hand_ik_ctrl','voss':'IK-Wrist','rosa':'IK-Hand','crane':'IK-Wrist'}[who];R=Rig(rig.name,{'L':(WR+'.L',(1,0,0),(0,0,-1)),'R':(WR+'.R',(-1,0,0),(0,0,-1))} if who!='mia' else {'L':('hand_ik_ctrl_L',(.8,0,-.55),(-.55,0,-.8)),'R':('hand_ik_ctrl_R',(-.8,0,-.55),(.55,0,-.8))},'master' if who=='mia' else None)
    zz=rig.data.bones[R.n['L'][0]].head_local
    for s,g in(('L',1),('R',-1)):R.hand(s,(g*(.27 if who!='voss' else .30),-.06,zz.z*.56),(0,-.15,-1),(-g,0,0))
    s=bpy.context.scene
    def L(loc,col,e,sz):
        l=bpy.data.lights.new('k','AREA');l.energy=e;l.color=col;l.size=sz;o=O.new('k',l);o.location=loc;s.collection.objects.link(o);o.rotation_euler=(Vector((0,0,1.2))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    L((1.5,-2.5,2.6),(1,.85,.7),130,1);L((-2.2,-1.2,1.8),(.6,.7,1),45,2);L((-1,2,2.6),(.7,.8,1),130,1);w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.06,.07,.1,1)
    s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.cycles.max_bounces=3;s.render.use_simplify=True;s.render.simplify_subdivision_render=1;s.render.simplify_child_particles_render=.5;s.render.resolution_x=400;s.render.resolution_y=600;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    if hasattr(s.render.image_settings,'media_type'):s.render.image_settings.media_type='IMAGE'
    s.render.image_settings.file_format='JPEG';c=bpy.data.cameras.new('c');co=O.new('c',c);s.collection.objects.link(co);s.camera=co;c.sensor_fit='VERTICAL';c.sensor_height=36;hz=1.62 if who!='mia' else 1.22
    for n,loc,t,lens in(('full',(1.0,-4.2,1.3),(0,0,.95),75),('face',(.35,-1.9,hz),(0,0,hz-.10),100)):
        co.location=loc;co.rotation_euler=(Vector(t)-Vector(loc)).to_track_quat('-Z','Y').to_euler();c.lens=lens;s.render.filepath=f'/home/user/bl/out_{who}_{n}.jpg';bpy.ops.render.render(write_still=True)
