import bpy,sys,math,bmesh
import numpy as np
sys.path.insert(0,'/home/user/bl')
bpy.ops.wm.open_mainfile(filepath='/home/user/bl/scene.blend',use_scripts=False,load_ui=False)
from alley import mat
rig=bpy.data.objects['RIG-rain']; O=bpy.data.objects
navy=mat('PNAVY',(.009,.018,.052),.78,.18,noise=22); dnavy=mat('PDARK',(.012,.018,.045),.6,.1,noise=20); blk=mat('PBLK',(.012,.012,.016),.32); gold=mat('PGOLD',(.85,.55,.16),.25,metal=1); shirt=mat('PSHIRT',(.32,.46,.72),.8,.1,noise=20)
# cloth weave bump
for m in(navy,dnavy,shirt):
    t=m.node_tree;b=t.nodes['Principled BSDF'];w=t.nodes.new('ShaderNodeTexNoise');w.inputs['Scale'].default_value=420;bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.25;bp.inputs['Distance'].default_value=.002
    tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],w.inputs['Vector']);t.links.new(w.outputs['Fac'],bp.inputs['Height']);t.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    b.inputs['Sheen Weight'].default_value=.06
# cloth folds: stretched noise ridges
def folds(m,sc,st,dist):
    t=m.node_tree;b=t.nodes['Principled BSDF'];old=b.inputs['Normal'].links[0].from_socket
    tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=sc;mp.inputs['Rotation'].default_value=(.3,.5,.4)
    n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=2.5;n.inputs['Distortion'].default_value=1.1
    bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=st;bp.inputs['Distance'].default_value=dist
    t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],n.inputs['Vector']);t.links.new(n.outputs['Fac'],bp.inputs['Height']);t.links.new(old,bp.inputs['Normal']);t.links.new(bp.outputs['Normal'],b.inputs['Normal'])
import copy
capm=navy.copy();folds(navy,(13,9,6),.42,.03);folds(dnavy,(11,9,5),.4,.03)
def mk(src,name,keep,m,off,mods):
    s=O[src];o=s.copy();o.data=s.data.copy();o.name=name
    for c in s.users_collection:c.objects.link(o)
    for md in list(o.modifiers):
        if md.type not in mods:o.modifiers.remove(md)
    bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update()
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep(o.matrix_world@v.co)],context='VERTS')
    for v in bm.verts: v.tag=False
    n={v:v.normal.copy() for v in bm.verts}
    for v in bm.verts: v.co+=n[v]*off(o.matrix_world@v.co)
    for _ in range(5): bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(o.data);bm.free();o.data.materials.clear();o.data.materials.append(m)
    for p in o.data.polygons:p.material_index=0
    return o
def jo(p):
    x=abs(p.x)
    if x>.22: return .020+.012*max(0,min(1,(x-.36)/.14))+.004*math.sin(x*90)*math.sin(p.y*60+1)   # sleeve with soft wrinkles
    return .026+.010*max(0,(1.0-p.z)/.2)
j=mk('GEO-rain-body','GEO-uniform',lambda p:p.z>.92 and abs(p.x)<.515 and not(p.z>1.262 and math.hypot(p.x,(p.y+.012))<.060),navy,jo,('ARMATURE',))
cs=j.modifiers.new('cs','CORRECTIVE_SMOOTH');cs.iterations=6;cs.use_only_smooth=False
so=j.modifiers.new('so','SOLIDIFY');so.thickness=.007;so.offset=1
sb=j.modifiers.new('sub','SUBSURF');sb.levels=1;sb.render_levels=2
for n in('GEO-rain-top','GEO-rain-scarf','GEO-rain-hair_ponytail','GEO-rain-hairband','GEO-rain-hair_strand'):O[n].hide_render=True;O[n].hide_viewport=True
def swap(ob,m):
    for i in range(len(O[ob].material_slots)):O[ob].material_slots[i].material=m
swap('GEO-rain-jeans',dnavy);swap('GEO-rain-shoes',blk)
def rig_to(o,bone):
    g=o.vertex_groups.new(name=bone);g.add(list(range(len(o.data.vertices))),1,'REPLACE');a=o.modifiers.new('Armature','ARMATURE');a.object=rig;o.parent=rig;return o
def mesh(n,V,F,m,bone,smooth=True,sub=2,thick=0):
    me=bpy.data.meshes.new(n);me.from_pydata(V,[],F);me.materials.append(m);o=O.new(n,me);bpy.data.collections['rain-clothes'].objects.link(o)
    for p in me.polygons:p.use_smooth=smooth
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free()
    rig_to(o,bone)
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
# surface lookup on jacket front
dg=None
from mathutils.bvhtree import BVHTree
from mathutils import Vector
bm=bmesh.new();bm.from_mesh(j.data);bm.transform(j.matrix_world);bv=BVHTree.FromBMesh(bm)
def front(x,z,d=.008):
    h=bv.ray_cast(Vector((x,-1,z)),Vector((0,1,0)));return (x,(h[0].y if h[0] else -.1)-d,z)
