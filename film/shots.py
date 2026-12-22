import math
from mathutils import Vector
SHOTS={}
def _e():
    import json,__main__ as m
    if hasattr(m,'VEN'):m.VEN.update(json.load(open('/home/user/bl/env_all.json')))
_e()
def S_():
    import __main__ as m
    if hasattr(m,'Act'):return m
    import story;return story
def shot(id_,st,who,L,**k):
    def d(f):SHOTS[id_]=dict(set=st,who=who,len=L,f=f,**k);return f
    return d
def yw(a,b):return math.atan2(b[0]-a[0],-(b[1]-a[1]))
FAM=['rosa','lily','mia'];
CH=(.10,.86)      # Rosa's feet, chair behind her
def eye(A,w):
    a=A[w];return a.M()@Vector((a.off[0],a.off[1]-.10-a.lean*.4,{'voss':1.62,'crane':1.62,'rosa':1.45,'dana':1.45,'lily':1.12,'mia':1.12}[w]+a.off[2]))
def rosasit(A,l,at,hands='lap',lean=.10,p=0,r=0,k=.75,**f):
    a=A['rosa'];m_=S_();m_.O['R-skirt'].hide_render=True;a.body(CH[0],CH[1],f.pop('yaw',0),(0,.33,-.33),lean,f.pop('tw',0),T=l+3,br=1);a.feet((.02,-.04,0),(-.02,-.02,0));a.head(at,p=p,r=r,k=k)
    if hands=='lap':
        for s,g in(('L',1),('R',-1)):a.hand(s,(g*.055,.02-.012*g,.70+.012*g),(-g*.85,-.5,-.1),(0,.15,-1),.35,True)
    a.face(l=l,**f);return a
def roomlight(m,k=26,kp=(1.5,.2,1.35),t=(.2,.9,1.0),r=30,rp=(-1.2,2.0,2.1)):
    m.keyl(kp,t,k,(1,.62,.30),size=.5);m.riml(rp,t,r,(.45,.62,1))
# ------------------------------------------------ ROOM
@shot('give','room',FAM+['dana'],5.2)
def give(l,A,s):
    m=S_();ky=m.ky;m.vis('rosa','lily','mia',*(['dana'] if 'dana' in A else []));gv=ky(l,(0,0),(1.0,0),(2.0,1));tk=ky(l,(2.1,0),(2.8,1));ea=ky(l,(3.4,0),(4.3,1))
    L=A['lily'];LP=(.62,.42);L.body(*LP,yw(LP,(CH[0]+.02,CH[1]+.30)),(0,-.02*gv,0),lean=.10+.10*gv,T=l);L.feet((0,0,0),(0,0,0))
    rosasit(A,l,tuple(Vector((.45,.45,.92)).lerp(Vector((.3,.5,.6)),ky(l,(3.7,0),(4.0,1)))),hands=None,lean=.12+.05*tk,r=-.06,brow=.55,up=.4,smile=.15+.55*tk,low=.4,yaw=.18)
    R=A['rosa'];b=m.prop('BR',lambda:m.sets.loaf((0,0,0)));re=eye(A,'rosa');le=eye(A,'lily')
    c0=Vector((.52,.52,.72));c1=Vector((.34,.72,.80));c=c0.lerp(c1,gv);c.z+=.02*tk
    b.location=c;b.rotation_euler=(.25,-.12,yw(LP,CH)+.15)
    d=(c1-c0).normalized();sd=Vector((-d.y,d.x,0))
    for h,g in(('L',-1),('R',1)):
        L.hand(h,c-d*.085+sd*(-g*-.095)*1+Vector((0,0,-.045)) if 0 else c-d*.09+sd*(.10*(1 if h=='L' else -1))*-1*-1+Vector((0,0,-.05)),d*.9+Vector((0,0,.25)),(0,0,1),.35)
    for h,g in(('L',1),('R',-1)):
        a=c+d*.10+sd*(-.11*g)*-1*-1+Vector((0,0,-.03));rest=Vector((CH[0]+g*.09,CH[1]-.03+.0,.70));q=rest.lerp(a,ky(l,(1.3,0),(2.1,1)));R.hand(h,q,(-d*.8+Vector((0,0,.1))),(-sd*g*.7*-1+Vector((0,0,.6))),.5)
    L.head(re,r=.05,k=.8);L.face('l1',2.3,l,sad=.35-.7*tk,fear=.15)
    M=A['mia'];MP=(-.46,.74);M.body(*MP,yw(MP,c1),lean=.12,T=l);M.arms(.4);M.head(c,k=.8);M.face(l=l,sad=-.2,fear=.2)
    m.camera((-.30+.04*l,-1.30+.05*l,1.12),(.36,.80,.84),36,3.2,foc=re.lerp(le,.5));roomlight(m)
@shot('bridge','room',FAM+['dana'],2.4)
def dana1(l,A,s):
    m=S_();ky=m.ky;m.vis('dana');D=A['dana'];DP=(-1.25,-.35);t=(.35,.7,.95);k=ky(l,(0,0),(1.4,1));D.body(*DP,yw(DP,t),T=l,lean=.04);D.arms();D.head(t,r=-.10*k,p=.03);D.face('d1',.55,l,brow=-.2+1.1*k,up=.3*k,smile=-.35,low=.5*k)
    h=eye(A,'dana');m.camera((-.52+.02*l,.30,1.42),h+Vector((0,0,-.05)),58,2.4,foc=h);m.keyl((.3,.4,1.5),h,16,(1,.62,.32),size=.5);m.riml((-1.9,-1.3,2.1),h,30,(.45,.62,1))
