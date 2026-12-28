"""Gold Face, whole body, ready to run: patches f10/man.py -> g1/gold.blend + g1/gold.npz"""
import re,os,sys
D='/home/user/ph/';os.chdir(D);src=open('f10/man.py').read();sys.argv=['x','3','1','1','/tmp/x.png']
def r(a,b):
    global src
    assert src.count(a)==1,(src.count(a),a);src=src.replace(a,b)
r("'lowerarm_r':(-.06,-.16,-1)}","'lowerarm_r':(-.06,-.16,-1),'thigh_l':(.05,-.02,-1),'calf_l':(.03,.03,-1),'thigh_r':(-.05,-.02,-1),'calf_r':(-.03,.03,-1)}")
r("    if b in aim:R[b]=mr(Rp@nz(T[b]-H[b]),nz(np.array(aim[b],float)))@Rp\n","""    if b in aim:R[b]=mr(Rp@nz(T[b]-H[b]),nz(np.array(aim[b],float)))@Rp
    if b.startswith('foot'):R[b]=np.eye(3)
    if b[:-5] in('index','middle','ring','pinky'):
        q_=b[-1];kn=R['hand_'+q_]@nz(H['pinky_01_'+q_]-H['index_01_'+q_]);a=kn if np.cross(kn,R[p]@nz(T[b]-H[b]))@np.array((-1 if q_=='l' else 1,0,0))>0 else -kn
        R[b]=np.array(Matrix.Rotation((.75,1.05,.6)[int(b[-3])-1],3,Vector(a)))@Rp
""")
r("line=lambda p:cz(","""bone=list(order);BI={b:k for k,b in enumerate(bone)};WM=np.zeros((n,len(bone)),np.float32)
for b,w in W.items():
    if b in BI:
        for i_,v_ in w:WM[i_,BI[b]]+=v_
WM[WM.sum(1)<1e-4,BI['head']]=1;WM/=WM.sum(1,keepdims=True)
def vgw(o,us):
    for k,b in enumerate(bone):
        g_=o.vertex_groups.new(name=b);i_=np.nonzero(WM[us,k]>1e-4)[0]
        for j_ in i_:g_.add([int(j_)],float(WM[us[j_],k]),'REPLACE')
def rdw(me):
    A=np.zeros((len(me.vertices),len(bone)),np.float32)
    for v in me.vertices:
        for g_ in v.groups:
            if g_.group<len(bone):A[v.index,g_.group]+=g_.weight
    return A/np.maximum(A.sum(1,keepdims=True),1e-6)
line=lambda p:cz(""")
r("m_=sh.modifiers.new('sm','SMOOTH')","vgw(sh,su);m_=sh.modifiers.new('sm','SMOOTH')");r("sb','SUBSURF').levels=2","sb','SUBSURF').levels=1")
r("sh.modifiers.clear();sh.vertex_groups.clear();sh.data=me","WSH=rdw(me);sh.modifiers.clear();sh.vertex_groups.clear();sh.data=me")
r("M=70000 if sty","M=26000 if sty")
r("cm=fabric('CLOTH',col,11.)","cm=fabric('CLOTH',col,11.,nstr=.5)")
r("sh.vertex_groups.clear();sh.data=me;s.frame_set(1);","""sh.vertex_groups.clear();sh.data=me;s.frame_set(1)
v_=np.array([q.co for q in sh.data.vertices]);zt_=1.36;ny_=v_.copy()
for i_ in np.nonzero((np.abs(v_[:,0])<.16)&(v_[:,2]>.93)&(v_[:,2]<zt_))[0]:
    p_=v_[i_];sl_=v_[(np.abs(v_[:,2]-p_[2])<.01)&(np.abs(v_[:,0])<.17)];ym_=(sl_[:,1].min()+sl_[:,1].max())/2
    if p_[1]>ym_:continue
    up_=v_[(np.abs(v_[:,0]-p_[0])<.015)&(v_[:,2]>=p_[2])&(v_[:,2]<zt_+.02)&(v_[:,1]<ym_)]
    if len(up_):
        tg_=up_[:,1].min()-.004*(zt_-p_[2])/.4;sw_=np.clip((.16-abs(p_[0]))/.05,0,1)
        if tg_<p_[1]:ny_[i_,1]=p_[1]+(tg_-p_[1])*sw_
ed_=np.array([e.vertices[:] for e in sh.data.edges]);sel_=(np.abs(v_[:,0])<.17)&(v_[:,2]>.95)&(v_[:,2]<1.42)
for p_ in v_[sel_]:pass
fr_=np.zeros(len(v_),bool)
for zz_ in np.unique(np.round(v_[sel_,2],2)):
    m_=np.abs(v_[:,2]-zz_)<.006;sl_=v_[(np.abs(v_[:,2]-zz_)<.01)&(np.abs(v_[:,0])<.17),1];fr_|=m_&sel_&(v_[:,1]<(sl_.min()+sl_.max())/2)
wq_=np.clip((.17-np.abs(v_[:,0]))/.05,0,1)*np.clip((v_[:,2]-.95)/.04,0,1)*np.clip((1.42-v_[:,2])/.05,0,1)*fr_
for it_ in range(60):
    S_=np.zeros_like(ny_);N_=np.zeros(len(ny_))
    np.add.at(S_,ed_[:,0],ny_[ed_[:,1]]);np.add.at(S_,ed_[:,1],ny_[ed_[:,0]]);np.add.at(N_,ed_[:,0],1);np.add.at(N_,ed_[:,1],1)
    av_=S_/np.maximum(N_,1)[:,None];ny_[:,1]+=(av_[:,1]-ny_[:,1])*wq_*.8;ny_[:,1]=np.minimum(ny_[:,1],v_[:,1]+.012)
dd_=np.abs(ny_-v_)[:,1];print("HANG",(dd_>.003).sum(),(dd_>.02).sum(),v_[dd_.argmax()],ny_[dd_.argmax()])
for q,p_ in zip(sh.data.vertices,ny_):q.co=p_
print('ATTR',[a.name for a in sh.data.attributes])
for an_ in ('custom_normal',):
    if an_ in sh.data.attributes:sh.data.attributes.remove(sh.data.attributes[an_])
""")
r("for k in 'lr':tg(f'eyes/{k}-eye-height2-incr',.18)","""for k in 'lr':tg(f'eyes/{k}-eye-height2-incr',.18)
for p_,w_ in(('torso/torso-muscle-pectoral-decr',.9),('breast/breast-volume-vert-down',.8),('breast/breast-point-decr',1.),('breast/nipple-point-decr',1.),('torso/measure-bust-circ-decr',.5),('torso/torso-vshape-incr',.7),('torso/measure-shoulder-dist-incr',.6),('hip/hip-scale-horiz-decr',.6),('torso/measure-hips-circ-decr',.5),('torso/measure-waist-circ-decr',.15)):tg(p_,w_)""")
i=src.index("# ---------------- light, sky, camera");src=src[:i]+"""
armw=sum(WM[:,k] for b,k in BI.items() if b[:4] in('hand','inde','midd','ring','pink','thum','lowe','uppe'))
def garment(nm,flt,off,it,mat,sub=1):
    o,uu=grp(nm,'body',flt);vgw(o,uu);m_=o.modifiers.new('sm','SMOOTH');m_.factor=.5;m_.iterations=it;m_=o.modifiers.new('di','DISPLACE');m_.strength=off;m_.mid_level=0;o.modifiers.new('su','SUBSURF').levels=sub;bpy.context.view_layer.objects.active=o;[bpy.ops.object.modifier_apply(modifier=q) for q in('sm','di','su')];w=rdw(o.data);o.vertex_groups.clear();o.data.materials.append(mat);return o,w
WT={'shirt':WSH}
pa,WT['pants']=garment('pants',lambda f:all(.085<O[i,2]<1.06 and armw[i]<.4 for i in f),.040,8,fabric('PANTS',(.013,.013,.016),11.))
wh=hardm('SHOE',(.82,.82,.80),.45,bump=.2,bscale=700);so=hardm('SOLE',(.90,.90,.88),.5);go=hardm('GTRIM',(1.,.55,.13),.25,1)
shu,WT['shoes']=garment('shoes',lambda f:all(O[i,2]<.115 for i in f),.008,12,wh,2)
from scipy.spatial import ConvexHull
X=[];Q=[];ws=[]
for q_,sx in(('l',1),('r',-1)):
    v_=np.array([v.co for v in shu.data.vertices]);v_=v_[(v_[:,0]*sx>0)&(v_[:,2]<.05)][:,:2];h=v_[ConvexHull(v_).vertices];c=h.mean(0);a=np.arctan2(*(h-c).T);t=np.linspace(-math.pi,math.pi,73)[:-1];ra=np.interp(t,np.sort(a),np.linalg.norm(h-c,axis=1)[np.argsort(a)],period=2*math.pi);ra=gaussian_filter(ra,1.2,mode='wrap')
    zb=float(np.array([v.co.z for v in shu.data.vertices]).min());rows=[(0,-.006),(.95,-.008),(1.00,-.004),(1.015,.008),(1.01,.018),(.96,.023)]
    b0=len(X)
    for k,z_ in rows:
        for t_,r_ in zip(t,ra):X.append((c[0]+math.sin(t_)*r_*k,c[1]+math.cos(t_)*r_*k,zb+z_+.004))
    for i_ in range(len(rows)-1):
        for j in range(72):Q.append((b0+i_*72+j,b0+i_*72+(j+1)%72,b0+(i_+1)*72+(j+1)%72,b0+(i_+1)*72+j))
X=np.array(X);o=mesh('sole',X,np.array(Q));o.data.materials.append(so)
from scipy.spatial import cKDTree as KD
def carry(nm,src_,k=6):
    v=np.array([q.co for q in bpy.data.objects[nm].data.vertices]);sv_=np.array([q.co for q in bpy.data.objects[src_].data.vertices]);d,i_=KD(sv_).query(v,k=k);w=1/(d+1e-4);w/=w.sum(1,keepdims=True);WT[nm]=(WT[src_][i_]*w[...,None]).sum(1)
carry('sole','shoes')
Xt=X.reshape(2,-1,72,3)
for q_ in(0,1):
    t=tube('trim%d'%q_,Xt[q_][4]+np.array((0,0,.004)),.0032,True);t.data.materials.append(go);carry(t.name,'shoes')
# ribbed ends of sleeves, hem and trousers
for nm,rad in(('shirt',.0065),('pants',.006)):
    o=bpy.data.objects[nm];v=np.array([q.co for q in o.data.vertices]);bm=bmesh.new();bm.from_mesh(o.data);nb={}
    for e in bm.edges:
        if e.is_boundary:
            for a,b in((e.verts[0].index,e.verts[1].index),(e.verts[1].index,e.verts[0].index)):nb.setdefault(a,[]).append(b)
    seen=set();c=0
    for st_ in nb:
        if st_ in seen or len(nb[st_])!=2:continue
        lp=[st_];seen.add(st_);cur=nb[st_][0]
        while cur not in seen:
            lp.append(cur);seen.add(cur);nx=[q for q in nb[cur] if q not in seen]
            if not nx:break
            cur=nx[0]
        p=v[lp]
        if len(lp)<20 or p[:,2].mean()>1.2:continue
        for _ in range(4):p=(np.roll(p,1,0)+p*2+np.roll(p,-1,0))/4
        for lv in range(3 if nm=='shirt' else 2):
            t=tube(f'end_{nm}{c}_{lv}',p*np.array((1,1,1))+np.array((0,0,lv*rad*1.25)),rad,True);t.data.materials.append(rib);carry(t.name,nm);
        c+=1
    bm.free()
# bake every object, note how it moves
dg=bpy.context.evaluated_depsgraph_get();RIG=('mask','ball','cornea','hair','lash','strap');body_keep=None;mode={}
s['_x']=0
for o in list(bpy.data.objects):
    nm=o.name
    if o.type=='CURVES':mode[nm]='head';continue
    if o.type!='MESH':continue
    if nm=='body':
        o.modifiers.clear();vgw(o,us);o.modifiers.new('s','SUBSURF').levels=2;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier='s');wb=rdw(o.data);nk=sum(wb[:,BI[b]] for b in bone if b[:4] in('hand','inde','midd','ring','pink','thum','head','neck'));zc_=np.array([v.co.z for v in o.data.vertices]);bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();kill=[v for v in bm.verts if nk[v.index]<.25 and not(zc_[v.index]>neckz-.09 and abs(v.co.x)<.13)];keep=np.setdiff1d(np.arange(len(wb)),[v.index for v in kill]);bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(o.data);bm.free();WT['body']=wb[keep];o.vertex_groups.clear();mode[nm]='skin';assert len(o.data.vertices)==len(WT['body']);continue
    if any(m_.type in('SOLIDIFY','BEVEL','SUBSURF') for m_ in o.modifiers) and nm not in('shirt',):
        me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me
    if nm=='shirt':o.modifiers.clear()
    if nm in WT:mode[nm]='skin';continue
    if nm.startswith(('mask','ball','cornea','lash','strap')):mode[nm]='head';continue
    M_=o.matrix_world.copy();o.data.transform(M_);o.matrix_world=Matrix();v=np.array([q.co for q in o.data.vertices])
    if nm in('hood','hem','hem2'):
        k=np.clip((v[:,2]-(neckz-.0))/(ez-neckz),0,1);k=k*k*(3-2*k);w=np.zeros((len(v),len(bone)),np.float32);w[:,BI['head']]=k*.92;w[:,BI['spine_03']]=1-k*.92;WT[nm]=w;mode[nm]='skin';continue
    carry(nm,'shirt',12);mode[nm]='skin'
    if nm=='collar':
        k=np.clip((v[:,2]-(neckz-.05))/.12,0,1)[:,None]*.35;w=WT[nm]*(1-k);w[:,BI['neck_01']]+=k[:,0];WT[nm]=w
print('Z',{k:(v,len(bpy.data.objects[k].data.vertices) if bpy.data.objects[k].type=='MESH' else 0) for k,v in mode.items()})
par=[BI[rig[b]['parent']] if rig[b]['parent'] else -1 for b in bone]
np.savez_compressed(D+'g1/gold.npz',bone=np.array(bone),par=np.array(par),H=np.array([H[b] for b in bone]),T=np.array([T[b] for b in bone]),R0=np.array([R[b] for b in bone]),P0=tr(np.array([P[b] for b in bone])),K=K,ez=ez,fy=fy,neckz=neckz,head=np.array([k for k,v in mode.items() if v=='head']),skin=np.array([k for k,v in mode.items() if v=='skin']),**{'w_'+k:v.astype(np.float16) for k,v in WT.items() if k in mode})
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=D+'g1/gold.blend',compress=True)
"""
src=src.replace('col=(.018,.018,.022)','col=(.0095,.0095,.0125)')
exec(compile(src,'gold','exec'))
