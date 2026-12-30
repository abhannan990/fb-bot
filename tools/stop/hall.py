# TOI-match test: school hallway set (lockers | glossy floor | big windows onto a sunny street). 2D people are composited later.
# usage: python hall.py CAM|all SCALE SPP OUTDIR -> OUT/CAM_bg.png, OUT/cams.json
import bpy,sys,json,math,random,os
cam_sel,SC,SPP,OUT=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
random.seed(7);os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.use_denoising=True
S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=int(SC*100)
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Punchy';S.view_settings.exposure=0.15
S.cycles.max_bounces=6
def hexc(h):h=h.lstrip('#');return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
M={}
def mat(name,col,rough=.6,emit=0,metal=0,coat=0):
    if name in M:return M[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=hexc(col);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
    if coat:b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.05
    if emit:b.inputs['Emission Color'].default_value=hexc(col);b.inputs['Emission Strength'].default_value=emit
    M[name]=m;return m
def box(name,loc,size,m,bev=.015,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot);o=bpy.context.object;o.name=name;o.scale=(size[0]/2,size[1]/2,size[2]/2)
    bpy.ops.object.transform_apply(scale=True)
    if bev:md=o.modifiers.new('b','BEVEL');md.width=bev;md.segments=3
    o.data.materials.append(m);return o
def cyl(name,loc,r,h,m,rot=(0,0,0),v=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,rotation=rot,vertices=v);o=bpy.context.object;o.name=name;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def sph(name,loc,r,m,sc=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=24,ring_count=14);o=bpy.context.object;o.name=name;o.scale=sc;o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
L=34;XL=-1.6;XR=1.6;H=3.2
# floor: glossy cream tiles with a coloured border strip
fl=bpy.data.materials.new('floor');fl.use_nodes=True;nt=fl.node_tree;b=nt.nodes['Principled BSDF'];ck=nt.nodes.new('ShaderNodeTexChecker');ck.inputs['Scale'].default_value=24
ck.inputs['Color1'].default_value=hexc('#f3ead6');ck.inputs['Color2'].default_value=hexc('#e6dcc4');nt.links.new(ck.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.06;b.inputs['Coat Weight'].default_value=.6
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,L/2,0));f=bpy.context.object;f.scale=(XR-XL,L,1);f.data.materials.append(fl)
for x,c in [(XL+.25,'#8fd0c4'),(XR-.25,'#e98a6b')]:box('strip'+c,(x,L/2,.002),(.12,L,.004),mat('st'+c,c,.1),0)
wall=mat('wall','#f1e2c6',.8);trim=mat('trim','#fbf6ec',.5);wood=mat('wood','#c98d55',.45)
box('wl',(XL-.05,L/2,H/2),(.1,L,H),wall,0);box('ceil',(0,L/2,H+.05),(XR-XL+.4,L,.1),mat('ceil','#f6f1e6',.9),0)
box('wend',(0,L+.05,H/2),(XR-XL,.1,H),mat('wend','#e9d7b8',.8),0)
# ceiling wooden beams + lamps
for y in range(1,L,3):box(f'beam{y}',(0,y,H-.12),(XR-XL,.22,.24),wood,.02)
for y in range(2,L,3):box(f'lamp{y}',(0,y+.5,H-.03),(1.2,.35,.04),mat('lampc','#fffbea',.5,emit=5),.01)
# lockers on the left wall, groups of 6 in different colours, with vents, handles, number plates
LC=['#e8b13a','#c9497a','#9a6fc4','#55b7a3','#e7734d','#4f86d9','#f0c84a','#7cbf5a']
y=1.0;g=0
while y<L-2:
    c=LC[g%len(LC)];m=mat('lk'+c,c,.35,coat=.4)
    for i in range(6):
        yy=y+i*.42;box(f'lk{g}_{i}',(XL+.22,yy,1.0),(.42,.4,2.0),m,.008)
        box(f'lkd{g}_{i}',(XL+.435,yy,1.0),(.01,.34,1.85),mat('lkd'+c,c,.3,coat=.6),.004)
        for v in range(4):box(f'lv{g}{i}{v}',(XL+.442,yy,1.65+v*.07),(.006,.24,.025),mat('vent','#3c3446',.6),.002)
        box(f'lh{g}_{i}',(XL+.45,yy+.12,1.0),(.02,.03,.14),mat('steel','#d8dde2',.2,metal=1),.006)
    y+=6*.42+1.2;g+=1
    # poster + plant between groups
    if y<L-2:
        box(f'pf{g}',(XL+.01,y-.6,2.1),(.02,.62,.82),mat('pfr','#5a3d8a',.5),.005)
        box(f'pp{g}',(XL+.025,y-.6,2.1),(.01,.54,.74),mat(f'pc{g%4}',['#f6c453','#ef7b6a','#7cc4e6','#9ad27a'][g%4],.6),0)
        sph(f'pd{g}',(XL+.035,y-.6,2.2),.14,mat('pdot','#fbf6ec',.6),(.1,1,1))
        cyl(f'pot{g}',(XL+.28,y-.6,.22),.16,.44,mat('potc','#c96f4a',.6));sph(f'pl{g}',(XL+.28,y-.6,.62),.28,mat('leaf','#5bb36a',.7),(1,1,1.3))
