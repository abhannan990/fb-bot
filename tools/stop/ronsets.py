# Ronaldo sets for the stop-time test (TOI method: real 3D set, 2D people composited later).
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
def vor(name,scale,cols,rough=.8,emit=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];v=nt.nodes.new('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=scale
    cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.interpolation='CONSTANT'
    while len(cr.color_ramp.elements)<len(cols):cr.color_ramp.elements.new(0)
    for i,c in enumerate(cols):e=cr.color_ramp.elements[i];e.position=i/len(cols);e.color=tuple(x**2.2 for x in hexc(c)[:3])+(1,)
    nt.links.new(v.outputs['Color'],cr.inputs[0]) if 'Color' in v.outputs else None
    sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(v.outputs['Color'],sep.inputs[0]);nt.links.new(sep.outputs[0],cr.inputs[0])
    nt.links.new(cr.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough
    if emit:nt.links.new(cr.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=emit
    return m
def checker(name,scale,c1,c2,rough=.3):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];ck=nt.nodes.new('ShaderNodeTexChecker');ck.inputs['Scale'].default_value=scale
    ck.inputs['Color1'].default_value=tuple(x**2.2 for x in hexc(c1)[:3])+(1,);ck.inputs['Color2'].default_value=tuple(x**2.2 for x in hexc(c2)[:3])+(1,)
    nt.links.new(ck.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=rough;return m
def plane(name,loc,size,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.name=name;o.scale=(size[0],size[1],1);o.data.materials.append(m);return o
gold=mat('gold','#f2b632',.25,metal=1);white=mat('white','#f7f5f0',.5);marble=checker('marble',6,'#f3efe8','#d9d2c6',.15)
# ===== A: mansion bedroom (origin)
A=(0,0)
plane('mfloor',(0,5,0),(14,12),marble)
box('mceil',(0,5,4.05),(14,12,.1),mat('mceilc','#fbf8f2',.9),0)
wallm=mat('mwall','#efe6d6',.7)
box('mwb',(0,11.05,2),(14,.1,4),wallm,0);box('mwl',(-7.05,5,2),(.1,12,4),wallm,0);box('mwf',(0,-1.05,2),(14,.1,4),wallm,0)
for x in (-6.9,6.9):
    for y in (1,9):box(f'col{x}{y}',(x,y,2),(.4,.4,4),gold,.02)
# right wall = glass to sea
plane('sea',(30,5,-1),(40,60),mat('seac','#2f8fd8',.1));plane('beach',(9,5,-.6),(4,60),mat('sand','#f1d9a0',.9))
for y in (0,3.3,6.6,9.9):box(f'wm{y}',(7,y,2),(.12,.15,4),gold,.01)
box('wsill',(7,5,.05),(.2,12,.1),gold,.01)
# round bed
cyl('bedbase',(0,7.6,.3),2.3,.6,white);cyl('bedtop',(0,7.6,.7),2.25,.25,mat('sheet','#fffdf8',.6));cyl('bedgold',(0,7.6,.05),2.4,.1,gold)
for i,x in enumerate((-.9,0,.9)):sph(f'pil{i}',(x,9.3,.95),.45,mat('pill','#c8102e',.5),(1,.5,.45))
box('headb',(0,10.9,1.4),(5,.2,2.4),mat('velvet','#7a1020',.7),.08)
# gold statue of "you" on a plinth (ball head, arms out, jumping pose)
box('plinth',(3.6,8.4,.5),(1.2,1.2,1.0),mat('blk','#1e1e24',.3),.03)
cyl('sbody',(3.6,8.4,1.75),.32,1.2,gold);sph('shead',(3.6,8.4,2.7),.45,gold)
for s in (-1,1):cyl(f'sarm{s}',(3.6+s*.55,8.4,1.95),.09,.9,gold,rot=(0,s*math.radians(60),0));cyl(f'sleg{s}',(3.6+s*.18,8.4,1.0),.11,.6,gold)
box('shair',(3.6,8.4,3.1),(.55,.5,.18),gold,.08)
# mirror on left wall
box('mframe',(-6.95,5,2),(.1,1.8,2.8),gold,.04);box('mglass',(-6.88,5,2),(.04,1.5,2.5),mat('mirr','#cfe3ee',.02,metal=.9),.01)
# trophy shelf back-left
box('shelf',(-4.5,10.7,1.6),(3,.5,.08),gold,.01);box('shelf2',(-4.5,10.7,2.4),(3,.5,.08),gold,.01)
for i in range(5):
    x=-5.7+i*.6
    for z in (1.64,2.44):cyl(f'tro{i}{z}',(x,10.7,z+.15),.08,.3,gold);sph(f'cup{i}{z}',(x,10.7,z+.38),.13,gold,(1,1,.9))
# rug, nightstand, phone
cyl('rug',(0,5,.01),3,.02,mat('rugc','#b1121f',.9));box('nst',(-2.9,9.4,.35),(.7,.6,.7),white,.03);box('phone',(-2.9,9.4,.72),(.18,.34,.02),mat('blackg','#111111',.2),.01)
for x in (-4,0,4):box(f'mlamp{x}',(x,5,4.0),(1.2,1.2,.05),mat('mlc','#fff6dd',.5,emit=5),.01)
# ===== B: tunnel (y offset 100)
TY=100
conc=mat('conc','#7d8794',.8);box('tfl',(0,TY+15,-.05),(5,32,.1),mat('tfloor','#2f5d3a',.9),0)
box('twl',(-2.55,TY+15,1.7),(.1,32,3.4),conc,0);box('twr',(2.55,TY+15,1.7),(.1,32,3.4),conc,0);box('tce',(0,TY+15,3.45),(5,32,.1),mat('tceil','#5a6470',.8),0)
for i in range(8):box(f'tl{i}',(0,TY+2+i*3.8,3.38),(1.6,.3,.04),mat('tlc','#e8f3ff',.5,emit=8),.01)
for i in range(6):box(f'tband{i}',(-2.49,TY+2+i*5,1.1),(.02,2.5,.5),mat('tred','#c8102e',.6),0);box(f'tbandr{i}',(2.49,TY+2+i*5,1.1),(.02,2.5,.5),M['tred'],0)
box('tend',(0,TY+31.1,1.7),(5,.1,3.4),mat('glow','#ffffff',.5,emit=25),0)
# ===== C: stadium (y offset 200). pitch along x, goal at +x
SY=200
pm=bpy.data.materials.new('pitch');pm.use_nodes=True;nt=pm.node_tree;b=nt.nodes['Principled BSDF'];w=nt.nodes.new('ShaderNodeTexWave');w.wave_type='BANDS';w.bands_direction='X';w.inputs['Scale'].default_value=3.2
cr=nt.nodes.new('ShaderNodeValToRGB');cr.color_ramp.interpolation='CONSTANT';cr.color_ramp.elements[0].color=tuple(x**2.2 for x in hexc('#3f9a3c')[:3])+(1,);cr.color_ramp.elements[1].position=.5;cr.color_ramp.elements[1].color=tuple(x**2.2 for x in hexc('#4fb049')[:3])+(1,)
tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Generated'],w.inputs['Vector']);nt.links.new(w.outputs['Fac'],cr.inputs[0]);nt.links.new(cr.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.9
plane('pitch',(0,SY,0),(80,54),pm)
line=mat('line','#ffffff',.6)
for nm,loc,sz in [('l1',(0,SY+25,.01),(70,.12)),('l2',(0,SY-25,.01),(70,.12)),('l3',(35,SY,.01),(.12,50)),('l4',(-35,SY,.01),(.12,50)),('l5',(0,SY,.01),(.12,50)),('l6',(18.5,SY,.01),(.12,40.3)),('l7',(26.75,SY+20.1,.01),(16.5,.12)),('l8',(26.75,SY-20.1,.01),(16.5,.12)),('l9',(29.5,SY,.01),(.12,18.3)),('l10',(32.25,SY+9.1,.01),(5.5,.12)),('l11',(32.25,SY-9.1,.01),(5.5,.12))]:plane(nm,loc,sz,line)
cyl('spot',(24,SY,.01),.15,.01,line)
# goal at x=35, mouth along y (7.3 wide), height 2.44
for s in (-1,1):cyl(f'post{s}',(35,SY+s*3.66,1.22),.07,2.44,mat('postc','#ffffff',.3))
cyl('bar',(35,SY,2.44),.07,7.4,M['postc'],rot=(math.pi/2,0,0))
net=bpy.data.materials.new('net');net.use_nodes=True;nt=net.node_tree;b=nt.nodes['Principled BSDF'];bk=nt.nodes.new('ShaderNodeTexBrick');bk.inputs['Scale'].default_value=60;bk.inputs['Mortar Size'].default_value=.08
nt.links.new(bk.outputs['Fac'],b.inputs['Alpha']) ;b.inputs['Base Color'].default_value=(1,1,1,1)
plane('netb',(37,SY,1.22),(2.44,7.3),net,rot=(0,math.pi/2,0));plane('nettop',(36,SY,2.44),(2,7.3),net)
for s in (-1,1):plane(f'nets{s}',(36,SY+s*3.66,1.22),(2,2.44),net,rot=(math.pi/2,0,0))
# stands: 4 sloped tiers with crowd voronoi
crowd=vor('crowd',260,['#c8102e','#ffffff','#1d6b39','#c8102e','#f2c94c','#ffffff','#2a2a33','#e85d75'],.8,emit=.6)
def stand(name,loc,size,rot):
    bpy.ops.mesh.primitive_plane_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.name=name;o.scale=(size[0],size[1],1);o.data.materials.append(crowd)
stand('sN',(0,SY+38,9),(96,30),(math.radians(-55),0,0));stand('sS',(0,SY-38,9),(96,30),(math.radians(55),0,0))
stand('sE',(50,SY,9),(30,80),(0,math.radians(-55),0));stand('sW',(-50,SY,9),(30,80),(0,math.radians(55),0))
box('roofN',(0,SY+44,22),(110,16,.6),mat('roof','#d6dbe3',.5),.1);box('roofS',(0,SY-44,22),(110,16,.6),M['roof'],.1)
for x in (-45,45):
    for y in (-30,30):box(f'fl{x}{y}',(x,SY+y,26),(6,.4,3),mat('flood','#ffffff',.3,emit=30),.05)
box('adb',(0,SY+27.5,.5),(70,.2,1),mat('adbc','#1a3e8c',.4,emit=1.5),.02);box('adb2',(0,SY-27.5,.5),(70,.2,1),M['adbc'],.02);box('adb3',(39,SY,.5),(.2,54,1),M['adbc'],.02)
# ===== D: tiny real bedroom (y offset 300)
DY=300
plane('dfl',(0,DY+2,0),(5,5),mat('dfloor','#b98a5a',.6));wd_=mat('dwall','#a9c6e8',.8)
box('dwb',(0,DY+4.55,1.4),(5,.1,2.8),wd_,0);box('dwl',(-2.55,DY+2,1.4),(.1,5,2.8),wd_,0);box('dwr',(2.55,DY+2,1.4),(.1,5,2.8),wd_,0);box('dce',(0,DY+2,2.85),(5,5,.1),mat('dceil','#f4f4f4',.9),0)
box('dbed',(-1.3,DY+3.3,.25),(1.1,2.2,.5),mat('dbedc','#f4a259',.7),.06);box('dblank',(-1.3,DY+3.0,.53),(1.15,1.6,.08),mat('dbl','#4f86c6',.8),.05);sph('dpil',(-1.3,DY+4.1,.62),.3,white,(1.4,.8,.5))
box('poster1',(0,DY+4.48,1.6),(.8,.02,1.1),mat('pst','#d64545',.7),0);box('poster2',(1.3,DY+4.48,1.7),(.6,.02,.8),mat('pst2','#ffd23f',.7),0)
box('ddesk',(1.6,DY+3.6,.38),(1.2,.6,.76),mat('ddeskc','#c98d55',.5),.02);box('dwin',(2.49,DY+2,1.6),(.02,1.2,1.0),mat('dwinc','#cfe8ff',.3,emit=3),0)
box('dlamp',(0,DY+2,2.79),(.6,.6,.04),mat('dlc','#fff2d8',.5,emit=4),.01)
# lights
bpy.ops.object.light_add(type='SUN',location=(0,0,10));sun=bpy.context.object;sun.data.energy=3.5;sun.data.color=(1,.95,.88);sun.rotation_euler=(math.radians(50),0,math.radians(-70));sun.data.angle=math.radians(5)
for loc,sz,en in [((0,5,3.8),10,1500),((0,TY+15,3.2),4,500),((0,DY+2,2.6),3,250)]:
    bpy.ops.object.light_add(type='AREA',location=loc);a=bpy.context.object;a.data.size=sz;a.data.energy=en;a.data.color=(1,.95,.86)
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(.55,.72,.95,1);bg.inputs[1].default_value=1.2
CAMS={
 'bedwide':((-5.5,0.2,2.6),(1.0,7.6,.6),18,[]),
 'bedcu':((0,5.2,1.25),(0,7.9,.9),30,[]),
 'statue':((1.2,5.0,1.2),(3.6,8.4,2.1),26,[]),
 'mirror':((-4.2,5,1.55),(-6.9,5,1.55),30,[]),
 'tunnel':((0,TY+3,1.3),(0,TY+30,1.3),20,[]),
 'tunnelcu':((0,TY+16,1.4),(0,TY+11,1.25),30,[]),
 'stadwide':((-10,SY-28,9),(20,SY+6,0),18,[]),
 'pitch':((-6,SY-1,1.1),(10,SY+1,1.2),22,[]),
 'crowd':((0,SY+12,1.6),(0,SY+38,10),24,[]),
 'penalty':((19.5,SY-.6,1.45),(35,SY,1.3),38,[]),
 'keeper':((34,SY+1.0,1.5),(23,SY-.3,1.0),30,[]),
 'celebrate':((19,SY-6,.8),(24,SY+4,1.9),18,[]),
 'tiny':((1.9,DY+.3,1.7),(-1.3,DY+3.4,.5),22,[]),
}
def look(o,t):
    d=Vector(t)-o.location;o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
info={}
for name,(pos,lk,lens,front) in CAMS.items():
    bpy.ops.object.camera_add(location=pos);c=bpy.context.object;c.name='cam_'+name;c.data.lens=lens;c.data.sensor_width=36;c.data.clip_start=.2;c.data.clip_end=300;look(c,lk)
    bpy.context.view_layer.update();info[name]={'mw':[list(r) for r in c.matrix_world],'lens':lens,'front':front}
json.dump(info,open(f'{OUT}/cams.json','w'),indent=0)
todo=list(CAMS) if cam_sel=='all' else [c for c in cam_sel.split(',') if c in CAMS]
for name in todo:
    S.camera=bpy.data.objects['cam_'+name];S.render.filepath=f'{OUT}/{name}_bg.png';bpy.ops.render.render(write_still=True);print('done',name,flush=True)