@shot('burst','room',['rosa','lily','mia','voss'],3.4)
def burst(l,A,s):
    m=S_();ky=m.ky;m.vis('voss');en=ky(l,(.15,0),(.95,1));V=A['voss'];p=Vector((-1.95,-.42,0)).lerp(Vector((-.95,-.10,0)),en);t=Vector((.45,.6,.9));w=math.sin(l*13)*(1-en)*(l>.15)
    V.body(p.x,p.y,yw(p,t)+w*.05,(0,0,abs(w)*.03-.02),lean=.10+.05*en,tw=w*.10,T=l*1.8,br=2.2);V.feet((0,-.10*w,.03*max(0,w)),(0,.10*w,.03*max(0,-w)))
    lo=ky(l,(.9,0),(1.15,-1),(1.7,-1),(2.0,1),(3.4,.8));V.head((.45,.6+lo*.5,.95),k=.8,p=.02);op,_=m.lipv('v1',l-.7);V.face('v1',.7,l,brow=-1,smile=-.5,up=.1,low=.4)
    pn=m.prop('pin',m.pin);sh=.03*math.sin(l*21)*op
    V.hand('R',(-.36,-.20,1.40+sh),(.10,-.95,.30),(.95,.10,.15),1.25,True);m.held(pn,V,'R',(.085,.19,.035),(math.pi/2,0,0));V.hand('L',(.36,-.20+sh,.95),(.05,-.75,-.65),(-1,0,0),1.2,True)
    h=eye(A,'voss');m.camera((.34,.62,1.16),Vector((-.95,-.12,1.36)).lerp(h,.35),34,2.8,foc=h,sh=.004+.006*op);m.keyl((.6,-.3,1.35),h,26,(1,.60,.30),size=.5);m.riml((-1.9,-1.4,2.2),h,45,(.45,.62,1))
@shot('shield','room',['rosa','lily','mia','voss'],3.8)
def shield(l,A,s):
    m=S_();ky=m.ky;m.vis('rosa','mia','lily');j=ky(l,(.05,0),(.42,1));M=A['mia'];p=Vector((-.55,.72,0)).lerp(Vector((-.26,.22,0)),j);t=Vector((-.95,-.15,1.62));w=math.sin(l*16)*(1-j)
    M.body(p.x,p.y,yw(p,t)*.75,(0,0,abs(w)*.03),lean=-.04,T=l*1.6,br=1.6);tr=.006*math.sin(l*31)
    for h,g in(('L',1),('R',-1)):M.hand(h,(g*(.16+.17*j),-.05-.03*j,.62+.24*j+tr),(g*.95,-.15,.35),(0,-1,.1),.05,True)
    M.head(t,k=.85,r=.04*math.sin(l*2.3));M.face('m1',.55,l,sad=.75,fear=.55)
    rosasit(A,l,(-.6,.1,1.2),lean=.02,brow=.9,up=.7,smile=-.35,tw=.0);L=A['lily'];LP=(.60,.50);L.body(*LP,yw(LP,t),lean=-.05,T=l);L.arms();L.head(t);L.face(l=l,sad=.5,fear=.9)
    h=eye(A,'mia');m.camera((-.80+.02*l,-1.02+.05*l,1.02),h+Vector((.17,0,-.06)),38,3.2,foc=h,sh=.002);roomlight(m,24,(.95,-.35,1.4),h,34);m.upd();m.tear(M,ky(l,(.7,.02),(3.4,.9)))
@shot('button','room',['rosa','lily','mia','voss'],5.2)
def button(l,A,s):
    m=S_();ky=m.ky;m.vis('rosa');t=Vector((-.95,-.10,1.62));k=ky(l,(.3,0),(1.5,1));lv=ky(l,(1.8,0),(3.4,1));look=Vector((.0,.3,.6)).lerp(t,k)
    a=rosasit(A,l,look,hands=None,lean=.06-.06*k,r=-.10*lv,brow=.5+.3*lv,up=.15+.75*k,smile=.1+.75*lv,low=.2+.4*lv,v='r1' if l<2.6 else 'r2',vo=1.6 if l<2.6 else 2.9);hh=ky(l,(2.4,0),(3.6,1));a.hand('R',Vector((-.05,-.02,.72)).lerp(Vector((-.045,.135,.80)),hh),(.80,-.12,.55),(.1,1,-.1),.35,True);a.hand('L',(.06,.02,.71),(-.85,-.5,-.1),(0,.15,-1),.35,True)
    h=eye(A,'rosa');m.camera((-.42+.015*l,-.10+.05*l,1.12),h+Vector((-.01,0,-.05)),60,2.2,foc=h);roomlight(m,17,(.95,.25,1.35),h,34);m.upd();m.tear(a,ky(l,(3.2,0),(5.2,.8)))
@shot('melt','room',['rosa','lily','mia','voss'],6.0)
def melt(l,A,s):
    m=S_();ky=m.ky;m.vis('voss');V=A['voss'];p=(-.95,-.10);k=ky(l,(.2,0),(1.2,1));g_=ky(l,(1.6,0),(3.6,1));V.body(*p,yw(p,CH),(0,0,-.012*g_),lean=.10-.10*k+.06*g_,T=l*1.5,br=1.8)
    V.hand('R',Vector((-.30,-.22,1.42)).lerp(Vector((-.27,-.08,.95)),ky(l,(.3,0),(1.6,1))),(-.02,-.35,-.95+1.7*(1-k)),(1,-.1,0),1.2-.6*k,True);V.hand('L',(.29,-.08,.92),(0,-.2,-1),(-1,0,0),.7,True)
    t=(CH[0],CH[1]+.3,1.08);V.head(t,k=.8,p=.05*g_,r=.07*g_);one=l<3.6;V.face('v2' if one else 'v6',1.2 if one else 4.0,l,brow=-1+1.0*k+1.0*g_,up=.9*k-.3*g_,smile=-.3*k-.25*g_,low=.5*g_)
    h=eye(A,'voss');m.camera((-.30+.012*l,.52-.03*l,1.46),h+Vector((0,0,-.05)),62,2.2,foc=h);m.keyl((.25,.35,1.45),h,17,(1,.62,.32),size=.5);m.riml((-1.9,-1.2,2.2),h,36,(.45,.62,1));m.upd();m.tear(V,ky(l,(2.4,0),(5.6,1)))
