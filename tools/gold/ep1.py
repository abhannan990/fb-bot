"""Gold Face: Locked in a $1 Billion Cell (30 s). python cell.py frames(a-b or a,b,c) scale spp outdir  -> outdir/c_0000.jpg (24 fps)"""
import bpy,sys,os,math,numpy as np,random,time
HERE=os.path.dirname(os.path.abspath(__file__))+'/';sys.path.insert(0,HERE)
from mathutils import Vector,Matrix,Euler;import anim;from anim import *
a_=sys.argv[1];FR=list(range(int(a_.split('-')[0]),int(a_.split('-')[1])+1)) if '-' in a_ else [int(q) for q in a_.split(',')]
SC,SP,OUT=float(sys.argv[2]),int(sys.argv[3]),sys.argv[4];os.makedirs(OUT,exist_ok=True);FPS=24
Z=anim.S;bpy.ops.wm.open_mainfile(filepath=HERE+'gold.blend',load_ui=False);s=bpy.context.scene;G=bpy.data.objects
for o in list(s.collection.objects):
    if o.type in('LIGHT','CAMERA'):bpy.data.objects.remove(o)
src=open(HERE+'run.py').read();KEY=[];anim3=lambda o,fn:None;manY=lambda t:0
exec(src[src.index("def mat("):src.index("rd=random.Random(5)")])
EZ,NZ,FY=float(Z['ez']),float(Z['neckz']),float(Z['fy'])
ss=lambda a,b,x:float((lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1)))
eo=lambda a,b,x:float((lambda u:1-(1-u)**3)(np.clip((x-a)/(b-a),0,1)))
ei=lambda a,b,x:float((lambda u:u**3)(np.clip((x-a)/(b-a),0,1)))
# ================= timeline (seconds) Episode 1: Number Seven
TPULL0,TPULL1=11.0,15.4          # hands pull at the mask
TLOOKUP=17.0                     # looks up at the speaker
TSTEP,TBURN=33.0,34.15           # steps, laser burns his sleeve
TM0,TTURN,THIT,TBOOM=39.4,49.6,50.2,50.6
TOFF,TDOOR=51.0,52.8
TWALK=53.4;TTURNX=56.9;TSTOP=63.9;END=72.0
OFFY=-.45                         # where he stands after the step
SHOTS=[(0,'S1'),(4.2,'S2'),(10.5,'S3'),(16.0,'S4a'),(19.6,'S4b'),(23.8,'S5'),(33.0,'S6'),(TM0,'D1'),(TTURN-.25,'D2'),(53.3,'S8'),(57.3,'S9'),(64.5,'S10'),(69.2,'S11')]
shot=lambda t:[n for a,n in SHOTS if t>=a][-1]
TK0,TKH,TB0,TAL,TE0,TGRD=-9,-9,-9,999,999,999
# ================= the man
IDLE=anim.Clip('q_Idle_Loop',loop=True);WALK=anim.Clip('q_Walk_Loop',loop=True)
from ik import ik_arm
def look(RR,yaw,pitch):
    for b,q in(('neck_01',.4),('head',1.)):RR[b]=rz(yaw*q)@rx(pitch*q)@RR[b]
VW=1.016
def yawf(t):return (math.pi/2)*ss(TTURNX,TTURNX+.7,t)*(1-ss(TSTOP,TSTOP+.6,t))
_PATH={}
def walkpos(t):
    """integrated walk path after TWALK: down -y out of the cell, then along +x"""
    k=round(t,3)
    if k in _PATH:return _PATH[k]
    x,y=0.,OFFY;dt=1/96;u=TWALK
    while u<min(t,TSTOP):
        sp=VW*ss(TWALK,TWALK+.3,u)*(1-ss(TSTOP-.3,TSTOP,u));yw=yawf(u);x+=sp*math.sin(yw)*dt;y-=sp*math.cos(yw)*dt;u+=dt
    _PATH[k]=(x,y);return x,y
