# Black-studio cut-away Tiger (Blue Paw Print style) in Cycles.
import bpy,sys,math,mathutils,json
A=dict(x.split('=',1) for x in sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=A['f'])
sc=bpy.context.scene; V=mathutils.Vector
CUT=float(A.get('cut','0.15'))          # slice away everything with x > CUT (the side facing camera)
NOCUT={'mat_1','mat_59'}
EM=[]
HL=set(A.get('hl','').split(','))-{''}  # object names glowing cyan
def node(nt,t,**kw):
    n=nt.nodes.new(t)
    for k,v in kw.items(): n.inputs[k].default_value=v
    return n
# palette per source material: (exterior colour, interior colour, roughness, metallic)
DG=(0.34,0.24,0.09); IV=(0.82,0.72,0.52); ST=(0.16,0.16,0.15); GR=(0.20,0.22,0.20)
BR=(0.80,0.52,0.16)
PAL={'mat_2':(DG,IV,0.62,0.0),'mat_56':(DG,IV,0.62,0.0),'mat_57':(IV,IV,0.6,0.0),'mat_59':(DG,DG,0.65,0.0),
     'mat_0':((0.30,0.29,0.27),)*2+(0.35,0.9),'mat_58':((0.06,0.07,0.065),)*2+(0.4,0.7),'mat_55':((0.11,0.115,0.12),)*2+(0.35,0.85),'mat_1':((0.07,0.065,0.06),)*2+(0.55,0.7),
     'mat_60':(BR,BR,0.25,1.0),'mat_61':(BR,BR,0.25,1.0),'mat_62':(BR,BR,0.25,1.0),'mat_63':(BR,BR,0.25,1.0)}
