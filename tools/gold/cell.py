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
# ================= timeline (seconds)
TK0,TKH=6.1,7.25        # plan A: kick starts, foot hits glass
TB0,TAL=11.2,13.9        # plan B: sneak starts, hood touches the laser (alarm)
TM0,TTURN,THIT,TBOOM=15.4,17.9,18.4,18.8   # mirror close-up, turns into the beam, beam hits mask, box explodes
TOFF,TE0,TDOOR,TWALK,TSTOP,TGRD=19.2,20.3,20.7,22.0,24.6,24.3
SHOTS=[(0,'A'),(2.6,'A2'),(5.0,'B'),(9.2,'B2'),(TB0,'C'),(TM0,'D1'),(TTURN-.25,'D2'),(TE0,'E')]
shot=lambda t:[n for a,n in SHOTS if t>=a][-1]
# ================= the man
IDLE=anim.Clip('q_Idle_Loop',loop=True);WALK=anim.Clip('q_Walk_Loop',loop=True);SNK=anim.Clip('sneak')
def legrot(RR,side,a,b):
    """thigh forward by a (rad, toward -y), knee bend b"""
    for bn,ang in((f'thigh_{side}',-a),(f'calf_{side}',-a+b),(f'foot_{side}',-a+b),(f'ball_{side}',-a+b)):RR[bn]=rx(ang)@RR[bn]
def look(RR,yaw,pitch):
    for b,q in(('neck_01',.4),('head',1.)):RR[b]=rz(yaw*q)@rx(pitch*q)@RR[b]
def man(t):
    """returns RR, hip(world), extra (dict)"""
    if t<TK0-.6 or (TM0<=t<TWALK):                       # idle in the middle
        RR,h=IDLE.at(t);RR=dict(RR);h=h*np.array((1,0,1));y0=0.
        if t<TK0:look(RR,.35*math.sin(t*2.1)*ss(.6,1.2,t)*(1-ss(2.4,2.8,t)),.05);y0=0.
        if TM0<=t:
            y0=-.15*ss(TTURN,THIT,t)                       # leans into the beam
            yaw=.20*ss(TM0+.3,TM0+.9,t)-.75*ss(TTURN,TTURN+.45,t)+.75*ss(TBOOM+.7,TBOOM+1.3,t);look(RR,yaw,-.06+.10*ss(TM0+.6,TM0+1.2,t)-.10*ss(TTURN,TTURN+.4,t))
            if TBOOM<t<TBOOM+1.:RR['spine_03']=rx(.10*math.sin(min(1,(t-TBOOM)/.25)*math.pi))@RR['spine_03']   # flinch
        h=h+np.array((0,y0,0));return RR,h
    if t<TB0:                                              # plan A: walk to the glass, kick, hop
        RR,h=IDLE.at(t);RR=dict(RR);h=h*np.array((1,0,1));y=-.72*ss(TK0-.6,TK0+.2,t);h=h+np.array((0,y,0))
        ch=ss(TK0+.35,TK0+.85,t)                           # anticipation: knee up, lean back
        ext=ei(TKH-.15,TKH,t)*(1-ss(TKH+.25,TKH+.6,t))     # snap out
        down=ss(TKH+.25,TKH+.6,t)
        legrot(RR,'r',(1.25*ch+.30*ext)*(1-down)+.25*down,(1.7*ch-1.6*ext)*(1-down)+1.5*down)
        RR['spine_02']=rx(.22*ch*(1-down))@RR['spine_02']
        if t>TKH+.35:                                      # hop on the left foot, right foot held up
            u=t-(TKH+.35);hop=abs(math.sin(u*math.pi/.42))*.09*ss(TKH+.35,TKH+.6,t)*(1-ss(TB0-.6,TB0-.2,t));h=h+np.array((.05*math.sin(u*2.2),.04*math.sin(u*1.7),hop))
            for q,sx in(('l',1),('r',-1)):RR['upperarm_'+q]=ry(sx*.9*ss(TKH+.35,TKH+.7,t))@RR['upperarm_'+q]
            look(RR,.25*math.sin(u*5),.25)
        if TKH<=t<TKH+.35:look(RR,0,.15*ss(TKH,TKH+.1,t))
        return RR,h
    if t<TM0:                                              # plan B: sneak in from the back, alarm, jump up and back off
        if t<TAL:
            RR,h=SNK.at((t-TB0)*.62+.3);RR=dict(RR);h=h.copy();h[1]+=1.2;h[0]*=.3;look(RR,0,-.05)
        else:
            RA,ha=SNK.at((TAL-TB0)*.62+.3);ha=ha.copy();ha[1]+=1.2;ha[0]*=.3;RB,hb=IDLE.at(t);hb=hb*np.array((1,0,1))+np.array((ha[0],ha[1],0))
            u=eo(TAL,TAL+.3,t);RR={k:lerpR(RA[k],RB[k],u) for k in RA};h=ha*(1-u)+hb*u+np.array((0,.35*eo(TAL,TAL+.5,t),.10*math.sin(min(1,(t-TAL)/.35)*math.pi)))
            look(RR,.5*math.sin((t-TAL)*12)*ss(TAL+.4,TAL+.7,t)*(1-ss(TAL+2.3,TAL+2.6,t)),.1)
            for q,sx in(('l',1),('r',-1)):RR['upperarm_'+q]=ry(sx*1.0*(eo(TAL,TAL+.2,t)-ss(TAL+1.2,TAL+1.8,t)))@RR['upperarm_'+q]
        return RR,h
    # walk out, stop when the guard's shadow falls on him
    if t<TWALK:RR,h=IDLE.at(t);RR=dict(RR);h=h*np.array((1,0,1))+np.array((0,-.15,0));look(RR,0,.03);return RR,h
    tw=min(t,TSTOP)-TWALK;RW,hw=WALK.at(tw);hw=hw*np.array((1,0,1))+np.array((0,-.15-1.016*tw,0))
    if t<TSTOP:RR=dict(RW);h=hw;look(RR,.15*math.sin(tw*1.7),0)
    else:
        RB,hb=IDLE.at(t);hb=hb*np.array((1,0,1))+np.array((0,hw[1],0));u=ss(TSTOP,TSTOP+.35,t);RR={k:lerpR(RW[k],RB[k],u) for k in RW};h=hw*(1-u)+hb*u
        look(RR,-.55*eo(TSTOP+.1,TSTOP+.45,t),.05)
    return RR,h