def man(t):
    """returns RR, hip (character space, before yaw), yaw, world offset"""
    if t<TWALK:
        RR,h=IDLE.at(t);RR=dict(RR);h=h*np.array((1,0,1));off=np.array((0,0,0.))
        if t<TPULL0:look(RR,.30*math.sin(t*.9)*ss(1.5,3,t)*(1-ss(8,9.5,t)),.03)
        # pulls at the mask with both hands
        wv=ss(TPULL0-.5,TPULL0,t)*(1-ss(TPULL1,TPULL1+.5,t))
        if wv>0:
            R_,P_=fk(RR,h);hd=P_[BI['head']];tug=.035*max(0,math.sin((t-TPULL0)*7.5))*ss(TPULL0+.6,TPULL0+1,t)
            for q,sx in(('l',1),('r',-1)):RR=ik_arm(RR,h,q,hd+np.array((sx*.12,-.12-tug,-.10)),hd+np.array((sx*.6,-.1,-.5)),wv,nz((-sx*.3,-.2,1)))
            look(RR,.10*math.sin((t-TPULL0)*7.5)*wv,-.08*wv);RR['spine_03']=rx(-.08*wv)@RR['spine_03']
        if t>=TPULL1:look(RR,0,.42*ss(TLOOKUP,TLOOKUP+.6,t)*(1-ss(23.4,24.0,t)))
        if t>=TLOOKUP:look(RR,-.35*ss(TLOOKUP,TLOOKUP+.6,t)*(1-ss(23.4,24.0,t)),0)
        if 23.8<=t<TSTEP:look(RR,.35*ss(24.,24.8,t),-.05*ss(24,24.8,t))
        # the step forward, then the burn: arm jerks in
        if t>=TSTEP:
            u=t-TSTEP
            if u<1.15:
                RW,hw=WALK.at(u+.2);w=ss(0,.2,u)*(1-ss(.95,1.15,u));RR={k:lerpR(RR[k],RW[k],w) for k in RR};h=h*(1-w)+hw*np.array((1,0,1))*w
            off=np.array((0,OFFY*ss(TSTEP,TSTEP+1.15,t),0))
            if t>TBURN:
                jw=eo(TBURN,TBURN+.12,t)*(1-ss(TBURN+2.2,TBURN+3.2,t))
                R_,P_=fk(RR,h);ch_=P_[BI['spine_03']];RR=ik_arm(RR,h,'l',ch_+np.array((.12,-.20,-.05)),ch_+np.array((.5,.2,-.4)),jw);look(RR,.45*jw,-.25*jw)
                RR['spine_02']=rx(.12*jw)@RR['spine_02']
        if t>=TM0:
            y0=-.15*ss(TTURN,THIT,t);off=off+np.array((0,y0,0))
            yaw=.20*ss(TM0+.3,TM0+.9,t)-.75*ss(TTURN,TTURN+.45,t)+.75*ss(TBOOM+.7,TBOOM+1.3,t);look(RR,yaw,-.06+.10*ss(TM0+.6,TM0+1.2,t)-.10*ss(TTURN,TTURN+.4,t))
            if TBOOM<t<TBOOM+1.:RR['spine_03']=rx(.10*math.sin(min(1,(t-TBOOM)/.25)*math.pi))@RR['spine_03']
        return RR,h,0.,off
    x,y=walkpos(t)
    if t<TSTOP:
        RW,hw=WALK.at(t-TWALK);RR=dict(RW);h=hw*np.array((1,0,1));look(RR,.12*math.sin(t*1.3),.02)
        if TTURNX+1<t<TSTOP-1:look(RR,-.55*ss(TTURNX+1.2,TTURNX+2,t),.05)   # looks at the cells
    else:
        RW,hw=WALK.at(TSTOP-TWALK);RB,hb=IDLE.at(t);u=ss(TSTOP,TSTOP+.4,t);RR={k:lerpR(RW[k],RB[k],u) for k in RW};h=hw*np.array((1,0,1))*(1-u)+hb*np.array((1,0,1))*u
        look(RR,0,-.12*ss(TSTOP+.5,TSTOP+1.2,t))
    return RR,h,yawf(t),np.array((x,y,0.))
SKN=[str(k) for k in Z['skin']];HDN=[str(k) for k in Z['head']];BASE={};WW={}
for k in SKN:
    a=np.empty(len(G[k].data.vertices)*3,np.float32);G[k].data.vertices.foreach_get('co',a);BASE[k]=a.reshape(-1,3).astype(float);w=Z['w_'+k].astype(np.float32);WW[k]=w/np.maximum(w.sum(1,keepdims=True),1e-6)
    if k in('shirt','pants'):G[k].modifiers.new('su','SUBSURF').render_levels=1;q=G[k].modifiers.new('so','SOLIDIFY');q.thickness=.003;q.offset=-1
HB={k:G[k].matrix_world.copy() for k in HDN};hb=BI['head']
def pose_man(t):
    RR,h,yw,off=man(t);R,P=fk(RR,h);Y=rz(yw);P=(Y@P.T).T+off;R=np.einsum('ij,bjk->bik',Y,R)
    for k in SKN:V=skin(BASE[k],WW[k],R,P);G[k].data.vertices.foreach_set('co',V.astype(np.float32).ravel());G[k].data.update()
    M=np.eye(4);M[:3,:3]=R[hb]@R0[hb].T;M[:3,3]=P[hb]-M[:3,:3]@P0[hb];M=Matrix(M.tolist())
    for k in HDN:G[k].matrix_world=M@HB[k]
    return Vector(P[hb])+Vector((0,0,.08)),M@Vector((0,FY+.01,EZ-.03)),R,P
