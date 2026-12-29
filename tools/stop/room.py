# Classroom set for the stop-time test (TOI method: real 3D set, 2D people composited later).
# usage: python room.py CAM|all SCALE SPP OUTDIR   -> OUT/CAM_bg.png, OUT/CAM_fg.png (front objects, alpha), OUT/cams.json
import bpy,sys,json,math,random
from mathutils import Vector
cam_sel,SC,SPP,OUT=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.use_denoising=True
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=int(SC*100)
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Punchy';S.view_settings.exposure=-0.1
S.cycles.max_bounces=6;S.render.film_transparent=False
def hexc(h,a=1):h=h.lstrip('#');return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))+(a,)
M={}
def mat(name,col,rough=.6,emit=0,metal=0):
    if name in M:return M[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    c=hexc(col);c=tuple(x**2.2 for x in c[:3])+(1,)
    b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if emit:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=emit
    M[name]=m;return m
TAG={}
def box(name,loc,size,m,bev=.02,tag=None):
    bpy.ops.mesh.primitive_cube_add(location=loc);o=bpy.context.object;o.name=name;o.scale=(size[0]/2,size[1]/2,size[2]/2)
    bpy.ops.object.transform_apply(scale=True)
    if bev:md=o.modifiers.new('b','BEVEL');md.width=bev;md.segments=3
    o.data.materials.append(m)
    if tag:TAG.setdefault(tag,[]).append(o)
    return o
def cyl(name,loc,r,h,m,tag=None,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,rotation=rot,vertices=32);o=bpy.context.object;o.name=name;o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    if tag:TAG.setdefault(tag,[]).append(o)
    return o
def sph(name,loc,r,m,sc=(1,1,1),tag=None):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=24,ring_count=16);o=bpy.context.object;o.name=name;o.scale=sc;o.data.materials.append(m);bpy.ops.object.shade_smooth()
    if tag:TAG.setdefault(tag,[]).append(o)
    return o
# ---- room
W,D,H=10,10.5,3.3
fl=bpy.data.materials.new('floor');fl.use_nodes=True;nt=fl.node_tree;b=nt.nodes['Principled BSDF'];ck=nt.nodes.new('ShaderNodeTexChecker');ck.inputs['Scale'].default_value=10.5
ck.inputs['Color1'].default_value=tuple(x**2.2 for x in hexc('#cfe3cf')[:3])+(1,);ck.inputs['Color2'].default_value=tuple(x**2.2 for x in hexc('#f4efe2')[:3])+(1,)
nt.links.new(ck.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.25
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,D/2,0));f=bpy.context.object;f.scale=(W,D,1);f.data.materials.append(fl)
up=mat('wall','#f3dcb0',.8);low=mat('wains','#5fae8c',.55);wood=mat('wood','#c98d55',.5);trim=mat('trim','#f7f2e6',.5)
box('ceil',(0,D/2,H+.05),(W,D,.1),mat('ceil','#f6f1e7',.9),0)
for nm,loc,sz in [('wf',(0,-.05,H/2),(W,.1,H)),('wb',(0,D+.05,H/2),(W,.1,H)),('wl',(-W/2-.05,D/2,H/2),(.1,D,H))]:box(nm,loc,sz,up,0)
for nm,loc,sz in [('lf',(0,.01,.55),(W,.04,1.1)),('lb',(0,D-.01,.55),(W,.04,1.1)),('ll',(-W/2+.01,D/2,.55),(.04,D,1.1))]:box(nm,loc,sz,low,.005)
for nm,loc,sz in [('tf',(0,.03,1.12),(W,.06,.06)),('tb',(0,D-.03,1.12),(W,.06,.06)),('tl',(-W/2+.03,D/2,1.12),(.06,D,.06))]:box(nm,loc,sz,trim,.01)
# right wall with 3 big windows
glass=bpy.data.materials.new('glass');glass.use_nodes=True;gb=glass.node_tree.nodes['Principled BSDF'];gb.inputs['Transmission Weight'].default_value=1;gb.inputs['Roughness'].default_value=0;gb.inputs['IOR'].default_value=1.05
xr=W/2+.05;wy=[(1.2,3.6),(4.2,6.6),(7.2,9.6)]
edges=[0]+[v for p in wy for v in p]+[D]
for i in range(0,len(edges),2):
    a,bq=edges[i],edges[i+1]
    if bq-a>0:box(f'wr{i}',(xr,(a+bq)/2,H/2),(.1,bq-a,H),up,0)
