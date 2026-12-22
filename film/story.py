"""THE BREAD THIEF: interior scenes. python story.py -- still ID:t,ID:t pct spp thr | seg i n spp"""
import sys;sys.path.insert(0,'/home/user/bl')
from film import *
import film,alley,sets
from faces import face,fing
VEN=json.load(open('/home/user/bl/env_all.json'))
def lipv(n,t):
    r,z=VEN[n];i=int(t*48)
    return (0,0) if i<0 or i>=len(r) else (cl(r[i])**.7,cl((z[i]-.06)/.14))
SPR=('lily','mia')
SC=dict(voss=1.02,crane=1.04,rosa=.97,dana=1.06,lily=.88,mia=.76)
HZ=dict(voss=1.62,crane=1.62,rosa=1.45,dana=1.45,lily=1.12,mia=1.12)
class Act:
    def __init__(s,w):
        s.w=w;s.sp=w in SPR
        if s.sp:s.R=Rig('RIG-'+w,{'L':('hand_ik_ctrl_L',(.8,0,-.55),(-.55,0,-.8)),'R':('hand_ik_ctrl_R',(-.8,0,-.55),(.55,0,-.8))},'master')
        else:
            k='IK-Wrist' if w in('voss','crane') else 'IK-Hand';s.R=Rig('RIG-'+w,{'L':(k+'.L',(1,0,0),(0,0,-1)),'R':(k+'.R',(-1,0,0),(0,0,-1))})
        s.off=(0,0,0);s.tw=0;s.lean=0;s.T=0;s.ey=(0,0);s.seed=sum(map(ord,w));s.sc=SC[w];R=s.R.r
        if R.animation_data:R.animation_data.action=None
        if w in('rosa','dana'):R.pose.bones['Properties_Character_Rain']['Scarf']=False
        s.rest()
    def rest(s):
        for b in s.R.r.pose.bones:
            if b.name in s.R.n['L'][0:1]+s.R.n['R'][0:1]:b.matrix_basis.identity()
    def M(s):
        if s.sp:q=s.R.b('master');return s.R.r.matrix_world@q.matrix@q.bone.matrix_local.inverted()
        return s.R.r.matrix_world.copy()
    def body(s,x,y,yaw,d=(0,0,0),lean=0,tw=0,roll=0,T=0,br=1,z=0):
        """T = time for breathing"""
        R=s.R;R.place(x,y,yaw,s.sc);
        if not s.sp:R.r.location.z=z
        s.off=d;s.tw=tw;b=math.sin(T*2.2+s.seed)*.0035*br;w=.004*ns(T*.7,s.seed);dx,dy,dz=d[0]+w,d[1],d[2]
        if s.sp:R.loc('master_torso',dx,dy,dz);R.rot('torso_ik_ctrl',lean,tw,roll);[R.loc('shoulder_'+k,0,0,.004+b*1.6) for k in'LR']
        elif s.w in('voss','crane'):R.loc('TORSO-Spine',dx,dy,dz);R.rot('TORSO-Spine',lean*.5,tw*.6,roll*.5);R.rot('IK-CTR-Chest',lean*.6+b*2,tw*.4,roll*.5)
        else:R.loc('MSTR-Hips',dx,dy,dz);R.loc('MSTR-Chest',dx,dy-lean*.22,dz+b-.02*abs(lean));R.rot('MSTR-Chest',lean,tw,roll);R.rot('MSTR-Hips',0,tw*.4,0)
        upd();s.T=T;s.lean=lean
    def head(s,at=None,p=0,y=0,r=0,k=.75,eyes=None):
        """at = world point to look at; k = how much the head does, eyes do the rest"""
        T=s.T;ex=ey=0
        if at is not None:
            H=s.M()@Vector((s.off[0],s.off[1]-.02-s.lean*.4,HZ[s.w]+s.off[2]));v=(s.M().to_3x3().inverted()@(Vector(at)-H));yw=math.atan2(v.x,-v.y);pt=math.atan2(-v.z,math.hypot(v.x,v.y));Y=cl(yw-s.tw,-.95,.95);PT=cl(pt-s.lean*.8,-.6,.6);y+=Y*k;p+=PT*k;ex=cl((Y*(1-k)+(yw-s.tw-Y))*.30,-.065,.065);ey=cl(-PT*(1-k)*.30,-.06,.06)
        if eyes:ex+=eyes[0];ey+=eyes[1]
        p+=.012*ns(T*.9,s.seed);y+=.014*ns(T*.8,s.seed+3);r+=.010*ns(T*.7,s.seed+5);s.ey=(ex,ey)
        if s.sp:s.R.rot('head_fk',p,y,r)
        else:s.R.rot('FK-Neck',p*.3,y*.3,r*.3);s.R.rot('FK-Head',p*.7,y*.7,r*.7)
    def face(s,v=None,vo=0,l=0,blink=(),op=None,**e):
        """e: brow up smile lid low (adults) / sad fear (girls). v = voice line, vo = its start"""
        o,wd=lipv(v,l-vo) if v else (0,.2)
        if op is not None:o=max(o,op)
        T=s.T;P=3.1+(s.seed%7)*.13;b=max(blinkf(T%P,1.1),blinkf(l,*blink))
        lk=e.pop('look',(0,0));lk=(s.ey[0]+lk[0],s.ey[1]+lk[1])
        if s.sp:film.faceS(s.R,(e.get('sad',0),e.get('fear',0)),o,wd,max(b,e.get('lid',0)),lk)
        else:face(s.R,s.w,jaw=o*.85+e.pop('jaw',0),wide=wd*.7*(o>.02),lid=max(b,e.pop('lid',0)),look=lk,**e)
        if not s.sp:   # eye target travels with the head
            upd();P=s.R.b('TGT-Eyes');H=s.R.b('FK-Head');P.matrix=H.matrix@H.bone.matrix_local.inverted()@Matrix.Translation((lk[0],0,lk[1]))@P.bone.matrix_local
    def hand(s,side,pos,f,n,curl=.4,local=False):
        """world wrist position + direction of fingers + palm normal (local=True: rig metres)"""
        if not local:
            M=s.M().inverted();pos=M@Vector(pos);q=M.to_3x3();f=q@Vector(f);n=q@Vector(n)
        s.R.hand(side,pos,f,n)
        if s.sp:s.R.b('hand_close_'+side).scale=(1,1-curl*.6,1)
        else:fing(s.R,s.w,side,curl)
    def arms(s,curl=.45):
        """relaxed arms, hanging"""
        d=s.off;q=.004*ns(s.T*.8,s.seed+1)
        for k,g in(('L',1),('R',-1)):
            if s.sp:s.hand(k,(g*.17+d[0],-.05+d[1]+q-s.lean*.2,.60+d[2]),(g*.05,-.2,-1),(-g,0,0),curl,True)
            else:s.hand(k,(g*(.27 if s.w=='voss' else .235)+d[0],-.05+d[1]+q-s.lean*.3,(.86 if s.w in('voss','crane') else .775)+d[2]),(0,-.18,-1),(-g,0,0),curl,True)
    def feet(s,L=None,Rr=None):
        """L/R: (x,y,z,pitch,yaw) offsets in rig metres"""
        for k,v in(('L',L),('R',Rr)):
            if v is None:continue
            n=('sole_ctrl_'+k) if s.sp else ('IK-Foot.'+k)
            s.R.loc(n,*v[:3]);s.R.rot(n,v[3] if len(v)>3 else 0,v[4] if len(v)>4 else 0)
            if s.sp:
                for c in s.R.b(n).constraints:
                    if c.type=='FLOOR':c.mute=True
    def sit(s,seat):
        """seat height, feet stay in front"""
        pass
