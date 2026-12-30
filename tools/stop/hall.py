# TOI-match test: school hallway set (lockers | glossy floor | big windows onto a sunny street). 2D people are composited later.
# usage: python hall.py CAM|all SCALE SPP OUTDIR -> OUT/CAM_bg.png, OUT/cams.json
import bpy,sys,json,math,random,os
cam_sel,SC,SPP,OUT=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
random.seed(7);os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.use_denoising=True
VERT=os.environ.get('VERT')=='1';S.render.resolution_x=1080 if VERT else 1920;S.render.resolution_y=1920 if VERT else 1080;S.render.resolution_percentage=int(SC*100)
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Punchy';S.view_settings.exposure=0.45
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

def grime(m,scale=8,amt=.12,bump=.15,detail=6):
    nt=m.node_tree;b=nt.nodes['Principled BSDF'];src=b.inputs['Base Color']
    nz=nt.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=scale;nz.inputs['Detail'].default_value=detail
    mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs['Factor'].default_value=amt
    if src.links:nt.links.new(src.links[0].from_socket,mx.inputs['A'])
    else:mx.inputs['A'].default_value=src.default_value
    nt.links.new(nz.outputs['Color'],mx.inputs['B']);nt.links.new(mx.outputs['Result'],src)
    rn=nt.nodes.new('ShaderNodeMapRange');nt.links.new(nz.outputs['Fac'],rn.inputs['Value']);rn.inputs['To Min'].default_value=b.inputs['Roughness'].default_value*.7;rn.inputs['To Max'].default_value=min(1,b.inputs['Roughness'].default_value*1.4+.05);nt.links.new(rn.outputs['Result'],b.inputs['Roughness'])
    bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.02;nt.links.new(nz.outputs['Fac'],bp.inputs['Height']);nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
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
box('walk',(XR+3.4,L/2,-.01),(2.4,L+60,.06),mat('walkc','#f4dfba',.6),0)
for y in range(-30,L+30):box(f'wt{y}',(XR+3.4,y,.025),(2.36,.03,.01),mat('wtl','#e2c79c',.7),0)
box('road',(XR+7.2,L/2,-.03),(5.4,L+80,.04),mat('roadc','#56565f',.8),0)
for y in range(-20,L+20,4):box(f'dash{y}',(XR+7.2,y,.0),(.12,1.6,.01),mat('dashc','#f4efe2',.6),0)
CARD=os.path.dirname(os.path.abspath(__file__))+'/cars/'
CARS=['suvLuxury','sedan','sedanSports','van','hatchbackSports']
def car(n,x,y,c,model):
    before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=CARD+model+'.glb');new=[o for o in bpy.data.objects if o not in before]
    root=[o for o in new if o.parent is None][0];root.location=(x,y,0);root.scale=(1.65,1.65,1.65);root.rotation_euler=(0,0,math.pi if random.random()<.5 else 0)
    for o in new:
        if o.type!='MESH':continue
        for i,m in enumerate(o.data.materials):
            nm=m.name.lower()
            if nm.startswith('paint'):o.data.materials[i]=mat('carpaint'+c,c,.12,coat=1)
            elif 'window' in nm:o.data.materials[i]=mat('cwin','#1b2330',.05,coat=1)
            elif 'lightfront' in nm:o.data.materials[i]=mat('clf','#fff6d0',.2,emit=1.5)
            elif 'lightback' in nm:o.data.materials[i]=mat('clb','#d6302e',.2,emit=1)
        if 'wheel' not in o.name.lower():
            bv=o.modifiers.new('bev','BEVEL');bv.width=.035;bv.segments=4;bv.limit_method='ANGLE';bv.angle_limit=math.radians(30);bv.harden_normals=True
            o.modifiers.new('wn','WEIGHTED_NORMAL').keep_sharp=True
        bpy.context.view_layer.objects.active=o;o.select_set(True)
        try:bpy.ops.object.shade_smooth()
        except Exception:pass
        o.select_set(False)
MAFIA=os.environ.get('MAFIA')=='1'
if MAFIA:
    for i,y in enumerate(range(-10,L+20,5)):car(f'car{i}',XR+5.6,y+.3,'#0e0e12',['suvLuxury','sedan'][i%2])
else:
    for i,y in enumerate(range(-6,L+16,5)):
        if i!=4:car(f'car{i}',XR+5.6,y+random.random(),['#141419','#141419','#1e2230','#141419','#2a2f3a'][i%5],CARS[i%len(CARS)])
    car('dadvan',XR+5.4,15.2,'#e9e6dc','van')
for i in range(0):
    y=-8+i*4.2;cyl(f'tt{i}',(XR+2.5,y,.9),.1,1.8,mat('trunk','#7a5236',.8))
    for k in range(16):sph(f'tl{i}{k}',(XR+2.5+random.uniform(-.6,.6),y+random.uniform(-.6,.6),2.4+random.uniform(-.4,.7)),random.uniform(.28,.42),mat(f'tleaf{k%3}',['#7fc45a','#9bd66a','#b6e47e'][k%3],.75))
import sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import facade
PH='/home/user/ph/a/'
def lin(h):return hexc(h)
WALLC=['#f2d6b8','#c96a52','#f5e6c8','#9fc4b0','#e8b27a','#d9c2e6','#f0c7a8','#b8d0e8']
yy=-14
while yy<L+20:
    nb=random.choice([2,3,3]);fls=random.choice([3,4,4,5]);w=nb*3.0
    facade.building(XR+11.45,yy+w,nb,fls,random.choice(['large','small','double']),(lin(random.choice(WALLC)),lin(random.choice(['#fbf6ec','#fbf6ec','#3b3b44','#2f4a3a']))))
    ac=random.choice(['#d9534f','#3f8a6a','#e0a030','#3f6aa8'])
    if random.random()<.6:
        for k in range(int((w-.6)/.4)):box(f'aw{yy}_{k}',(XR+11.0,yy+.3+.2+k*.4,2.9),(.9,.4,.1),mat('awn'+str(k%2)+ac,ac if k%2 else '#fbf3e6',.6),.0,rot=(0,.3,0))
    yy+=w+.2
def gl(n,loc,rot=0,sc=1.0):
    before=set(bpy.data.objects)
    if not os.path.exists(f'{PH}{n}/{n}.gltf'):print('MISSING',n,os.listdir(PH+n) if os.path.isdir(PH+n) else 'nodir',flush=True);return []
    bpy.ops.import_scene.gltf(filepath=f'{PH}{n}/{n}.gltf');new=[o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.parent is None:o.location=loc;o.rotation_euler=(0,0,rot);o.scale=(sc,sc,sc)
    return new
def keep_first(new,names):
    for o in new:
        if o.type=='MESH' and not any(o.name.startswith(n) for n in names):bpy.data.objects.remove(o)
for i,y in enumerate(range(-8,L+16,7)):gl('street_lamp_01',(XR+4.45,y,0),math.pi/2)
for y in (3.2,17.5):keep_first(gl('fire_hydrant',(XR+4.3,y,0),math.pi/2),['fire_hydrant_cap','fire_hydrant_chain'] and ['fire_hydrant'])
for y in (1.0,9.8,22.0):gl('trashbag',(XR+10.6,y,0),random.random()*6)
for y in (5.5,13.8,26.0):gl('planter_box_01',(XR+10.75,y,0),math.pi/2,1.4)
for y in (7.3,20.5):gl('utility_box_01',(XR+4.35,y,0),math.pi/2)
for y in (11.6,24.2):gl('potted_plant_02',(XR+10.7,y,0),random.random()*6,1.3)
for i,(x,y,z,r) in enumerate([] if MAFIA else [(XR+4.2,14.2,0,.2),(XR+4.3,14.9,0,1.1),(XR+4.25,14.5,.5,.6),(XR+4.5,16.6,0,2.0)]):gl('cardboard_box_01',(x,y,z),r,1.6)
for y in (2.0,21.0,28.0):gl('jacaranda_tree',(XR+2.5,y,-.1),random.random()*6,.28)
def texmat(name,d,s,rough=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/s,1/s,1/s);nt.links.new(tc.outputs['Object'],mp.inputs['Vector'])
    import glob
    def T(k,col=True):
        f=glob.glob(f'{PH}{d}/textures/*_{k}_*.jpg')
        if not f:return None
        t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f[0]);t.image.colorspace_settings.name='sRGB' if col else 'Non-Color';nt.links.new(mp.outputs['Vector'],t.inputs['Vector']);return t
    t=T('diff');nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
    n=T('nor_gl',False);nm=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(n.outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],b.inputs['Normal'])
    a=T('arm',False) or T('rough',False)
    if a and a.image.filepath.find('_arm_')>0:
        sp=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(a.outputs['Color'],sp.inputs['Color']);nt.links.new(sp.outputs['Green'],b.inputs['Roughness'])
    elif a:nt.links.new(a.outputs['Color'],b.inputs['Roughness'])
    return m
for o in bpy.data.objects:
    if o.name=='road':o.data.materials.clear();o.data.materials.append(texmat('roadt','asphalt_02',3))
    if o.name=='walk':o.data.materials.clear();o.data.materials.append(texmat('walkt','brick_pavement_02',1.6))
    if o.name.startswith('wt') and o.type=='MESH' and o.name[2:].lstrip('-').isdigit():o.hide_render=True
for nm,sc,am,bu in [('wall',6,.10,.08),('floor',3,.08,.03),('walkc',4,.18,.25),('roadc',9,.25,.3),('lawnc',20,.3,.2),('ceil',5,.06,.05),('sillc',6,.12,.1),('wood',14,.18,.2)]:
    if nm in M or nm in bpy.data.materials:grime(M.get(nm) or bpy.data.materials[nm],sc,am,bu)
