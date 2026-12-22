import sys;sys.path.insert(0,'/home/user/bl')
import bpy,math,random,time,json
import numpy as np,wave
from act import *;import alley
from mathutils.bvhtree import BVHTree
FPS=24
def cl(x,a=0,b=1):return max(a,min(b,x))
def sm(t):t=cl(t);return t*t*(3-2*t)
def ky(t,*k):
    if t<=k[0][0]:return k[0][1]
    for (a,u),(b,v) in zip(k,k[1:]):
        if t<=b:return u+(v-u)*sm((t-a)/(b-a))
    return k[-1][1]
def ns(t,s=0):return math.sin(t*1.7+s)*.5+math.sin(t*2.9+s*2.3)*.3+math.sin(t*4.7+s*.7)*.2
def env(n):
    w=wave.open(f'/home/user/bl/vo/{n}.wav');sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('f4')/32768
    if w.getnchannels()>1:x=x[::w.getnchannels()]
    H=sr//48;k=len(x)//H;f=x[:k*H].reshape(k,H);r=np.sqrt((f**2).mean(1));r=np.convolve(r,[.25,.5,.25],'same');r/=np.percentile(r,95)
    z=(np.diff(np.sign(f),axis=1)!=0).mean(1);z=np.convolve(z,np.ones(5)/5,'same')
    return r,z
EJ='/home/user/bl/env.json'
if sys.argv[-1:]==['env']:json.dump({n:[a.round(3).tolist() for a in env(n)] for n in('d2','l2','d3','l3')},open(EJ,'w'));sys.exit()
VO=json.load(open(EJ))
def lip(n,t):
    r,z=VO[n];i=int(t*48)
    if i<0 or i>=len(r):return 0,0
    return cl(r[i])**.7,cl((z[i]-.06)/.14)   # open, hiss(wide)