def build(m,hl=False):
    key=m.name.split('.')[0]; ext,inn,rough,met=PAL.get(key,(DG,IV,0.6,0.0))
    nt=m.node_tree; nt.nodes.clear(); L=nt.links.new
    out=node(nt,'ShaderNodeOutputMaterial'); geo=node(nt,'ShaderNodeNewGeometry')
    b=node(nt,'ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=met
    # interior-facing test: normal points toward the hull centre line (x=0,z=1.1)
    sep=node(nt,'ShaderNodeSeparateXYZ'); L(geo.outputs['Position'],sep.inputs[0])
    cx=node(nt,'ShaderNodeCombineXYZ'); L(sep.outputs['X'],cx.inputs['X']); sub=node(nt,'ShaderNodeMath'); sub.operation='SUBTRACT'; L(sep.outputs['Z'],sub.inputs[0]); sub.inputs[1].default_value=1.1; L(sub.outputs[0],cx.inputs['Z'])
    dot=nt.nodes.new('ShaderNodeVectorMath'); dot.operation='DOT_PRODUCT'; L(geo.outputs['Normal'],dot.inputs[0]); L(cx.outputs[0],dot.inputs[1])
    lt=node(nt,'ShaderNodeMath'); lt.operation='LESS_THAN'; L(dot.outputs['Value'],lt.inputs[0]); lt.inputs[1].default_value=0.0
    mixc=nt.nodes.new('ShaderNodeMix'); mixc.data_type='RGBA'; L(lt.outputs[0],mixc.inputs[0]); mixc.inputs[6].default_value=(*ext,1); mixc.inputs[7].default_value=(*inn,1)
    # grime: noise + AO darkening for real-metal look
    nz=node(nt,'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=6; nz.inputs['Detail'].default_value=8
    ao=nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=0.25; ao.samples=8
    g1=nt.nodes.new('ShaderNodeMix'); g1.data_type='RGBA'; g1.blend_type='MULTIPLY'; g1.inputs[0].default_value=0.35; L(mixc.outputs[2],g1.inputs[6]); L(nz.outputs['Fac'],g1.inputs[7])
    g2=nt.nodes.new('ShaderNodeMix'); g2.data_type='RGBA'; g2.blend_type='MULTIPLY'; g2.inputs[0].default_value=0.5; L(g1.outputs[2],g2.inputs[6]); L(ao.outputs['AO'],g2.inputs[7])
    col=g2.outputs[2]
    if A.get('wear','1')=='1':
        # dust on the lower hull and running gear
        zr=node(nt,'ShaderNodeMapRange'); L(sep.outputs['Z'],zr.inputs['Value']); zr.inputs['From Min'].default_value=0.15; zr.inputs['From Max'].default_value=1.3; zr.inputs['To Min'].default_value=1.0; zr.inputs['To Max'].default_value=0.0
        nz2=node(nt,'ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value=2.5; nz2.inputs['Detail'].default_value=10; nz2.inputs['Roughness'].default_value=0.7
        dm=node(nt,'ShaderNodeMath'); dm.operation='MULTIPLY'; L(zr.outputs[0],dm.inputs[0]); L(nz2.outputs['Fac'],dm.inputs[1])
        d2=node(nt,'ShaderNodeMath'); d2.operation='MULTIPLY'; d2.inputs[1].default_value=2.4; L(dm.outputs[0],d2.inputs[0]); d2.use_clamp=True
        du=nt.nodes.new('ShaderNodeMix'); du.data_type='RGBA'; L(d2.outputs[0],du.inputs[0]); L(col,du.inputs[6]); du.inputs[7].default_value=(0.16,0.13,0.095,1); col=du.outputs[2]
        # worn paint edges: convex edges lighter
        pt=node(nt,'ShaderNodeMapRange'); L(geo.outputs['Pointiness'],pt.inputs['Value']); pt.inputs['From Min'].default_value=0.53; pt.inputs['From Max'].default_value=0.62
        ew=nt.nodes.new('ShaderNodeMix'); ew.data_type='RGBA'; ew.blend_type='SCREEN'; L(pt.outputs[0],ew.inputs[0]); L(col,ew.inputs[6]); ew.inputs[7].default_value=(0.25,0.22,0.17,1); col=ew.outputs[2]
        # dark grime spots
        vo=node(nt,'ShaderNodeTexNoise'); vo.inputs['Scale'].default_value=18; vo.inputs['Detail'].default_value=4
        cr=node(nt,'ShaderNodeMapRange'); L(vo.outputs['Fac'],cr.inputs['Value']); cr.inputs['From Min'].default_value=0.5; cr.inputs['From Max'].default_value=0.72; cr.inputs['To Max'].default_value=0.6
        tc=node(nt,'ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(40,40,1.5); L(tc.outputs['Object'],mp.inputs[0])
        sn=node(nt,'ShaderNodeTexNoise'); sn.inputs['Detail'].default_value=6; sn.inputs['Scale'].default_value=1.0; L(mp.outputs[0],sn.inputs['Vector'])
        sr=node(nt,'ShaderNodeMapRange'); L(sn.outputs['Fac'],sr.inputs['Value']); sr.inputs['From Min'].default_value=0.5; sr.inputs['From Max'].default_value=0.8; sr.inputs['To Max'].default_value=0.5
        st=nt.nodes.new('ShaderNodeMix'); st.data_type='RGBA'; L(sr.outputs[0],st.inputs[0]); L(col,st.inputs[6]); st.inputs[7].default_value=(0.09,0.06,0.035,1); col=st.outputs[2]
        gs=nt.nodes.new('ShaderNodeMix'); gs.data_type='RGBA'; L(cr.outputs[0],gs.inputs[0]); L(col,gs.inputs[6]); gs.inputs[7].default_value=(0.05,0.045,0.035,1); col=gs.outputs[2]
        fin=nt.nodes.new('ShaderNodeMix'); fin.data_type='RGBA'; L(lt.outputs[0],fin.inputs[0]); L(col,fin.inputs[6]); L(g2.outputs[2],fin.inputs[7]); col=fin.outputs[2]
    L(col,b.inputs['Base Color'])
    rn=node(nt,'ShaderNodeMapRange'); rn.inputs['To Min'].default_value=rough-0.15; rn.inputs['To Max'].default_value=min(1,rough+0.15); L(nz.outputs['Fac'],rn.inputs['Value']); L(rn.outputs[0],b.inputs['Roughness'])
    sh=b.outputs[0]
    if hl:  # cyan x-ray glow
        lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=0.35
        em=node(nt,'ShaderNodeEmission',Color=(0.12,0.85,1.0,1),Strength=float(A.get('hls','6'))); EM.append(em)
        fr=node(nt,'ShaderNodeMath'); fr.operation='MULTIPLY_ADD'; L(lw.outputs['Facing'],fr.inputs[0]); fr.inputs[1].default_value=0.75; fr.inputs[2].default_value=0.25
        zm=node(nt,'ShaderNodeMath'); zm.operation='LESS_THAN'; L(sep.outputs['Z'],zm.inputs[0]); zm.inputs[1].default_value=float(A.get('hlz','99')); fm_=node(nt,'ShaderNodeMath'); fm_.operation='MULTIPLY'; L(fr.outputs[0],fm_.inputs[0]); L(zm.outputs[0],fm_.inputs[1])
        mh=nt.nodes.new('ShaderNodeMixShader'); L(fm_.outputs[0],mh.inputs[0]); L(sh,mh.inputs[1]); L(em.outputs[0],mh.inputs[2]); sh=mh.outputs[0]
    # cut-away: transparent beyond the slice plane
    gt=node(nt,'ShaderNodeMath'); gt.operation='GREATER_THAN'; L(sep.outputs['X'],gt.inputs[0]); gt.inputs[1].default_value=CUT if key not in NOCUT else 999
    L(sh,out.inputs[0])
import bmesh
for o in [o for o in sc.objects if o.type=='MESH']:
    key=o.material_slots[0].material.name.split('.')[0] if o.material_slots else ''
    me=o.data; me.transform(o.matrix_world); o.matrix_world=mathutils.Matrix()
    bm=bmesh.new(); bm.from_mesh(me)
    if key not in NOCUT and CUT<50:
        r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(CUT,0,0),plane_no=(1,0,0),clear_outer=True)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    mod=o.modifiers.new('sm','NODES') if False else None
    if len(me.vertices)==0: bpy.data.objects.remove(o)
for o in [o for o in sc.objects if o.type=='MESH']:
    bpy.context.view_layer.objects.active=o; o.select_set(True)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
for m in list(bpy.data.materials): m.use_nodes=True; build(m)
HLALL=set(HL)
if 'anim' in A:
    for sh in json.load(open(A['anim'])): HLALL|=set(sh.get('hl',[]))
HLMAT={}
for o in sc.objects:
    if o.type=='MESH' and o.name in HLALL and o.material_slots:
        om=o.material_slots[0].material; nm=om.copy(); nm.name=om.name.split('.')[0]+'.hl'; build(nm,True); HLMAT[o.name]=(om,nm)
        if o.name in HL:
            for s_ in o.material_slots: s_.material=nm
# studio: glossy black floor fading to black
fl=bpy.data.meshes.new('fl'); import bmesh; bm=bmesh.new(); bmesh.ops.create_circle(bm,cap_ends=True,radius=30,segments=96); bm.to_mesh(fl)
fo=bpy.data.objects.new('floor',fl); sc.collection.objects.link(fo)
fm=bpy.data.materials.new('floor'); fm.use_nodes=True; nt=fm.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.006,0.006,0.007,1); b.inputs['Roughness'].default_value=0.2
fo.data.materials.append(fm)
def light(t,loc,tgt,en,col=(1,1,1),size=1,spot=None):
    l=bpy.data.lights.new(t,t); l.energy=en; l.color=col
    if t=='AREA': l.size=size
    if t=='SPOT': l.spot_size=spot or 0.9; l.spot_blend=0.6; l.shadow_soft_size=size
    o=bpy.data.objects.new(t,l); sc.collection.objects.link(o); o.location=loc
    if t=='AREA': o.visible_glossy=False
    o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler(); return o
K=float(A.get('k','1'))
light('SPOT',(1.5,-0.5,11),(0,-0.5,0),9000*K,(1,0.95,0.88),1.2,1.0)     # top key spotlight
light('AREA',(9,-7,5),(0,-0.5,1.2),900*K,(1,0.93,0.82),5)               # warm soft front-right
light('AREA',(-8,6,4.5),(0,0,1.2),1100*K,(0.55,0.72,1),4)                # cool rim back-left
light('AREA',(7,4,3),(0,0,1),350*K,(1,1,1),4)                           # fill
li=light('POINT',(0.0,0,1.3),(0,0,0),float(A.get('inl','60')),(1,0.62,0.3),0.3)  # warm lamp inside the hull
li2=light('POINT',(0.0,1.9,1.4),(0,0,0),float(A.get('inl','60'))*0.6,(1,0.62,0.3),0.3)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.02,0.02,0.025,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.0
sc.render.engine='CYCLES'; c=sc.cycles; c.samples=int(A.get('s','96')); c.use_denoising=True; c.transparent_max_bounces=64; c.max_bounces=6
c.filter_width=float(A.get('fw','1.0')); sc.view_settings.view_transform='AgX'; sc.view_settings.look=A.get('look','AgX - Medium High Contrast')
sc.view_settings.exposure=float(A.get('ev','0'))
sc.render.resolution_x=int(A.get('w','1920')); sc.render.resolution_y=int(A.get('h','1080'))
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.lens=float(A.get('lens','35'))
shots=json.loads(A['shots'])
if 'anim' in A:
    S=json.load(open(A['anim'])); fs,fe=int(A['fs']),int(A['fe']); t0=0; seq=[]
    for sh in S:
        for k in range(sh['n']): seq.append((sh,k/(sh['n']-1)))
    for f in range(fs,fe+1):
        sh,k=seq[f-1]; e=k*k*(3-2*k); lp=lambda a,b:V(a).lerp(V(b),e)
        p=lp(*sh['c']); t=lp(*sh['l']); cam.location=p; cam.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler()
        on=set(sh.get('hl',[]))
        for n,(om,nm) in HLMAT.items():
            for s_ in sc.objects[n].material_slots: s_.material=nm if n in on else om
        glow=min(1,k*3)*(0.8+0.2*math.sin(f/30*4))*float(A.get('hls','6'))
        for em in EM: em.inputs['Strength'].default_value=glow
        sc.render.filepath=f"{A['o']}{f:05d}.png"; bpy.ops.render.render(write_still=True)
    shots=[]
for i,(p,t) in enumerate(shots):
    cam.location=p; cam.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=f"{A['o']}_{i}.png"; bpy.ops.render.render(write_still=True)
