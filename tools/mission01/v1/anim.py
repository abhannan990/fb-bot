"""BVH mocap -> the hero. Pure numpy. pose at time t, feet stay on the ground, right hand can hold the lantern."""
import numpy as np,os,struct
from scipy.spatial.transform import Rotation as Ro,Slerp
D=os.path.dirname(os.path.abspath(__file__))+'/';S=np.load(D+'skin.npz');BN=[str(b) for b in S['bone']];BI={b:i for i,b in enumerate(BN)};PAR=S['par'];K=float(S['K']);H,T,R0,P0=S['H'],S['T'],S['R0'],S['P0']
C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float);nz=lambda a:np.asarray(a,float)/np.linalg.norm(a)
def mr(a,b):
    a,b=nz(a),nz(b);v=np.cross(a,b);c=a@b;k=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+k+k@k/(1+c+1e-9)
MAP=dict(pelvis='Hips',spine_01='LowerBack',spine_02='Spine',spine_03='Spine1',neck_01='Neck',head='Head')
for s_,q in(('l','Left'),('r','Right')):MAP.update({f'clavicle_{s_}':q+'Shoulder',f'upperarm_{s_}':q+'Arm',f'lowerarm_{s_}':q+'ForeArm',f'hand_{s_}':q+'Hand',f'thigh_{s_}':q+'UpLeg',f'calf_{s_}':q+'Leg',f'foot_{s_}':q+'Foot',f'ball_{s_}':q+'ToeBase'})
class Clip:
    def __init__(s,name,loop=False):
        L=open(D+'../mo/'+name+'.bvh').read().split('\n');J=[];st=[];i=0;off={};ch={};par={}
        while 'MOTION' not in L[i]:
            w=L[i].split()
            if w and w[0] in('ROOT','JOINT'):J.append(w[1]);par[w[1]]=st[-1] if st else None;cur=w[1]
            elif w and w[0]=='End':cur='_E'+str(i);off[cur]=0
            elif w and w[0]=='{':st.append(cur)
            elif w and w[0]=='}':st.pop()
            elif w and w[0]=='OFFSET':off[st[-1]]=np.array([float(q) for q in w[1:]])
            elif w and w[0]=='CHANNELS':ch[st[-1]]=w[2:]
            i+=1
        n=int(L[i+1].split()[1]);s.dt=float(L[i+2].split()[2]);M=np.array([[float(q) for q in l.split()] for l in L[i+3:i+3+n]]);s.n=n;s.loop=loop;s.J=J;s.par=par;s.off=off;k=0;s.loc={};s.pos={}
        for j in J:
            c=ch[j];d=M[:,k:k+len(c)];k+=len(c);ro=[q for q in range(len(c)) if 'rot' in c[q]];ax=''.join(c[q][0] for q in ro);s.loc[j]=Ro.from_euler(ax,d[:,ro],degrees=True);p=[q for q in range(len(c)) if 'pos' in c[q]]
            if p:s.pos[j]=d[:,p]
        s.G={};s.X={}
        for j in J:
            p=par[j]
            if p is None:s.G[j]=s.loc[j].as_matrix();s.X[j]=s.pos.get(j,np.zeros((n,3)))+0
            else:s.G[j]=s.G[p]@s.loc[j].as_matrix();s.X[j]=s.X[p]+(s.G[p]@(s.pos[j] if j in s.pos and np.abs(s.pos[j]).max()>1e-6 else np.tile(off[j],(n,1)))[...,None])[...,0]
        s.kid={}
        for j in J:
            if par[j] and par[j] not in s.kid:s.kid[par[j]]=j
        leg=np.linalg.norm(off['LeftLeg'])+np.linalg.norm(off['LeftFoot']);tl=np.linalg.norm(T[BI['thigh_l']]-H[BI['thigh_l']])+np.linalg.norm(T[BI['calf_l']]-H[BI['calf_l']]);s.sc=tl*K/leg
        s.A={}
        for b,j in MAP.items():
            if b[:-2] in('upperarm','lowerarm','thigh','calf','clavicle') and np.linalg.norm(off[s.kid[j]])>1e-6:s.A[b]=mr(T[BI[b]]-H[BI[b]],C@off[s.kid[j]])
            else:s.A[b]=np.eye(3)
        for q in 'lr':s.A['hand_'+q]=s.A['lowerarm_'+q]
        s.R={b:C@s.G[j]@C.T@s.A[b] for b,j in MAP.items()};s.hip=(C@s.X['Hips'].T).T*s.sc;s.len=(n-1)*s.dt
    def at(s,t):
        if s.loop:t=t%s.len
        f=np.clip(t/s.dt,0,s.n-1.001);i=int(f);u=f-i;return {b:lerpR(r[i],r[i+1],u) for b,r in s.R.items()},s.hip[i]*(1-u)+s.hip[i+1]*u
def lerpR(a,b,u):
    if u<=0:return a
    if u>=1:return b
    d=Ro.from_matrix(a.T@b).as_rotvec();return a@Ro.from_rotvec(d*u).as_matrix()