# shot list: name, start, length, voice, voice offset
SH=[('A',0,3.5,'d2',.4),('B',3.5,3.1,'l2',.35),('C',6.6,2.3,'d3',.3),('D',8.9,3.4,'l3',.5)]
TOT=12.3
def extras():
    M=lambda n,c,**k:alley.mat(n,c,**k)
    # far street behind the camera side
    wm=M('farw',(.10,.09,.15),noise=2);lit=M('farl',(1,.55,.2),emit=1.5);B=[];W=[]
    R=random.Random(3)
    alley.boxes('farwall',[(0,-12.5,4,16,.2,9)],wm,0)
    for i in range(-5,6):
        for k in range(4):
            (W if R.random()<.45 else B).append((i*1.25,-12.38,1.5+k*1.75,.62,.05,1.05))
    alley.boxes('farwin',W,lit,0);alley.boxes('mull',[(x,y+.05,z,.05,.06,h) for x,y,z,w,d,h in W+B]+[(x,y+.05,z+.12,w,.06,.05) for x,y,z,w,d,h in W+B]+[(x,y+.03,z-h/2-.06,w+.16,.2,.08) for x,y,z,w,d,h in W+B],M('mul',(.05,.05,.08)),0);alley.boxes('cur',[(x+g*w*.38,y+.03,z,w*.2,.03,h) for x,y,z,w,d,h in W for g in(-1,1)],M('cu',(.45,.10,.06),emit=.35),0);alley.boxes('farwin2',B,M('fard',(.03,.04,.08),rough=.1),0);alley.boxes('farroad',[(0,-9,-.08,16,7,.08)],M('farr',(.05,.055,.09),rough=.12),0)
    alley.tube('lp',[(1.0,-7,0),(1.0,-7,3.1)],.045,bpy.data.materials['dark']);alley.lathe('lph',[(0,-.2),(.12,-.16),(.17,.1),(0,.16)],M('lpg',(1,.75,.4),emit=16),(1.0,-7,3.25),inkw=0)
    alley.light('POINT',(1.0,-7,3.0),(1,.65,.3),260,.15)
    alley.tube('pipe2',[(.62,7.02,7),(.62,7.02,0)],.05,bpy.data.materials['dark']);alley.boxes('pst',[(-.62,7.03,1.75,.62,.012,.85),(-.45,7.02,1.72,.5,.012,.66,.02)],bpy.data.materials['paper'],0);alley.boxes('psi',[(-.45,7.01,1.86,.34,.006,.26),(-.45,7.01,1.62,.36,.006,.03),(-.45,7.01,1.55,.36,.006,.03),(-.45,7.01,1.48,.24,.006,.03)],bpy.data.materials['dark'],0)
    # bread
    n,k=40,72;V=[];F=[];r2=random.Random(5)
    for j in range(k+1):
        for i in range(n):
            th=math.pi*j/k;a=math.tau*i/n;e=.85;x=math.copysign(abs(math.cos(th))**e,math.cos(th));s=math.sin(th)**.75
            y,z=s*math.cos(a),s*math.sin(a);u=x*4.2+z*0+y*.7;cut=max(0,min(1,2-min(abs(x+.22*y-g) for g in(-.52,-.02,.48))/.055)) if z>.12 else 0
            q=1-.16*cut+.018*math.sin(9*x+4*y)+.012*math.sin(23*a+11*x);V.append((x*.165,y*.072*q,(z*(.066 if z>0 else .045))*q))
    for j in range(k):
        for i in range(n):F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    me=bpy.data.meshes.new('bread');me.from_pydata(V,[],F);cr=me.color_attributes.new('tone','FLOAT_COLOR','POINT')
    for i,v in enumerate(V):
        x,z=v[0]/.165,v[2]/.066;y=v[1]/.072;u=x*4.2+y*.7;cut=max(0,min(1,2-min(abs(x+.22*y-g) for g in(-.52,-.02,.48))/.055)) if z>.12 else 0
        c=np.array([.42,.165,.045])*(1.15-.45*max(0,z)*(.6+.4*math.sin(7*x+3*y))+.12*math.sin(19*x+5*z));c=c*(1-cut)+np.array([.90,.62,.30])*cut;cr.data[i].color=(*c,1)
    m=M('bread',(.6,.3,.1),rough=.62);t=m.node_tree;at=t.nodes.new('ShaderNodeAttribute');at.attribute_name='tone';b=t.nodes['Principled BSDF'];t.links.new(at.outputs['Color'],b.inputs['Base Color'])
    nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=60;bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.5;bp.inputs['Distance'].default_value=.004;tc=t.nodes.new('ShaderNodeTexCoord');t.links.new(tc.outputs['Object'],nz.inputs['Vector']);t.links.new(nz.outputs['Fac'],bp.inputs['Height']);t.links.new(bp.outputs['Normal'],b.inputs['Normal'])
    me.materials.append(m);o=O.new('BREAD',me);bpy.context.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    # tears
    tm=M('tear',(.9,.95,1),rough=.02);b=tm.node_tree.nodes['Principled BSDF'];b.inputs['Alpha'].default_value=.42;b.inputs['Emission Color'].default_value=(.8,.9,1,1);b.inputs['Emission Strength'].default_value=.12;b.inputs['Specular IOR Level'].default_value=1
    for s in'LR':
        me=bpy.data.meshes.new('tear'+s);me.materials.append(tm);o=O.new('TEAR'+s,me);bpy.context.collection.objects.link(o)
    # rain
    rm=bpy.data.materials.new('rain');rm.use_nodes=True;t=rm.node_tree;t.nodes.clear();ou=t.nodes.new('ShaderNodeOutputMaterial');mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=.30;tr=t.nodes.new('ShaderNodeBsdfTransparent');em=t.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.62,.75,1,1);em.inputs[1].default_value=.75
    t.links.new(tr.outputs[0],mx.inputs[1]);t.links.new(em.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],ou.inputs[0])
    me=bpy.data.meshes.new('RAIN');me.materials.append(rm);o=O.new('RAIN',me);bpy.context.collection.objects.link(o);o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False