def kf(l,*k):return ky(l,*k)
def camera(p,t,lens,fs,foc=None,sh=0,T=0):
    C=bpy.context.scene.camera;p=Vector(p);t=Vector(t)
    p+=Vector((.004*ns(T*.8,1)+sh*ns(T*13,2),0,.003*ns(T*.9,5)+sh*ns(T*15,4)));C.location=p;C.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler();C.data.lens=lens;C.data.dof.focus_distance=((Vector(foc)-p).length if foc is not None else (t-p).length);C.data.dof.aperture_fstop=fs
def keyl(p,t,e,col=None,o=None,size=None):
    o=o or film.KEY;o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();o.data.energy=e
    if col:o.data.color=col
    if size:o.data.size=size
def riml(p,t,e,col=None):keyl(p,t,e,col,film.RIM)
# ---- tears on any face: path in head rest space
TP=dict(lily=(.060,1.176,1.088,'head_fk'),mia=(.060,1.176,1.088,'head_fk'),voss=(.040,1.611,1.525,'FK-Head'),rosa=(.040,1.452,1.366,'FK-Head'))
def tear(A,amt,wet=1):
    w=A.w;x0,z0,z1,bn=TP[w]
    for s in'LR':
        n='TEAR'+w+s
        if n not in O:
            me=bpy.data.meshes.new(n);m=bpy.data.materials.get('tear')
            if not m:
                m=alley.mat('tear',(.9,.95,1),.02);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Alpha'].default_value=.42;b.inputs['Emission Color'].default_value=(.8,.9,1,1);b.inputs['Emission Strength'].default_value=.12;b.inputs['Specular IOR Level'].default_value=1
            me.materials.append(m);o=O.new(n,me);bpy.context.collection.objects.link(o)
        O[n].hide_render=amt<=0
    if amt<=0:return
    dg=bpy.context.evaluated_depsgraph_get();h=O[HEAD[w]];e=h.evaluated_get(dg);me=e.to_mesh();co=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);mw=np.array(e.matrix_world);co=co@mw[:3,:3].T+mw[:3,3]
    bv=BVHTree.FromPolygons(co.tolist(),[tuple(p.vertices) for p in me.polygons]);e.to_mesh_clear()
    r_=A.R.r.evaluated_get(dg);p=r_.pose.bones[bn];H=r_.matrix_world@p.matrix@p.bone.matrix_local.inverted();dr=(H.to_3x3()@Vector((0,1,0))).normalized();k_=H.to_scale().x
    for s in'LR':
        g=1 if s=='L' else -1;a=cl(amt*(1.0 if s=='L' else .8));N=22;pts=[];Q=(z0-z1)
        for i in range(N+1):
            u=i/N*a;x=x0+Q*(.136*math.sin(u*2.2)+.023*math.sin(u*14));z=z0-Q*u;r=bv.ray_cast(H@Vector((g*x,-.5,z)),dr)
            if r[0]:pts.append((r[0],r[1]))
        if len(pts)<3:O['TEAR'+w+s].hide_render=True;continue
        V=[];F=[];K=8
        for i,(q,n) in enumerate(pts):
            w_=.0015+.0004*math.sin(i*1.3);d=(len(pts)-1-i)
            if d<4:w_=.0015+.0026*math.sin(math.pi*(1-d/4)*.5)*(1 if d>0 else .3)
            w_*=k_*wet;sd=(H.to_3x3()@Vector((1,0,0)));sd=(sd-n*sd.dot(n)).normalized()
            for k in range(K):an=k*math.tau/K;V.append(q+sd*w_*math.cos(an)+n*(w_*.6*math.sin(an)+.0002))
        for i in range(len(pts)-1):
            for k in range(K):F.append((i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k))
        m=O['TEAR'+w+s].data;m.clear_geometry();m.from_pydata(V,[],F)
        for p_ in m.polygons:p_.use_smooth=True