for a,bq in wy:
    box(f'sill{a}',(xr,(a+bq)/2,.5),(.1,bq-a,1.0),up,0);box(f'over{a}',(xr,(a+bq)/2,(2.9+H)/2),(.1,bq-a,H-2.9),up,0)
    box(f'lowp{a}',(xr-.06,(a+bq)/2,.5),(.04,bq-a,1.0),low,.005)
    box(f'sillt{a}',(xr-.12,(a+bq)/2,1.02),(.24,bq-a+.1,.05),trim,.01)
    for z in (1.0,2.9):pass
    fr=mat('frame','#ffffff',.4)
    for yy in (a,(a+bq)/2,bq):box(f'mul{a}{yy}',(xr-.02,yy,1.95),(.08,.07,1.9),fr,.01)
    for zz in (1.02,1.95,2.88):box(f'tr{a}{zz}',(xr-.02,(a+bq)/2,zz),(.08,bq-a,.07),fr,.01)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(xr,(a+bq)/2,1.95),rotation=(0,math.pi/2,0));g=bpy.context.object;g.scale=(1.9,bq-a,1);g.data.materials.append(glass)
# outside: snowy street, buildings, trees
snow=mat('snow','#f2f5fb',.9)
bpy.ops.mesh.primitive_plane_add(size=1,location=(30,D/2,-.6));g=bpy.context.object;g.scale=(50,80,1);g.data.materials.append(snow)
for i,(y,h,c) in enumerate([(-6,9,'#d98b6a'),(1,7,'#e7c27d'),(7,10,'#9fb7d6'),(13,8,'#d4a0a8'),(19,9,'#c9b28f')]):
    bb=box(f'bld{i}',(19,y,h/2-.6),(6,5.6,h),mat(f'b{i}',c,.8),.05);box(f'roof{i}',(19,y,h-.55),(6.3,5.9,.35),snow,.08)
    for wz in range(2,int(h)-1,2):
        for wyy in (-1.6,0,1.6):box(f'bw{i}{wz}{wyy}',(15.98,y+wyy,wz),(.05,.8,1.0),mat('bwin','#3d4f6b',.2),.01)
for i,y in enumerate([-3,3.5,10,16]):
    cyl(f'trunk{i}',(10,y,.6),.15,2.4,mat('trunk','#6b4a35'));sph(f'crown{i}',(10,y,2.6),1.3,mat('pine','#3f7a5a',.8),(1,1,1.15));sph(f'cs{i}',(10,y,3.3),.9,snow,(1.2,1.2,.6))
box('sidewalk',(13,D/2,-.55),(3,80,.12),mat('swalk','#dfe5ee',.8),0)
# ---- board wall
box('board',(0,.04,1.75),(4.6,.05,1.35),mat('chalk','#2e5a4a',.9),.01);box('bframe',(0,.02,1.75),(4.8,.04,1.5),wood,.01)
box('tray',(0,.12,1.06),(4.6,.14,.04),wood,.01)
ch=mat('chalkw','#eef2ea',.9,emit=.15)
def text(s,loc,size,m,rot=(math.pi/2,0,math.pi),tag=None):
    bpy.ops.object.text_add(location=loc,rotation=rot);t=bpy.context.object;t.data.body=s;t.data.size=size;t.data.extrude=.002;t.data.align_x='LEFT';t.data.materials.append(m)
    if tag:TAG.setdefault(tag,[]).append(t)
    return t
text('SURPRISE TEST',(1.9,.07,2.15),.22,ch);text('1)  3x + 7 = 22',(1.9,.07,1.8),.16,ch);text('2)  x² - 9 = 0',(1.9,.07,1.55),.16,ch);text('3)  ?',(1.9,.07,1.3),.16,ch)
cyl('clock',(0,.06,2.85),.25,.05,mat('clk','#ffffff',.3),rot=(math.pi/2,0,0));cyl('clockr',(0,.05,2.85),.28,.04,mat('clkr','#c0392b',.4),rot=(math.pi/2,0,0))
box('hand1',(0,.1,2.92),(.02,.01,.15),mat('ink','#1c1624'),0);box('hand2',(.06,.1,2.85),(.12,.01,.02),M['ink'],0)
# posters left wall + door
for i,(y,c) in enumerate([(3.2,'#f4b942'),(5.0,'#5aa9e6'),(6.8,'#ef6f6c'),(8.6,'#8ac926')]):
    box(f'post{i}',(-W/2+.02,y,1.9),(.02,1.0,.7),mat(f'pc{i}',c,.7),0);box(f'postb{i}',(-W/2+.03,y,1.85),(.02,.7,.25),trim,0)