def low(a,l,p,yaw,at,k,**f):
    """man on his knees (k 0 stand .. 1 kneel)"""
    a.body(p[0],p[1],yaw,(0,.02*k,-.44*k),f.pop('lean',.06),f.pop('tw',0),T=f.pop('T',l),br=f.pop('br',1))
    for s_,g in(('L',1),('R',-1)):
        a.R.loc('IK-Foot.'+s_,g*.03*k,.34*k,.045*k);a.R.rot('IK-Foot.'+s_,1.15*k);a.R.loc('POLE-Leg.'+s_,g*.10*k,0,-.36*k)
KP=(-.10,.34)     # Voss kneels here, in front of Rosa
@shot('hug','room',['rosa','lily','mia','voss'],5.6)
def hug(l,A,s):
    m=S_();ky=m.ky;m.vis('voss','rosa');V=A['voss'];k=ky(l,(0,.35),(.9,1));t=Vector((CH[0],CH[1]+.28,1.10));low(V,l,KP,yw(KP,CH)*.8,t,k,lean=.10,T=l*1.6,br=2)
    re=eye(A,'rosa');to=ky(l,(1.7,0),(2.9,1));sob=math.sin(l*7)*.01*ky(l,(1,0),(2,1),(4.6,1),(5.6,.4))
    V.head(t,k=.9,r=.10*to,p=.02+sob);V.face('v3',1.0,l,brow=1,up=.4,smile=-.2+.75*ky(l,(2.8,0),(4.6,1)),low=.6,lid=.15*to);ve=eye(A,'voss')
    a=rosasit(A,l,ve,hands=None,lean=.20+.05*to,r=.08*to,brow=.8,up=.35,smile=.85,low=.8,lid=.12)
    c=ve+Vector((0,0,-.075));a.hand('L',Vector((CH[0]+.16,CH[1]-.10,.74)).lerp(c+Vector((.105,.075,-.075)),to),(-.05,-.55,.8) if to>.3 else (.2,-1,.3),(-1,-.15,0),.12);a.hand('R',(CH[0]-.12,CH[1]-.16,.735),(.7,-.7,.1),(0,0,-1),.3)
    V.hand('L',(CH[0]+.17,CH[1]-.20,.78),(-.3,.9,-.1),(-.2,0,-1),.5);V.hand('R',(CH[0]-.24,CH[1]-.14,.72),(.3,.9,-.1),(.2,0,-1),.5)
    m.camera((1.78-.05*l,.36+.02*l,1.16),(.0,.70,1.03),38,3.0,foc=ve.lerp(re,.5));roomlight(m,24,(1.45,1.0,1.7),(0,.6,1.0),34,(-1.6,-.4,2.1));m.upd();m.tear(V,1);m.tear(a,.85)
@shot('paid','room',['rosa','lily','mia','voss'],3.4)
def paid(l,A,s):
    m=S_();ky=m.ky;m.vis('voss','rosa');V=A['voss'];t=Vector((.62,.15,.98));low(V,l,KP,yw(KP,t)*.75,t,1,lean=.05,tw=.15,T=l*1.6,br=2);op,_=m.lipv('v4',l-.35);b=ky(l,(1.5,0),(1.75,1),(2.4,1),(2.9,.6))
    V.head(t,k=.85,p=.03-.05*op);V.face('v4',.35,l,brow=.35-.8*b,up=.5,smile=-.35,low=.5);V.hand('R',(-.26,-.24+.02*op,.70+.10*b),(.25,-.9,.35),(.3,.1,1),.25,True);V.hand('L',(.25,-.28-.03*op,.76+.14*b),(-.15,-.9,.4),(-.3,.1,1),.25,True)
    a=rosasit(A,l,(.0,.4,1.0),lean=.04,brow=.6,up=.1,smile=.1);h=eye(A,'voss');m.camera((.62-.02*l,-.80+.05*l,1.02),h+Vector((.02,0,-.10)),50,2.4,foc=h,sh=.002);m.keyl((1.2,-.1,1.4),h,19,(1,.62,.30),size=.5);m.riml((-1.3,1.2,2.0),h,38,(.45,.62,1));m.upd();m.tear(V,1)
@shot('kids','room',['rosa','lily','mia','voss'],4.6)
def kids(l,A,s):
    m=S_();ky=m.ky;m.vis('lily','mia');vt=Vector((-.10,.25,1.06));b=ky(l,(2.1,0),(2.6,1));L=A['lily'];M=A['mia'];LP=(.80,.62);MP=(.50,.52)
    L.body(*LP,yw(LP,vt)*.8,lean=.02,T=l);L.arms(.5);L.hand('R',(LP[0]-.16,LP[1]-.12,.60),(-.6,-.3,-.5),(0,0,-1),.3);L.head(vt.lerp(Vector((.5,.5,.75)),b*.6),r=-.05);L.face('l4',.25,l,sad=.75,fear=.15)
    M.body(*MP,yw(MP,vt)*.8,lean=0,T=l);M.hand('L',(.035,-.17,.72),(-.6,-.15,.75),(0,1,.1),.45,True);M.hand('R',(-.035,-.18,.69),(.6,-.15,.75),(0,1,.1),.45,True);M.head(vt,k=.85,r=.10*b);M.face('m2',2.35,l,sad=.65,fear=.2)
    e=eye(A,'lily').lerp(eye(A,'mia'),.5);f=eye(A,'lily').lerp(eye(A,'mia'),b);m.camera((-.02-.01*l,-.78+.05*l,.98),e+Vector((0,0,-.07)),46,2.8,foc=f);m.keyl((-.9,-.4,1.5),e,15,(1,.62,.30),size=.5);m.riml((1.8,1.7,2.0),e,36,(.45,.62,1));m.upd();m.tear(L,ky(l,(.3,.05),(4,.8)))