def mix(a,b,u):return {k:lerpR(a[0][k],b[0][k],u) for k in a[0]},a[1]*(1-u)+b[1]*u
rx=lambda a:Ro.from_euler('x',a).as_matrix();ry=lambda a:Ro.from_euler('y',a).as_matrix();rz=lambda a:Ro.from_euler('z',a).as_matrix()
def _curl():
    """fingers of the right hand closed round a stick, thumb across"""
    c={};kn=nz(H[BI['pinky_01_r']]-H[BI['index_01_r']]);fw=nz(T[BI['hand_r']]-H[BI['hand_r']]);best=None
    pd=np.cross(kn,fw);th=H[BI['thumb_03_r']]-H[BI['hand_r']];pd=pd if pd@th>0 else -pd   # palm side is where the thumb hangs
    ax=nz(np.cross(fw,pd))
    for f in('index','middle','ring','pinky'):
        for j,a in(('01',1.05),('02',1.35),('03',.9)):
            b=f'{f}_{j}_r'
            if b in BI:c[b]=Ro.from_rotvec(ax*a).as_matrix()
    x=[-0.139, -0.103, -0.223, 0.167, 0.369, -0.627, 0.484, 0.442, -0.412]   # thumb laid over the fingers (fitted)
    for i,j in enumerate(('01','02','03')):c[f'thumb_{j}_r']=Ro.from_rotvec(x[i*3:i*3+3]).as_matrix()
    return c
CURL=_curl()
def fk(RR,hip):
    """RR: bone -> character-space rotation. Returns all bone rotations + heads"""
    R=np.zeros((len(BN),3,3));P=np.zeros((len(BN),3))
    for i,b in enumerate(BN):
        p=PAR[i]
        if p<0:R[i]=RR['pelvis'];P[i]=hip-RR['pelvis']@(H[BI['pelvis']]-H[i])*K;continue
        P[i]=P[p]+R[p]@(H[i]-H[p])*K;R[i]=RR[b] if b in RR else R[p]@(R0[p].T@(R0[i]@CURL[b] if RR.get('_curl') and b in CURL else R0[i]))
    return R,P
def lamp_arm(RR,w,lift=0.,out=.0):
    """right hand carries the lantern in front of him"""
    B=RR['spine_03'];yaw=np.arctan2(-B[0,1],B[1,1]);Y=rz(yaw)
    for b,d in(('upperarm_r',(-.38-out,-.40-lift*.5,-.82+lift*.5)),('lowerarm_r',(-.20,-.93,.02+lift*.5)),('hand_r',(-.08,-1,-.12))):
        a=T[BI[b]]-H[BI[b]];tw=mr(a,nz(d));
        if b=='hand_r' or b=='lowerarm_r':
            kn=nz(H[BI['pinky_01_r']]-H[BI['index_01_r']]);h=nz(d);best=min(np.linspace(-np.pi,np.pi,91),key=lambda t:-((Ro.from_rotvec(h*t).as_matrix()@tw@kn)@np.array((-1,0,.05)))*(1 if b=='hand_r' else .4));tw=Ro.from_rotvec(h*best*(1 if b=='hand_r' else .5)).as_matrix()@tw
        RR[b]=lerpR(RR[b],Y@tw,w)
    return RR
def selfie_arm(RR,w,up=0.):
    """right arm stretched to the lens, hand closed round the stick"""
    B=RR['spine_03'];yaw=np.arctan2(-B[0,1],B[1,1])*.5;Y=rz(yaw)
    for b,d in(('upperarm_r',(-.16,-.76,-.62+up)),('lowerarm_r',(.13,-.95,.24+up)),('hand_r',(.10,-.97,.20))):
        a=T[BI[b]]-H[BI[b]];tw=mr(a,nz(d))
        if b!='upperarm_r':
            kn=nz(H[BI['pinky_01_r']]-H[BI['index_01_r']]);h=nz(d);best=min(np.linspace(-np.pi,np.pi,91),key=lambda t:-((Ro.from_rotvec(h*t).as_matrix()@tw@kn)@np.array((-.1,0,-1.)))*(1 if b=='hand_r' else .4));tw=Ro.from_rotvec(h*best*(1 if b=='hand_r' else .5)).as_matrix()@tw
        RR[b]=lerpR(RR[b],Y@tw,w)
    return RR
def push_arm(RR,w):
    B=RR['spine_03'];yaw=np.arctan2(-B[0,1],B[1,1]);Y=rz(yaw)
    for q,sx in(('r',-1),('l',1)):
        for b,d in(('upperarm_',(.12*sx,-.80,-.62)),('lowerarm_',(-.05*sx,-.86,-.50)),('hand_',(0,-.9,-.3))):b+=q;RR[b]=lerpR(RR[b],Y@mr(T[BI[b]]-H[BI[b]],nz(d)),w)
    return RR
FEET=[BI[b] for b in('foot_l','ball_l','foot_r','ball_r')]
def skin(V,W,R,P):
    M=np.einsum('bij,bkj->bik',R,R0);t=P-np.einsum('bij,bj->bi',M,P0);return np.einsum('vb,bij,vj->vi',W,M,V,optimize=True)+W@t
def pc2(path,A):
    A=np.asarray(A,np.float32);open(path,'wb').write(b'POINTCACHE2\0'+struct.pack('<iiffi',1,A.shape[1],0.,1.,A.shape[0])+A.tobytes())
def rootmotion(F,fps,grounded=True):
    """F: list of (R,P) with the hips over the origin. Adds forward travel from the foot that is on the ground, puts the lowest foot at z=0"""
    n=len(F);X=np.zeros((n,3));lo=[];
    foot=np.array([[f[1][k] for k in FEET] for f in F]);
    for i in range(1,n):
        z=(foot[i,:,2]+foot[i-1,:,2])/2;w=np.exp(-(z-z.min())/.012);w/=w.sum();d=((foot[i]-foot[i-1])*w[:,None]).sum(0);X[i]=X[i-1]-np.array((0,d[1],0))
    return X