SKN=[str(k) for k in Z['skin']];HDN=[str(k) for k in Z['head']];BASE={};WW={}
for k in SKN:
    a=np.empty(len(G[k].data.vertices)*3,np.float32);G[k].data.vertices.foreach_get('co',a);BASE[k]=a.reshape(-1,3).astype(float);w=Z['w_'+k].astype(np.float32);WW[k]=w/np.maximum(w.sum(1,keepdims=True),1e-6)
    if k in('shirt','pants'):G[k].modifiers.new('su','SUBSURF').render_levels=1;q=G[k].modifiers.new('so','SOLIDIFY');q.thickness=.003;q.offset=-1
HB={k:G[k].matrix_world.copy() for k in HDN};hb=BI['head']
def pose_man(t):
    RR,h=man(t);R,P=fk(RR,h)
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
        if abs(q.x)<.42 and q.z<2.05:ok=False
    if ok:o=beam();setb(o,A,B);BEAMS.append(o)
YC=.10;ZC=None    # the low beam his hood touches in plan B (height set from the pose)
BC=beam()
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
box((0,-6,CH/2),(14,.3,CH),dk,.02);[box((x,-5.84,1.6),(.06,.04,2.8),led,0) for x in(-4,-2,2,4)]
# guard (just out of frame): torch + long shadow
gm=mat('GU',(.01,.01,.012),.6);GUARD=bpy.data.objects.new('GUARD',None);s.collection.objects.link(GUARD)
for p,sz in(((0,0,1.0),(.26,.42,1.1)),((0,0,1.72),(.24,.22,.26)),((0,-.12,.32),(.18,.14,.64)),((0,.12,.32),(.18,.14,.64)),((-.25,.2,1.2),(.5,.09,.09)),((0,0,1.9),(.3,.3,.05))):o=box(p,sz,gm,.05,seg=3);o.parent=GUARD
def spot(nm,loc,e,size,col,blend=.4,soft=.05):
    l=bpy.data.lights.new(nm,'SPOT');l.energy=e;l.spot_size=size;l.spot_blend=blend;l.color=col;l.shadow_soft_size=soft;o=bpy.data.objects.new(nm,l);s.collection.objects.link(o);o.location=loc;return o
