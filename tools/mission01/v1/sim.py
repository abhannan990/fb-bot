"""cloth of one shot -> sim_<K>.npz (body, clothes, cloak, hood per frame). python sim.py K [out dir]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy;from shots import *;from mathutils import Vector
k=sys.argv[1];OUTD=(sys.argv[2] if len(sys.argv)>2 else D)+'/';fr=act(k);import shots;PR=shots.PR;bpy.ops.wm.open_mainfile(filepath=D+'man.blend',load_ui=False);s=bpy.context.scene;OB=bpy.data.objects
g=lambda n:np.array([v.co for v in OB[n].data.vertices],np.float64)
top,hy,ez,exx,fy,neckz,z1,z0,hw=s['m'];n=len(fr);N=len(BN)
bv,sv_,pv,btv,cv,hv=g('body'),g('shirt'),g('pants'),g('boots'),g('cloak'),g('hood')
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
wh=sm(neckz-.005,ez+.0,hv[:,2]);WH=np.zeros((len(hv),N));WH[:,BI['head']]=wh;WH[:,BI['spine_03']]=1-wh
WC=np.zeros((len(cv),N));WC[:,BI['spine_03']]=1
def run(V,W):
    use=np.nonzero(W.sum(0)>1e-6)[0];W2=W[:,use].astype(np.float64);out=np.empty((n,len(V),3),np.float32)
    for i,f in enumerate(fr):
        M=np.einsum('bij,bkj->bik',f['R'][use],R0[use]);t=f['P'][use]-np.einsum('bij,bj->bi',M,P0[use]);out[i]=np.einsum('vb,bij,vj->vi',W2,M,V,optimize=True)+W2@t
    return out
B=run(bv,S['w_body']);SHI=run(sv_,S['w_shirt']);PA=run(pv,S['w_pants']);BO=run(btv,S['w_boots']);HO=run(hv,WH);CK=run(cv,WC)
s.render.fps=FPS;s.frame_start=1;s.frame_end=n
def cache(o,A):
    p=f'/tmp/{k}_{o.name}.pc2';pc2(p,A);m=o.modifiers.new('mc','MESH_CACHE');m.cache_format='PC2';m.filepath=p;m.frame_start=1;return m
for nm,A,th in(('body',B,.010),('shirt',SHI,.010),('pants',PA,.012)):
    o=OB[nm];cache(o,A);o.modifiers.new('c','COLLISION');o.collision.thickness_outer=th;o.collision.cloth_friction=8;o.collision.damping=.4
o=OB['cloak'];cache(o,CK);r=np.hypot(cv[:,0],cv[:,1]-hy-.035);pin=((cv[:,2]>neckz-.030)&(r<.150)).astype(float);print('Z pins',int(pin.sum()),'of',len(cv))
# the shoulders hold the cloth a little, it must not slide off when he runs
sh=np.clip((cv[:,2]-(neckz-.16))/.10,0,1)*.16;pin=np.maximum(pin,sh)
vg=o.vertex_groups.new(name='pin');[vg.add([i],float(p),'REPLACE') for i,p in enumerate(pin) if p>0]
cl=o.modifiers.new('cloth','CLOTH');q=cl.settings;q.quality=8;q.mass=SH[k].get('mass',.28);q.tension_stiffness=q.compression_stiffness=18;q.shear_stiffness=8;q.bending_stiffness=SH[k].get('bend',.6);q.air_damping=1.4;q.vertex_group_mass='pin';q.pin_stiffness=1.;cs=cl.collision_settings;cs.collision_quality=3;cs.distance_min=.006;cs.use_self_collision=True;cs.self_distance_min=.005;cl.point_cache.frame_end=n
w=bpy.data.objects.new('wind',None);s.collection.objects.link(w);bpy.context.view_layer.objects.active=w;w.select_set(True);bpy.ops.object.forcefield_toggle();w.field.type='WIND';w.field.strength=SH[k]['ws'];w.field.noise=3.;w.field.flow=.5;w.field.seed=7;d=Vector(SH[k]['wind']);w.rotation_euler=d.to_track_quat('Z','Y').to_euler();w.location=Vector(SH[k]['start'])-d*3
C=[]
for f in range(1,n+1):
    s.frame_set(f);ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty(len(cv)*3,np.float32);ev.data.vertices.foreach_get('co',a);C.append(a.reshape(-1,3))
C=np.array(C)
print('Z',k,n,'cloak stretch max %.2f'%np.abs(C[-1]-CK[-1]).max(),'low %.2f'%C[PR:,:,2].min())
kp=slice(PR,None);np.savez_compressed(OUTD+f'sim_{k}.npz',body=B[kp],shirt=SHI[kp],pants=PA[kp],boots=BO[kp],hood=HO[kp],cloak=C[kp],headM=np.array([np.r_[np.c_[f['R'][BI['head']]@R0[BI['head']].T,f['P'][BI['head']]-f['R'][BI['head']]@R0[BI['head']].T@P0[BI['head']]],[[0,0,0,1]]] for f in fr[PR:]]),grip=np.array([f['grip'] for f in fr[PR:]]),swing=np.array([f['swing'] for f in fr[PR:]]),blink=np.array([f['blink'] for f in fr[PR:]]),wide=np.array([f['wide'] for f in fr[PR:]]),gaze=np.array([f['gaze'] for f in fr[PR:]]),hip=np.array([f['P'][BI['pelvis']] for f in fr[PR:]]))