RD=None
def rain(t,cam):
    global RD
    if RD is None:
        r=random.Random(11);RD=[(r.uniform(-1.7,1.7),r.uniform(-3,7),r.random(),r.uniform(6.5,8.5),r.uniform(.10,.2)) for _ in range(620)]
    V=[];F=[]
    for x,y,p,v,l in RD:
        z=6.5-((p*6.5+v*t)%6.5)
        if math.hypot(x-cam.x,y-cam.y)<.75:continue
        w=.0016;b=len(V);d=.06*l
        V+=[(x-w,y,z),(x+w,y,z),(x+w-d,y,z-l),(x-w-d,y,z-l)];F.append((b,b+1,b+2,b+3))
    # splashes: tiny crowns
    r=random.Random(int(t*12))
    for _ in range(70):
        x,y=r.uniform(-1.6,1.6),r.uniform(-1,6.8)
        for k in range(4):
            a=k*math.tau/4+r.random();h=.02+.025*r.random();b=len(V);q=.004;V+=[(x+.012*math.cos(a)-q,y,.0),(x+.012*math.cos(a)+q,y,.0),(x+.035*math.cos(a),y+.02*math.sin(a),h)];F.append((b,b+1,b+2))
    m=O['RAIN'].data;mt=m.materials[0];m.clear_geometry();m.from_pydata(V,[],F)
def tears(S,amt):
    """amt 0..1 = how far the tear has run"""
    for s in'LR':O['TEAR'+s].hide_render=amt<=0
    if amt<=0:return
    dg=bpy.context.evaluated_depsgraph_get();h=O['GEO-spring_head'];e=h.evaluated_get(dg);me=e.to_mesh();co=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',co);co=co.reshape(-1,3);mw=np.array(e.matrix_world);co=co@mw[:3,:3].T+mw[:3,3]
    bv=BVHTree.FromPolygons(co.tolist(),[tuple(p.vertices) for p in me.polygons]);e.to_mesh_clear()
    p=S.r.evaluated_get(dg).pose.bones['head_fk'];H=p.matrix@p.bone.matrix_local.inverted();dr=(H.to_3x3()@Vector((0,1,0))).normalized()
    for s in'LR':
        g=1 if s=='L' else -1;a=cl(amt*(1.0 if s=='L' else .8));N=22;pts=[]
        for i in range(N+1):
            u=i/N*a;x=.060+.012*math.sin(u*2.2)+.002*math.sin(u*14);z=1.176-.088*u
            r=bv.ray_cast(H@Vector((g*x,-.4,z)),dr)
            if r[0]:pts.append((r[0],r[1]))
        if len(pts)<3:O['TEAR'+s].hide_render=True;continue
        V=[];F=[];K=8
        for i,(q,n) in enumerate(pts):
            f=i/(len(pts)-1);w=.0017+.0005*math.sin(i*1.3)
            d=(1-f)*(len(pts)-1)
            if d<4:w=.0017+.0030*math.sin(math.pi*(1-d/4)*.5+.0)*(1 if d>0 else .3)
            sd=(H.to_3x3()@Vector((1,0,0)));sd=(sd-n*sd.dot(n)).normalized()
            for k in range(K):an=k*math.tau/K;V.append(q+sd*w*math.cos(an)+n*(w*.62*math.sin(an)+.0002))
        for i in range(len(pts)-1):
            for k in range(K):F.append((i*K+k,i*K+(k+1)%K,(i+1)*K+(k+1)%K,(i+1)*K+k))
        m=O['TEAR'+s].data;m.clear_geometry();m.from_pydata(V,[],F)
        for p_ in m.polygons:p_.use_smooth=True
def faceS(S,e,op=0,wd=0,blink=0,look=(0,0)):
    """e: sad, fear, soft(0-1)"""
    sad,fear=e;h=max(0,-sad);sad=max(0,sad)     # negative sad = happy
    for s,g in(('L',1),('R',-1)):
        S.loc('brow_ctrl_1_'+s,-.003*g*sad,0,.013*sad+.007*fear);S.loc('brow_ctrl_3_'+s,0,0,-.008*sad+.006*fear);S.loc('brow_ctrl_'+s,0,0,.005*fear+.003*sad)
        S.loc('eyelid_up_ctrl_'+s,0,0,-.050*blink-(.007*sad+.006*h)*(1-blink)+.004*fear*(1-blink));S.loc('eyelid_low_ctrl_'+s,0,0,(.009*sad+.008*h)*(1-blink))
        S.loc('mouth_corner_'+s,g*(-.007*sad*(1-wd)-.004*op+.006*wd*op+.013*h),0,-.0085*sad*(1-.4*op)+.017*h);S.loc('cheek_ctrl_'+s,.003*g*h,0,.004*sad+.013*h)
    S.loc('frown_ctrl',0,0,-.004*sad);S.loc('mouth_ctrl',0,0,-.024*op*(1-.35*wd));S.loc('look',look[0],0,look[1]*.42)