# ================= the cell
w=bpy.data.worlds.new('W');s.world=w;w.use_nodes=True;WN=w.node_tree;WN.nodes['Background'].inputs[0].default_value=(.01,.012,.02,1)
v=WN.nodes.new('ShaderNodeVolumeScatter');v.inputs['Density'].default_value=.05;v.inputs['Anisotropy'].default_value=.3;WN.links.new(v.outputs[0],WN.nodes['World Output'].inputs['Volume'])
wh=rough_noise(mat('WH',(.30,.31,.34),.22,0,coat=.6),4,.15,.32);dk=rough_noise(mat('DK',(.02,.022,.028),.28,.5),5,.18,.40);gd=rough_noise(mat('GD',(1.,.56,.14),.17,1),6,.12,.28);fl=rough_noise(mat('FL',(.02,.021,.026),.05,0,coat=1.),2.2,.03,.14)
led=mat('LED',(1,1,1),.5,emit=2.5,ecol=(.6,.8,1));red=mat('RED',(1,.02,.01),.4,emit=60,ecol=(1,.02,.005));redl=mat('REDL',(1,.02,.01),.4,emit=60,ecol=(1,.02,.005))
def emis(m):return m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
def ecol(m):return m.node_tree.nodes['Principled BSDF'].inputs['Emission Color']
gl=bpy.data.materials.new('GLASS');gl.use_nodes=True;b=gl.node_tree.nodes['Principled BSDF'];b.inputs['Transmission Weight'].default_value=1;b.inputs['Roughness'].default_value=.02;b.inputs['Base Color'].default_value=(.85,.95,1,1);b.inputs['IOR'].default_value=1.45
CW,CD,CH=1.6,1.6,3.2
box((0,0,-.05),(12,12,.1),fl,0);box((0,-5,-.04),(10,6.5,.1),rough_noise(mat('CF',(.16,.16,.17),.35,0),3,.2,.5),0)
for sx in(-1,1):
    box((sx*(CW+.15),0,CH/2),(.3,2*CD+.3,CH),wh,.02,seg=3)
    for z in(.6,1.4,2.2):box((sx*(CW-.01),0,z),(.04,2*CD-.2,.035),gd,.006)
    box((sx*(CW-.03),0,CH-.15),(.06,2*CD,.06),led,0)
box((0,CD+.15,CH/2),(2*CW+.6,.3,CH),dk,.02);[box((x,CD-.01,CH/2),(.035,.04,CH-.4),gd,.006) for x in(-1.0,-.35,.35,1.0)]
box((0,0,CH+.05),(2*CW+.6,2*CD+.6,.1),wh,.02);box((0,0,CH-.02),(.25,2*CD-.4,.03),led,0)
def beam(r=.0045,m=red):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=1,location=(0,0,0),vertices=12);o=bpy.context.object;o.data.materials.append(m);o.visible_shadow=False;return o
def setb(o,a,b):
    a,b=Vector(a),Vector(b);d=b-a;o.location=(a+b)/2;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.scale=(1,1,max(d.length,1e-4))
LB=[];rd=random.Random(2)
for sx in(-1,1):
    for k,(y,z) in enumerate(((-.9,.55),(-.2,1.05),(.6,.4),(.9,1.6),(-.5,1.9),(.2,2.5))):
        p=(sx*(CW-.06),y,z);box(p,(.10,.16,.16),dk,.015);bpy.ops.mesh.primitive_cylinder_add(radius=.035,depth=.03,location=(sx*(CW-.115),y,z),rotation=(0,math.pi/2,0));bpy.context.object.data.materials.append(redl);LB.append(p)
BEAMS=[]
for a,b in[(0,9),(1,6),(2,10),(3,7),(4,11),(5,8),(6,4),(7,1),(0,8),(2,9),(5,10)]:
    A=Vector(LB[a])+Vector((-.12*np.sign(LB[a][0]),0,0));B=Vector(LB[b])+Vector((-.12*np.sign(LB[b][0]),0,0))
    ok=True
    for u in np.linspace(0,1,40):           # keep his walking lane (x=0) and the door free
        q=A+(B-A)*u
        if abs(q.x)<.55 and q.z<2.05:ok=False
    if ok:o=beam();setb(o,A,B);BEAMS.append(o)
