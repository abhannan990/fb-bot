# Mafia mansion hall (TOI first-30s test): glossy marble floor, cream walls + gold pilasters, arched windows, red carpet, chandeliers.
# usage: python mansion.py CAM|all SCALE SPP OUTDIR -> OUT/CAM_bg.png, OUT/mcams.json
import bpy,sys,json,math,os
cam_sel,SC,SPP,OUT=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.use_denoising=True
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=int(SC*100)
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Punchy';S.view_settings.exposure=0.3;S.cycles.max_bounces=6
def hexc(h):h=h.lstrip('#');return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
M={}
def mat(name,col,rough=.6,emit=0,metal=0,coat=0):
    if name in M:return M[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=hexc(col);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if coat:b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.03
    if emit:b.inputs['Emission Color'].default_value=hexc(col);b.inputs['Emission Strength'].default_value=emit
    M[name]=m;return m
def box(name,loc,size,m,bev=.01):
    bpy.ops.mesh.primitive_cube_add(location=loc);o=bpy.context.object;o.name=name;o.scale=(size[0]/2,size[1]/2,size[2]/2);bpy.ops.object.transform_apply(scale=True)
    if bev:md=o.modifiers.new('b','BEVEL');md.width=bev;md.segments=3
    o.data.materials.append(m);return o
def cyl(name,loc,r,h,m,v=32,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,vertices=v,rotation=rot);o=bpy.context.object;o.name=name;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def sph(name,loc,r,m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=20,ring_count=12);o=bpy.context.object;o.name=name;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
W=12;L=34;H=7
# checker marble floor (procedural): checker + noise veins, mirror-ish coat
fm=bpy.data.materials.new('floor');fm.use_nodes=True;nt=fm.node_tree;b=nt.nodes['Principled BSDF']
ck=nt.nodes.new('ShaderNodeTexChecker');ck.inputs['Scale'].default_value=1.0;ck.inputs['Color1'].default_value=hexc('#f3ece0');ck.inputs['Color2'].default_value=hexc('#cfc2ae')
tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.8,.8,.8);nt.links.new(tc.outputs['Object'],mp.inputs['Vector']);nt.links.new(mp.outputs['Vector'],ck.inputs['Vector'])
nz=nt.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=3;nz.inputs['Detail'].default_value=12;nz.inputs['Distortion'].default_value=3
mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs['Factor'].default_value=.12
nt.links.new(ck.outputs['Color'],mx.inputs['A']);nt.links.new(nz.outputs['Color'],mx.inputs['B']);nt.links.new(mx.outputs['Result'],b.inputs['Base Color'])
b.inputs['Roughness'].default_value=.08;b.inputs['Coat Weight'].default_value=1;b.inputs['Coat Roughness'].default_value=.02
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,L/2,0));f=bpy.context.object;f.scale=(W,L,1);f.data.materials.append(fm)
wall=mat('wall','#f2e2c4',.7);gold=mat('gold','#e0b25a',.25,metal=1);cream=mat('cream','#fbf1dc',.5);red=mat('red','#b0222c',.85)
for x in (-W/2,W/2):box('w'+str(x),(x,L/2,H/2),(.2,L,H),wall,0)
box('end',(0,L,H/2),(W,.2,H),wall,0);box('ceil',(0,L/2,H),(W,L,.2),cream,0)
box('carpet',(0,L/2,.005),(2.4,L,.01),red,0);box('cb1',(-1.25,L/2,.006),(.1,L,.012),gold,0);box('cb2',(1.25,L/2,.006),(.1,L,.012),gold,0)
win=mat('win','#fff3d6',.2,emit=6)
for y in range(3,L,4):
    for x,d in ((-W/2,1),(W/2,-1)):
        box(f'pil{x}{y}',(x+d*.25,y-2,H/2),(.4,.5,H),cream,.02);box(f'pcap{x}{y}',(x+d*.3,y-2,H-.4),(.5,.6,.3),gold,.02);box(f'pbase{x}{y}',(x+d*.3,y-2,.2),(.5,.6,.4),gold,.02)
        box(f'win{x}{y}',(x+d*.11,y,2.9),(.05,1.6,3.4),win,0);cyl(f'arch{x}{y}',(x+d*.11,y,4.6),.8,.05,win,32,(0,math.pi/2,0))
        box(f'cur{x}{y}a',(x+d*.2,y-1.05,3.2),(.12,.5,4.6),red,.03);box(f'cur{x}{y}b',(x+d*.2,y+1.05,3.2),(.12,.5,4.6),red,.03)
box('frieze',(0,L/2,H-.5),(W-.1,L,.25),gold,0)
glow=mat('bulb','#fff0c8',.2,emit=25)
for y in range(4,L,7):
    cyl(f'ch{y}',(0,y,H-1.2),.7,.12,gold);cyl(f'chr{y}',(0,y,H-1.5),.45,.1,gold);cyl(f'chs{y}',(0,y,H-.6),.03,1.2,gold)
    for k in range(10):a=k/10*math.pi*2;sph(f'b{y}{k}',(math.cos(a)*.7,y+math.sin(a)*.7,H-1.05),.07,glow)
    bpy.ops.object.light_add(type='POINT',location=(0,y,H-1.4));l=bpy.context.object;l.data.energy=600;l.data.color=(1,.85,.6);l.data.shadow_soft_size=.6
# throne/desk at the far end
box('desk',(0,L-3,.5),(3,1,1),mat('dk','#4a2a1a',.4,coat=.6),.03);box('chair',(0,L-2.2,1.2),(1.2,.6,2.4),red,.08)
bpy.ops.object.light_add(type='SUN',location=(0,0,10));sun=bpy.context.object;sun.data.energy=2.5;sun.data.color=(1,.85,.65);sun.rotation_euler=(math.radians(55),0,math.radians(-70))
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;wd.node_tree.nodes['Background'].inputs[0].default_value=hexc('#ffe9c4');wd.node_tree.nodes['Background'].inputs[1].default_value=.6
CAMS={'m_low':((1.9,5.0,.22),(1.5,9,.55),18,(1.2,3)),'m_wide':((0.0,1.2,1.7),(0.0,16,1.2),22,(10,6))}
def look(o,t):
    from mathutils import Vector
    d=Vector(t)-o.location;o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
out={}
for n,(pos,lk,lens,dof) in CAMS.items():
    bpy.ops.object.camera_add(location=pos);c=bpy.context.object;c.name='cam_'+n;c.data.lens=lens;c.data.sensor_width=36;look(c,lk)
    if dof:c.data.dof.use_dof=True;c.data.dof.focus_distance=dof[0];c.data.dof.aperture_fstop=dof[1]
    bpy.context.view_layer.update();out[n]={'mw':[list(r) for r in c.matrix_world],'lens':lens}
json.dump(out,open(OUT+'/mcams.json','w'))
for n in (CAMS if cam_sel=='all' else cam_sel.split(',')):
    S.camera=bpy.data.objects['cam_'+n];S.render.filepath=f'{OUT}/{n}_bg.png';bpy.ops.render.render(write_still=True);print('done',n,flush=True)