HEAD={};OBJ={}
def load(who):
    A={}
    for w in who:
        with bpy.data.libraries.load(f'/home/user/bl/cast_{w}.blend',link=False) as(a,b):b.collections=['CAST-'+w]
        c=b.collections[0];bpy.context.scene.collection.children.link(c)
        upd();OBJ[w]=[o for o in c.all_objects if o]
        for o in OBJ[w]:
            if o.animation_data and any(d.data_path=='hide_render' for d in o.animation_data.drivers):o.driver_remove('hide_render');o.hide_render=w not in SPR
            if w in('voss','crane') and 'hair_bun' in o.name:o.hide_render=True
            if o.name.startswith(('WGT','cs_')):o.hide_render=True
            nm=o.name.lower()
            if o.type=='MESH' and ('head' in nm) and nm.startswith('geo') and w in nm and (w not in HEAD or len(o.name)<len(HEAD[w])):HEAD[w]=o.name
            for m in o.modifiers:
                if w in SPR and 'boot' in nm and m is o.modifiers[-1] and m.type in('DISPLACE','SUBSURF','SMOOTH'):m.show_render=False
    upd()
    import bmesh
    for w in who:     # the rig's hair bun sits inside the hats: cut it off
        if w in('voss','crane'):
            me=O[f'GEO-{w}-hair_base'].data;bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>1.735 or (v.co.y>.105 and v.co.z>1.66)],context='VERTS');bm.to_mesh(me);bm.free()
    if 'voss' in who:     # apron never lets the knees through
        for o in OBJ['voss']:
            if o.name.startswith('apron') and not o.modifiers.get('knee'):
                q=o.modifiers.new('knee','SHRINKWRAP');q.target=O['GEO-voss-pants'];q.wrap_method='NEAREST_SURFACEPOINT';q.wrap_mode='OUTSIDE';q.offset=.016;i=len(o.modifiers)-1
                o.modifiers.move(i,1)
    for w in who:A[w]=Act(w)
    return A