# the mirror beam: from a box on the left wall, across in front of his face to the right wall
BIN=beam(.006);BOUT=beam(.006);BOX_IN=box((-CW+.06,-.45,1.62),(.1,.16,.16),dk,.015);BOX_R=box((CW-.06,-.45,1.62),(.1,.16,.16),dk,.015)
CTRL=Vector((.80,CD-.2,2.15));box((CTRL.x,CD-.08,CTRL.z),(.42,.12,.34),dk,.02);CL_LED=[box((CTRL.x-.12+.08*i,CD-.145,CTRL.z+.1),(.04,.01,.04),redl,0) for i in range(4)]
SPM=mat('SP',(1,.5,.1),.5,emit=60,ecol=(1,.5,.12));SPK=[]
for k in range(80):
    d=Vector((rd.uniform(-1,1),rd.uniform(-1.4,-.1),rd.uniform(-.3,1.2))).normalized()*rd.uniform(2,6);SPK.append((beam(.0022,SPM),d,rd.uniform(.0,.12)))
bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=CTRL+Vector((0,-.08,0)));FLASH=bpy.context.object;FM=mat('FL2',(1,1,1),.5,emit=60,ecol=(1,.6,.25));FLASH.data.materials.append(FM);FLASH.visible_shadow=False
# glass front with sliding door
for x0,x1 in((-CW,-.55),(.55,CW)):box(((x0+x1)/2,-CD,CH/2),(x1-x0,.025,CH),gl,0)
DOOR=box((0,-CD-.06,CH/2-.05),(1.1,.02,CH-.1),gl,0);HANDLE=box((.50,-CD-.09,1.2),(.03,.04,.55),gd,.01)
box((0,-CD,CH-.06),(2*CW+.3,.10,.12),dk,.02);SM=mat('STRIP',(1,1,1),.5,emit=30,ecol=(1,.02,.01));box((0,-CD-.055,CH-.06),(1.4,.01,.02),SM,0)
box((3,-6.2,CH/2),(24,.3,CH),dk,.02);box((3,-4,-.04),(24,5,.1),rough_noise(mat('CF2',(.16,.16,.17),.35,0),3,.2,.5),0);box((8.45,-1.75,CH/2),(13,.3,CH),wh,.02);box((-5.45,-1.75,CH/2),(7,.3,CH),wh,.02)
box((3,-3.9,CH+.05),(24,4.8,.1),dk,.02);[box((x,-3.9,CH-.02),(1.6,.12,.03),led,0) for x in(0,2.5,5,7.5,10)]
# six cells across the corridor, each with a gold mask on the floor; the seventh has the photo
MV=np.array([v.co[:] for v in G['mask'].data.vertices]);mc=MV.mean(0)
def mask_copy(loc,rot):
    me=bpy.data.meshes.new('m7');me.from_pydata([tuple(v-mc) for v in MV],[],[tuple(p.vertices) for p in G['mask'].data.polygons]);me.materials.append(bpy.data.materials['GOLD']);o=bpy.data.objects.new('m7',me);s.collection.objects.link(o);o.location=loc;o.rotation_euler=rot;return o
