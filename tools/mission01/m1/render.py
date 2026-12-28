"""python render.py STYLE(toon|low) K frames(a,b,c | all | every:n) scale spp outdir [simdir]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,json,numpy as np
from mathutils import Vector,Matrix
from mathutils.kdtree import KDTree
from shots import *
STY,k,FR,SCL,SPP,OUT=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5]),sys.argv[6];SD=sys.argv[7] if len(sys.argv)>7 else D;LOW=STY=='low'
bpy.ops.wm.open_mainfile(filepath=D+'man.blend',load_ui=False);s=bpy.context.scene;OB=bpy.data.objects;MAN=[o for o in OB];top,hy,ez,exx,fy,neckz,z1,z0,hw=s['m'];q_=list(s['eyes'])
import env;E=env.build(STY)
n=round(TL[NM.index(k)]*FPS);Z=np.load(f'{SD}/sim_{k}.npz') if SH[k].get('none') is None else None
FL=list(range(n)) if FR=='all' else (list(range(0,n,int(FR[6:]))) if FR.startswith('every:') else [int(f) for f in FR.split(',')])
# ---------------- the man
def simple(name,col,rough=.5,sss=0,coat=0,gold=False,spec=.4,bump=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Subsurface Weight'].default_value=sss;b.inputs['Subsurface Radius'].default_value=(1,.4,.25);b.inputs['Subsurface Scale'].default_value=.006;b.inputs['Coat Weight'].default_value=coat;b.inputs['Specular IOR Level'].default_value=spec
    if gold:
        at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='gold';x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.inputs['A'].default_value=(*col,1);x.inputs['B'].default_value=(.95,.52,.08,1);mr=t.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.55;t.links.new(at.outputs['Fac'],mr.inputs[0]);t.links.new(mr.outputs[0],x.inputs['Factor']);t.links.new(x.outputs['Result'],b.inputs['Base Color'])
    return m
COL=dict(body=(.50,.265,.155),shirt=(.050,.058,.085),pants=(.032,.036,.052),boots=(.030,.018,.014),cloak=(.80,.15,.02),hood=(.80,.15,.02),hem=(.95,.33,.07),mask=(.80,.76,.68),strap=(.05,.03,.02),lash=(.01,.008,.008),lock=(.022,.016,.018),brow=(.022,.016,.018))
RG=dict(body=.45,mask=.3,lock=.4)
MT={a:simple('m'+a,c,.7 if LOW else RG.get(a,.8),.25 if a=='body' and not LOW else 0,.25 if a=='mask' and not LOW else 0,a=='mask') for a,c in COL.items()};glove=simple('glove',(.10,.05,.03),.6)
G=lambda n:next((g for g in('body','shirt','pants','boots','cloak','hood','hem','mask','strap','lash','ball','cornea','lock','brow') if n.startswith(g)),None)
IDX=dict(body=1,shirt=2,cloak=3,hood=4,hem=5,mask=6,strap=7,lash=8,ball=9,lock=10,brow=11,pants=12,boots=13)
EY=[(Vector(q_[i*4:i*4+3]),q_[i*4+3]) for i in range(2)]
def warpV(V):
    V=V.copy()
    for c_,r_ in EY:
        d=V-np.array(c_);l=np.linalg.norm(d,axis=1);u=np.clip((l-.013)/.018,0,1);V=np.array(c_)+d*(1+.36*(1-u*u*(3-2*u)))[:,None]
    return V
REST={o.name:np.array([v.co for v in o.data.vertices]) for o in MAN};hands=set(map(int,S['hands']))
def eyeM(kind):
    m=bpy.data.materials.new('E'+kind);m.use_nodes=True;return m
def paint_eyes():
    """iris + pupil from the angle to the look direction"""
    m=bpy.data.materials.new('EYE');m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];tc=t.nodes.new('ShaderNodeTexCoord');nn=t.nodes.new('ShaderNodeVectorMath');nn.operation='NORMALIZE';t.links.new(tc.outputs['Object'],nn.inputs[0]);sp=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(nn.outputs[0],sp.inputs[0]);ac=t.nodes.new('ShaderNodeMath');ac.operation='ARCCOSINE';t.links.new(sp.outputs[2],ac.inputs[0]);rp=t.nodes.new('ShaderNodeValToRGB');e=rp.color_ramp.elements;e[0].position=.215;e[0].color=(.004,.002,.002,1);e[1].position=.55;e[1].color=(.72,.68,.63,1)
    for p,c in((.235,(.16,.07,.02,1)),(.36,(.42,.20,.05,1)),(.43,(.10,.045,.015,1)),(.475,(.05,.02,.01,1)),(.50,(.72,.68,.63,1))):z=e.new(p);z.color=c
    t.links.new(ac.outputs[0],rp.inputs[0]);t.links.new(rp.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.08;return m
EM=paint_eyes()
low_n=dict(cloak=900,hood=560,mask=240,shirt=340,pants=260,boots=220,lock=26,brow=14,strap=60)
ANI={};HEM={}
def decimate(o,g):
    o.modifiers.clear();cur=len(o.data.polygons)*2
    if g=='body':
        vg=o.vertex_groups.new(name='f')
        for v in o.data.vertices:
            if (v.co-Vector((0,fy,ez))).length<.055:vg.add([v.index],1,'REPLACE')
        z=o.modifiers.new('d','DECIMATE');z.ratio=.30;z.vertex_group='f';z.vertex_group_factor=.6;z.invert_vertex_group=True
    elif g in low_n and cur>low_n[g]:z=o.modifiers.new('d','DECIMATE');z.ratio=low_n[g]/cur
    else:return None
    bpy.context.view_layer.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.vertex_groups.clear();o.data=me
if LOW and Z is not None:   # the gold cracks stay sharp on the faceted mask
    o=OB['mask'];ga=np.zeros(len(o.data.vertices));o.data.attributes['gold'].data.foreach_get('value',ga);V=REST['mask'];F=[tuple(p.vertices) for p in o.data.polygons if ga[list(p.vertices)].max()>.5];us=sorted({i for f in F for i in f});mp={i:j for j,i in enumerate(us)};me=bpy.data.meshes.new('maskgold');W_=V[us].copy();W_[:,1]-=.0065;me.from_pydata(W_.tolist(),[],[[mp[i] for i in f] for f in F]);mg=bpy.data.objects.new('crackgold',me);s.collection.objects.link(mg);m=simple('gg',(.95,.50,.07),.35);me.materials.append(m)
for o in MAN:
    g=G(o.name);o.pass_index=IDX.get(g,0)
    if g is None or Z is None:o.hide_render=True;continue
    if g=='cornea':o.hide_render=True;continue
    if g=='body':   # only head, neck and hands are visible
        import bmesh
        bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();kill=[f for f in bm.faces if not(all(v.co.z>neckz-.075 for v in f.verts) and all(abs(v.co.x)<.15 for v in f.verts) or any(v.index in hands for v in f.verts))]
        hf=[f for f in bm.faces if any(v.index in hands for v in f.verts)]
        for f in bm.faces:f.material_index=0
        for f in hf:f.material_index=1
        org=bm.verts.layers.int.new('org')
        for v in bm.verts:v[org]=v.index
        bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(o.data);bm.free()
    if LOW:decimate(o,g)
    o.data.materials.clear();o.data.materials.append(EM if g=='ball' else MT[g])
    if g=='body':o.data.materials.append(glove)
    for p in o.data.polygons:p.use_smooth=not LOW or g=='ball'
    if g=='hem' and LOW:o.hide_render=True;continue
    if g in('body','shirt','pants','boots','cloak','hood'):
        R_=REST[o.name];V=np.array([v.co for v in o.data.vertices]);kd=KDTree(len(R_));[kd.insert(c,i) for i,c in enumerate(R_)];kd.balance();ANI[g]=(o,np.array([kd.find(v)[1] for v in V]))
        if not LOW:
            if g in('cloak','hood','shirt','pants','boots'):
                z=o.modifiers.new('sm','SMOOTH');z.factor=.5;z.iterations={'cloak':5,'hood':9,'shirt':3,'pants':2,'boots':8}[g]
            if g in('shirt','pants'):   # loose cloth, folds that stay on the cloth
                tx=bpy.data.textures.new('fold'+g,'CLOUDS');tx.noise_scale=.030 if g=='shirt' else .035;tx.noise_depth=1;z=o.modifiers.new('fo','DISPLACE');z.texture=tx;z.texture_coords='UV';z.strength=.030;z.mid_level=.32
            if g in('cloak','hood'):z=o.modifiers.new('so','SOLIDIFY');z.thickness=.0045;z.offset=0
            z=o.modifiers.new('su','SUBSURF');z.levels=z.render_levels=2 if g=='body' else 1
        elif g in('cloak','hood'):z=o.modifiers.new('so','SOLIDIFY');z.thickness=.006
    if g=='hem':
        src='cloak' if o.name.startswith('hem_c') else 'hood';R_=REST[src];kd=KDTree(len(R_));[kd.insert(c,i) for i,c in enumerate(R_)];kd.balance();V=REST[o.name]
        # rings of the tube move together with the nearest edge point
        ix=[];off=[]
        for v in V:f=kd.find(v);ix.append(f[1])
        HEM[o.name]=(o,src,np.array(ix),V-R_[ix])
if Z is not None:
    bz=REST['body'];BLw=warpV(bz+S['BL']*1.0)-warpV(bz);OPw=warpV(bz+S['OP'])-warpV(bz);LASH={}
    inv=lambda V:V
    for o in MAN:
        if G(o.name)=='lash':
            q='1' if o.name.startswith('lash1') else '2';sd=o.name.split('_')[1][0];LASH[o.name]=(o,REST[o.name],S['lb_'+sd+q]*1.36,S['lo_'+sd+q]*1.36)
            if q=='1' :LASH[o.name][0].hide_render=True
# which lash sheet is the upper one
    zz={nm:v[1][:,2].mean() for nm,v in LASH.items()}
    for sd in'lr':
        a,b=[x for x in LASH if x.endswith('_'+sd)];hi=a if zz[a]>zz[b] else b;LASH[a][0].hide_render=a!=hi;LASH[b][0].hide_render=b!=hi
    RIG=[o for o in MAN if G(o.name) in('mask','strap','lock','brow','lash')]+([mg] if LOW else [])
def bootshape(V):
    V=V.copy()
    for sg in(-1,1):
        m=np.sign(V[:,0])==sg;c=P0[BI['foot_l' if sg>0 else 'foot_r']];q=V[m];zz=q[:,2];leg=np.clip((zz-.07)/.05,0,1);k=1+.20*leg+.10*np.clip((zz-.30)/.05,0,1)
        q[:,0]=c[0]+(q[:,0]-c[0])*k;q[:,1]=c[1]+(q[:,1]-c[1])*k;fx_=c[0]+ (q[:,1]-c[1])*-.10*sg;ft=1-leg   # broad rounded toe, straight sides, thick flat sole
        hf=np.abs(q[:,0]-fx_);w=.050;q[:,0]=np.where(ft>.3,fx_+np.sign(q[:,0]-fx_)*np.minimum(np.maximum(hf*1.12,np.minimum(hf*1.5,w)),.060),q[:,0])
        toe=np.clip((c[1]-.09-q[:,1])/.09,0,1);q[:,2]=np.where(ft>.3,np.maximum(q[:,2],0)*(1+.55*toe)+0,q[:,2]);q[:,1]-=.018*toe*ft;q[:,2]=np.where(q[:,2]<.022,np.minimum(q[:,2],.004)-.010,q[:,2]);V[m]=q
    return V
if Z is not None:
    Z=dict(Z);AC=act(k)[PR:];BV=bootshape(REST['boots']);WB=S['w_boots'].astype(float);Z['boots']=np.array([skin(BV,WB,f['R'],f['P']) for f in AC],np.float32)
def setv(o,A):o.data.vertices.foreach_set('co',np.asarray(A,np.float32).ravel());o.data.update()
def man(i):
    M=Z['headM'][i];Rm=M[:3,:3];d=BLw*Z['blink'][i]+OPw*Z['wide'][i]*.9
    for g,(o,ix) in ANI.items():
        V=Z[g][i]
        if g=='body':V=V+d@Rm.T
        setv(o,V[ix])
    for nm,(o,src,ix,off) in HEM.items():setv(o,Z[src][i][ix]+off*.9)
    for nm,(o,V,lb,lo) in LASH.items():setv(o,V+lb*Z['blink'][i]+lo*Z['wide'][i]*.9)
    MM=Matrix(M.tolist())
    for o in RIG:o.matrix_world=MM
    gy,gp=Z['gaze'][i];bl=[o for o in MAN if o.name.startswith('ball')]
    for o,(c,r) in zip(sorted(bl,key=lambda a:a.name),EY):
        dr=Vector((math.sin(gy)*math.cos(gp)*-1 if 0 else math.sin(-gy)*math.cos(gp)*-1,-math.cos(gy)*math.cos(gp),-math.sin(gp)));o.matrix_world=MM@Matrix.Translation(c)@dr.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Scale(1.36,4)
# ---------------- cameras, light, props per shot
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_start=.05;c.clip_end=900
def area(e,col,sz):l=bpy.data.lights.new('a','AREA');l.energy=e;l.color=col;l.size=sz;o=bpy.data.objects.new('a',l);s.collection.objects.link(o);return o
KEY,RIM,FILL=area(60,(1,.86,.70),.9),area(150,(.55,.76,1),.8),area(20,(.60,.75,1),1.6)
def at(o,p,to):o.location=p;o.rotation_euler=(Vector(to)-Vector(p)).to_track_quat('-Z','Y').to_euler()
hsh=lambda t,a:Vector((math.sin(t*3.1)+.6*math.sin(t*7.3+1),math.sin(t*2.7+2)+.5*math.sin(t*6.1),math.sin(t*3.7+4)+.5*math.sin(t*8.3)))*a
def cam(p,to,lens,t,sh=.006,foc=None,f=None):
    p=Vector(p)+hsh(t,sh);co.location=p;co.rotation_euler=(Vector(to)+hsh(t+9,sh*1.5)-p).to_track_quat('-Z','Y').to_euler();c.lens=lens;c.dof.use_dof=f is not None and not LOW
    if f:c.dof.focus_distance=(Vector(foc)-p).length;c.dof.aperture_fstop=f
def lamp(p,sw=(0,0),sc=1.25,e=26,on=True):
    p=Vector(p);M=Matrix.Translation(p)@Matrix.Rotation(sw[1],4,'X')@Matrix.Rotation(-sw[0],4,'Y')@Matrix.Translation((0,0,-.285*sc))@Matrix.Scale(sc,4)
    for o in E['lamp']:o.matrix_world=M;o.hide_render=not on
    E['lampL'].location=M@Vector((0,0,.10));E['lampL'].data.energy=e if on else 0
def frame(i):
    t=i/FPS;u=i/max(1,n-1);sm=u*u*(3-2*u);oc=E['sea'];oc.time=1.5+NM.index(k)*2.3+t*.9;E['boat'].hide_render=k not in'GH';E['set_doors'](0)
    if Z is not None:
        man(i);h=Vector(Z['headM'][i]@np.r_[0,fy*.6,ez-.03,1])[:3];h=Vector(h);hp=Vector(Z['hip'][i]);y=hp.y
        # steady point that follows him
        ym=float(np.interp(i,[0,n-1],[Z['hip'][0][1],Z['hip'][-1][1]]))
    fl=lambda a:a*(1+.10*math.sin(t*23)+.07*math.sin(t*37+1));KEY.data.energy=RIM.data.energy=FILL.data.energy=0;pw=1.
    def lights(ctr,face,K_,R_,F_):
        """face: unit vector the camera side"""
        ctr=Vector(ctr);f_=Vector(face).normalized();sd=Vector((-f_.y,f_.x,0));at(KEY,ctr+f_*1.9+sd*1.5+Vector((0,0,1.0)),ctr);at(RIM,ctr-f_*1.7-sd*1.3+Vector((0,0,1.3)),ctr);at(FILL,ctr+f_*2.4-sd*1.6+Vector((0,0,.2)),ctr);KEY.data.energy,RIM.data.energy,FILL.data.energy=K_*.42,R_*.45,F_*.5
    if k=='A':
        cam((1.05,ym-3.9+.5*u,.85),(.15,ym+14,5.6),23,t);E['aim']((-13+22*sm,30-6*u,0),2.6);lights((0,y,1.3),(.3,-1,.1),10,120,14);lamp(Z['grip'][i],Z['swing'][i],1.3,fl(34))
    elif k=='B':
        cam((-.50+.25*u,ym+2.45-.25*u,1.36),(.13,ym,1.31),36,t,.005,h,2.0);E['aim']((9-14*sm,y+15,0),2.6);lights(h,(-.2,1,0),26,120,12);lamp(Z['grip'][i],Z['swing'][i],1.25,fl(20))
    elif k=='C':
        a=-.55+.85*sm;d=1.18-.10*u;ctr=Vector((h.x,h.y,h.z-.035));cam(ctr+Vector((math.sin(a)*d,math.cos(a)*d,-.02)),ctr,46,t,.003,h,2.4);E['aim']((14-10*u,34,0),2.6,.6);lights(h,(math.sin(a),math.cos(a),0),17,70,8);lamp(Z['grip'][i],Z['swing'][i],1.25,fl(16))
    elif k=='D':
        cam((-1.6+.6*u,39.5,12.5-.6*u),(.3,ym+1.2,0),54,t,.02);E['aim']((-9.5+17*sm,ym+4.0-2.4*u,0),2.5,.7);lights((0,y,1.),(0,1,.5),40,160,20);lamp(Z['grip'][i],Z['swing'][i],1.4,fl(60))
    elif k=='E':
        cam((.95-.15*u,ym+3.5-.5*u,.95),(.0,ym+.1,1.10),31,t,.016);bk=-5.2+4.9*ss(.1,.85,u);E['aim']((.2+.5*math.sin(t*3),y+bk,0),1.9,.6);lights((0,y,1.2),(.5,1,0),55,170,24);lamp(Z['grip'][i],Z['swing'][i],1.25,fl(26))
    elif k=='F':
        dn=ss(.9,1.5,t)-ss(2.45,2.95,t);ctr=Vector((h.x+.05+.13*dn,h.y,h.z-.07-.10*dn));cam(ctr+Vector((-.42,1.42-.12*u,-.02)),ctr,37,t,.004,h,2.8);E['aim']((h.x,h.y+.1,h.z),2.2,.18,.16+.5*math.exp(-t/.09));lights(h,(-.3,1,0),8,60,14);lamp(Z['grip'][i],Z['swing'][i],1.25,fl(15))
    elif k=='G':
        bx=2.15+1.25*sm;by=31.7-.35*u;bz=-1.47+.05*math.sin(t*2.4);B=Matrix.Translation((bx,by,bz))@Matrix.Rotation(1.15+.25*u,4,'Z')@Matrix.Rotation(.05*math.sin(t*2.1),4,'Y')@Matrix.Rotation(.04*math.sin(t*1.7+1),4,'X');E['boat'].matrix_world=B;lp=B@Vector((0,.05,.37+.285*1.4));cam((5.3-.2*u,29.5,-.40),(1.30+.5*u,31.55,-.20),31,t,.012);E['aim']((1.5,y+9-4*sm,0),2.4);lights((.5,31.5,.8),(1,-.4,0),190,260,90);lamp(lp,(.05*math.sin(t*2.1),0),1.4,fl(46))
    elif k=='H':
        bx=9.5+2.6*u;by=33-1.*u;B=Matrix.Translation((bx,by,-1.47+.06*math.sin(t*2.4)))@Matrix.Rotation(.7+.2*u,4,'Z')@Matrix.Rotation(.06*math.sin(t*2.1),4,'Y');E['boat'].matrix_world=B;lp=B@Vector((0,.05,.37+.285*1.6));cam((3.4+.5*u,17.5,3.6),(8.2+1.2*u,36.5,6.0),25,t,.014);j=1-ss(0,.45,u);E['aim']((bx-9*j,by+5*j,-1.4),2.9);lamp(lp,(0,0),1.6,fl(80));KEY.data.energy=0
    elif k=='I':
        cam((-.75+.3*u,ym-3.3,1.2),(.12,ym+6,2.35),26,t,.014);E['aim']((26,24,-1.4),2.9);E['set_doors'](.55+.75*sm);lights((0,y,1.2),(-.2,-1,.1),22,150,18);lamp((0,0,-9),on=False)
    elif k=='J':
        w=ss(2.2,4.6,t);ctr=Vector((h.x,h.y,h.z-.07+.03*w));cam(ctr+Vector((.30-.2*w,1.75-.62*w,.0)),ctr,44,t,.003,h,2.8);E['set_doors'](1.25*(1-ss(.1,1.05,t)));E['aim']((26,24,-1.4),2.9,0);lights(h,(.15,1,0),24,80,10);lamp((0,0,-9),on=False)
        E['door_glow'].data.energy=160*(1-ss(.1,1.05,t))+0
    if k in'J':pass
l=bpy.data.lights.new('dg','AREA');l.color=(.62,.82,1);l.size=2.4;l.energy=0;dgl=bpy.data.objects.new('dg',l);s.collection.objects.link(dgl);dgl.location=(0,45.,1.9);dgl.rotation_euler=(math.pi/2,0,0);E['door_glow']=dgl
if k=='J':
    for x in(-2.2,2.4):
        l=bpy.data.lights.new('in','POINT');l.color=(1,.50,.18);l.energy=60;l.shadow_soft_size=.15;o=bpy.data.objects.new('in',l);o.location=(x,48.6,2.6);s.collection.objects.link(o)
# ---------------- render
r=s.render;r.engine='CYCLES';cy=s.cycles;cy.samples=SPP;cy.use_adaptive_sampling=True;cy.adaptive_threshold=.03;cy.use_denoising=True;cy.max_bounces=4;cy.diffuse_bounces=2;cy.glossy_bounces=2;cy.transparent_max_bounces=8;cy.sample_clamp_indirect=3;cy.sample_clamp_direct=12;r.use_persistent_data=True;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=int(SCL*100);s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.75;r.film_transparent=False
if STY=='toon':
    vl=s.view_layers[0];vl.use_pass_normal=vl.use_pass_diffuse_color=vl.use_pass_object_index=vl.use_pass_z=True
# view transform goes into the jpg; the raw passes go to an exr for the anime version
def shot(i,base):
    r.image_settings.file_format='JPEG';r.image_settings.quality=95;r.filepath=base+'.jpg';bpy.ops.render.render(write_still=True)
    if STY=='toon' and os.environ.get('ANIME','1')=='1':
        im=bpy.data.images['Render Result']
        try:r.image_settings.media_type='MULTI_LAYER_IMAGE'
        except Exception:pass
        r.image_settings.file_format='OPEN_EXR_MULTILAYER';r.image_settings.color_depth='16';im.save_render(base+'.exr',scene=s)
        try:r.image_settings.media_type='IMAGE'
        except Exception:pass
import time;os.makedirs(OUT,exist_ok=True)
for i in FL:
    t0=time.time();frame(i);shot(i,f'{OUT}/{k}_{i:04d}');print('Z',k,i,round(time.time()-t0,1),flush=True)