CUR=[None];A={};LAST=[None]
RND0={}
def scene(st,who,w=720,h=1280,pct=150,spp=24,thr=4,sub=2,ch=1):
    global A
    if 'st' not in RND0:RND0.update(st=sets.R.getstate(),al=alley.R.getstate())
    sets.R.setstate(RND0['st']);alley.R.setstate(RND0['al'])      # same planks, loaves and books whichever machine builds the set
    q=time.time();alley.reset();alley.INK=None;HEAD.clear();sets.SET[st]();alley.setup(w,h,pct,spp);s=bpy.context.scene;s.render.use_simplify=True;s.render.simplify_subdivision_render=sub;s.render.simplify_child_particles_render=ch;s.render.threads_mode='FIXED';s.render.threads=thr;s.cycles.max_bounces=4;s.view_settings.exposure=.42 if st=='bakeryD' else .15
    film.KEY=alley.light('AREA',(0,0,2),(1,.74,.47),20,.7,name='KEY');film.RIM=alley.light('AREA',(0,0,2),(.45,.62,1),30,.9,name='RIM');film.KEY.visible_camera=film.RIM.visible_camera=False;alley.cam((0,0,1),(0,1,1));A=load(who);CUR[0]=(st,tuple(who));print('T scene',st,who,round(time.time()-q,1),HEAD,flush=True);return A
def vis(*on):
    """only these people are in the shot"""
    for w in A:
        for o in OBJ[w]:
            if 'v0' not in o:o['v0']=int(o.hide_render)
            o.hide_render=bool(o['v0'] or w not in on)
            if o.type=='MESH' and o.name.startswith('GEO'):
                if 'v1' not in o:o['v1']=int(o.hide_viewport)
                o.hide_viewport=bool(o['v1'] or w not in on)
    for o in O:
        if o.name.startswith(('TEAR','BR','pin','PR_','note')):
            o.hide_render=True
            for c in o.children:c.hide_render=True
def prop(n,mk):
    if n not in O:o=mk();o.name=n
    O[n].hide_render=False;return O[n]
def held(o,A_,side,off,rot=(0,0,0)):
    """fix a prop to a wrist: off in hand frame (along fingers, thumb side, palm out)"""
    R=A_.R;bn,f0,n0=R.n[side];r=R.r;p=r.pose.bones[bn];D=(r.matrix_world@p.matrix).to_3x3().normalized()@p.bone.matrix_local.to_3x3().inverted();B=D@B3(f0,n0,side);o.rotation_mode='QUATERNION';o.rotation_quaternion=(B@Euler(rot).to_matrix()).to_quaternion();o.location=(r.matrix_world@p.matrix).translation+B@Vector(off)
def pin():
    m=alley.mat('pinw',(.50,.28,.12),.5,.25,noise=6);return alley.lathe('pin',[(0,-.30),(.014,-.30),(.018,-.27),(.014,-.21),(.012,-.19),(.034,-.185),(.037,-.17),(.037,.17),(.034,.185),(.012,.19),(.014,.21),(.018,.27),(.014,.30),(0,.30)],m,inkw=0)
from shots import SHOTS
def run(id_,l):
    s=SHOTS[id_];s['f'](l,A,s)