CELLX=[1.0+1.0*i for i in range(6)];PHX=7.25
for i,x in enumerate(CELLX+[PHX]):
    box((x,-5.22,CH/2),(.92,.02,CH),gl,0);box((x+.5,-5.7,CH/2),(.08,1.0,CH),wh,.01);box((x,-5.22,2.55),(.92,.05,.05),dk,.01)
    if i<6:mask_copy((x+.05*math.sin(i*2),-5.65,.045),(math.pi/2+.25*math.sin(i*3),0,.6*math.sin(i*1.7)))
    else:
        pm=bpy.data.materials.new('PHOTO');pm.use_nodes=True;nt=pm.node_tree;ti=nt.nodes.new('ShaderNodeTexImage');ti.image=bpy.data.images.load(HERE+'photo.jpg');nt.links.new(ti.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']);nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.6
        box((x,-5.203,1.45),(.25,.004,.31),mat('PAPER',(.9,.88,.82),.7),0)
        me=bpy.data.meshes.new('ph');me.from_pydata([(-.105,0,-.13),(.105,0,-.13),(.105,0,.13),(-.105,0,.13)],[],[(0,1,2,3)]);uv=me.uv_layers.new(name='uv')
        for l in me.loops:uv.data[l.index].uv=[(0,0),(1,0),(1,1),(0,1)][l.vertex_index]
        me.materials.append(pm);PHO=bpy.data.objects.new('photo',me);s.collection.objects.link(PHO);PHO.location=(x,-5.2005,1.47)
        box((x,-5.199,1.62),(.06,.003,.03),mat('TAPE',(.85,.8,.6),.5),0)
# speaker high in the corner of the cell
SPK_M=mat('SPKLED',(1,.05,.02),.4,emit=0,ecol=(1,.05,.02));SPKP=Vector((-1.30,1.30,2.92))
box(SPKP,(.34,.20,.22),dk,.02);[box(SPKP+Vector((.0,-.105,-.07+.035*i)),(.26,.012,.012),gd,0) for i in range(5)];SPLED=box(SPKP+Vector((.13,-.106,.085)),(.025,.01,.025),SPK_M,0)
# scratches on the inside of the front glass: six counted and crossed out, and a seventh
SCR=mat('SCR',(.9,.92,.95),.4,emit=1.2,ecol=(.9,.95,1))
for i in range(6):box((-1.10+.045*i,-1.585,1.42+.008*math.sin(i*3)),(.009,.004,.18),SCR,0,rot=(0,.06*math.sin(i*5),0))
box((-.99,-1.585,1.42),(.32,.004,.01),SCR,0,rot=(0,-.45,0));box((-.74,-1.585,1.42),(.009,.004,.18),SCR,0,rot=(0,.05,0))
# the laser that burns his sleeve, the ember and the smoke
BURN=beam();EMB_M=mat('EMB',(1,.4,.1),.5,emit=40,ecol=(1,.45,.12));bpy.ops.mesh.primitive_uv_sphere_add(radius=.012);EMB=bpy.context.object;EMB.data.materials.append(EMB_M)
SMK_M=bpy.data.materials.new('SMK');SMK_M.use_nodes=True;bb=SMK_M.node_tree.nodes['Principled BSDF'];bb.inputs['Base Color'].default_value=(.55,.55,.58,1);bb.inputs['Alpha'].default_value=.18;bb.inputs['Roughness'].default_value=1
SMK=[]
for k in range(26):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=10,ring_count=6);o=bpy.context.object;o.data.materials.append(SMK_M);o.visible_shadow=False;SMK.append((o,rd.uniform(0,1.2),Vector((rd.uniform(-.06,.06),rd.uniform(-.06,.06),rd.uniform(.25,.45)))))
def spot(nm,loc,e,size,col,blend=.4,soft=.05):
    l=bpy.data.lights.new(nm,'SPOT');l.energy=e;l.spot_size=size;l.spot_blend=blend;l.color=col;l.shadow_soft_size=soft;o=bpy.data.objects.new(nm,l);s.collection.objects.link(o);o.location=loc;return o
def aim(o,to):o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z','Y').to_euler()
CORL=[light((x,-3.9,2.8),(x,-3.9,0),70,(.75,.85,1),1.2) for x in(0,3,6)]
CELLL=[light((x,-5.7,2.5),(x,-5.7,0),12,(.6,.7,1),.5) for x in CELLX+[PHX]]
L1=light((-.8,-2.2,2.4),(0,0,1.5),60,(1,.92,.80),.5);L2=light((1.6,-1.4,1.2),(0,0,1.3),18,(.55,.75,1),1.)
KR=spot('KR',(0,1.3,2.4),180,.35,(1,.85,.65),.5,.08);KF=spot('KF',(-.7,-1.5,2.1),120,.35,(1,.93,.8),.5,.08)
RL=[]
for sx in(-1,1):
    l=bpy.data.lights.new('R','AREA');l.energy=5;l.color=(1,.05,.02);l.size=.8;o=bpy.data.objects.new('R',l);s.collection.objects.link(o);o.location=(sx*(CW-.1),0,1.2);o.rotation_euler=Vector((-sx,0,0)).to_track_quat('-Z','Y').to_euler();RL.append(o)