# wainscot + top trim above lockers
box('topt',(XL+.05,L/2,2.06),(.1,L,.08),trim,.01)
# right side: windows floor to ceiling with white pillars and a low sill
glass=bpy.data.materials.new('glass');glass.use_nodes=True;gb=glass.node_tree.nodes['Principled BSDF'];gb.inputs['Transmission Weight'].default_value=1;gb.inputs['Roughness'].default_value=0;gb.inputs['IOR'].default_value=1.02
for y in range(0,L+1,3):box(f'pil{y}',(XR,y,H/2),(.22,.22,H),trim,.02)
box('sill',(XR,L/2,.3),(.3,L,.6),mat('sillc','#e9b98a',.4),.02);box('sillt',(XR-.02,L/2,.61),(.36,L,.04),mat('sillt','#f3d08f',.3,coat=.5),.01)
box('glass',(XR+.02,L/2,1.9),(.02,L,2.6),glass,0)
box('topw',(XR,L/2,H-.1),(.24,L,.2),trim,0)
# outside: lawn strip, sidewalk, road, cars, trees, townhouses
box('lawn',(XR+1.2,L/2,-.02),(2.0,L+40,.04),mat('lawnc','#7fc46a',.8),0)
for i in range(40):sph(f'bush{i}',(XR+.6,-6+i*1.2,.2),.32,mat('bushc','#6fbf5a',.7),(1,1,.75))
box('walk',(XR+3.4,L/2,-.01),(2.4,L+60,.06),mat('walkc','#e7d3b4',.7),0)
box('road',(XR+7.2,L/2,-.03),(5.4,L+80,.04),mat('roadc','#56565f',.8),0)
for y in range(-20,L+20,4):box(f'dash{y}',(XR+7.2,y,.0),(.12,1.6,.01),mat('dashc','#f4efe2',.6),0)
def car(n,x,y,c):
    m=mat('car'+c,c,.15,coat=1);box(n+'b',(x,y,.55),(1.8,4.4,.6),m,.12);box(n+'t',(x,y-.2,1.05),(1.6,2.4,.5),m,.12)
    box(n+'w',(x,y-.2,1.06),(1.62,2.2,.42),mat('cglass','#1e2430',.05,coat=1),.1)
    for dy in (-1.4,1.4):
        for dx in (-.9,.9):cyl(n+f'wh{dx}{dy}',(x+dx,y+dy,.34),.34,.25,mat('tyre','#1a1a1f',.7),rot=(0,math.pi/2,0));cyl(n+f'hub{dx}{dy}',(x+dx*1.07,y+dy,.34),.2,.04,mat('hub','#c9ccd2',.2,metal=1),rot=(0,math.pi/2,0))
for i,y in enumerate(range(-6,L+16,5)):car(f'car{i}',XR+5.6,y+random.random(),'#15151b' if i%4 else '#2a2f3a')
for i in range(14):
    y=-8+i*4.2;cyl(f'tt{i}',(XR+2.5,y,.9),.1,1.8,mat('trunk','#7a5236',.8))
    for k in range(5):sph(f'tl{i}{k}',(XR+2.5+random.uniform(-.5,.5),y+random.uniform(-.5,.5),2.3+random.uniform(-.3,.5)),random.uniform(.5,.75),mat(f'tleaf{k%2}',['#8bcf5c','#a7dc6e'][k%2],.7))