def faceD(D,stern,soft,op=0,wd=0,blink=0,look=(0,0)):
    for s,g in(('.L',1),('.R',-1)):
        D.loc('MSTR-Eyebrow'+s,-.004*g*stern,0,-.006*stern+.009*soft);D.rot('MSTR-Eyebrow'+s,0,0,g*(-.18*stern+.30*soft))
        D.loc('ACT-Eyelid_Upper'+s,0,0,-.045*blink-.005*stern*(1-blink)-.003*soft*(1-blink));D.loc('ACT-Eyelid_Lower'+s,0,0,.004*stern)
        D.loc('ACT-Lips_Corner'+s,g*(-.006*op*(1-wd)+.003*wd*op),0,-.004*stern-.004*soft)
    D.rot('MSTR-Jaw',.21*op*(1-.3*wd));D.loc('TGT-Eyes',look[0],0,look[1])
def fingers(D,side,a,sp=0):
    for n,k in(('Index',.8),('Middle',.95),('Ring',1.05),('Pinky',1.15)):
        for i in(1,2,3):D.curl(f'FK-{n}{i}.{side}',a*k*(.8 if i==1 else 1))
    for i in(2,3):D.curl(f'FK-Thumb{i}.{side}',a*.5)
def blinkf(t,*at):
    return max([0]+[1-abs(t-a)/.09 for a in at if abs(t-a)<.09])
PDA=(.27,2.62,math.pi-.12,1.06)
PS=(.0,4.55,.0,.88);PD=(.30,2.35,math.pi,1.06)
VIS=[None]
def show(n):
    if VIS[0]==n:return
    VIS[0]=n
    for o in O:
        if o.type!='MESH' or o.name.startswith(('WGT','cs_')):continue
        c=' '.join(x.name for x in o.users_collection)
        who='D' if 'rain-' in c else 'S' if 'spring' in c else None
        if not who:continue
        off=(who=='D' and n in'BD') or (who=='S' and n=='C')
        if 'vis0' not in o:o['vis0']=int(o.hide_render);o['vis1']=int(o.hide_viewport)
        o.hide_render=bool(o['vis0'] or off);o.hide_viewport=bool(o['vis1'] or off)
    for x in('BREAD',):O[x].hide_render=n=='C'
