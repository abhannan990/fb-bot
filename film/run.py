import sys;sys.path.insert(0,'/home/user/bl')
import numpy as np,math
def rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]])
FN={'X':rx,'Y':ry,'Z':rz}
class BVH:
    """global joint positions/rotations; .P[frame][joint] (z-up, facing -y like the rig)"""
    def __init__(s,f):
        T=open(f).read().split();i=0;st=[];s.n=[];s.par=[];s.off=[];s.ch=[];end=False
        while T[i]!='MOTION':
            t=T[i]
            if t in('ROOT','JOINT'):s.n.append(T[i+1]);s.par.append(st[-1] if st else -1);cur=len(s.n)-1;s.off.append(None);s.ch.append([]);i+=2
            elif t=='End':s.n.append(s.n[st[-1]]+'_end');s.par.append(st[-1]);cur=len(s.n)-1;s.off.append(None);s.ch.append([]);i+=2
            elif t=='{':st.append(cur);i+=1
            elif t=='}':st.pop();i+=1
            elif t=='OFFSET':s.off[cur]=np.array([float(x) for x in T[i+1:i+4]]);i+=4
            elif t=='CHANNELS':k=int(T[i+1]);s.ch[cur]=T[i+2:i+2+k];i+=2+k
            else:i+=1
        N=int(T[i+2]);dt=i+3
        while T[dt]!='Time:':dt+=1
        s.dt=float(T[dt+1]);D=np.array(T[dt+2:],float).reshape(N,-1);s.N=N;s.P=np.zeros((N,len(s.n),3));s.R=np.zeros((N,len(s.n),3,3))
        C=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)     # y-up facing +z -> z-up facing -y
        for f_ in range(N):
            k=0
            for j in range(len(s.n)):
                R=np.eye(3);p=s.off[j].copy()
                for c in s.ch[j]:
                    v=D[f_,k];k+=1
                    if c.endswith('position'):p['XYZ'.index(c[0])]=v+0*p[0]
                    else:R=R@FN[c[0]](math.radians(v))
                q=s.par[j]
                if q<0:s.R[f_,j]=R;s.P[f_,j]=p
                else:s.R[f_,j]=s.R[f_,q]@R;s.P[f_,j]=s.P[f_,q]+s.R[f_,q]@p
        s.P=s.P@C.T;s.R=C@s.R@C.T
    def i(s,n):return s.n.index(n)
if __name__=='__main__':
    for f in sys.argv[1:]:
        b=BVH(f);h=b.i('Hips');a=b.i('LeftFoot');r=b.i('RightFoot');g=lambda x:np.round(x,2).tolist()
        print(f,b.N,b.dt,'hip',g(b.P[0,h]),g(b.P[-1,h]),'zmin',b.P[:,[a,r],2].min().round(2))
        for k in range(0,b.N,max(1,b.N//14)):
            q=b.P[k]-b.P[k,h]*[1,1,0];print(k,'hipxy',g(b.P[k,h,:2]),'hz',round(q[h,2],2),'LF',g(q[a]),'RF',g(q[r]),'fwd',g(-b.R[k,h][:,1]))