@shot('takeme','room',['rosa','lily','mia','voss'],2.6)
def takeme(l,A,s):
    m=S_();ky=m.ky;m.vis('voss');V=A['voss'];k=1-ky(l,(0,.15),(.75,1));t=Vector((-1.3,-1.2,1.5));low(V,l,KP,yw(KP,(.3,-1)),t,k,lean=.10*k+.03,T=l*1.8,br=2.2);V.R.r;tn=ky(l,(.35,0),(.85,1))
    V.head(Vector((.5,.5,.9)).lerp(t,tn),k=.8,p=.04);V.face('v8',.85,l,brow=.4-1.4*ky(l,(.2,0),(.8,1)),up=0,smile=-.45,low=.5,lid=.06);V.hand('R',(-.28,-.14,.90-.44*k),(.05,-.4,-.9),(1,0,0),1.25,True);V.hand('L',(.28,-.14,.90-.44*k),(-.05,-.4,-.9),(-1,0,0),1.25,True)
    h=eye(A,'voss');m.camera((-.42,-.78+.03*l,1.24),Vector((h.x,h.y,h.z*.75+.35)),44,2.6,foc=h,sh=.003);m.keyl((.95,-.35,1.5),h,22,(1,.60,.28),size=.5);m.riml((-1.4,1.3,2.1),h,46,(.45,.62,1));m.upd();m.tear(V,1,.8)
# ------------------------------------------------ OFFICE
def sitcrane(A,l,at,**f):
    a=A['crane'];a.body(.15,1.02,f.pop('yaw',0),(0,0,-.27),f.pop('lean',.10),f.pop('tw',0),T=l+1,br=f.pop('br',1));a.feet((0,0,0),(0,0,0));return a
def offlight(m,t,k=20,kp=(1.1,-.9,1.9),r=40,rp=(-1.3,2.2,2.3)):m.keyl(kp,t,k,(1,.70,.40),size=.6);m.riml(rp,t,r,(.45,.62,1))
def bundle(m,n):
    def mk():
        o=m.alley.boxes(n,[(0,0,0,.15,.066,.022)],m.bpy.data.materials['money'],.002);q=m.alley.boxes(n+'b',[(0,0,0,.024,.068,.0232)],m.bpy.data.materials['band'],.001);q.parent=o;return o
    o=m.prop('PR_'+n,mk)
    for c in o.children:c.hide_render=False
    return o
@shot('greed','office',['crane','dana','rosa','voss'],3.6)
def greed(l,A,s):
    m=S_();ky=m.ky;m.vis('crane');C=sitcrane(A,l,None);cy=(l%.8)/.8;up=ky(l,(2.6,0),(2.85,1));mv=math.sin(math.pi*cy);t=Vector((.1,.62,.86)).lerp(Vector((-2.2,-.6,1.45)),up)
    C.head(t,k=.8,r=.05*math.sin(l*2)*(1-up));C.face(l=l,brow=-.45+.5*up,up=.3+.6*up,smile=.95-1.1*up,lid=.26*(1-up),low=.6*(1-up))
    B=bundle(m,'cash1');hx=.02+.26*ky(cy,(0,0),(.55,1),(1,0));z=.90+.09*mv if up<.5 else .92;C.hand('L',(.40-hx,.60,z),(-.45,-.75,-.35),(-.6,.3,-.7),.75);C.hand('R',(-.10,.60,.88),(.5,-.75,-.2),(.6,.2,-.6),.6)
    m.held(B,C,'L',(.10,-.02,.035),(0,0,.5));h=eye(A,'crane');m.camera((-.36+.03*l,-.78+.04*l,1.30),(.10,.80,1.12),42,2.8,foc=h);offlight(m,h)
@shot('lie','office',['crane','dana','rosa','voss'],5.6)
def lie(l,A,s):
    m=S_();ky=m.ky;m.vis('crane','dana');C=sitcrane(A,l,None,lean=.02);d=Vector((-.62,-.28,1.50));op,_=m.lipv('c1',l-.5);g=ky(l,(1.2,0),(1.6,1),(2.4,.4),(3.2,1),(4.4,.6));C.head(d,k=.75,r=.10*math.sin(l*2.2),p=-.03*op);C.face('c1',.5,l,brow=.25,up=.75-.2*g,smile=.75,low=.6,look=(.02*math.sin(l*3.1),0))
    C.hand('L',(.29,-.30,.98+.12*g),(.25,-.6,.75),(-.2,.2,1),.2,True);C.hand('R',(-.27,-.32,.96+.10*g),(-.25,-.6,.75),(.2,.2,1),.2,True);D=A['dana'];D.body(-.72,-.36,yw((-.72,-.36),(.15,.9)),T=l);D.arms();D.head(eye(A,'crane'));D.face(l=l,brow=-.4)
    h=eye(A,'crane');m.camera((-.52+.02*l,-1.30+.05*l,1.55),(.08,.85,1.20),42,2.6,foc=h);offlight(m,h)
@shot('hello','office',['crane','dana','rosa','voss'],3.6)
def hello(l,A,s):
    m=S_();ky=m.ky;m.vis('dana','rosa','voss');k=ky(l,(.1,0),(1.1,1));c=Vector((.15,.85,1.30));D=A['dana'];DP=Vector((-.30,-.62)).lerp(Vector((-1.20,-.72)),k);w=math.sin(l*9)*(1-k)*(l>.1);D.body(DP.x,DP.y,yw(DP,c),(0,0,abs(w)*.02-.01),T=l);D.arms();D.head(c.lerp(Vector((-.2,-.8,1.4)),.6*k));D.face(l=l,brow=.1,smile=.1)
    R=A['rosa'];k2=ky(l,(.5,0),(1.6,1));RP=Vector((-.38,-1.25)).lerp(Vector((-.24,-.80)),k2);w=math.sin(l*8)*(1-k2);R.body(RP.x,RP.y,yw(RP,c),(0,0,abs(w)*.02-.02),lean=.10,T=l)
    for q,g in(('L',1),('R',-1)):R.hand(q,(g*.045,-.245,1.0+.02*g),(-g*.85,-.35,.2),(0,.6,-.7),.45,True)
    R.head(c,k=.85,r=-.06);R.face('r4',1.75,l,brow=.35,up=.45,smile=.9,low=.7,lid=.10);V=A['voss'];VP=(.10,-1.36);V.body(*VP,yw(VP,c),lean=.06,T=l*1.6,br=2);V.arms(1.2);V.head(c,k=.85,p=.05);V.face(l=l,brow=-1,smile=-.5,low=.4)
    h=eye(A,'rosa');m.camera((-.08-.01*l,.78+.03*l,1.36),(-.18,-.95,1.40),35,3.2,foc=h);offlight(m,h,20,(.95,.45,1.95),42,(-1.6,-2.2,2.3))