def aim(o,to):o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z','Y').to_euler()
GB=spot('GB',(4.6,-3.6,1.5),3500,.9,(1,.9,.75),.3);aim(GB,(-1,-3.2,0));GT=spot('GT',(1.7,-3.4,1.25),500,.35,(1,.95,.85),.4,.02)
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
_,_,R_,P_=pose_man(TAL);ZC=P_[hb][2]+.20;YC=P_[hb][1]-.02;setb(BC,(-CW+.12,YC,ZC),(CW-.12,YC,ZC));box((-CW+.06,YC,ZC),(.1,.16,.16),dk,.015);box((CW-.06,YC,ZC),(.1,.16,.16),dk,.015)
rs=random.Random(9);SHK=[(rs.uniform(0,6.28),rs.uniform(0,6.28)) for _ in range(3)]
def shake(t,t0,amp,dur=.5):
    if t<t0 or t>t0+dur:return Vector((0,0,0))
    u=(t-t0)/dur;a=amp*(1-u)**2;return Vector((a*math.sin(t*61+SHK[0][0]),0,a*math.sin(t*53+SHK[1][0])))
def frame(t):
    HEAD,MASK,R,P=pose_man(t);sh=shot(t)
    # lasers on one by one, die after the explosion
    for i,o in enumerate(BEAMS):
        on=t>.15+.04*i and not(t>TOFF+.06*i);fl=TOFF+.06*i-.25<t<TOFF+.06*i and int(t*40)%2==0
        o.hide_render=not on or fl
    BC.hide_render=not(TB0-.5<t<TOFF+.3)
    # mirror beam
    beamy=-.45;src=Vector((-CW+.12,beamy,1.62));dst=Vector((CW-.12,beamy,1.62))
    hit=MASK+Vector((-.03,-.07,0));BOUT.hide_render=True;MLo.hide_render=True
    BIN.hide_render=not(TM0-.6<t<TOFF+.25);BOX_IN.hide_render=False
    if t<THIT:setb(BIN,src,dst)
    else:
        setb(BIN,src,hit);g=eo(THIT,THIT+.25,t);setb(BOUT,hit,hit+(CTRL+Vector((0,-.06,0))-hit)*g);BOUT.hide_render=not(t<TOFF+.25);MLo.hide_render=BOUT.hide_render;MLo.location=hit+Vector((0,-.12,0));ML.energy=4
    # explosion
    u=t-TBOOM;FLASH.hide_render=not(0<=u<.6);FLASH.scale=[.05+.35*eo(0,.12,u)]*3;emis(FM).default_value=80*(1-ss(.05,.6,u))
    XL.energy=0 if u<0 else 400*math.exp(-u*3)+(15 if u<6 else 0)*(.5+.5*math.sin(u*37))
    for o,d,t0 in SPK:
        v=u-t0
        if v<0 or v>1.1:o.hide_render=True;continue
        o.hide_render=False;p=CTRL+Vector((0,-.1,0))+d*v+Vector((0,0,-4.9*v*v));vel=d+Vector((0,0,-9.8*v));setb(o,p,p-vel.normalized()*min(.35,vel.length*.04))
    for o in CL_LED:o.hide_render=u>0
    # alarm and room light
    alarm=ss(TAL,TAL+.1,t)*(1-ss(TOFF,TOFF+.4,t));pul=.5+.5*math.sin(t*2*math.pi*2.2)
    AL.energy=alarm*(250*pul);emis(LEDM).default_value=2.5*(1-alarm*.85)*(1 if t<TOFF or t>TOFF+.9 or int(t*25)%3 else .1)+1.5*ss(TOFF+.9,TOFF+1.4,t)
    ecol(LEDM).default_value=(.6+.4*alarm,.8*(1-alarm),1*(1-alarm),1)
    lon=(t>.15)*(1-ss(TOFF,TOFF+1.,t));emis(redl).default_value=60*lon;[setattr(o.data,'energy',5*lon) for o in RL]
    # door
    dx=1.05*(1-eo(0,.45,t))+1.05*ss(TDOOR,TDOOR+.9,t);bo=.03*math.sin(min(1,max(0,(t-.45)/.3))*math.pi*2)*(1-min(1,max(0,(t-.45)/.3)))
    DOOR.location.x=dx+bo;HANDLE.location.x=.5+dx+bo;gr=ss(TDOOR-.1,TDOOR,t);ecol(SM).default_value=(1-gr*.9,.02+.98*gr,.01+.29*gr,1)
    # glass flex at the kick
    k=t-TKH;DOOR.location.y=-CD-.06-(.025*math.exp(-k*9)*math.sin(k*70) if k>0 else 0)
    # guard
    GUARD.location=(2.4+2.6*(1-eo(TGRD,TGRD+.6,t)),-3.6,0);GB.data.energy=3500*ss(TGRD-.3,TGRD+.2,t);GT.location=GUARD.location+Vector((-.7,.2,1.25));aim(GT,HEAD);GT.data.energy=500*ss(TGRD+.5,TGRD+.6,t)
    # key lights on the mask
    for o in(KR,KF):aim(o,HEAD)
    KF.location=HEAD+Vector((-.7,-1.5,.55));KR.location=HEAD+Vector((0,1.3,.85));KF.data.energy=(220 if t<3 else 120) if sh not in('D2','D1') else 50
    # camera
    if sh=='A':cp=Vector((.4,-2.9+.25*ss(0,3,t),1.3));tg=Vector((0,0,1.25));c.lens=24;st=3.5
    elif sh=='A2':cp=HEAD+Vector((.28,-1.25+.15*ss(2.6,5,t),-.12));tg=HEAD+Vector((0,0,-.15));c.lens=32;st=2.8
    elif sh=='B2':cp=Vector((.40,-1.52,1.0));tg=Vector((0,P[hb][1],P[hb][2]-.5));c.lens=15;st=3.5
    elif sh=='B':cp=Vector((1.40,-1.0,1.15));tg=Vector((-.02,-.95,1.0));c.lens=14;st=4
    elif sh=='C':cp=Vector((.75,-1.5,.85+.25*ss(TAL,TAL+.4,t)));tg=Vector((0,P[hb][1]*.5+.3,P[hb][2]-.35));c.lens=18;st=3.5
    elif sh=='D1':cp=HEAD+Vector((.16,-.78+.12*ss(TM0,TTURN,t),.13));tg=HEAD+Vector((0,0,-.1));c.lens=40;st=2.4
    elif sh=='D2':cp=Vector((.22,-1.45,HEAD.z-.25))+Vector((0,0,0));tg=Vector((.18,.4,HEAD.z+.08));c.lens=24;st=2.8
    else:cp=Vector((-1.5+.35*ss(TE0,30,t),-5.3,1.7-.15*ss(TE0,30,t)));tg=Vector((.3,-2.4+1.0*(1-ss(TWALK,TSTOP,t)),.85));c.lens=24+4*ss(TSTOP,TSTOP+1.5,t);st=4
    cp=cp+shake(t,TKH,.03)+shake(t,TBOOM,.05,.8)+shake(t,TAL,.015,.4)
    co.location=cp;co.rotation_euler=(tg-cp).to_track_quat('-Z','Y').to_euler();c.dof.focus_distance=(HEAD-cp).length;c.dof.aperture_fstop=st
s.render.engine='CYCLES';s.cycles.samples=SP;s.cycles.use_denoising=True;s.cycles.max_bounces=8;s.cycles.transmission_bounces=8;s.cycles.volume_bounces=0;s.cycles.sample_clamp_indirect=4;s.cycles.volume_step_rate=3;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=int(SC*100);s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Punchy';s.view_settings.exposure=.35;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94
for f in FR:
    t=f/FPS;frame(t);s.render.filepath=os.path.abspath(f'{OUT}/c_{f:04d}.jpg');T0=time.time();bpy.ops.render.render(write_still=True);print('Z c',f,shot(t),round(time.time()-T0),flush=True)
