"""the hero in a neutral pose, ready to animate -> man.blend + man.npz.  Built from hero2.py + styles3d.py so he is the same man."""
import re,os,sys
D='/home/user/ph/';os.chdir(D);src=open('hero2.py').read()
def r(a,b,c=1):
    global src
    assert a in src,a
    src=src.replace(a,b,c)
r("sys.argv[1]","24");r("sys.argv[2]","24")
i=src.index("aim={");j=src.index("\n",i)
src=src[:i]+"aim={'upperarm_l':(.26,.02,-1),'lowerarm_l':(.10,-.20,-1),'upperarm_r':(-.26,.02,-1),'lowerarm_r':(-.10,-.20,-1),'thigh_l':(.05,-.02,-1),'calf_l':(.03,.03,-1),'thigh_r':(-.05,-.02,-1),'calf_r':(-.03,.03,-1)}"+src[j:]
i=src.index("    if b=='hand_r':");j=src.index("O=np.zeros((n,3))")
src=src[:i]+"""    if b[:-5] in('index','middle','ring','pinky'):
        q_=b[-1];kn=R['hand_'+q_]@nz(H['pinky_01_'+q_]-H['index_01_'+q_]);a=kn if np.cross(kn,R[p]@nz(T[b]-H[b]))@np.array((-1 if q_=='l' else 1,0,0))>0 else -kn
        ang={'r':(1.05,1.45,.8),'l':(.45,.55,.35)}[q_][int(b[-3])-1];R[b]=ax(a,ang)@Rp
"""+src[j:]
r("2200)","0)")  # no wind: the wind comes with the movement
i=src.index("bpy.ops.wm.save_as_mainfile")
src=src[:i]+"""
bone=[b for b in order];BI={b:k for k,b in enumerate(bone)};WM=np.zeros((n,len(bone)),np.float32)
for b,w in W.items():
    if b in BI:
        for i_,v_ in w:WM[i_,BI[b]]+=v_
WM[WM.sum(1)<1e-4,BI['head']]=1;WM/=WM.sum(1,keepdims=True)
par=[BI[rig[b]['parent']] if rig[b]['parent'] else -1 for b in bone]
def clos(p):
    q=np.zeros((n,3))
    for side in('left','right'):
        for l in gzip.open(MP+f'targets/expression/units/caucasian/eye-{side}-{p}.target.gz','rt'):
            a=l.split()
            if len(a)==4 and a[0].isdigit():z_=np.array([float(z) for z in a[1:]]);q[int(a[0])]+=np.array((z_[0],-z_[2],z_[1]))*.1*K
    return q
BL,OP=clos('closure'),clos('opened-up');print('Z blink',np.abs(BL).max(),np.abs(OP).max())
def near(P_):
    from scipy.spatial import cKDTree
    bv=np.unique(np.concatenate(G['body']));t_=cKDTree(O[bv]);d,i=t_.query(P_,k=4);w=1/(d+1e-4);w/=w.sum(1,keepdims=True);return (WM[bv][i]*w[...,None]).sum(1)
# trousers, boots: copies of the legs, looser
def garment(nm,flt,off,it,sub=1):
    o,uu=grp(nm,'body',flt);m_=o.modifiers.new('sm','SMOOTH');m_.factor=.5;m_.iterations=it;m_=o.modifiers.new('di','DISPLACE');m_.strength=off;m_.mid_level=0;bpy.context.view_layer.objects.active=o;[bpy.ops.object.modifier_apply(modifier=q) for q in('sm','di')];return o
armw=sum(WM[:,k] for b,k in BI.items() if b[:4] in('hand','inde','midd','ring','pink','thum','lowe','uppe'))
garment('pants',lambda f:all(.20<O[i,2]<1.06 and armw[i]<.4 for i in f),.017,10)
garment('boots',lambda f:all(O[i,2]<.36 for i in f),.024,16)
hands=[k for k,i in enumerate(us) if sum(WM[i,BI[b]] for b in BI if b[:4] in('hand','inde','midd','ring','pink','thum'))>.4]
s['nohand']=1
ob={o.name:np.array([v.co for v in o.data.vertices]) for o in bpy.data.objects if o.type=='MESH'}
np.savez('m1/skin.npz',bone=np.array(bone),par=np.array(par),H=np.array([H[b] for b in bone]),T=np.array([T[b] for b in bone]),R0=np.array([R[b] for b in bone]),P0=tr(np.array([P[b] for b in bone])),K=K,us=us,hands=hands,BL=BL[us],OP=OP[us],**{'lb_'+k+q:BL[np.unique(np.concatenate(G[f'helper-{k}-eyelashes-{q}']))] for k in 'lr' for q in '12'},**{'lo_'+k+q:OP[np.unique(np.concatenate(G[f'helper-{k}-eyelashes-{q}']))] for k in 'lr' for q in '12'},w_body=WM[us],w_shirt=near(ob['shirt']),w_pants=near(ob['pants']),w_boots=near(ob['boots']))
"""+src[i:].replace('hero2.blend','m1/man0.blend')
exec(compile(src,'man','exec'))
# second half: hair locks, brows, bigger eyes (same code as the style sheet)
sys.argv=['x','toon','1','8','/tmp/x.png'];t=open('styles3d.py').read();t=t[:t.index("def G(o):")].replace("src0=src0[:src0.index","src0=src0.replace('hero2.blend','m1/man0.blend');src0=src0[:src0.index")
exec(compile(t,'st','exec'))
for o in list(bpy.data.objects):
    if o.type!='MESH' or o.name in('hair',):bpy.data.objects.remove(o)
    else:o.modifiers.clear();o.data.materials.clear()
bpy.ops.wm.save_as_mainfile(filepath=D+'m1/man.blend');print('Z',[(o.name,len(o.data.vertices)) for o in bpy.data.objects])