@shot('panic','office',['crane','dana','rosa','voss'],3.2)
def panic(l,A,s):
    m=S_();ky=m.ky;m.vis('crane');C=A['crane'];u=ky(l,(.15,0),(.6,1));C.body(.15,1.02+.10*u,0,(0,.02,-.27*(1-u)),lean=-.05*u,T=l*2.2,br=2.4);C.feet((0,0,0),(0,0,0));t=Vector((-.24,-.80,1.35)).lerp(Vector((.5,-1.2,1.6)),ky(l,(1.2,0),(1.5,1),(2.2,1),(2.5,0)));sh=.012*math.sin(l*23);C.head(t,k=.8,y=.05*math.sin(l*9));C.face('c2',.5,l,brow=1,up=1,smile=-.45,low=0,lid=-.12)
    for q,g in(('L',1),('R',-1)):C.hand(q,(g*(.27+.02*u),-.36-.05*u,1.02+.34*u+sh*g),(g*.12,-.25,1),(0,-1,.1),.08,True)
    import random;r=random.Random(5)
    for i in range(12):
        B=m.prop('note%d'%i,lambda:m.alley.boxes('nt',[(0,0,0,.15,.066,.0012)],m.bpy.data.materials['money'],0));t0=.35+r.random()*.7;q=l-t0;x0=r.uniform(-.55,.75);vx=r.uniform(-.35,.35);vz=r.uniform(1.2,2.4);fr=r.uniform(3,6);a0=r.random()*6
        if q<0:B.hide_render=True;continue
        z=.95+vz*(1-math.exp(-q*3))/3*1.6-.42*max(0,q-.35);B.location=(x0+vx*q+.05*math.sin(q*fr+a0),.55+r.uniform(-.35,.1)-.12*q,max(.80,z));B.rotation_mode='XYZ';B.rotation_euler=(q*fr+a0,.6*math.sin(q*fr),a0+q)
    h=eye(A,'crane');m.camera((-.06,-.62+.06*l,1.40),h+Vector((0,0,-.09)),42,2.8,foc=h,sh=.004);offlight(m,h,22)
@shot('thief','office',['crane','dana','rosa','voss'],3.7)
def thief(l,A,s):
    m=S_();ky=m.ky;m.vis('crane','dana');C=A['crane'];CP=(.02,.02);C.body(*CP,.25,(0,0,-.02),lean=.18,T=l*1.4,br=1.6);C.hand('L',(.06,.20,.93),(-.3,.1,-1),(0,1,0),.6,True);C.hand('R',(-.06,.21,.93),(.3,.1,-1),(0,1,0),.6,True);C.head(p=.32,r=.08);C.face(l=l,brow=.9,up=.2,smile=-.8,lid=.35,look=(0,-.05))
    D=A['dana'];DP=(-.40,-.16);k=ky(l,(.2,0),(1.0,1));cam=Vector((-.30,-2.05,1.42));D.body(*DP,.10,T=l);D.hand('L',(-.165,.02,1.40),(.75,.15,-.35),(0,0,-1),.45);D.hand('R',(-.225,-.05,.775),(0,-.18,-1),(1,0,0),.4,True)
    D.head(eye(A,'crane').lerp(cam,k),k=.8,r=-.04*k);D.face('d4',.95,l,brow=-.25,up=.35,smile=.35*ky(l,(2.6,0),(3.1,1)),lid=.10);h=eye(A,'dana');m.camera(cam+Vector((.01*l,.05*l,0)),(-.13,-.10,1.36),42,2.8,foc=h);offlight(m,h,20,(.9,-1.5,1.9),44,(-1.4,1.3,2.3))
# ------------------------------------------------ BAKERY
def bk(m,t,k=20,kp=(1.2,-.9,1.8),r=30,rp=(-1.3,1.6,2.2),day=False):
    m.keyl(kp,t,k,(1,.90,.76) if day else (1,.70,.40),size=.7);m.riml(rp,t,r,(1,.88,.70) if day else (.55,.68,1))
@shot('steal','bakeryN',['lily','voss'],5.4)
def steal(l,A,s):
    m=S_();ky=m.ky;m.vis('lily','voss');b=m.prop('BR',lambda:m.sets.loaf((0,0,0)));L=A['lily'];up=ky(l,(.25,0),(1.3,1));go=ky(l,(4.35,0),(4.9,1));LP=(-.02,-.62)
    L.body(*LP,yw(LP,(-.02,1)),(0,0,-.30*(1-up)-.34*go),lean=.10,T=l*1.8,br=1.8);tk=ky(l,(2.4,0),(3.1,1));dr=ky(l,(3.3,0),(4.2,1));side=ky(l,(1.4,0),(1.65,1),(2.3,1),(2.5,0),(4.0,0),(4.15,1));vv=Vector((1.0,1.0,1.6));c0=Vector((.02,-.06,.974));c1=Vector((.0,-.38,.96));c=c0.lerp(c1,dr);c.z+=.03*math.sin(math.pi*dr)-.34*go
    b.location=c;b.rotation_euler=(0,.04*math.sin(dr*3),.12+.2*dr);L.head(c.lerp(vv,side),k=.7,p=-.02,r=.04*side);L.face(l=l,op=.12*tk,sad=.35,fear=.75+.2*side)
    for h,g in(('L',-1),('R',1)):
        q=Vector((g*.10,-.40,.80)).lerp(c+Vector((g*.115,-.125,.045)),tk);q.z+=.07*math.sin(math.pi*tk);L.hand(h,q,(-g*.35,.95,-.12),(-g*.45,.1,-.9),.25+.2*dr)
    V=A['voss'];VP=(.66,.62);V.body(*VP,yw(VP,(1.1,3)),lean=.12+.03*math.sin(l*5),T=l);V.hand('L',(.17,-.38+.03*math.sin(l*5),1.02),(-.2,-1,-.2),(0,0,-1),.3,True);V.hand('R',(-.17,-.38+.03*math.sin(l*5),1.02),(.2,-1,-.2),(0,0,-1),.3,True);V.head(p=.25);V.face(l=l,brow=0)
    h=Vector((-.02,-.60,.97));m.camera((-.30+.03*l,1.34-.06*l,1.27),(.14,-.55,1.06),43,2.8,foc=h);m.keyl((-.95,.35,1.9),h,17,(1,.70,.40),size=.6);m.riml((.9,-1.9,2.1),h,34,(.45,.62,1))