def pose(t):
    sh=next((s for s in SH if t<s[1]+s[2]),SH[-1]);n,st,L,v,vo=sh;show(n);l=t-st;op,wd=lip(v,l-vo);D,S=CAST
    # ---- child
    talk=n in'BD' and -.1<l-vo<len(VO[v][0])/48+.1;shiver=ns(t*9,1)*.0045*(0 if talk else sm(math.sin(t*2.6+.6)*3-1.4));br=math.sin(t*3.1)
    S.place(*PS);sad,fear=.75,.6;hp,hy,hr=.05,.0,.0;look=(0,.12);cr=0;bl=blinkf(t,1.3,4.15,5.9,9.9,11.6)
    if n=='A':back=ky(l,(0,.0),(.9,.0),(1.5,1));sad,fear=.35,1;hp=-.10+.03*ns(t,2);hy=.06*ns(t,1);cr=.035;look=(.02,.14)
    elif n=='B':
        k=sm((l-.2)/.9);sad,fear=.75+.15*sm((l-1.4)/.8),.45;hp=ky(l,(0,.16),(.55,-.04),(1.3,-.06),(1.65,.05),(2.6,-.12));hr=ky(l,(0,.0),(1.3,.03),(2.4,.11));hy=ky(l,(0,-.10),(.6,0),(3,.05));look=(ky(l,(0,-.12),(.45,.05)),ky(l,(0,-.12),(.45,.16)))
    elif n=='D':
        sad=.95;fear=.25;hp=ky(l,(0,-.10),(.5,.10),(1.3,.14),(2.2,-.05),(3.3,-.08));hr=ky(l,(0,.06),(1.2,-.05),(2.6,-.12));hy=ky(l,(0,.05),(.8,-.16),(2.0,.0));look=(ky(l,(0,.05),(.5,-.16),(1.9,-.12),(2.2,.05)),ky(l,(0,.1),(.5,-.22),(1.9,-.2),(2.2,.16)))
    else:hp=-.06
    S.loc('master_torso',.006*ns(t,4),.012+.0*br,-.028-cr+.003*br);S.rot('torso_ik_ctrl',.10+.02*br+(.05 if n!='A' else -.02),hy*.3,hr*.35)
    S.rot('head_fk',hp+shiver*2+op*-.02,hy+shiver,hr)
    for s,g in(('L',1),('R',-1)):S.loc('shoulder_'+s,0,-.012,.018+.006*br+shiver)
    up=(.022 if n!='A' else .03)+.004*br
    S.hand('L',(-.015+shiver,-.250,.800+up),(-.93,-.18,.22),(.10,1,.12));S.hand('R',(.035+shiver,-.238,.725+up),(.93,-.20,.20),(-.10,1,.35))
    S.b('hand_close_L').scale=(1,.72,1);S.b('hand_close_R').scale=(1,.72,1)
    q=S.b('master');MM=q.matrix@q.bone.matrix_local.inverted()
    O['BREAD'].matrix_world=MM@Matrix.Translation((.004+shiver,-.205,.775+up))@Matrix.Rotation(.30,4,'Y')@Matrix.Rotation(1.0,4,'X')
    sp=n in'BD';faceS(S,(sad,fear),op if sp else .06+.05*ns(t*2,1),wd if sp else 0,bl,look)
    # ---- officer
    D.place(*(PDA if n=='A' else PD));stern,soft=.8,0;hp,hy,hr=.10,0,0;w=.008*ns(t*.6,3);lookd=(0,-.08);bd=blinkf(t,.8,6.95,8.5)
    if n=='A':
        r=ky(l,(0,0),(.9,.0),(1.45,1));hp=.10+.05*sm((l-.5)/.4);D.hand('L',(.20-.02*r,-.10-.33*r,.80+.30*r),(-.05,-.15-r,-1+1.12*r),(-1+.9*r,.0,1.0*r));fingers(D,'L',.42-.26*r)
        D.hand('R',(-.215,-.05+w,.775),(.02,-.16,-1),(1,0,0));fingers(D,'R',.38)
    else:
        D.hand('R',(-.215,-.05+w,.775),(.02,-.16,-1),(1,0,0));fingers(D,'R',.38)
    if n!='A':D.hand('L',(.215,-.03-w,.775),(-.02,-.14,-1),(-1,0,0));fingers(D,'L',.42)
    if n=='C':
        q=ky(l,(0,0),(.55,.35),(1.5,1));stern,soft=.75*(1-q),.95*q;hp=ky(l,(0,.06),(.35,-.02),(1.0,.05),(2.3,.13));hr=ky(l,(0,0),(1.0,-.03),(2.2,-.13));hy=ky(l,(0,.05),(.6,0),(2.2,-.04));lookd=(0,ky(l,(0,-.05),(.6,-.10),(2,-.12)))
    D.loc('MSTR-Chest',w,-.01*0,.004*math.sin(t*2));D.rot('FK-Neck',hp*.35,hy*.4,hr*.3);D.rot('FK-Head',hp,hy,hr)
    faceD(D,stern,soft,op if n in'AC' else 0,wd,bd,lookd);upd()
    # ---- camera
    if n=='A':c=((-.42+.04*l,.78+.10*l,1.42),(.10,4.4,1.04),40,4)
    elif n=='B':c=((.16-.02*l,3.10+.035*l,1.17),(.0,4.5,1.02),48,2.4)
    elif n=='C':c=((-.05+.015*l,4.02-.03*l,1.36),(.29,2.35,1.545),46,2.4)
    else:c=((-.10+.01*l,3.18+.05*l,1.15),(-.0,4.5,1.055),52,2.2)
    C=bpy.context.scene.camera;C.location=c[0];d=Vector(c[1])-Vector(c[0]);C.rotation_euler=d.to_track_quat('-Z','Y').to_euler();C.data.lens=c[2];C.data.dof.focus_distance=d.length-(.10 if n!='A' else 0);C.data.dof.aperture_fstop=c[3]
    k=KEY;k.location={'A':(1.0,3.0,2.7),'B':(-1.15,3.55,2.0),'C':(-1.0,3.35,2.2),'D':(-1.15,3.6,1.95)}[n];tg=Vector((0,4.5,1.05)) if n!='C' else Vector((.3,2.35,1.5));k.rotation_euler=(tg-k.location).to_track_quat('-Z','Y').to_euler();k.data.energy={'A':16,'B':20,'C':22,'D':20}[n]
    r=RIM;r.location={'A':(1.2,5.6,2.6),'B':(1.2,5.5,2.2),'C':(1.35,1.2,2.4),'D':(1.2,5.5,2.2)}[n];r.rotation_euler=(tg-r.location).to_track_quat('-Z','Y').to_euler();r.data.energy=36
    rain(t,C.location);upd();tears(S,ky(l,(0,.25),(.9,.4),(3,.8)) if n=='B' else ky(l,(0,.75),(3.2,1)) if n=='D' else 0);upd()