# collar + tie + shirt vee
def E(rx,ry,cy,z,tilt=0):return lambda a:(rx*math.sin(a),cy-ry*math.cos(a),z+tilt*math.cos(a))
rings('white',[E(.054,.058,-.008,1.290,-.018),E(.053,.057,-.008,1.332,-.020),E(.058,.062,-.008,1.332,-.020),E(.060,.064,-.008,1.290,-.018)],shirt,'DEF-Neck1' if 'DEF-Neck1' in rig.data.bones else 'DEF-Spine3',sub=2,seg=48)
rings('col',[E(.150,.120,-.004,1.262,-.050),E(.126,.116,-.006,1.296,-.046),E(.092,.096,-.008,1.312,-.034),E(.069,.074,-.008,1.304,-.024),E(.064,.069,-.008,1.324,-.021),E(.060,.065,-.008,1.325,-.021)],navy,'DEF-Spine3',thick=.006,sub=2,seg=48)
def disk(n,x,z,r,m,bone,d=.012,star=False):
    c=front(x,z,d);V=[(x,c[1]-r*.35,z)];k=20
    for i in range(k):
        a=i*math.tau/k;rr=r*(1 if not star else (1.0,.8,.62,.8)[i%4]);V.append((x+rr*math.sin(a),c[1],z+rr*math.cos(a)*(1.15 if star else 1)))
    return mesh(n,V,[(0,1+i,1+(i+1)%k) for i in range(k)],m,bone,sub=0 if star else 1,smooth=not star)
for z in(1.17,1.11,1.05,.99):disk('btn',0,z,.0085,gold,'DEF-Spine2')
disk('badge',.082,1.165,.027,gold,'DEF-Spine3',.014,True)
for s in(-1,1):   # pocket flaps + epaulettes
    x0=.082*s;V=[front(x0+dx,z,.010) for z,dxs in((1.128 if s>0 else 1.15,(-.032,0,.032)),(1.105 if s>0 else 1.125,(-.032,0,.032))) for dx in dxs]
    V[4]=(V[4][0],V[4][1],V[4][2]-.010);mesh('flap',V,[(0,1,4,3),(1,2,5,4)],dnavy,'DEF-Spine3',sub=0,thick=.006,smooth=False)
# belt
def B(z,g):return lambda a:((.135+g)*math.sin(a),-.022-(.100+g)*math.cos(a),z)
def bel(z,g):
    def f(a):
        d=Vector((math.sin(a),-math.cos(a),0));h=bv.ray_cast(Vector((0,-.02,z))+d*.5,-d);p=h[0]+d*g if h[0] else Vector((0,-.02,z))+d*.14;return tuple(p)
    return f
rings('belt',[bel(.915,.004),bel(.915,.016),bel(.955,.016),bel(.955,.004)],blk,'DEF-Spine1',seg=48,sub=1)
pep=lambda z,g:(lambda a:((.146+g+.004*math.sin(a*8))*math.sin(a),-.022-(.108+g+.004*math.sin(a*8))*math.cos(a),z))
rings('peplum',[pep(.945,-.012),pep(.92,.0),pep(.87,.018),pep(.815,.030),pep(.790,.033)],navy,'DEF-Spine1',thick=.007,sub=2,seg=64)
c=front(0,.935,.024);mesh('buck',[(x*.028,c[1]-.0,.935+z*.026) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],gold,'DEF-Spine1',sub=0,thick=.008,smooth=False)
# cap: band, flared crown, visor, badge
cx,cy=0,-.012
def C(r1,r2,z,t=0):return lambda a:(r1*math.sin(a),cy-r2*math.cos(a),z+t*math.cos(a)+.0)
T=.012
rings('cap',[C(.136,.142,1.545,T),C(.137,.143,1.590,T),C(.139,.146,1.594,T),C(.168,.178,1.640,T+.012),C(.172,.183,1.655,T+.016),C(.160,.172,1.672,T+.016),C(.09,.1,1.682,T+.01),C(.02,.02,1.684,T)],capm,'DEF-Head',close=True,seg=40,sub=2)
rings('band',[C(.1385,.1445,1.547,T),C(.1405,.1465,1.549,T),C(.1405,.1465,1.586,T),C(.1385,.1445,1.588,T)],blk,'DEF-Head',seg=40,sub=1)
V=[];F=[];n=18
for i in range(n+1):
    a=-1.15+2.3*i/n;e=math.cos(a/1.15*math.pi/2)
    for k,(ex,dz) in enumerate(((0,0),(.35,-.010),(.75,-.026),(1,-.040))):
        r=.139+.072*ex*e**.6;V.append((r*math.sin(a),cy-(r+.006)*math.cos(a),1.552+T*math.cos(a)+dz*e**.6))
for i in range(n):
    for k in range(3):a=i*4+k;F.append((a,a+1,a+5,a+4))
mesh('visor',V,F,blk,'DEF-Head',thick=.005,sub=1)
V=[(0,cy-.162,1.602+T)];
for i in range(10):
    a=i*math.tau/10;r=(.026,.012)[i%2];V.append((r*math.sin(a),cy-.156-.006*math.cos(a),1.602+T+r*math.cos(a)))
mesh('capbadge',V,[(0,1+i,1+(i+1)%10) for i in range(10)],gold,'DEF-Head',sub=0,smooth=False)
bpy.ops.wm.save_as_mainfile(filepath='/home/user/bl/scene2.blend',compress=False)