@shot('shout','bakeryN',['lily','voss'],3.2)
def shout(l,A,s):
    m=S_();ky=m.ky;m.vis('voss');V=A['voss'];VP=(.42,.72);t0=yw(VP,(1.1,3));t1=yw(VP,(-.4,-1));k=ky(l,(.12,0),(.55,1));t=Vector((-.5,-1.6,1.1));V.body(*VP,t1*k+(t0-6.283 if t0-t1>3.1 else t0)*(1-k),lean=.02+.12*k+.035*math.sin(l*8.5)*k*ky(l,(.6,0),(.8,1),(2.5,1),(2.9,.3)),T=l*2,br=2.4);op,_=m.lipv('v0',l-.65);sh=.05*math.sin(l*17)*k*ky(l,(.6,0),(.8,1),(2.5,1),(2.9,.3))
    V.head(t,k=.8) if k>.5 else V.head();V.face('v0',.65,l,brow=-1*k,up=.35*(1-k),smile=-.5*k,low=.3);pn=m.prop('pin',m.pin);V.hand('R',Vector((-.25,-.30,1.0)).lerp(Vector((-.36,-.20,1.40+sh)),k),(.10,-.95,.12+.18*k),(.95,.10,.15),1.25,True);m.held(pn,V,'R',(.085,.19,.035),(math.pi/2,0,0));V.hand('L',(.24,-.36-.10*k,1.06+.18*k+sh*.5),(-.1,-1,.12*k),(-.2,0,-1),.25,True)
    h=eye(A,'voss');m.camera((-.22,-1.02+.05*l,1.36),(.36,.70,1.42),42,2.8,foc=h,sh=.002+.006*op);bk(m,h,24)

@shot('morning','bakeryD',['lily','mia','rosa','voss'],3.6)
def morning(l,A,s):
    m=S_();ky=m.ky;m.vis('lily','mia','rosa','voss');b=m.prop('BR',lambda:m.sets.loaf((0,0,0)));V=A['voss'];VP=(.40,.72);V.body(*VP,yw(VP,(.1,-1)),lean=.10,T=l);gv=ky(l,(.3,0),(1.4,1));c=Vector((.30,.10,1.10)).lerp(Vector((.12,-.32,1.02)),gv);b.location=c;b.rotation_euler=(.1,0,.1)
    for h,g in(('L',1),('R',-1)):V.hand(h,c+Vector((g*.13,.12,-.03)),(-g*.35,-1,.05),(-g*.7,0,.6),.45)
    L=A['lily'];LP=(.10,-.78);L.body(*LP,yw(LP,(.25,1)),lean=.05,T=l);tk=ky(l,(.9,0),(1.6,1))
    for h,g in(('L',-1),('R',1)):L.hand(h,Vector((LP[0]+g*.14,LP[1]+.10,.62)).lerp(c+Vector((g*.12,-.10,-.03)),tk),(-g*.3,.9,.1),(-g*.6,0,.7),.35)
    L.head(eye(A,'voss'),k=.85);L.face(l=l,sad=-.5,fear=.1);M=A['mia'];MP=(-.42,-.70);hop=abs(math.sin(l*5.2))*(1-ky(l,(2.4,0),(3,1)));M.body(*MP,yw(MP,(.2,.5)),(0,0,0),T=l,lean=-.02*hop)
    for h,g in(('L',1),('R',-1)):M.hand(h,(g*.06,-.17,.80+.05*hop),(-g*.45,-.15,.85),(0,1,.1),.5,True)
    M.head(c,k=.85,p=-.05*hop);M.face(l=l,op=.35*hop,sad=-.6,fear=.35);R=A['rosa'];RP=(.74,-.52);R.body(*RP,yw(RP,(-.3,-.75)),lean=.06,T=l)
    for q,g in(('L',1),('R',-1)):R.hand(q,(g*.045,-.245,1.0+.02*g),(-g*.85,-.35,.2),(0,.6,-.7),.45,True)
    R.head(eye(A,'mia').lerp(c,.4),k=.85);R.face(l=l,brow=.3,up=.4,smile=.9,low=.7);V.head(eye(A,'lily'),k=.85);V.face(l=l,brow=.35,up=.4,smile=.9,low=.6)
    m.camera((-1.62+.06*l,-2.12+.08*l,1.40),(.16,-.25,1.06),34,4,foc=(0,-.6,1.0));bk(m,(0,-.3,1.1),60,(-.4,-2.6,2.3),50,(1.6,1.4,2.3),True)
DW=(.10,-.95);DL=(-.38,-1.30)     # Voss kneels in front of the counter, Lily faces him
@shot('sorry','bakeryD',['lily','voss'],3.9)
def sorry(l,A,s):
    m=S_();ky=m.ky;m.vis('voss','lily');V=A['voss'];low(V,l,DW,yw(DW,DL),None,1,lean=.08,T=l);L=A['lily'];L.body(*DL,yw(DL,DW),T=l);L.arms();L.head(eye(A,'voss'));L.face(l=l,sad=.1,fear=.15);le=eye(A,'lily')
    d=ky(l,(.3,0),(.9,1),(1.7,1),(2.2,0));V.head(le+Vector((0,0,-.45*d)),k=.8,r=.05);V.face('v5',.5,l,brow=.95,up=.35,smile=-.15+.55*ky(l,(2.6,0),(3.6,1)),low=.5,lid=.10+.12*d);V.hand('R',(-.06,-.19,.70),(.80,-.1,.45),(0,1,0),.3,True);V.hand('L',(.20,-.14,.50),(-.1,-.7,-.5),(0,0,-1),.4,True)
    h=eye(A,'voss');m.camera((.20-.02*l,-2.42+.03*l,1.12),h+Vector((-.10,0,-.12)),50,2.6,foc=h);bk(m,h,38,(-.9,-2.3,2.0),44,(1.2,.2,2.2),True);m.upd();m.tear(V,ky(l,(1.6,0),(3.6,.8)))