AL=bpy.data.lights.new('AL','POINT');AL.color=(1,.03,.01);ALo=bpy.data.objects.new('AL',AL);s.collection.objects.link(ALo);ALo.location=(0,0,CH-.3)
XL=bpy.data.lights.new('X','POINT');XL.color=(1,.5,.2);XLo=bpy.data.objects.new('X',XL);s.collection.objects.link(XLo);XLo.location=CTRL+Vector((0,-.25,0))
ML=bpy.data.lights.new('X2','POINT');ML.color=(1,.05,.02);ML.shadow_soft_size=.02;MLo=bpy.data.objects.new('X2',ML);s.collection.objects.link(MLo)
for o in s.collection.objects:
    if o.type=='LIGHT':o.visible_camera=False;o.visible_transmission=False;o.visible_volume_scatter=not o.name.startswith('K');o.visible_glossy=o.name.startswith(('X','G'))
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;c.sensor_fit='VERTICAL';c.sensor_height=36;c.clip_start=.03;c.dof.use_dof=True
LEDM=bpy.data.materials['LED']
# plan B contact beam height: the top of his hood at TAL
_,_,R_,P_=pose_man(TBURN);FA=Vector(P_[BI['lowerarm_l']]*.45+P_[BI['hand_l']]*.55);setb(BURN,(-CW+.12,FA.y,FA.z),(CW-.12,FA.y,FA.z));box((-CW+.06,FA.y,FA.z),(.1,.16,.16),dk,.015);box((CW-.06,FA.y,FA.z),(.1,.16,.16),dk,.015)
BX=OFFY-.45;BOX_IN.location.y=BX;BOX_R.location.y=BX
rs=random.Random(9);SHK=[(rs.uniform(0,6.28),rs.uniform(0,6.28)) for _ in range(3)]
def shake(t,t0,amp,dur=.5):
    if t<t0 or t>t0+dur:return Vector((0,0,0))
    u=(t-t0)/dur;a=amp*(1-u)**2;return Vector((a*math.sin(t*61+SHK[0][0]),0,a*math.sin(t*53+SHK[1][0])))