HC=['#e8a98a','#f2c97a','#9fc9b4','#d98a7a','#c9b6e4','#f0b27a','#a9c7e8','#e6c3a0']
yy=-14
while yy<L+20:
    w=random.choice([5,6,7]);h=random.choice([10,13,16]);c=HC[random.randrange(len(HC))]
    box(f'h{yy}',(XR+13,yy+w/2,h/2),(3,w-.1,h),mat('house'+c,c,.8),.03);box(f'hr{yy}',(XR+11.45,yy+w/2,h-.2),(.2,w,.3),trim,0)
    for fl_ in range(1,int(h/2.2)):
        for k in range(int(w/1.6)):
            wx=yy+.8+k*1.6
            box(f'win{yy}{fl_}{k}',(XR+11.48,wx,fl_*2.2),(.05,.8,1.2),mat('winc','#4a6a8c',.1,coat=1),.01);box(f'wf{yy}{fl_}{k}',(XR+11.46,wx,fl_*2.2),(.04,.95,1.35),trim,.01)
            if fl_>1:box(f'sh{yy}{fl_}{k}',(XR+11.45,wx-.55,fl_*2.2),(.04,.2,1.2),mat('shut'+c,'#8a4a3a' if k%2 else '#3f6a8a',.6),.005)
    box(f'aw{yy}',(XR+11.1,yy+w/2,2.6),(.9,w-.6,.12),mat('awn','#d9534f' if random.random()<.5 else '#3f8a6a',.6),.03,rot=(0,.3,0))
    yy+=w
# lights: warm sun from the street side + soft fill
bpy.ops.object.light_add(type='SUN',location=(10,0,10));sun=bpy.context.object;sun.data.energy=4.5;sun.data.color=(1,.95,.86);sun.rotation_euler=(math.radians(55),0,math.radians(65));sun.data.angle=math.radians(3)
bpy.ops.object.light_add(type='AREA',location=(0,L/2,H-.3));a=bpy.context.object;a.data.size=10;a.scale=(.3,3,1);a.data.energy=1500;a.data.color=(1,.96,.9)
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;bg=wd.node_tree.nodes['Background'];bg.inputs[0].default_value=(.62,.8,1,1);bg.inputs[1].default_value=1.6
# cameras: name -> (pos, look, lens, dof (dist, f))
CAMS={
 'wide':((0.35,1.2,1.25),(0.1,14,1.0),20,None),
 'low':((0.3,6.0,.18),(0.0,12,1.1),16,None),
 'mcu':((0.15,7.5,1.25),(0.45,10.0,1.25),30,(2.5,2.4)),
 'out':((-.6,9.0,1.35),(4.5,12.5,1.5),24,(2.0,4)),
 'lock':((1.1,11.0,1.2),(-1.6,13.0,1.15),24,(2.6,3)),
 'end':((0.2,30.0,1.6),(0.0,10.0,1.0),26,None),
}
def look(o,t):
    from mathutils import Vector
    d=Vector(t)-o.location;o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
out={}
for n,(pos,lk,lens,dof) in CAMS.items():
    bpy.ops.object.camera_add(location=pos);c=bpy.context.object;c.name='cam_'+n;c.data.lens=lens;c.data.sensor_width=36;c.data.clip_start=.05;look(c,lk)
    if dof:c.data.dof.use_dof=True;c.data.dof.focus_distance=dof[0];c.data.dof.aperture_fstop=dof[1]
    bpy.context.view_layer.update();out[n]={'mw':[list(r) for r in c.matrix_world],'lens':lens}
json.dump(out,open(OUT+'/cams.json','w'))
for n in (CAMS if cam_sel=='all' else cam_sel.split(',')):
    S.camera=bpy.data.objects['cam_'+n];S.render.filepath=f'{OUT}/{n}_bg.png';bpy.ops.render.render(write_still=True);print('done',n,flush=True)