if __name__=='__main__':
    import os
    a=sys.argv[sys.argv.index('--')+1:]
    if a[0]=='serve':     # stage stays loaded: write 'ID:t,ID:t pct spp' into /tmp/cmd.NAME
        import importlib,traceback,shots
        name,st,who=a[1],a[2],a[3].split(',');scene(st,who,pct=50,spp=8,thr=int(a[4]),sub=1,ch=.4);print('READY',flush=True);f='/tmp/cmd.'+name
        while True:
            if not os.path.exists(f):time.sleep(.3);continue
            time.sleep(.1);c=open(f).read().split();os.remove(f)
            if c[0]=='quit':break
            try:
                importlib.reload(shots);VEN.update(json.load(open('/home/user/bl/env_all.json')));SHOTS=shots.SHOTS;r=bpy.context.scene;r.render.resolution_percentage=int(c[1]);r.cycles.samples=int(c[2])
                for q in c[0].split(','):
                    i,t=q.split(':');k=time.time();SHOTS[i]['f'](float(t),A,SHOTS[i]);SHOTS[i]['f'](float(t),A,SHOTS[i]);u=time.time();alley.shot(f'/home/user/bl/f/S_{i}_{t}.jpg');print('T',i,t,'pose',round(u-k,1),'rend',round(time.time()-u,1),flush=True)
            except Exception:traceback.print_exc()
            print('DONE',flush=True);open(f+'.done','w').write('1')
    if a[0]=='still':
        for q in a[1].split(','):
            i,t=q.split(':');s=SHOTS[i]
            if CUR[0]!=(s['set'],tuple(s['who'])):scene(s['set'],s['who'],pct=int(a[2]),spp=int(a[3]),thr=int(a[4]),sub=1,ch=.5)
            k=time.time();run(i,float(t));u=time.time();alley.shot(f'/home/user/bl/f/S_{i}_{t}.jpg');print('T',i,t,'pose',round(u-k,1),'rend',round(time.time()-u,1),flush=True)

    if a[0]=='seg':       # seg I N mode : mode full | prev (every 4th frame, small)
        i,n,md=int(a[1]),int(a[2]),a[3];from shots import ORDER;st=4 if md=='prev' else 1;J=[]
        for x in ORDER:
            for f in range(0,round(SHOTS[x]['len']*FPS),st):J.append((x,f,2.0 if set(SPR)&set(SHOTS[x]['on']) else 1.0))
        W=np.cumsum([j[2] for j in J]);J=[j for j,w in zip(J,W) if int((w-1e-6)/W[-1]*n)==i];
        if md=='list':q=[x.rsplit('_',1) for x in open('/home/user/bl/list.txt').read().split()];J=[(x,int(f),2.0 if set(SPR)&set(SHOTS[x]['on']) else 1.0) for x,f in q];W=np.cumsum([j[2] for j in J]);J=[j for j,w in zip(J,W) if int((w-1e-6)/W[-1]*n)==i]
        os.makedirs('/home/user/bl/fr',exist_ok=True)
        for x,f,_ in J:
            s=SHOTS[x];p=f'/home/user/bl/fr/{x}_{f:04d}.jpg';who=s['on']
            if CUR[0]!=(s['set'],tuple(who)):scene(s['set'],who,pct=50 if md=='prev' else 150,spp=6 if md=='prev' else 24,thr=4,sub=1 if md=='prev' else 2,ch=.4 if md=='prev' else 1)
            q=time.time()
            if LAST[0]!=x:s['f'](f/FPS,A,s);LAST[0]=x      # people look at each other: settle once
            s['f'](f/FPS,A,s);u=time.time();alley.shot(p);print('T',x,f,round(u-q,1),round(time.time()-u,1),flush=True)

    if a[0]=='mot':
        os.makedirs('/home/user/bl/pvl',exist_ok=True)
        for x in a[1].split(','):
            s=SHOTS[x]
            if CUR[0]!=(s['set'],tuple(s['on'])):scene(s['set'],s['on'],w=360,h=640,pct=60,spp=3,thr=2,sub=0,ch=.1)
            s['f'](0,A,s)
            for f in range(0,round(s['len']*FPS),4):s['f'](f/FPS,A,s);alley.shot(f'/home/user/bl/pvl/{x}_{f:04d}.jpg');print('T',x,f,flush=True)