@shot('hungry','bakeryD',['lily','voss'],2.8)
def hungry(l,A,s):
    m=S_();ky=m.ky;m.vis('lily');L=A['lily'];t=Vector((.10,-.95,1.18));L.body(*DL,yw(DL,DW),T=l);L.hand('L',(.035,-.18,.63),(-.85,-.2,-.35),(0,.8,-.6),.5,True);L.hand('R',(-.035,-.20,.61),(.85,-.2,-.35),(0,.8,-.6),.5,True);d=ky(l,(0,0),(.5,1),(1.4,1),(2.0,0));L.head(t+Vector((0,0,-.55*d)),k=.8,r=-.06);L.face('l5',.45,l,sad=.65-.5*ky(l,(2,0),(2.6,1)),fear=.1);h=eye(A,'lily');m.camera((.78-.02*l,-1.52,1.04),h+Vector((0,0,-.06)),50,2.2,foc=h);bk(m,h,30,(.9,-.6,1.7),44,(-1.5,-2.0,2.0),True)
@shot('stay','bakeryD',['lily','mia','rosa','voss'],7.6)
def stay(l,A,s):
    m=S_();ky=m.ky;m.vis('lily','mia','voss','rosa');V=A['voss'];VP=(.22,-.72);MP=(-.24,-1.20);LP=(.60,-1.22);low(V,l,VP,yw(VP,(-.05,-2)),None,1,lean=.06,T=l);M=A['mia'];hg=ky(l,(5.0,0),(5.9,1));MP=(MP[0]+.18*hg,MP[1]+.20*hg);LP=(LP[0]-.02*hg,LP[1]+.24*hg);ve=eye(A,'voss');M.body(*MP,yw(MP,VP),lean=.03,T=l);L=A['lily'];L.body(*LP,yw(LP,VP),T=l)
    if hg<.02:
        for h,g in(('L',1),('R',-1)):M.hand(h,(g*.035,-.17,.76+.02*g),(-g*.6,-.15,.75),(0,1,.1),.55,True)
        L.arms()
    else:
        vc=Vector((VP[0],VP[1],.98))
        for a,p in((M,MP),(L,LP)):
            for h,g in(('L',1),('R',-1)):r0=a.M()@Vector((g*.10,-.12,.66));a.hand(h,r0.lerp(vc+Vector((-.16 if a is M else .16,-.16,.06*g)),hg),(Vector((VP[0],VP[1],.9))-Vector((p[0],p[1],.75))),(0,.6,-.5),.3)
    M.head(ve,k=.85,r=.08);M.face('m3',.4,l,sad=.30-1.0*ky(l,(4.2,0),(4.9,1)),fear=.3);L.head(ve,k=.85);L.face(l=l,sad=.2-.85*ky(l,(4.2,0),(4.9,1)),fear=.2);no=ky(l,(1.9,0),(2.4,1),(2.9,1),(3.6,0));t=eye(A,'mia').lerp(eye(A,'lily'),ky(l,(3.4,0),(4.0,1),(5,.5)))
    V.head(t,k=.85,y=.05*math.sin(l*9)*no,r=.05*hg);V.face('v11',2.1,l,brow=.4+.3*no,up=.3,smile=-.35*no+1.0*ky(l,(3.2,0),(4.0,1)),low=.6,lid=.12*hg)
    op=hg
    for h,g,p in(('L',1,LP),('R',-1,MP)):V.hand(h,(V.M()@Vector((g*.05,-.21,.60+.012*g))).lerp(Vector((p[0]+g*.13,p[1]-.02,.66)),op),(-g*(.85-.25*op),-.35-.25*op,-.15*(1-op)),(-g*.8*op,.6-.4*op,-.7*(1-op)-.2*op),.35)
    R=A['rosa'];RP=(-.36,-.36);R.body(*RP,yw(RP,(.1,-1.4)),lean=.05,T=l)
    for q,g in(('L',1),('R',-1)):R.hand(q,(g*.045,-.245,1.0+.02*g),(-g*.85,-.35,.2),(0,.6,-.7),.45,True)
    R.head(ve,k=.85);R.face(l=l,brow=.4,up=.4,smile=.9,low=.7);m.camera((.10+.02*l,-3.12+.05*l,1.12),(.14,-.70,.98),34,3.6,foc=ve);bk(m,(0,-.9,1.0),58,(-1.0,-2.8,2.2),50,(1.5,.6,2.3),True)
