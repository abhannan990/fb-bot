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
    mi_=[p.material_index for p in o.data.polygons];o.data.materials.clear();o.data.materials.append(EM if g=='ball' else MT[g])
    if g=='body':
        o.data.materials.append(glove)
        for p,q_i in zip(o.data.polygons,mi_):p.material_index=q_i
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
    Z=dict(Z);AC=act(k);import shots;PR=shots.PR;AC=AC[PR:];BV=bootshape(REST['boots']);WB=S['w_boots'].astype(float);Z['boots']=np.array([skin(BV,WB,f['R'],f['P']) for f in AC],np.float32)
def setv(o,A):o.data.vertices.foreach_set('co',np.asarray(A,np.float32).ravel());o.data.update()
def man(i):
    M=Z['headM'][i];Rm=M[:3,:3];d=BLw*Z['blink'][i]+OPw*Z['wide'][i]*.9
    for g,(o,ix) in ANI.items():
        V=Z[g][i]
        if g=='body':V=V+d@Rm.T
        setv(o,V[ix])
    for nm,(o,src,ix,off) in HEM.items():setv(o,Z[src][i][ix]+off*.9)
    for nm,(o,V,lb,lo) in LASH.items():setv(o,V+lb*Z['blink'][i]+lo*Z['wide'][i]*.9)
    MM=Matrix(M.tolist());e_=AC[i]['talk'];pv=Vector((0,fy,ez-.030));TKM=MM@Matrix.Translation(pv+Vector((0,-.0015*e_,-.0012*e_)))@Matrix.Diagonal((1-.012*e_,1,1+.075*e_,1))@Matrix.Translation(-pv)
    for o in RIG:o.matrix_world=TKM if G(o.name)=='mask' or o.name=='crackgold' else MM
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
LINES=json.load(open(D+'lines.json'))
SX=dict(A=.10,B=.08,D=.04,E=.03,H=.05,J=.04)
bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.0085,depth=1);STK=bpy.context.object;STK.name='stick';STK.data.transform(Matrix.Translation((0,0,.5)));STK.data.materials.append(simple('stk',(.03,.032,.04),.35))
if Z is not None:   # lens path: tip of the stick, a little smoothed like a phone does
    HD=np.array([(f['R'][BI['head']]@R0[BI['head']].T@(np.array((0,fy*.6,ez-.03))-P0[BI['head']])+f['P'][BI['head']]) for f in AC]);GR=np.array([f['grip'] for f in AC]);dr_=np.array([rz(AC[0]['yaw'])@nz((.02,-.98,.14))]);sf=lambda A,w:np.stack([np.convolve(np.pad(A[:,j],w//2,'edge'),np.hanning(w+2)[1:-1]/np.hanning(w+2)[1:-1].sum(),'valid') for j in range(3)],1);TIP=sf(GR+dr_*STICK,7);HS=sf(HD,9);SP=list(zip(HS,TIP,GR))
def afloat(bx,by,rot):   # the boat rides on the highest water under it, so no water shows inside
    dg=bpy.context.evaluated_depsgraph_get();so=E['sea_o'].evaluated_get(dg);IM=so.matrix_world.inverted();hs=[]
    for a,b in((0,0),(0,1.3),(0,-1.3),(.45,0),(-.45,0),(.4,.8),(-.4,.8),(.4,-.8),(-.4,-.8),(0,.65),(0,-.65)):
        p=Vector((bx+a*math.cos(rot)-b*math.sin(rot),by+a*math.sin(rot)+b*math.cos(rot),5));ok,l,_,_=so.ray_cast(IM@p,Vector((0,0,-1)))
        if ok:hs.append((so.matrix_world@l).z)
    return (max(hs) if hs else -1.4)-.03
def frame(i):
    t=i/FPS;u=i/max(1,n-1);sm=u*u*(3-2*u);oc=E['sea'];oc.time=1.5+NM.index(k)*2.3+t*.9;E['boat'].hide_render=k not in'FGH';E['set_doors'](0);STK.hide_render=True
    if k=='H':E['boat'].matrix_world=Matrix.Translation((9.5+2*u,24,-1.47))@Matrix.Rotation(.9,4,'Z')
    if Z is not None:
        man(i);h=Vector(Z['headM'][i]@np.r_[0,fy*.6,ez-.03,1])[:3];h=Vector(h);hp=Vector(Z['hip'][i]);y=hp.y
        # steady point that follows him
        ym=float(np.interp(i,[0,n-1],[Z['hip'][0][1],Z['hip'][-1][1]]))
    fl=lambda a:a*(1+.10*math.sin(t*23)+.07*math.sin(t*37+1));KEY.data.energy=RIM.data.energy=FILL.data.energy=0;pw=1.
    def lights(ctr,face,K_,R_,F_):
        """face: unit vector the camera side"""
        ctr=Vector(ctr);f_=Vector(face).normalized();sd=Vector((-f_.y,f_.x,0));at(KEY,ctr+f_*1.9+sd*1.5+Vector((0,0,1.0)),ctr);at(RIM,ctr-f_*1.7-sd*1.3+Vector((0,0,1.3)),ctr);at(FILL,ctr+f_*2.4-sd*1.6+Vector((0,0,.2)),ctr);KEY.data.energy,RIM.data.energy,FILL.data.energy=K_*.42,R_*.45,F_*.5
    if k in SELF:
        hd,tip,gr=SP[i];fw=Vector((0,-1 if AC[i]['yaw']==0 else 1,0));sh_=dict(D=.020,B=.007,H=.009).get(k,.004);co.location=Vector(tip)+hsh(t,sh_);tg=Vector(hd)+Vector((SX[k],0,-.115))+hsh(t+5,sh_*.8)
        q=(tg-co.location).to_track_quat('-Z','Y').to_matrix().to_4x4()@Matrix.Rotation(.035*math.sin(t*1.9+NM.index(k))+(.05*math.sin(t*9.) if k=='D' else 0),4,'Z');co.rotation_euler=q.to_euler();c.lens=22;LN=LINES.get(k);c.dof.use_dof=False
        a=Vector(gr);b=co.location+(q.to_3x3()@Vector((0,-.075,-.03)));d_=b-a;STK.matrix_world=Matrix.Translation(a-d_.normalized()*.07)@d_.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((1,1,d_.length+.07,1));STK.hide_render=False
        LP=Vector(gr)+d_.normalized()*.06;ls=.62;lon=k in'ABDE'
        lamp(LP if lon else (0,0,-9),Z['swing'][i]*.8,ls,fl(5.5),lon)
        if k=='B':   # fast intro cuts
            if t<BT[0]:co.location=Vector(tip);co.rotation_euler=(Vector(hd)+Vector((.0,0,-.045))+hsh(t+5,.004)-co.location).to_track_quat('-Z','Y').to_euler();c.lens=62+10*t;STK.hide_render=True;LP=Vector(gr)+Vector((0,0,-9))
            elif t<BT[1]:
                LP=Vector(hd)+Vector((-.16,-.40,.02));lc=LP-Vector((0,0,.10));co.location=lc+Vector((-.06,-.62,.03))+hsh(t,.005);co.rotation_euler=(lc+Vector((.05,0,.0))-co.location).to_track_quat('-Z','Y').to_euler();c.lens=34+8*(t-BT[0]);STK.hide_render=True
            else:
                w=ss(BT[2]+.25,BT[2]+.55,t);co.rotation_euler=(q@Matrix.Rotation(-1.25*w,4,'Y')@Matrix.Rotation(.35*w,4,'Z')).to_euler();c.lens=22+5*ss(BT[2]-.05,BT[2]+.08,t)
            lamp(LP,Z['swing'][i]*.8 if t>BT[1] else (.25*math.sin(t*9),0),ls if t>BT[1] else .8,fl(5.5),True)
        if k=='A' and t>=LN[8][1]-.05:c.lens=30
        if k=='J' and LN[8][1]-.05<=t<LN[14][1]-.05:c.lens=33
        if k=='E' and t>=LN[10][1]-.08:c.lens=36
        elif k=='E' and t>=LN[1][1]-.06:   # he holds the lantern up and stares at it
            LP=Vector(hd)+Vector((.17,.40,.03));lc=LP-Vector((0,0,.12));co.location=lc+Vector((.05,.66,.03))+hsh(t,.005);co.rotation_euler=(lc+Vector((-.09,0,.02))-co.location).to_track_quat('-Z','Y').to_euler();c.lens=30+3*t;STK.hide_render=True;lamp(LP,(.16*math.sin(t*4),0),.8,fl(5.5),True)
        if k=='A':E['aim']((-16+30*sm,33,0),2.8,.9);lights(h,(-.2,-1,0),9,130,10)
        elif k=='B':E['aim']((14-28*sm,31,0),2.8,.9);lights(h,(-.2,-1,0),10,130,11)
        elif k=='D':bk=-7.5+2.6*u;E['beamF'].inputs[1].default_value=.2;E['beamF'].inputs[2].default_value=3.;E['aim']((.95*math.sin(t*3.4),y+bk,0),1.5,1.8,.6);lights(h,(.3,1,0),9,140,10)
        elif k=='E':E['aim']((h.x,h.y-.3,.8),2.0,.5,.10);lights(h,(-.3,1,0),6,90,8)
        elif k=='H':E['aim']((26,24,-1.4),2.9);lights(h,(-.2,-1,.1),16,150,12)
        else:E['set_doors'](1.25*(1-ss(.05,.70,t)));E['aim']((26,24,-1.4),2.9,0);lights(h,(.15,1,0),26,90,10);KEY.data.color=(1,.70,.42);E['door_glow'].data.energy=160*(1-ss(.05,.70,t))
    elif k=='C':
        p=Vector(SP[i][0])+Vector((-.10,.24,.06));cam(p,p+Vector((.25*math.sin(t*1.3),10,2.6-1.7*ss(.9,1.5,t))),24,t,.012);E['aim']((-13+13.5*ss(.1,1.,u),y+13-4.5*u,0),2.5);lights((.35,y+.6,1.1),(0,-1,.2),5,30,6);lamp(Z['grip'][i],Z['swing'][i],1.0,fl(16))
    elif k=='F':
        KEY.visible_glossy=RIM.visible_glossy=FILL.visible_glossy=False
        bx=2.05+1.15*ss(.3,1.,u);by=31.7-.35*u;B=Matrix.Translation((bx,by,afloat(bx,by,1.15+.25*u)))@Matrix.Rotation(1.15+.25*u,4,'Z')@Matrix.Rotation(.05*math.sin(t*2.1),4,'Y')@Matrix.Rotation(.04*math.sin(t*1.7+1),4,'X');E['boat'].matrix_world=B;lp=B@Vector((0,.05,.37+.285*1.4));cam((1.25,34.3,1.15),(1.42,31.5,-.20),22,0,0.);E['aim']((-12,y-16+5*sm,0),2.4,.7);lights((.5,31.5,.8),(.4,1,.2),60,200,40);lamp(lp,(.05*math.sin(t*2.1),0),1.4,fl(46))
    elif k=='G':
        bx=8.5+3.2*u;by=33.5-1.*u;B=Matrix.Translation((bx,by,afloat(bx,by,.7+.2*u)))@Matrix.Rotation(.7+.2*u,4,'Z')@Matrix.Rotation(.06*math.sin(t*2.1),4,'Y');E['boat'].matrix_world=B;lp=B@Vector((0,.05,.37+.285*1.6));z=ss(.55,.95,t);cam((1.0,25.5,1.55),(bx-1.6+1.5*z,by,2.6-3.2*z),24+30*z,t,.016);j=1-ss(0,.35,u);E['aim']((bx-10*j,by+3*j,-1.4),2.6);lamp(lp,(0,0),1.6,fl(80))
    elif k=='I':
        yy=39.6+6.2*(t/TL[8]);cam((.15*math.sin(t*5.2),yy,1.45+.055*abs(math.sin(t*8.5))),(.1+.5*math.sin(t*4),yy+8,1.75),21,t,.022);E['aim']((26,24,-1.4),2.9,0);E['set_doors'](.45+.85*ss(0,.9,t));lamp((0,0,-9),on=False);E['door_glow'].data.energy=0
l=bpy.data.lights.new('dg','AREA');l.color=(.62,.82,1);l.size=2.4;l.energy=0;dgl=bpy.data.objects.new('dg',l);s.collection.objects.link(dgl);dgl.location=(0,45.,1.9);dgl.rotation_euler=(math.pi/2,0,0);E['door_glow']=dgl
if k in'IJ':
    if k=='I':l=bpy.data.lights.new('in2','AREA');l.color=(1,.55,.22);l.energy=900;l.size=5;o=bpy.data.objects.new('in2',l);o.location=(0,52,6);s.collection.objects.link(o)
    for x in(-2.2,2.4):
        l=bpy.data.lights.new('in','POINT');l.color=(1,.50,.18);l.energy=60 if k=='J' else 260;l.shadow_soft_size=.15;o=bpy.data.objects.new('in',l);o.location=(x,48.6,2.6);s.collection.objects.link(o)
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
