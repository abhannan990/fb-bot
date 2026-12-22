"""running girl test: recorded sprint -> Spring rig"""
from film import *
import film
from run import BVH
class Run:
    """recorded clip -> feet, hips, chest in rig space (metres, rig facing -y)"""
    def __init__(s,f,f0,f1,S,loop=0):
        b=BVH(f);s.loop=loop;s.b=b;s.f0,s.f1=f0,f1;I=b.i;P=b.P
        L=lambda a,c:np.linalg.norm(P[0,I(a)]-P[0,I(c)])
        r=S.r.data.bones;ln=lambda a,c:(r[a].head_local-r[c].head_local).length
        s.k=(ln('thigh_fk_L','shin_fk_L')+ln('shin_fk_L','foot_fk_L'))/(L('LeftUpLeg','LeftLeg')+L('LeftLeg','LeftFoot'));s.dz=r['foot_fk_L'].head_local.z-s.k*P[:,[I('LeftFoot'),I('RightFoot')],2].min()
        s.ka=(ln('arm_fk_L','forearm_fk_L')+(r['forearm_fk_L'].head_local-r['forearm_fk_L'].tail_local).length)/(L('LeftArm','LeftForeArm')+L('LeftForeArm','LeftHand'))
        h=P[f0:f1,I('Hips')];n=np.arange(len(h));s.v=np.polyfit(n,h[:,1],1);s.vx=np.polyfit(n,h[:,0],3)
        if loop:s.v=np.array([-loop*b.dt/s.k,h[:,1].mean()]);s.vx=np.array([h[:,0].mean()]);s.h0=h[:,1].mean()   # loop = real speed in rig metres/s
    def at(s,t):
        x=t/s.b.dt if s.loop else cl(t/s.b.dt,0,s.f1-s.f0-1.001);X=x
        if s.loop:x%=(s.f1-s.f0-1)
        i=int(x);u=x-i;i+=s.f0;I=s.b.i
        def p(n):j=I(n);return (1-u)*s.b.P[i,j]+u*s.b.P[i+1,j]
        def R(n):j=I(n);return Matrix(s.b.R[i,j].tolist()).to_quaternion().slerp(Matrix(s.b.R[i+1,j].tolist()).to_quaternion(),u).to_matrix()
        o=np.array([np.polyval(s.vx,X),np.polyval(s.v,X),0]);s.o=o;return (np.array([s.vx[-1],s.h0,0]) if s.loop else o),p,R
def setm(S,n,R,pos=None):
    b=S.b(n);q=S.b('master');MM=q.matrix@q.bone.matrix_local.inverted();rs=b.bone.matrix_local;M=(R@rs.to_3x3()).to_4x4();M.translation=pos if pos is not None else rs.translation;b.matrix=MM@M;upd()
def MM_(S):q=S.b('master');return q.matrix@q.bone.matrix_local.inverted()
def runpose(S,R,t,x0,y0,look=0,sc=.88):
    """t seconds in the clip; look 0..1 = looks back over her shoulder"""
    o,p,Rm=R.at(t);k=R.k;S.place(x0+k*sc*(R.o[0]-np.polyval(R.vx,0)),y0+k*sc*(R.o[1]-np.polyval(R.v,0)),0,sc)
    g=lambda n:Vector(((p(n)-o)*k).tolist())+Vector((0,0,R.dz))
    hip=(g('LeftUpLeg')+g('RightUpLeg'))/2;H=Rm('Hips');rs=S.r.data.bones;S.HP=hip
    setm(S,'master_torso',H,hip+Vector((0,.003,-.004)))
    ch=Rm('Spine1');tw=Matrix.Rotation(.42*look,3,'Z');C=tw@ch;S.b('torso_ik_ctrl').matrix_basis.identity();setmr(S,'torso_ik_ctrl',C)
    LO=lambda m:min((Rm(m+'Foot')@Vector(q)).z for q in((0,-.17,-.085),(0,.06,-.085)))+g(m+'Foot').z
    if R.loop:
        S.gap=min(LO('Left'),LO('Right'));dn=S.gap*.5 if S.gap<0 else min(S.gap,.05+.25*max(0,S.gap-.05));g0=g;g=lambda n:g0(n)-Vector((0,0,dn));hip.z-=dn;setm(S,'master_torso',H,hip+Vector((0,.003,-.004)));setmr(S,'torso_ik_ctrl',C)
    # feet
    for s_ in 'LR':
        S.b('knee_pole_'+s_)['FOLLOW_FOOT_'+s_]=0.
        for c in S.b('sole_ctrl_'+s_).constraints:
            if c.type=='FLOOR':c.mute=True
    for s_,m in(('L','Left'),('R','Right')):
        a=g(m+'Foot');a.x=a.x*.8+(.035 if s_=='L' else -.035);F=Rm(m+'Foot');rf=rs['foot_ik_ctrl_'+s_].matrix_local;h0=rf.translation;low=0
        for q in((0,-.17,-.085),(0,.06,-.085),(.04,-.13,-.085),(-.04,-.13,-.085)):low=min(low,(F@Vector(q)).z+a.z)
        a.z-=low;setm(S,'sole_ctrl_'+s_,F,a+F@(rs['sole_ctrl_'+s_].head_local-h0));kn=g(m+'Leg');S.b('knee_pole_'+s_).matrix=MM_(S)@Matrix.Translation(kn+(H@Vector((0,-.45,0))));S.low=low
    return C,Rm,g
