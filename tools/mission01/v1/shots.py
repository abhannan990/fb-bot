"""MISSION 01, 10 shots. World: pier along +Y (deck z=0), gate at y=46, sea both sides. He faces -Y when yaw=0."""
import json,os
from anim import *
FPS=24
TL=json.load(open(D+'cut.json')) if os.path.exists(D+'cut.json') else [3.2,3.6,2.8,2.6,3.2,2.8,2.4,1.8,1.4,4.6]
NM='ABCDEFGHIJ'
_c={}
def clip(n,loop=True):
    if n not in _c:_c[n]=Clip(n,loop)
    return _c[n]
ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
def look(yaw=0,pitch=0,up=0.):
    return yaw,pitch,up
# he films himself: right hand holds a selfie stick, the lantern hangs from his hand. head() is relative to the lens
TK=np.load(D+'talk.npy') if os.path.exists(D+'talk.npy') else .5+.5*np.sin(np.arange(1200)*1.3)
SELF='ABDEHJ'
STICK=.46
BT=json.load(open(D+'beats.json')) if os.path.exists(D+'beats.json') else [.95,1.9,2.9]   # shot B: one mask | one lantern | zero plan | let's go
def tk(k,t):
    i=(sum(TL[:NM.index(k)])+t)*FPS;return float(np.interp(i,np.arange(len(TK)),TK)) if t>=0 else 0.