KEEP=[(16.4,22.3),(65.8,69.2)]
def frame(t):
    HEAD,MASK,R,P=pose_man(t);sh=shot(t)
    for i,o in enumerate(BEAMS):
        on=t>.3+.05*i and not(t>TOFF+.06*i);fl=TOFF+.06*i-.25<t<TOFF+.06*i and int(t*40)%2==0
        o.hide_render=not on or fl
    BURN.hide_render=not(.3<t<TOFF)
    # the ember and smoke on his sleeve
    fa=Vector(P[BI['lowerarm_l']]*.45+P[BI['hand_l']]*.55)+Vector((0,-.04,0));u=t-TBURN
    EMB.hide_render=not(0<=u<4.);EMB.location=fa;emis(EMB_M).default_value=40*math.exp(-max(u,0)*.8)
    for o,t0,v in SMK:
        w_=u-t0*1.6
        if w_<0 or w_>2.6 or u<0:o.hide_render=True;continue
        o.hide_render=False;o.location=fa+v*w_+Vector((.05*math.sin(w_*3+t0*9),0,0));o.scale=[.015+.05*w_]*3
    # mirror beam
    src=Vector((-CW+.12,BX,1.62));dst=Vector((CW-.12,BX,1.62));hit=MASK+Vector((-.03,-.07,0));BOUT.hide_render=True;MLo.hide_render=True
    BIN.hide_render=not(.3<t<TOFF+.25)
    if t<THIT:setb(BIN,src,dst)
    else:
        setb(BIN,src,hit);g_=eo(THIT,THIT+.25,t);setb(BOUT,hit,hit+(CTRL+Vector((0,-.06,0))-hit)*g_);BOUT.hide_render=not(t<TOFF+.25);MLo.hide_render=BOUT.hide_render;MLo.location=hit+Vector((0,-.12,0));ML.energy=4
    # a glint on the mask when he notices it
    if TM0+3<t<TTURN:MLo.hide_render=False;MLo.location=MASK+Vector((-.05,-.10,.02));ML.energy=2.5*(.6+.4*math.sin(t*9))
    u=t-TBOOM;FLASH.hide_render=not(0<=u<.6);FLASH.scale=[.05+.35*eo(0,.12,u)]*3;emis(FM).default_value=80*(1-ss(.05,.6,u))
    XL.energy=0 if u<0 else 400*math.exp(-u*3)+(15 if u<6 else 0)*(.5+.5*math.sin(u*37))
    for o,d,t0 in SPK:
        v_=u-t0
        if v_<0 or v_>1.1:o.hide_render=True;continue
        o.hide_render=False;p=CTRL+Vector((0,-.1,0))+d*v_+Vector((0,0,-4.9*v_*v_));vel=d+Vector((0,0,-9.8*v_));setb(o,p,p-vel.normalized()*min(.35,vel.length*.04))
    for o in CL_LED:o.hide_render=u>0
    # speaker LED talks with the Keeper
    kv=any(a<=t<b for a,b in KEEP);emis(SPK_M).default_value=(30*(.5+.5*math.sin(t*23)*math.sin(t*7)) if kv else 1.5)
    lon=(t>.3)*(1-ss(TOFF,TOFF+1.,t));emis(redl).default_value=60*lon;[setattr(o.data,'energy',5*lon) for o in RL]
    emis(LEDM).default_value=(2.5*ss(0,.4,t))*(1 if t<TOFF or t>TOFF+.9 or int(t*25)%3 else .1)+1.5*ss(TOFF+.9,TOFF+1.4,t)
    dx=1.05*ss(TDOOR,TDOOR+.9,t);DOOR.location.x=dx;HANDLE.location.x=.5+dx;gr=ss(TDOOR-.1,TDOOR,t);ecol(SM).default_value=(1-gr*.9,.02+.98*gr,.01+.29*gr,1)
    for o in(KR,KF):aim(o,HEAD)
    KF.location=HEAD+Vector((-.7,-1.5,.55));KR.location=HEAD+Vector((0,1.3,.85));KF.data.energy=(150 if sh in('S1','S2','S3','S4b','S5','S6') else 50) if t<TWALK else 90
    mx=P[BI['pelvis']][0]
    if sh=='S1':cp=HEAD+Vector((.26,-1.25+.35*ss(0,4.2,t),-.08));tg=HEAD+Vector((0,0,-.12));c.lens=35;st=2.4
    elif sh=='S2':cp=Vector((.4,-2.75+.2*ss(4.2,10.5,t),1.3));tg=Vector((0,0,1.25));c.lens=24;st=3.5
    elif sh=='S3':cp=HEAD+Vector((.12,-.95,-.30));tg=HEAD+Vector((0,0,-.12));c.lens=30;st=2.4
    elif sh=='S4a':cp=Vector((-.35,-.35,1.55));tg=SPKP+Vector((0,0,-.05));c.lens=38-6*ss(16,19.6,t);st=2.8
    elif sh=='S4b':cp=HEAD+Vector((.30,-.85,-.55));tg=HEAD+Vector((-.05,0,.05));c.lens=28;st=2.4
    elif sh=='S5':cp=Vector((-1.10,-2.10,1.45));tg=Vector((-.62,0,1.40));c.lens=30;st=1.6
    elif sh=='S6':cp=Vector((.95,-1.40,1.15));tg=Vector((-.1,-.45,1.05));c.lens=18;st=3.5
    elif sh=='D1':cp=HEAD+Vector((.16,-.78+.12*ss(TM0,TTURN,t),.13));tg=HEAD+Vector((0,0,-.1));c.lens=40;st=2.4
    elif sh=='D2':cp=Vector((.05,-1.5,HEAD.z-.22));tg=Vector((.28,BX+.85,HEAD.z+.08));c.lens=24;st=2.8
    elif sh=='S8':cp=Vector((-1.25,-4.75,1.55));tg=Vector((.15,-1.9,1.05));c.lens=22;st=4
    elif sh=='S9':cp=Vector((mx-1.9,-2.15,1.55));tg=Vector((mx+.6,-4.8,.85));c.lens=22;st=4
    elif sh=='S10':cp=Vector((PHX-.25,-2.55,1.75));tg=Vector((PHX,-5.2,1.42));c.lens=32+10*ss(64.5,69.2,t);st=2.8
    else:cp=Vector((PHX+.03,-4.70+.12*ss(69.2,END,t),1.47));tg=Vector((PHX,-5.2,1.46));c.lens=50;st=2.8
    if sh=='S5':fd=(Vector((-.92,-1.585,1.42))-cp).length*(1-ss(29.5,30.6,t))+(HEAD-cp).length*ss(29.5,30.6,t)
    elif sh in('S10','S11'):fd=(Vector((PHX,-5.2,1.45))-cp).length
    elif sh=='S4a':fd=(SPKP-cp).length
    else:fd=(HEAD-cp).length
    cp=cp+shake(t,TBOOM,.05,.8)+shake(t,TBURN,.012,.3)+Vector((.004*math.sin(t*1.3),0,.003*math.sin(t*1.7)))
    co.location=cp;co.rotation_euler=(tg-cp).to_track_quat('-Z','Y').to_euler();c.dof.focus_distance=fd;c.dof.aperture_fstop=st
