import bpy,math,mathutils,sys
V=mathutils.Vector
bpy.ops.wm.open_mainfile(filepath=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'base.blend'))
S=bpy.context.scene;D=bpy.data
S.render.engine='CYCLES';S.cycles.use_denoising=True;S.cycles.max_bounces=5;pass
S.render.use_persistent_data=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
W=D.worlds.new('w');S.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
C=D.cameras.new('c');C.clip_start=.02;CO=D.objects.new('cam',C);S.collection.objects.link(CO);S.camera=CO
def cam(a,b,lens=24,roll=0):
    CO.location=a;q=(V(b)-V(a)).to_track_quat('-Z','Y');CO.rotation_euler=(q.to_matrix()@mathutils.Matrix.Rotation(math.radians(roll),3,'Z')).to_euler();C.lens=lens
def light(name,kind,loc,to,col,e,size=.1,sy=None):
    l=D.lights.new(name,kind);l.color=col;l.energy=e
    if kind=='AREA':
        l.size=size
        if sy: l.shape='RECTANGLE';l.size_y=sy
    else: l.shadow_soft_size=size
    o=D.objects.new(name,l);o.location=loc
    if to: o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
    S.collection.objects.link(o);return o
LID=D.objects['LID']
def lid(deg): LID.rotation_euler=(math.radians(deg),0,0)
A=D.objects['LOADER'];top=A
while top.parent: top=top.parent
for o in D.objects:
    if o.parent==A and o.type=='MESH' and o.name!='Object_13.001': o.hide_render=True
K=1.76/91
def loader(x,y,z,rot=0):
    top.scale=(K,)*3 if top.get('s0') is None else top.scale;top.location=(x,y,z);top.rotation_mode='XYZ';top.rotation_euler=(top.rotation_euler[0],0,math.radians(rot))
T={}
for s in('Left','Right'):
    e=D.objects.new('T'+s,None);S.collection.objects.link(e);T[s]=e
    p=D.objects.new('P'+s,None);S.collection.objects.link(p);T[s+'P']=p
    pb=[b for b in A.pose.bones if s+'ForeArm' in b.name][0]
    c=pb.constraints.new('IK');c.target=e;c.chain_count=2
def bone(k): return [b for b in A.pose.bones if k in b.name][0]
def rotb(k,ax,deg):
    b=bone(k);b.rotation_mode='QUATERNION';b.rotation_quaternion=b.rotation_quaternion@mathutils.Quaternion(ax,math.radians(deg))
def render(path,w=960,h=540,spp=24):
    S.render.resolution_x=w;S.render.resolution_y=h;S.cycles.samples=spp;S.render.filepath=path;bpy.ops.render.render(write_still=True)
# ---- loader dressing: black jacket, skin kept on head/hands, short hair, headset
body=D.objects['Object_13.001'];me=body.data
vg={g.index:g.name for g in body.vertex_groups}
def cls(v):
    if not v.groups: return 'b'
    n=vg[max(v.groups,key=lambda g:g.weight).group]
    return 'h' if 'Head' in n else 'n' if 'Hand' in n else 'b'
vc=[cls(v) for v in me.vertices]
base=me.materials[0]
def variant(name,mul,sat):
    m=base.copy();m.name=name;t=m.node_tree;b=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0]
    l=b.inputs['Base Color'].links
    if l:
        src=l[0].from_socket;hs=t.nodes.new('ShaderNodeHueSaturation');hs.inputs['Saturation'].default_value=sat;hs.inputs['Value'].default_value=mul;t.links.new(src,hs.inputs['Color']);t.links.new(hs.outputs[0],b.inputs['Base Color'])
    return m
def grime(m):
    t=m.node_tree;b=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'][0];src=b.inputs['Base Color'].links[0].from_socket
    tc=t.nodes.new('ShaderNodeTexCoord');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=60;n.inputs['Detail'].default_value=9;n.inputs['Roughness'].default_value=.7;t.links.new(tc.outputs['UV'],n.inputs['Vector'])
    r=t.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.38;r.color_ramp.elements[1].position=.66;r.color_ramp.elements[0].color=(.30,.24,.20,1);r.color_ramp.elements[1].color=(.72,.66,.6,1);t.links.new(n.outputs['Fac'],r.inputs[0])
    x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;t.links.new(src,x.inputs[6]);t.links.new(r.outputs[0],x.inputs[7]);t.links.new(x.outputs[2],b.inputs['Base Color'])
jm=variant('jacket',.22,.3);sm=variant('skin',.8,.9);grime(sm)
hair=D.materials.new('hair');hair.use_nodes=True;hb=hair.node_tree.nodes['Principled BSDF'];hb.inputs['Base Color'].default_value=(.03,.02,.013,1);hb.inputs['Roughness'].default_value=.75
me.materials.clear()
for m in (jm,sm,hair): me.materials.append(m)
hz=[me.vertices[i].co for i,c in enumerate(vc) if c=='h']
lo=[min(p[k] for p in hz) for k in range(3)];hi=[max(p[k] for p in hz) for k in range(3)]
print('HEAD',lo,hi)
for p in me.polygons:
    c=[vc[i] for i in p.vertices]
    if c.count('h')>=2:
        q=sum((me.vertices[i].co for i in p.vertices),V())/len(p.vertices)
        p.material_index=2 if (q.z>86.6+.35*max(0,-q.y-3) and q.y>-5.6) or (q.y>-.6 and q.z>81.5) else 1
    elif c.count('n')>=2: p.material_index=1
    else: p.material_index=0

# wool toque (tube scarf-cap worn by German crews in winter): copy of the head skin without the face
tq=body.copy();tq.data=body.data.copy();S.collection.objects.link(tq)
import bmesh
bm=bmesh.new();bm.from_mesh(tq.data);dl=[]
bz=[v.co.copy() for v in bm.verts]
for f in bm.faces:
    q=f.calc_center_median();hc=sum(vc[v.index]=='h' for v in f.verts)>=2
    face=q.y<-2.9 and 78.3<q.z<86.9-.12*q.x*q.x*.4 and abs(q.x)<3.7
    if not hc or face: dl.append(f)
bmesh.ops.delete(bm,geom=dl,context='FACES')
bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True)
for _ in range(6): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.normal_update()
for v in bm.verts: v.co+=v.normal*(.55 if not v.is_boundary else .35)
bm.to_mesh(tq.data);bm.free()
wool=D.materials.new('wool');wool.use_nodes=True;wt=wool.node_tree;wb=wt.nodes['Principled BSDF'];wb.inputs['Base Color'].default_value=(.055,.057,.055,1);wb.inputs['Roughness'].default_value=.95
tc=wt.nodes.new('ShaderNodeTexCoord');wv=wt.nodes.new('ShaderNodeTexWave');wv.inputs['Scale'].default_value=130;wv.inputs['Distortion'].default_value=2;wt.links.new(tc.outputs['UV'],wv.inputs['Vector']);bp=wt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.4;bp.inputs['Distance'].default_value=.002;wt.links.new(wv.outputs['Fac'],bp.inputs['Height']);wt.links.new(bp.outputs[0],wb.inputs['Normal'])
tq.data.materials.clear();tq.data.materials.append(wool)
for p in tq.data.polygons: p.material_index=0;p.use_smooth=True
so=tq.modifiers.new('so','SOLIDIFY');so.thickness=.45;so.offset=1
bpy.context.view_layer.objects.active=tq
while tq.modifiers[0].name!='so': bpy.ops.object.modifier_move_up(modifier='so')