def setmr(S,n,R):
    b=S.b(n);t=b.matrix.translation.copy();q=S.b('master');MM=q.matrix@q.bone.matrix_local.inverted();M=(MM.to_3x3()@R@b.bone.matrix_local.to_3x3()).to_4x4();M.translation=t;b.matrix=M;upd()
def girl(t,S,R,x0=0,y0=6,look=0,fear=1,sad=.5,op=.25,blink=0):
    for n in('head_fk',):S.b(n).matrix_basis.identity()
    C,Rm,g=runpose(S,R,t,x0,y0,look)
    q=S.b('master');MM=q.matrix@q.bone.matrix_local.inverted();T=S.b('torso_ik_ctrl');CH=MM.inverted()@T.matrix@T.bone.matrix_local.inverted()   # chest delta in rig space
    up=lambda v:CH@Vector(v);dr=lambda v:CH.to_3x3()@Vector(v)
    # right arm hugs the bread, left arm pumps with the recording
    S.hand('R',up((.045,-.215,.80)),dr((.93,-.25,.25)),dr((-.10,1,.35)));S.b('hand_close_R').scale=(1,.72,1)
    sh=up((.107,.015,.982));v=Vector(((p_ - q_)*R.ka*.97).tolist()) if False else None
    o,p,_=R.at(t);v=Vector(((p('LeftHand')-p('LeftArm'))*R.ka*.96).tolist());w=sh+v;fa=Vector((p('LeftHand')-p('LeftForeArm')).tolist()).normalized()
    S.hand('L',w,fa,Vector((-1,0,0)));S.b('hand_close_L').scale=(1,.62,1)
    O['BREAD'].matrix_world=MM@CH@Matrix.Translation((-.005,-.185,.845))@Matrix.Rotation(-.55,4,'Y')@Matrix.Rotation(1.0,4,'X')
    # head: steadier than the chest, turns back with look
    bo=t/.667*math.tau;HR=Matrix.Rotation(1.05*look+.05*math.sin(bo),3,'Z')@Matrix.Rotation(.08*(1-look)+.045*math.sin(2*bo-.6),3,'X')@Matrix.Rotation(.05*math.sin(bo+.8),3,'Y');setmr(S,'head_fk',HR)
    faceS(S,(sad,fear),op,.25,blink,(.22*look,.05))
SHR=[('front',0,2.3),('feet',2.3,1.25),('face',3.55,2.35)];RT=5.9;CYC=.6
def aim(o,p,tg):o.location=p;o.rotation_euler=(Vector(tg)-Vector(p)).to_track_quat('-Z','Y').to_euler()
CT=None
def splash(t,cs):
    """water thrown up by each boot: cs = [(time,x,y)]"""
    if 'SPL' not in O:
        me=bpy.data.meshes.new('SPL');me.materials.append(O['RAIN'].data.materials[0]);o=O.new('SPL',me);bpy.context.collection.objects.link(o)
    V=[];F=[]
    for j,(tc,x,y) in enumerate(cs):
        a=t-tc
        if not 0<=a<.42:continue
        r=random.Random(j)
        for _ in range(46):
            an=r.random()*math.tau;v=r.uniform(.25,1.0);vz=r.uniform(.6,2.1);z=.02+vz*a-4.9*a*a
            if z<0:continue
            px,py=x+math.cos(an)*(.05+v*a),y+math.sin(an)*(.07+v*a)-.5*a;q=r.uniform(.0025,.0065);b=len(V);sz=1+.8*abs(vz-9.8*a)
            V+=[(px-q,py,z),(px+q,py,z),(px,py-q,z),(px,py+q,z),(px,py,z+q*sz),(px,py,z-q*sz)];F+=[(b+i,b+k,b+m) for m in(4,5) for i,k in((0,2),(2,1),(1,3),(3,0))]
    m=O['SPL'].data;m.clear_geometry();m.from_pydata(V,[],F)