@shot('again','bakeryD',['rosa','voss'],7.0)
def again(l,A,s):
    m=S_();ky=m.ky;m.vis('rosa','voss');R=A['rosa'];V=A['voss'];RP=(-.32,-1.0);VP=(.27,-.92);V.body(*VP,yw(VP,(-.35,-1.60)),lean=.03,T=l);R.body(*RP,yw(RP,(.35,-1.60)),lean=.04,T=l);sd=ky(l,(1.9,0),(2.6,1));wm=ky(l,(3.6,0),(4.8,1));to=ky(l,(3.0,0),(3.8,1))
    R.head(eye(A,'voss'),k=.85,r=-.08);R.face('r5',.7,l,brow=.55,up=.55,smile=.35+.5*wm,low=.3+.4*wm);V.head(eye(A,'rosa'),k=.85,r=.05,p=.02);V.face('v9',3.1,l,brow=.35+.6*sd,up=.35,smile=.55-.65*sd+.8*wm,low=.5,lid=.08)
    V.hand('R',(V.M()@Vector((-.26,-.06,.86))),(0,-.2,-1),(1,0,0),.45);V.hand('L',(V.M()@Vector((.27,-.06,.86))),(0,-.2,-1),(-1,0,0),.45);tk=ky(l,(3.3,0),(4.2,1));R.hand('R',(-.045+.02*tk,-.245+.045*tk,.98),(.85,-.35,.2),(0,.6,-.7),.45,True);P=Vector((.045,-.245,1.02)).lerp(R.M().inverted()@(V.M()@Vector((-.13,-.185,1.12))+Vector((-.015,-.075,.02))),tk);P.y-=.05*math.sin(math.pi*tk);R.hand('L',P,Vector((-.85,-.35,.2)).lerp(Vector((.38,.05,.92)),tk),Vector((0,.6,-.7)).lerp(Vector((.75,.45,-.35)),tk),.45-.2*tk,True)
    e=eye(A,'rosa').lerp(eye(A,'voss'),.5);m.camera((-.03,-2.88+.07*l,1.44),(-.02,-.95,1.36),41,3,foc=eye(A,'rosa').lerp(eye(A,'voss'),sd));bk(m,e,48,(-.9,-2.7,2.1),50,(1.3,.3,2.2),True);m.upd();m.tear(V,ky(l,(3.4,0),(6.2,.85)))
@shot('forgot','bakeryD',['voss'],3.0)
def forgot(l,A,s):
    m=S_();ky=m.ky;m.vis('voss');V=A['voss'];VP=(.42,.72);t=Vector((-.5,-1.9,1.05));k=ky(l,(.1,0),(.5,1));V.body(*VP,yw(VP,t),lean=.03+.09*k,T=l*1.6,br=2);op,_=m.lipv('v7',l-.45);j=ky(l,(1.9,0),(2.35,1));b=m.prop('BR',lambda:m.sets.loaf((0,0,0)));sh=.03*math.sin(l*20)*op
    V.head(t,k=.85);V.face('v7',.45,l,brow=-1+1.5*j,up=.5*j,smile=-.4+1.4*j,low=.3+.4*j);V.hand('R',Vector((-.25,-.30,1.0)).lerp(Vector((-.29,-.20,1.46+sh)),k),(-.05,-.35,.95) if k>.4 else (0,-1,.1),(.35,-.9,-.1),.6,True);m.held(b,V,'R',(.10,0,.075),(math.pi/2,0,0));V.hand('L',(.24,-.40,1.04),(-.1,-1,.05),(-.2,0,-1),.3,True);h=eye(A,'voss');m.camera((-.22,-1.02+.05*l,1.36),(.36,.70,1.42),42,2.8,foc=h,sh=.002);bk(m,h,34,(-1.0,-1.2,2.0),40,(1.3,1.9,2.3),True)
@shot('laugh','bakeryD',['lily','mia'],5.0)
def laugh(l,A,s):
    m=S_();ky=m.ky;m.vis('lily','mia');L=A['lily'];M=A['mia'];LP=(-.12,-1.55);MP=(-.52,-1.62);t=Vector((.42,.72,1.6));tn=ky(l,(0,.35),(.45,1));j=ky(l,(1.2,0),(1.8,1));b=m.prop('BR',lambda:m.sets.loaf((0,0,0)));f=yw(LP,(.3,-3));g_=yw(LP,(1.3,.0));L.body(*LP,f+(g_-f)*tn*.6,lean=.02,tw=.15*tn,T=l*1.4);bn=.012*math.sin(l*11)*j*(1-ky(l,(3.2,0),(4.4,1)))
    R3=m.Matrix;up=(.030+bn);L.hand('L',(-.015,-.250,.800+up),(-.93,-.18,.22),(.10,1,.12),.45,True);L.hand('R',(.035,-.238,.725+up),(.93,-.20,.20),(-.10,1,.35),.45,True);b.rotation_mode='XYZ';mw=L.M()@R3.Translation((.004,-.205,.775+up))@R3.Rotation(.30,4,'Y')@R3.Rotation(1.0,4,'X');b.location=mw.translation;b.rotation_euler=mw.to_euler()
    L.head(t,k=.85,p=-.05*j+bn*2,r=.06*j);L.face(l=l,op=.05+.42*j*(1-ky(l,(3,0),(4.2,.75))),sad=.45*(1-j)-1.0*j,fear=.9*(1-j)+.15*j,lid=.12*j);M.body(*MP,yw(MP,(.6,-.6)),T=l*1.4);h_=.03*abs(math.sin(l*8))*j
    for h,g in(('L',1),('R',-1)):M.hand(h,(g*.05,-.17,.76+.05*j+h_),(-g*.45,-.15,.85),(0,1,.1),.5,True)
    M.head(t.lerp(eye(A,'lily'),ky(l,(1.6,0),(2.2,1))),k=.8);M.face(l=l,op=.4*j*(1-ky(l,(3,0),(4.2,.7))),sad=.3-.95*j,fear=.4)
    e=eye(A,'lily').lerp(eye(A,'mia'),.4);m.camera((.44-.02*l,-.46-.01*l,1.00),e+Vector((.01,0,-.07)),36,3.2,foc=eye(A,'lily'));bk(m,e,34,(1.1,-1.3,1.9),44,(-1.5,-2.6,2.2),True)

ORDER='steal shout give bridge burst shield button melt hug paid kids takeme greed lie hello panic thief morning sorry hungry stay again forgot laugh'.split()
ON=dict(steal='lily voss',shout='voss',give='rosa lily mia',bridge='dana',burst='voss',shield='rosa lily mia',button='rosa',melt='voss',hug='rosa voss',paid='voss rosa',kids='lily mia',takeme='voss',greed='crane',lie='crane dana',hello='dana rosa voss',panic='crane',thief='crane dana',morning='lily mia rosa voss',sorry='lily voss',hungry='lily',stay='lily mia rosa voss',again='rosa voss',forgot='voss',laugh='lily mia')
for k,v in ON.items():SHOTS[k]['on']=v.split()