W=lambda n,v,o=.3:(lambda t:clip(n).at(t*v+o))
SH=dict(
 A=dict(body=W('q_Walk_Loop',1.),yaw=0.,start=(0,21.,0),lamp=1,head=lambda t,n:(.62*(ss(1.05,1.4,t)-ss(2.3,2.65,t)),-.10*(ss(1.05,1.4,t)-ss(2.3,2.65,t)),.7),gaze=lambda t,n:(.35*(ss(.95,1.15,t)-ss(2.2,2.4,t)),0),blink=[1.0,2.3,4.2],wide=lambda t:.5*ss(1.6,1.9,t),wind=(-1.,.35,.1),ws=700),
 B=dict(body=W('q_Idle_Loop',2.2),yaw=0.,start=(0,16.,0),lamp=1,head=lambda t,n:(.17*np.sin((t-BT[1])*11)*ss(BT[1],BT[1]+.1,t)*(1-ss(BT[2]-.15,BT[2],t)),-.05*ss(BT[2],BT[2]+.15,t),.75),gaze=lambda t,n:(0,0),blink=[BT[1]+.05],wide=lambda t:.9*ss(BT[2],BT[2]+.1,t),wind=(-1.,.3,.1),ws=700),
 C=dict(body=W('q_Walk_Loop',.8),yaw=np.pi,start=(0,14.,0),lamp=2,blink=[],wind=(-1.,-.2,.15),ws=600),
 D=dict(body=W('q_Sprint_Loop',.92),yaw=np.pi,start=(0,17.,0),lamp=1,head=lambda t,n:(.75*(ss(.75,.95,t)-ss(1.35,1.6,t)),0,.6),gaze=lambda t,n:(.4*(ss(.7,.85,t)-ss(1.3,1.45,t)),0),blink=[1.4],wide=lambda t:.8,wind=(-.35,-1.,-.10),ws=230,mass=.62,bend=1.6),
 E=dict(body=W('q_Idle_Loop',1.9),yaw=np.pi,start=(0,31.,0),lamp=1,head=lambda t,n:(.0-.16*(ss(.55,.85,t)-ss(2.45,2.75,t)),.36*(ss(.55,.85,t)-ss(2.45,2.75,t)),.7),gaze=lambda t,n:(-.25*(ss(.45,.6,t)-ss(2.35,2.5,t)),.40*(ss(.45,.6,t)-ss(2.35,2.5,t))),blink=[.45,2.45,3.0],wide=lambda t:0.,wind=(-1.,-.4,.1),ws=700),
 F=dict(body=lambda t:clip('q_Crouch_Idle_Loop').at(t),yaw=np.pi/2+.5,start=(.55,31.5,0),lamp=0,reach=1,head=lambda t,n:(0,.15,.5),blink=[],wind=(-1.,.2,.1),ws=600),
 G=dict(none=1),
 H=dict(body=W('q_Idle_Loop',2.),yaw=0.,start=(0,37.6,0),lamp=3,head=lambda t,n:(.62*(ss(.1,.4,t)-ss(.95,1.25,t))+.14*np.sin((t-1.3)*12)*ss(1.3,1.4,t)*(1-ss(1.9,2.1,t)),0,.7),gaze=lambda t,n:(.3*(ss(.0,.25,t)-ss(.85,1.05,t)),0),blink=[.9],wide=lambda t:.8*ss(1.1,1.3,t),wind=(-1.,.4,.05),ws=400),
 I=dict(none=1),
 J=dict(body=W('q_Idle_Loop',1.5),yaw=np.pi,start=(0,51.,0),lamp=3,head=lambda t,n:(.6*(ss(1.0,1.25,t)-ss(1.7,2.0,t))-.5*(ss(2.0,2.3,t)-ss(2.6,2.9,t)),0,.75),gaze=lambda t,n:(.3*(ss(.9,1.1,t)-ss(1.6,1.8,t))-.3*(ss(1.9,2.1,t)-ss(2.5,2.7,t)),0),blink=[.95,2.55,3.9],wide=lambda t:.7*(1-ss(.8,1.,t))+.5*ss(3.,3.2,t),wind=(-1.,.3,.1),ws=160),
)
PR=30
SPREAD=1
def act(k):
    global PR;PR=66 if k=='D' else 30   # the run needs longer to settle the cloak
    s=SH[k];n=round(TL[NM.index(k)]*FPS);fr=[]
    if s.get('none'):return None
    stay=k in'BEFHJ';F0=[]
    for i in range(-PR,n):
        t=i/FPS;RR,hip=s['body'](t+3.);RR=dict(RR);hip=hip.copy();
        if stay:hip=hip*np.array((1,1,1))
        else:hip=hip*np.array((1,0,1))
        w=1.
        t_=tk(k,t)
        if k in SELF:selfie_arm(RR,1.,.02*np.sin(t*2.3+NM.index(k)))
        elif s.get('lamp'):lamp_arm(RR,1.,.28)
        if k!='F':RR['_curl']=1
        else:push_arm(RR,.95*(1-ss(.9,1.7,t)))
        hd=s.get('head');y,p,st=hd(t,n/FPS) if hd else (0,0,.4)
        if k in SELF:y+=-.17+.05*np.sin(t*2.9+1)+.04*np.sin(t*5.1);p+=.03+.075*t_+.02*np.sin(t*4.3)
        for b,q in(('neck_01',.45),('head',1.)):RR[b]=rz(y*q)@rx(p*q)@lerpR(RR[b],np.eye(3),st)
        if i<-PR+16:   # start in the neutral pose so that the cloth can follow
            u=ss(-PR,-PR+16,i);R0c={b:R0[BI[b]] for b in RR if b in BI};RR={b:lerpR(R0c[b],RR[b],u) for b in R0c};RR.update({'_curl':1} if k!='F' else {});hip=np.array(P0[BI['pelvis']])*(1-u)+hip*u
        R,P=fk(RR,hip);F0.append((R,P))
    X=np.zeros((len(F0),3)) if stay else rootmotion(F0,FPS)
    if not stay:   # even speed, small foot-driven changes left in
        v=np.gradient(X[:,1]);v2=np.convolve(np.pad(v,12,'edge'),np.ones(13)/13,'same')[12:-12];v=.75*v2+.25*v;X[:,1]=np.cumsum(v);X[:,1]-=X[PR,1]
    base=float(P0[BI['foot_l']][2]);low=np.array([min(f[1][BI['foot_l']][2],f[1][BI['foot_r']][2],f[1][BI['ball_l']][2]+.055,f[1][BI['ball_r']][2]+.055) for f in F0]);dz=base-low;
    dz=np.full(len(F0),np.percentile(dz[PR:],88)) if k in'D' else np.convolve(np.pad(dz,3,'edge'),np.ones(7)/7,'valid')
    Y=rz(s['yaw']);st=np.array(s['start'],float);sw=np.zeros(2);sv=np.zeros(2);gp=None;gv=np.zeros(3);swa=[]
    for i,(R,P) in enumerate(F0):
        t=(i-PR)/FPS;off=X[i]+np.array((0,0,dz[i]));P=(Y@(P+off).T).T+st;R=Y@R
        g=.5*(P[BI['middle_01_r']]+P[BI['middle_02_r']])+np.array((0,0,-.02));vel=(g-gp)*FPS if gp is not None else gv;acc=(vel-gv)*FPS if gp is not None and i>1 else np.zeros(3);gp=g;gv=vel
        for _ in range(4):sv+=(-9.8/.30*sw-np.clip(acc[:2],-14,14)/.30-3.2*sv)/FPS/4;sw+=sv/FPS/4
        bl=max([0]+[np.exp(-((t-b)/.055)**2)*1.15 for b in s['blink']]);gz=s['gaze'](t,n/FPS) if 'gaze' in s else (0,0)
        fr.append(dict(R=R,P=P,grip=g,swing=np.clip(sw,-.6,.6).copy(),blink=min(1.,bl),wide=float(s['wide'](t)) if 'wide' in s else 0.,gaze=gz,talk=tk(k,t),yaw=s['yaw']))
    return fr