def chase(t):
    n,st,L=next((s for s in SHR if t<s[1]+s[2]),SHR[-1]);l=t-st;D,S=film.CAST;show('B');R=film.RUN
    look={'front':ky(l,(0,0),(.75,0),(1.05,1),(1.6,1),(1.95,0)),'feet':0,'face':ky(l,(0,.0),(.9,.0),(1.25,.85),(1.7,.85),(2.05,0))}[n];w=.06*math.sin(t*2)
    y0={'front':6.3,'feet':4.6,'face':6.3}[n];rt=l*(.667/CYC)*1.0
    op=.32+.22*math.sin(t*math.tau/.62);girl(rt,S,R,x0=w,y0=y0,look=look,fear=1,sad=.75 if n=='face' else .55,op=op,blink=blinkf(t,1.02,1.72,4.5,5.35))
    ph=l/CYC*math.tau*2;S.rot('ponytail_ctrl',-.30+.22*math.sin(ph-1.2),.10*math.sin(ph/2));
    for x in 'LR':S.rot('side_hair_ctrl_'+x,-.22+.16*math.sin(ph-1.0),0)
    m=S.b('master').matrix.translation;y=m.y;v=R.loop*.88*(.667/CYC);C=bpy.context.scene.camera;sh=lambda s_,a:a*ns(t*4.5,s_);b_=.012*math.sin(ph)
    # boots hit the water
    cs=[]
    for i in range(12):
        for s_,o in(('L',.0),('R',.52)):tc=(i+o)*CYC-.01;cs.append((tc,w+(.09 if s_=='L' else -.09),y0-v*tc-.20))
    splash(l,cs)
    if n=='front':p=(.34-.10*l,y-2.55+.12*l,.62+.05*l);tg=(m.x*.6,y,.60);lens,fs=40,4
    elif n=='feet':p=(1.05,y-.85,.15);tg=(m.x,y+.02,.20);lens,fs=42,4
    else:p=(-.16+.03*l,y-1.50+.05*l,.98);tg=(m.x*.8+.01,y-.12,.925);lens,fs=52,2.4
    p=Vector(p)+Vector((sh(1,.014),0,sh(2,.014)+b_*.5));aim(C,p,tg);d=(Vector((m.x,y-.12,.95 if n!='feet' else .2))-p).length;C.data.lens=lens;C.data.dof.focus_distance=d;C.data.dof.aperture_fstop=fs
    aim(film.KEY,(-1.1,y-1.1,2.0),(0,y,.9));film.KEY.data.energy={'front':20,'feet':16,'face':19}[n]*(1+.18*math.sin(y*2.1));aim(film.RIM,(1.1,y+1.3,2.0),(0,y,.9));film.RIM.data.energy=42
    rain(t,p);upd();tears(S,ky(l,(0,.45),(2.3,.95)) if n=='face' else 0);upd()
def begin(**k):
    start(**k);D,S=film.CAST;show('B');film.RUN=Run('/home/user/bl/moc/q_Sprint_Loop.bvh',0,21,S,loop=3.35)
    for o in O:
        if o.name.startswith(('bin','lid')):o.hide_render=True
if __name__=='__main__':
    import os
    a=sys.argv[sys.argv.index('--')+1:]
    if a[0]=='seg':
        i,n=int(a[1]),int(a[2]);begin(pct=150,spp=int(a[3]),thr=4,sub=2,ch=1);os.makedirs('/home/user/bl/fr',exist_ok=True);F=int(RT*FPS);k=-(-F//n)
        for x in range(i*k,min(F,(i+1)*k)):q=time.time();chase(x/FPS);alley.shot(f'/home/user/bl/fr/{x:04d}.jpg');print('T',x,round(time.time()-q,1),flush=True)
    elif a[0]=='local':
        begin(pct=75,spp=10,thr=3,sub=1,ch=.6);bpy.context.scene.cycles.max_bounces=3;os.makedirs('/home/user/bl/lr',exist_ok=True);F=int(RT*FPS)
        for x in [*range(0,F,2),*range(1,F,2)]:
            p=f'/home/user/bl/lr/{x:04d}.jpg'
            if not os.path.exists(p):chase(x/FPS);alley.shot(p)
    else:
        begin(pct=int(a[1]),spp=int(a[2]),thr=4);S=film.CAST[1]
        for x in a[0].split(','):t=float(x);q=time.time();chase(t);alley.shot(f'/home/user/bl/f/r{t:.3f}.jpg');print('T',t,'gap',round(S.gap,3),round(time.time()-q,1),flush=True)