box('door',(-W/2+.04,1.3,1.05),(.06,1.0,2.1),mat('doorc','#d8704a',.5),.01);cyl('knob',(-W/2+.1,1.65,1.0),.04,.08,mat('gold','#e8b84a',.3,metal=1),rot=(0,math.pi/2,0))
# lockers back wall + shelves
lc=['#e57373','#64b5f6','#81c784','#ffd54f','#ba68c8','#4db6ac','#ff8a65']
for i in range(12):box(f'lock{i}',(-4.3+i*.62,D-.25,.95),(.58,.45,1.9),mat(f'l{i%7}',lc[i%7],.45),.01)
for i in range(4):
    p=cyl(f'pot{i}',(4.6,1.2+i*0.0,.2) if i==0 else (-4.6,9.6-i*.0,.2),.22,.4,mat('potc','#c96f4a',.6))
sph('plant',(4.6,1.2,.65),.38,mat('leaf','#4caf6a',.7),(1,1,1.3));sph('plant2',(-4.6,9.6,.65),.38,M['leaf'],(1,1,1.3))
# ceiling lamps
for x in (-2.5,2.5):
    for y in (2.5,5.5,8.5):box(f'lamp{x}{y}',(x,y,H-.04),(1.4,.5,.06),mat('lampc','#fffbe8',.5,emit=6),.01)
# ---- teacher desk
TD=(0,1.6)
box('tdesk',(TD[0],TD[1],.39),(1.7,.8,.78),wood,.02,tag='tdesk');box('ttop',(TD[0],TD[1],.79),(1.8,.9,.05),mat('woodd','#a86d3e',.4),.015,tag='tdesk')
box('sheet',(.25,1.65,.82),(.32,.44,.004),mat('paper','#fbfbf6',.8),0,tag='tdesk')
for k in range(6):box(f'ln{k}',(.25,1.5+k*.055,.823),(.22,.012,.001),mat('ink2','#33415c',.5),0,tag='tdesk')
for k in range(3):box(f'pile{k}',(-.5,1.55,.83+k*.012),(.3,.42,.01),M['paper'],0,tag='tdesk')
sph('apple',(.65,1.45,.87),.06,mat('applec','#d63031',.35),tag='tdesk');cyl('mug',(-.15,1.35,.86),.05,.12,mat('mugc','#2d98da',.4),tag='tdesk')
# ---- student desks: pairs. columns x, rows y. chair behind (bigger y)
dtop=mat('dtop','#e0a96d',.45);leg=mat('leg','#6c7a89',.35,metal=.6);cc=['#f6a33a','#3fb6a8','#f06a6a','#5b8def']
COLS=[-3.0,0.0,3.0];ROWS=[3.4,4.9,6.4,7.9]
for ri,y in enumerate(ROWS):
    for ci,x in enumerate(COLS):
        t=f'desk_r{ri}_c{ci}'
        box(t+'top',(x,y,.74),(1.3,.6,.04),dtop,.012,tag=t);box(t+'front',(x,y-.27,.55),(1.26,.03,.32),dtop,.008,tag=t)
        for lx in (-.6,.6):
            for ly in (-.25,.25):cyl(t+f'leg{lx}{ly}',(x+lx,y+ly,.36),.018,.72,leg,tag=t)
        for s in (-.33,.33):
            c=f'chair_r{ri}_c{ci}_{"l" if s<0 else "r"}';m=mat(f'ch{(ri+ci+int(s>0))%4}',cc[(ri+ci+int(s>0))%4],.5)
            box(c+'seat',(x+s,y+.58,.45),(.42,.4,.04),m,.012,tag=c);box(c+'back',(x+s,y+.8,.72),(.42,.03,.3),m,.012,tag=c)
            for lx in (-.18,.18):
                for ly in (-.17,.17):cyl(c+f'leg{lx}{ly}',(x+s+lx,y+.58+ly,.22),.014,.44,leg,tag=c)
        # books/pencil case on desks
        box(t+'book',(x-.3,y-.05,.77),(.22,.3,.02),mat(f'bk{ri%3}',['#e74c3c','#2980b9','#27ae60'][ri%3],.6),.004,tag=t)
        box(t+'book2',(x+.33,y,.77),(.22,.3,.02),mat(f'bk{(ri+1)%3}',['#e74c3c','#2980b9','#27ae60'][(ri+1)%3],.6),.004,tag=t)