s.render.engine='CYCLES';s.cycles.samples=SP;s.cycles.use_denoising=True;s.cycles.max_bounces=8;s.cycles.transmission_bounces=8;s.cycles.volume_bounces=0;s.cycles.sample_clamp_indirect=4;s.cycles.volume_step_rate=3;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=int(SC*100);s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Punchy';s.view_settings.exposure=.35;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
TOON=os.environ.get('STYLE')=='flat'
if TOON:
    # ---------- flat 2D materials
    def hexv(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in(0,2,4))
    for o in s.objects:
        if o.type!='MESH':continue
        for sl in o.material_slots:
            m=sl.material
            if not m or not m.use_nodes:continue
            b=m.node_tree.nodes.get('Principled BSDF')
            if not b:continue
            em=b.inputs['Emission Strength'].default_value
            if em>3:continue
            bc=b.inputs['Base Color'];nm=m.name.lower()
            if nm in('photo','smk','paper','tape'):continue
            # cut texture links so colours are flat
            for l in list(bc.links):m.node_tree.links.remove(l)
            for l in list(b.inputs['Roughness'].links):m.node_tree.links.remove(l)
            for l in list(b.inputs['Normal'].links):m.node_tree.links.remove(l)
            cc=bc.default_value[:3];met=b.inputs['Metallic'].default_value
            if met>.5 and cc[0]>.5:cc=hexv('F2B632')   # gold
            elif max(cc)<.03:cc=hexv('2A2E3A')          # black cloth/walls -> dark slate
            b.inputs['Base Color'].default_value=(*cc,1);b.inputs['Metallic'].default_value=0;b.inputs['Roughness'].default_value=1;b.inputs['Coat Weight'].default_value=0
            b.inputs['Specular IOR Level'].default_value=0
            if 'glass' in nm:b.inputs['Transmission Weight'].default_value=1;b.inputs['Roughness'].default_value=0
    for k in[str(q) for q in Z['skin']]+[str(q) for q in Z['head']]:
        for sl in G[k].material_slots:
            m=sl.material
            if m and m.use_nodes and m.node_tree.nodes.get('Principled BSDF'):
                n=m.node_tree.nodes['Principled BSDF'];nm=(m.name+k).lower()
                for l in list(n.inputs['Base Color'].links):m.node_tree.links.remove(l)
                for l in list(n.inputs['Normal'].links):m.node_tree.links.remove(l)
                n.inputs['Subsurface Weight'].default_value=0 if 'Subsurface Weight' in n.inputs else 0
                if nm.startswith('cor'):continue
                if 'mask' in nm or 'gold' in nm or 'trim' in nm:n.inputs['Base Color'].default_value=(*hexv('F2B632'),1)
                elif 'shoe' in nm or 'sole' in nm:n.inputs['Base Color'].default_value=(*hexv('E8E6E0'),1)
                elif 'skin' in nm or 'body' in nm:n.inputs['Base Color'].default_value=(*hexv('C68A64'),1)
                elif 'eye' in nm or 'lash' in nm or 'brow' in nm or 'hair' in nm:n.inputs['Base Color'].default_value=(*hexv('17141A'),1)
                elif 'lace' in nm or 'cord' in nm or k.startswith('Cylinder'):n.inputs['Base Color'].default_value=(*hexv('E8E6E0'),1)
                else:n.inputs['Base Color'].default_value=(*hexv('2B2F3D'),1)
    for mn in('GOLD','GTRIM'):
        m=bpy.data.materials.get(mn)
        if not m:continue
        nt=m.node_tree;[nt.nodes.remove(n) for n in list(nt.nodes)];b=nt.nodes.new('ShaderNodeBsdfPrincipled');out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(b.outputs[0],out.inputs[0])
        b.inputs['Base Color'].default_value=(*hexv('F2B632'),1);b.inputs['Roughness'].default_value=1;b.inputs['Specular IOR Level'].default_value=0
    s.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.36,.42,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=1
    for l in list(s.world.node_tree.links):
        if l.to_socket.name=='Volume':s.world.node_tree.links.remove(l)
    vl=s.view_layers[0];vl.use_pass_normal=vl.use_pass_diffuse_color=vl.use_pass_diffuse_direct=vl.use_pass_diffuse_indirect=vl.use_pass_object_index=vl.use_pass_z=vl.use_pass_emit=True
    MAN=set([str(q) for q in Z['skin']]+[str(q) for q in Z['head']])
    for i,o in enumerate(s.objects):o.pass_index=(1+sorted(MAN).index(o.name)) if o.name in MAN else 100+(i%150)
    s.render.image_settings.media_type='MULTI_LAYER_IMAGE';s.render.image_settings.file_format='OPEN_EXR_MULTILAYER';s.render.image_settings.color_depth='16';
    s.cycles.use_denoising=True
    for o in s.objects:
        if o.type=='MESH' and any(sl.material and sl.material.name=='GLASS' for sl in o.material_slots):o.visible_camera=False
    
for f in FR:
    t=f/FPS;frame(t);s.render.filepath=os.path.abspath(f'{OUT}/'+('f' if TOON else 'c')+f'_{f:04d}.'+('exr' if TOON else 'jpg'));T0=time.time();bpy.ops.render.render(write_still=True);print('Z c',f,shot(t),round(time.time()-T0),flush=True)
