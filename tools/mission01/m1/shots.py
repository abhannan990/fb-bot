"""MISSION 01, 10 shots. World: pier along +Y (deck z=0), gate at y=46, sea both sides. He faces -Y when yaw=0."""
import json,os
from anim import *
FPS=24
TL=json.load(open(D+'cut.json')) if os.path.exists(D+'cut.json') else [2.6,2.6,3.2,2.6,3.0,3.2,2.2,2.4,2.4,5.0]
NM='ABCDEFGHIJ'
_c={}
def clip(n,loop=True):
    if n not in _c:_c[n]=Clip(n,loop)
    return _c[n]
ss=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
def look(yaw=0,pitch=0,up=0.):
    return yaw,pitch,up
# per shot: body(t)->(RR,hip) ; yaw ; start ; head(t)->(yaw,pitch,stabilise) ; gaze(t) ; blink times ; lantern?
SH=dict(
 A=dict(body=lambda t:clip('q_Walk_Loop').at(t*1.05),yaw=np.pi,start=(0,4.,0),lamp=1,blink=[],wind=(-1.,.35,.1),ws=900),
 B=dict(body=lambda t:clip('q_Walk_Loop').at(t*1.05+.3),yaw=np.pi,start=(0,9.,0),lamp=1,head=lambda t,n:(0,.03,.6),gaze=lambda t,n:(0,-.02),blink=[1.25],wind=(-1.,-.5,.1),ws=800),
 C=dict(body=lambda t:clip('q_Idle_Loop').at(t),yaw=np.pi+.15,start=(0,14.,0),lamp=1,head=lambda t,n:(-.42*ss(.5,1.0,t)+.62*ss(1.7,2.3,t),.0-.06*ss(1.7,2.3,t),.7),gaze=lambda t,n:(-.30*ss(.35,.6,t)+.30*ss(.9,1.2,t)+.28*ss(1.55,1.8,t)-.2*ss(2.2,2.5,t),0),blink=[.55,1.72],wind=(-1.,-.2,.15),ws=700),
 D=dict(body=lambda t:clip('q_Walk_Loop').at(t),yaw=np.pi,start=(0,16.,0),lamp=1,blink=[],wind=(-1.,.2,.1),ws=700),
 E=dict(body=lambda t:clip('q_Sprint_Loop').at(t*.92),yaw=np.pi,start=(0,17.,0),lamp=1,lift=.1,head=lambda t,n:(.0,.0,.55),gaze=lambda t,n:(0,0),blink=[],wind=(-.15,-1.,.02),ws=700,mass=.62,bend=1.6),
 F=dict(body=lambda t:clip('q_Idle_Loop').at(t*1.3),yaw=np.pi-.1,start=(0,31.,0),lamp=1,liftf=lambda t:.55*ss(.85,1.55,t),head=lambda t,n:(.10-.34*ss(1.0,1.5,t)+.24*ss(2.5,2.95,t),.30*ss(1.0,1.5,t)-.32*ss(2.5,2.95,t),.6),gaze=lambda t,n:(-.22*ss(.85,1.1,t)+.22*ss(2.4,2.6,t),.30*ss(.85,1.1,t)-.30*ss(2.4,2.6,t)),blink=[.88,2.42],wide=lambda t:1-ss(.6,.9,t),wind=(-1.,-.4,.1),ws=800),
 G=dict(body=lambda t:clip('q_Crouch_Idle_Loop').at(t),yaw=np.pi/2+.5,start=(.55,31.5,0),lamp=0,reach=1,head=lambda t,n:(0,.15,.5),blink=[],wind=(-1.,.2,.1),ws=600),
 H=dict(none=1),
 I=dict(body=lambda t:clip('q_Walk_Loop').at(t*1.3),yaw=np.pi,start=(0,40.2,0),lamp=0,blink=[],wind=(-1.,-.5,.05),ws=350),
 J=dict(body=lambda t:clip('q_Idle_Loop').at(t),yaw=np.pi,start=(0,51.,0),lamp=0,head=lambda t,n:(.45-.45*ss(1.3,2.0,t),.12-.14*ss(1.3,2.0,t),.75),gaze=lambda t,n:(.25-.25*ss(1.1,1.45,t),.05-.06*ss(1.1,1.45,t)),blink=[1.15,2.9],wide=lambda t:0,wind=(-1.,.3,.1),ws=160),
)
PR=30
SPREAD=1
def act(k):
    s=SH[k];n=round(TL[NM.index(k)]*FPS);fr=[]
    if s.get('none'):return None
    stay=k in'CFGJ';F0=[]
    for i in range(-PR,n):
        t=i/FPS;RR,hip=s['body'](t+3.);RR=dict(RR);hip=hip.copy();
        if stay:hip=hip*np.array((1,1,1))
        else:hip=hip*np.array((1,0,1))
        w=1.
        if s.get('lamp'):lf=s['liftf'](t) if 'liftf' in s else s.get('lift',0.);lamp_arm(RR,1.,lf)
        hd=s.get('head');y,p,st=hd(t,n/FPS) if hd else (0,0,.4)
        for b,q in(('neck_01',.45),('head',1.)):RR[b]=rz(y*q)@rx(p*q)@lerpR(RR[b],np.eye(3),st)
        if i<-PR+16:   # start in the neutral pose so that the cloth can follow
            u=ss(-PR,-PR+16,i);R0c={b:R0[BI[b]] for b in RR};RR={b:lerpR(R0c[b],RR[b],u) for b in RR};hip=np.array(P0[BI['pelvis']])*(1-u)+hip*u
        R,P=fk(RR,hip);F0.append((R,P))
    X=np.zeros((len(F0),3)) if stay else rootmotion(F0,FPS)
    if not stay:   # even speed, small foot-driven changes left in
        v=np.gradient(X[:,1]);v2=np.convolve(np.pad(v,12,'edge'),np.ones(13)/13,'same')[12:-12];v=.75*v2+.25*v;X[:,1]=np.cumsum(v);X[:,1]-=X[PR,1]
    base=float(P0[BI['foot_l']][2]);low=np.array([min(f[1][BI['foot_l']][2],f[1][BI['foot_r']][2],f[1][BI['ball_l']][2]+.055,f[1][BI['ball_r']][2]+.055) for f in F0]);dz=base-low;
    dz=np.full(len(F0),np.percentile(dz[PR:],88)) if k in'E' else np.convolve(np.pad(dz,3,'edge'),np.ones(7)/7,'valid')
    Y=rz(s['yaw']);st=np.array(s['start'],float);sw=np.zeros(2);sv=np.zeros(2);gp=None;gv=np.zeros(3);swa=[]
    for i,(R,P) in enumerate(F0):
        t=(i-PR)/FPS;off=X[i]+np.array((0,0,dz[i]));P=(Y@(P+off).T).T+st;R=Y@R
        g=.5*(P[BI['middle_01_r']]+P[BI['middle_02_r']])+np.array((0,0,-.02));vel=(g-gp)*FPS if gp is not None else gv;acc=(vel-gv)*FPS if gp is not None and i>1 else np.zeros(3);gp=g;gv=vel
        for _ in range(4):sv+=(-9.8/.30*sw-np.clip(acc[:2],-14,14)/.30-3.2*sv)/FPS/4;sw+=sv/FPS/4
        bl=max([0]+[np.exp(-((t-b)/.055)**2)*1.15 for b in s['blink']]);gz=s['gaze'](t,n/FPS) if 'gaze' in s else (0,0)
        fr.append(dict(R=R,P=P,grip=g,swing=np.clip(sw,-.6,.6).copy(),blink=min(1.,bl),wide=float(s['wide'](t)) if 'wide' in s else 0.,gaze=gz))
    return fr