# ---- lights
bpy.ops.object.light_add(type='SUN',location=(0,0,10));sun=bpy.context.object;sun.data.energy=3.2;sun.data.color=(1,.96,.9);sun.rotation_euler=(math.radians(58),math.radians(0),math.radians(-75));sun.data.angle=math.radians(6)
bpy.ops.object.light_add(type='AREA',location=(0,D/2,H-.2));a=bpy.context.object;a.data.size=8;a.data.energy=900;a.data.color=(1,.95,.85)
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(.75,.83,.95,1);bg.inputs[1].default_value=1.4
# ---- cameras: name: (pos, look, lens, front tags)
CAMS={
 'wide':((-4.2,.7,2.5),(1.6,7.2,.7),17,[f'desk_r{r}_c{c}' for r in range(4) for c in range(3)]),
 'pair':((2.95,5.35,1.12),(2.97,6.9,.98),26,['desk_r2_c2']),
 'herocu':((2.5,5.45,1.3),(2.7,7.0,1.18),30,['desk_r2_c2']),
 'samicu':((3.5,5.45,1.3),(3.3,7.0,1.18),30,['desk_r2_c2']),
 'teacher':((1.0,4.4,1.3),(-.5,1.1,1.25),30,['tdesk']),
 'teachcu':((.1,3.9,1.4),(-.8,1.05,1.3),38,[]),
 'sheet':((.25,1.9,1.75),(.25,1.62,.8),30,[]),
 'aisle':((1.5,9.3,.45),(1.2,1.0,1.3),16,[]),
 'pov':((2.75,6.95,1.15),(-1.0,2.0,.85),22,['desk_r2_c2']),
 'back':((4.4,10.1,2.7),(-.6,2.0,.6),18,[]),
 'window':((3.0,6.0,1.35),(6.0,7.6,1.6),28,[]),
 'walk':((1.15,1.75,.55),(1.55,8.0,1.0),17,[f'desk_r{r}_c{c}' for r in range(4) for c in range(3)]),
}
def look(o,t):
    d=Vector(t)-o.location;o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
info={}
import bpy_extras
from bpy_extras.object_utils import world_to_camera_view
ANCH={'hero':(2.67,6.98,.47),'sami':(3.33,6.98,.47),'teacher':(-.8,1.05,0),'teacher2':(.9,1.15,0),'heroA':(1.2,4.15,0)}
for ri,y in enumerate(ROWS):
    for ci,x in enumerate(COLS):
        for s,n in ((-.33,'l'),(.33,'r')):ANCH[f'k{ri}{ci}{n}']=(x+s,y+.58,.47)
for name,(pos,lk,lens,front) in CAMS.items():
    bpy.ops.object.camera_add(location=pos);c=bpy.context.object;c.name='cam_'+name;c.data.lens=lens;c.data.sensor_width=36;c.data.clip_start=.25;look(c,lk)
    S.camera=c;bpy.context.view_layer.update()
    d={}
    for an,p in ANCH.items():
        v=world_to_camera_view(S,c,Vector(p));
        # pixels per metre at that depth (horizontal)
        v2=world_to_camera_view(S,c,Vector(p)+c.matrix_world.to_3x3()@Vector((0,.5,0)))
        ppm=abs(v2.y-v.y)*1080*2 if v.z>0 else 0
        d[an]=[round(v.x*1920,1),round((1-v.y)*1080,1),round(v.z,3),round(ppm,1)]
    mw=[list(r) for r in c.matrix_world];info[name]={'anch':d,'front':front,'mw':mw,'lens':lens}
json.dump(info,open(f'{OUT}/cams.json','w'),indent=0)
todo=list(CAMS) if cam_sel=='all' else [c for c in cam_sel.split(',') if c in CAMS]
for name in todo:
    S.camera=bpy.data.objects['cam_'+name];front=CAMS[name][3]
    for o in bpy.data.objects:o.is_holdout=False;o.hide_render=False
    S.render.film_transparent=False;S.render.filepath=f'{OUT}/{name}_bg.png';bpy.ops.render.render(write_still=True)
    if front:
        fs=set(o.name for t in front for o in TAG.get(t,[]))
        for o in bpy.data.objects:
            if o.type=='MESH' or o.type=='FONT':o.is_holdout=o.name not in fs
        S.render.film_transparent=True;S.render.filepath=f'{OUT}/{name}_fg.png';bpy.ops.render.render(write_still=True)
    print('done',name,flush=True)