def start(pct=100,spp=24,w=720,h=1280,thr=4,sub=1,ch=.5):
    global CAST,KEY,RIM
    bpy.ops.wm.open_mainfile(filepath='/home/user/bl/scene2.blend',use_scripts=False,load_ui=False)
    q=time.time()
    CAST=cast();extras();alley.setup(w,h,pct,spp);s=bpy.context.scene;s.render.use_simplify=True;s.render.simplify_subdivision_render=sub;s.render.simplify_child_particles_render=ch;s.render.threads_mode='FIXED';s.render.threads=thr;s.cycles.max_bounces=4;s.cycles.debug_bvh_type='DYNAMIC_BVH';O['GEO_spring_boots.l'].modifiers[-1].show_render=O['GEO_spring_boots.r'].modifiers[-1].show_render=False
    KEY=alley.light('AREA',(0,0,2),(1,.74,.47),20,.7,name='KEY');RIM=alley.light('AREA',(0,0,2),(.45,.62,1),30,.9,name='RIM');alley.cam((0,0,1),(0,1,1));print('T start',time.time()-q,flush=True)
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]
    if a[0]=='seg':   # seg I N : every N-th frame starting at I
        import os
        i,n=int(a[1]),int(a[2]);start(pct=150,spp=int(a[3]),thr=4,sub=2,ch=1);os.makedirs('/home/user/bl/fr',exist_ok=True);F=int(TOT*FPS);k=-(-F//n)
        al='/home/user/bl/alist.txt';XS=[int(v) for v in open(al).read().split()][i::n] if os.path.exists(al) else range(i*k,min(F,(i+1)*k))
        for x in XS:
            q=time.time();pose(x/FPS);alley.shot(f'/home/user/bl/fr/{x:04d}.jpg');print('T',x,round(time.time()-q,1),flush=True)
    if a[0]=='local':   # coarse-to-fine, resumable
        import os
        start(pct=75,spp=10,thr=4,sub=1,ch=.6);s=bpy.context.scene;s.cycles.denoising_quality='FAST';s.cycles.denoising_prefilter='FAST';s.cycles.max_bounces=3;os.makedirs('/home/user/bl/lo',exist_ok=True);F=int(TOT*FPS)
        for x in [*range(0,F,8),*range(4,F,8),*range(2,F,4),*range(1,F,2)]:
            p=f'/home/user/bl/lo/{x:04d}.jpg'
            if not os.path.exists(p):pose(x/FPS);alley.shot(p)
    if a[0]=='still':
        start(pct=int(a[2]) if len(a)>2 else 60,spp=12,thr=int(a[3]) if len(a)>3 else 2)
        for x in a[1].split(','):
            q=time.time();pose(float(x));u=time.time();alley.shot(f'/home/user/bl/f/s{float(x):.2f}.jpg');print('T',x,'pose',round(u-q,1),'rend',round(time.time()-u,1),flush=True)