for k,v in list(M.items()):
    if k.startswith('house') or k.startswith('lk'):grime(v,5,.12,.12)
# lights: warm sun from the street side + soft fill
bpy.ops.object.light_add(type='SUN',location=(10,0,10));sun=bpy.context.object;sun.data.energy=6.5;sun.data.color=(1,.88,.72);sun.rotation_euler=(math.radians(66),0,math.radians(58));sun.data.angle=math.radians(3)
bpy.ops.object.light_add(type='AREA',location=(0,L/2,H-.3));a=bpy.context.object;a.data.size=10;a.scale=(.3,3,1);a.data.energy=1500;a.data.color=(1,.96,.9)
wd=bpy.data.worlds.new('w');S.world=wd;wd.use_nodes=True;wnt=wd.node_tree;bg=wnt.nodes['Background'];env=wnt.nodes.new('ShaderNodeTexEnvironment');env.image=bpy.data.images.load(os.path.dirname(os.path.abspath(__file__))+'/hdr/sky.hdr')
mp=wnt.nodes.new('ShaderNodeMapping');tc=wnt.nodes.new('ShaderNodeTexCoord');wnt.links.new(tc.outputs['Generated'],mp.inputs['Vector']);mp.inputs['Rotation'].default_value=(0,0,math.radians(150));wnt.links.new(mp.outputs['Vector'],env.inputs['Vector']);wnt.links.new(env.outputs['Color'],bg.inputs['Color']);bg.inputs[1].default_value=1.3
# cameras: name -> (pos, look, lens, dof (dist, f))
CAMS={
 'wide':((0.35,1.2,1.25),(0.1,14,1.0),20,None),
 'low':((0.3,6.0,.18),(0.0,12,1.1),16,None),
 'mcu':((0.15,7.5,1.25),(0.45,10.0,1.25),30,(2.5,2.4)),
 'out':((-.6,9.0,1.35),(4.5,12.5,1.5),24,(2.0,4)),
 'lock':((1.1,11.0,1.2),(-1.6,13.0,1.15),24,(2.6,3)),
 'end':((0.2,30.0,1.6),(0.0,10.0,1.0),26,None),
 'two':((-0.4,10.0,1.5),(4.0,12.6,1.15),30,(1.4,7)),
 'v_mint':((0.6,9.6,1.3),(-0.9,12.3,1.1),30,(3.1,2.8)),
 'v_hall':((0.2,2.5,1.35),(0.0,14,1.0),20,None),
 'v_two':((-0.6,9.9,1.45),(4.0,12.8,1.1),24,(1.5,5)),
 'v_out':((1.2,12.8,1.4),(6.5,15.3,1.1),32,None),
 'v_leo':((1.2,13.8,1.3),(-0.8,11.4,1.1),32,(2.6,2.8)),
 'v_teach':((0.1,19.5,1.3),(0.0,30,1.25),28,(7,4)),
 'v_low':((-0.2,10.9,.55),(-0.9,12.3,1.45),22,(1.6,3)),
 't0':((0.1,2.5,1.25),(0.15,16,1.05),24,(6.5,6)),
 't4':((0.05,8.6,1.35),(0.25,13,1.1),28,(2.6,4)),
 't5':((0.95,12.6,1.3),(-1.6,10.2,1.2),30,(1.9,3)),
 't6':((-1.05,9.7,1.3),(1.6,11.7,1.1),28,(1.5,3)),
 't7':((0.55,11.7,.85),(-1.6,10.0,1.7),26,(1.6,3)),
 't8':((-1.0,5.0,1.3),(0.6,12,1.1),22,(6,6)),
 't9':((-1.25,10.3,1.25),(1.6,11.9,1.2),34,(1.6,2.8)),
 't10':((5.2,13.8,1.45),(0.5,11.0,1.2),26,(4.8,5)),
 't11':((4.7,13.0,1.25),(6.3,14.9,1.0),35,(1.1,2.8)),
 't12':((4.3,11.9,1.45),(6.5,14.8,1.25),30,(1.6,3)),
 't13':((4.9,15.6,1.0),(7.25,17.4,1.0),26,(2.6,4)),
 't14':((5.4,0.0,6.5),(7.4,20,0),24,None),
 't15':((4.4,20.3,.7),(6.8,21.6,1.0),26,(2.2,4)),
 't16':((-0.95,8.3,1.0),(0.7,12.6,.75),24,(3.2,4)),
 't17':((-1.15,9.5,1.25),(1.6,11.3,1.15),30,(1.7,3)),
 't18':((4.5,17.6,1.0),(6.8,19.6,1.1),28,(2.2,4)),
 't19':((-1.15,9.2,1.3),(1.6,11.2,1.2),24,(2.0,4)),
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
