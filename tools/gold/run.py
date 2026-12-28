"""Gold Face runs. python run.py WORLD(card|gold) frames(0,5,..) scale spp outdir   -> outdir/WORLD_0000.jpg  (24 fps)"""
import bpy,bmesh,sys,os,math,numpy as np,random
HERE=os.path.dirname(os.path.abspath(__file__))+'/';sys.path.insert(0,HERE)
from mathutils import Vector,Matrix;import anim;from anim import *
WLD,FR,SC,SP,OUT=sys.argv[1],[int(q) for q in sys.argv[2].split(',')],float(sys.argv[3]),int(sys.argv[4]),sys.argv[5];os.makedirs(OUT,exist_ok=True)
FPS=24;Z=anim.S;G=bpy.data.objects;ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1));nzv=lambda v:v/np.linalg.norm(v)
bpy.ops.wm.open_mainfile(filepath=HERE+'gold.blend',load_ui=False);s=bpy.context.scene;G=bpy.data.objects
for o in list(s.collection.objects):
    if o.type in('LIGHT','CAMERA'):bpy.data.objects.remove(o)
CL=anim.Clip('q_Sprint_Loop',loop=True);RATE=1.0;VEL=6.4;HIPZ=0.;EZ,NZ,FY=float(Z['ez']),float(Z['neckz']),float(Z['fy'])
manY=lambda t:-VEL*t
def pose(t):
    RR,hip=CL.at(t*RATE+.1);RR=dict(RR);hip=hip.copy();ph=2*math.pi*(t*RATE+.1)/CL.len;hip=hip*np.array((1,0,1))+np.array((0,0,.018*math.sin(2*ph)))
    lb=ss(2.55,2.75,t)-ss(3.1,3.35,t)            # one look over the shoulder
    for b,q in(('neck_01',.45),('head',1.)):RR[b]=rz(.62*lb*q-.10*q+.03*math.sin(ph))@rx((.05+.02*math.sin(2*ph))*q)@lerpR(RR[b],np.eye(3),.72)
    R,P=fk(RR,hip);P=P+np.array((0,manY(t),0));return R,P,ph
# ---------------- skinned objects through a 3-frame cache (before, now, after: gives real motion blur)
SK=[str(k) for k in Z['skin']];HD=[str(k) for k in Z['head']];BASE={};WW={}
for k in SK:
    a=np.empty(len(G[k].data.vertices)*3,np.float32);G[k].data.vertices.foreach_get('co',a);BASE[k]=a.reshape(-1,3).astype(float);w=Z['w_'+k].astype(np.float32);WW[k]=w/np.maximum(w.sum(1,keepdims=True),1e-6)
def flow(k,V,ph):
    d=np.zeros_like(V)
    if k.startswith('lace') or k.startswith('Cylinder'):h=np.clip((NZ-.06-V[:,2])/.18,0,1.1);sg=np.sign(V[:,0].mean());d[:,0]=.050*h*math.sin(ph+.6*sg);d[:,1]=-.035*h*(1+math.cos(2*ph+sg));d[:,2]=.045*h*abs(math.sin(ph))
    if k in('shirt',) or k.startswith('end_shirt'):h=np.clip((1.25-V[:,2])/.3,0,1);a=np.arctan2(V[:,0],V[:,1]);r=.010*h*np.sin(3*a+V[:,2]*22+2*ph)+.007*h*np.sin(2*ph+5*a);d[:,0]=np.sin(a)*r;d[:,1]=np.cos(a)*r
    if k=='pants':d[:,0]=.006*np.sin(V[:,2]*30+2*ph)*np.clip((.85-V[:,2])/.3,0,1);d[:,1]=.006*np.cos(V[:,2]*26+2*ph)
    if k in('hood','hem','hem2'):h=np.clip((V[:,2]-NZ-.05)/.2,0,1);d[:,1]=.010*h*math.sin(2*ph+.8);d[:,2]=.006*h*math.sin(2*ph)
    return d
E_=bpy.data.objects.new('HEAD',None);s.collection.objects.link(E_)
for k in HD:G[k].parent=E_
for k in SK:
    m=G[k].modifiers.new('mc','MESH_CACHE');m.cache_format='PC2';m.frame_start=1
    if k in('shirt','pants'):G[k].modifiers.new('su','SUBSURF').render_levels=1
for k in('shirt','pants'):
    q=G[k].modifiers.new('so','SOLIDIFY');q.thickness=.003;q.offset=-1
KEY=[]  # (object, function t -> dict(loc, rot, scale))
def anim3(o,fn):KEY.append((o,fn))
def mat(nm,col,rough=.5,metal=0,emit=0,ecol=None,coat=0):
    m=bpy.data.materials.new(nm);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat
    if emit:b.inputs['Emission Color'].default_value=(*(ecol or col),1);b.inputs['Emission Strength'].default_value=emit
    return m
def N(m,k,**v):
    n=m.node_tree.nodes.new('ShaderNode'+k)
    for a,q in v.items():setattr(n,a,q)
    return n
def rough_noise(m,sc,lo,hi,bump=0,bs=60,bd=.003):
    L=m.node_tree.links.new;b=m.node_tree.nodes['Principled BSDF'];tc=N(m,'TexCoord');n=N(m,'TexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=7;L(tc.outputs['Object'],n.inputs['Vector']);r=N(m,'MapRange');r.inputs[1].default_value=.35;r.inputs[2].default_value=.65;r.inputs[3].default_value=lo;r.inputs[4].default_value=hi;L(n.outputs[0],r.inputs[0]);L(r.outputs[0],b.inputs['Roughness'])
    if bump:n2=N(m,'TexNoise');n2.inputs['Scale'].default_value=bs;n2.inputs['Detail'].default_value=6;L(tc.outputs['Object'],n2.inputs['Vector']);q=N(m,'Bump');q.inputs['Strength'].default_value=bump;q.inputs['Distance'].default_value=bd;L(n2.outputs[0],q.inputs['Height']);L(q.outputs[0],b.inputs['Normal'])
    return m
def box(loc,size,m,bev=.01,rot=(0,0,0),seg=2):
    x,y,z=[q/2 for q in size];me=bpy.data.meshes.new('b');me.from_pydata([(a*x,b*y,c*z) for a in(-1,1) for b in(-1,1) for c in(-1,1)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.materials.append(m);o=bpy.data.objects.new('b',me);s.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
    if bev:q=o.modifiers.new('b','BEVEL');q.width=bev;q.segments=seg
    return o
def card(loc,w,h,m,rot=(0,0,0),pivot=(0,0),thick=.012,alpha=False):
    """picture plane facing -Y, pivot = offset of its origin in the plane"""
    a,b=pivot;me=bpy.data.meshes.new('c');nx,nz_=10,16;V=[];F=[];U=[]
    for j in range(nz_+1):
        for i in range(nx+1):u,v=i/nx,j/nz_;V.append(((u-.5)*w-a,.012*math.sin(u*5+w*9)*math.sin(v*4+h),v*h-b));U.append((u,v))
    F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz_) for i in range(nx)];me.from_pydata(V,[],F);uv=me.uv_layers.new(name='uv')
    for l in me.loops:uv.data[l.index].uv=U[l.vertex_index]
    me.materials.append(m);o=bpy.data.objects.new('c',me);s.collection.objects.link(o);o.location=loc;o.rotation_euler=rot
    if not alpha:q=o.modifiers.new('s','SOLIDIFY');q.thickness=thick
    return o
def tex(f,alpha=False,rough=.85):
    m=mat(f,(1,1,1),rough);t=N(m,'TexImage');t.image=bpy.data.images.load(HERE+'tex/'+f);b=m.node_tree.nodes['Principled BSDF'];m.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
    if alpha:m.node_tree.links.new(t.outputs[1],b.inputs['Alpha'])
    return m
def light(loc,to,e,col,sz,follow=False,szy=None):
    l=bpy.data.lights.new('L','AREA');l.energy=e;l.color=col;l.size=sz
    if szy:l.shape='RECTANGLE';l.size_y=szy
    o=bpy.data.objects.new('L',l);s.collection.objects.link(o);r=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();o.rotation_euler=r;o.location=loc
    if follow:anim3(o,lambda t:dict(loc=(loc[0],loc[1]+manY(t),loc[2])))
    return o
rd=random.Random(5);DOOR0,DSTEP=-1.2,7.7;tpass=lambda y:-y/VEL;w=bpy.data.worlds.new('W');s.world=w;w.use_nodes=True;WN=w.node_tree
def volume(d,col=(1,1,1),an=.35):v=WN.nodes.new('ShaderNodeVolumeScatter');v.inputs['Density'].default_value=d;v.inputs['Color'].default_value=(*col,1);v.inputs['Anisotropy'].default_value=an;WN.links.new(v.outputs[0],WN.nodes['World Output'].inputs['Volume'])
def sparks(y,t0,n,m,sx,sp=(3.,7.),g=9.8,life=.9,size=.006,z=(.2,3.)):
    """little streaks thrown towards the camera, plain ballistics"""
    for k in range(n):
        p=np.array((rd.uniform(-sx,sx)*.15,y-.1,rd.uniform(*z)));v=np.array((rd.uniform(-1,1)*3.2,-rd.uniform(*sp),rd.uniform(-.5,4.)));L0=life*rd.uniform(.5,1.)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=6,radius=size*rd.uniform(.6,1.5));o=bpy.context.object;o.data.materials.append(m)
        def fn(t,p=p,v=v,L0=L0):
            u=t-t0;
            if u<0 or u>L0:return dict(loc=(0,0,-50),scale=(1,1,1))
            q=p+v*u+np.array((0,0,-g*u*u/2));
            if q[2]<.02:q[2]=.02+abs(q[2]-.02)*.3
            return dict(loc=q,scale=(1-.6*u/L0,)*3 if WLD=='gold' else (1.,.12,.8),rot=(9*u+p[0]*9,7*u,0) if WLD=='card' else (0,0,0))
        anim3(o,fn)
if WLD=='man':
    e=WN.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(HERE+'sky.hdr');WN.links.new(e.outputs[0],WN.nodes['Background'].inputs[0]);WN.nodes['Background'].inputs[1].default_value=.9;s.render.film_transparent=True
    o=box((0,-40,-.002),(8,120,.004),mat('SC',(.5,.5,.5)),0);o.is_shadow_catcher=True
    l=bpy.data.lights.new('S','SUN');l.energy=3.6;l.color=(1,.90,.76);l.angle=.03;o=bpy.data.objects.new('S',l);s.collection.objects.link(o);o.rotation_euler=Vector((-.45,.55,-.80)).to_track_quat('-Z','Y').to_euler()
    light((-.9,-2.6,2.6),(0,0,1.3),30,(1,.93,.80),1.2,True);DOOR0=999;EXPO=.05
elif WLD=='card':
    e=WN.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(HERE+'sky.hdr');mp=WN.nodes.new('ShaderNodeMapping');tc=WN.nodes.new('ShaderNodeTexCoord');WN.links.new(tc.outputs['Generated'],mp.inputs[0]);mp.inputs['Rotation'].default_value=(0,0,math.radians(60));WN.links.new(mp.outputs[0],e.inputs[0]);WN.links.new(e.outputs[0],WN.nodes['Background'].inputs[0]);WN.nodes['Background'].inputs[1].default_value=1.5
    l=bpy.data.lights.new('S','SUN');l.energy=4.2;l.color=(1,.90,.74);l.angle=.02;o=bpy.data.objects.new('S',l);s.collection.objects.link(o);o.rotation_euler=Vector((-.55,.62,-.75)).to_track_quat('-Z','Y').to_euler()
    WM=[tex(f'wall{i}.jpg') for i in range(4)];DM=[tex('door0.jpg'),tex('door1.jpg')];GM=tex('guard.png',True);cb=mat('CB',(.46,.28,.13),.9);tape=mat('TAPE',(.62,.47,.26),.25,coat=.4);str_=mat('STR',(.9,.9,.85),.8);fl=tex('floor.jpg')
    WX=1.75;k=0;y=12.
    while y>-52:
        for sx in(-1,1):
            j=(k*2+(sx>0)*3)%4;h=3.05+rd.uniform(-.18,.18);o=card((sx*WX+rd.uniform(-.04,.04),y,0),2.24,h,WM[j],rot=(0,rd.uniform(-.018,.018),-sx*math.pi/2+rd.uniform(-.03,.03)))
            for q in(.55,1.6,2.5):box((sx*(WX-.03),y-1.1,q+rd.uniform(-.1,.1)),(.006,.34,.075),tape,0,(rd.uniform(-.15,.15),0,0))
        o=card((0,y,0),2.3,3.7,fl,rot=(-math.pi/2,0,rd.uniform(-.02,.02)),pivot=(0,1.85));o.location.z=.004*(k%2);o.scale=(1.62,.64,1)
        k+=1;y-=2.2
    for k in range(9):   # frames, flaps, paper guards
        yd=DOOR0-DSTEP*k+DSTEP;t0=tpass(yd)+.13
        for sx in(-1,1):box((sx*1.62,yd,1.55),(.30,.10,3.1),cb,.004,(0,sx*.02,0))
        box((0,yd,3.12),(3.6,.12,.34),cb,.004,(0,.02,0))
        for sd,sx in((0,-1),(1,1)):
            o=card((sx*1.48,yd+.02,.02),1.46,2.92,DM[sd],pivot=(sx*.73,0))
            def fn(t,sx=sx,t0=t0+(.05 if sd else 0),o=o):
                u=t-t0;a=1.50 if u<0 else 1.50*(1-ss(0,.24,u))+(.16*math.exp(-5*(u-.24))*math.sin(22*(u-.24)) if u>.24 else 0);return dict(rot=(.02*sx,0,-sx*a))
            anim3(o,fn)
        yg=yd-DSTEP*.52;sx=-1 if k%2 else 1;tg=tpass(yg)-.42;o=card((sx*1.02,yg,.01),.86,1.84,GM,rot=(0,0,-sx*.25),alpha=True)
        anim3(o,lambda t,tg=tg,sx=sx:dict(rot=(-(1.45*min(1,max(0,t-tg)/.55)**2)+(.10*math.exp(-6*(t-tg-.55))*abs(math.sin(16*(t-tg-.55))) if t>tg+.55 else 0),.05*math.sin(9*t),-sx*.25+.0*t)))
        for q in range(3):   # paper stars on strings
            xs,ys,zs_=rd.uniform(-1.1,1.1),yd-rd.uniform(1,6.5),rd.uniform(2.65,3.0);ang=[(math.sin(a*math.pi/5)*(.13 if a%2==0 else .055),0,math.cos(a*math.pi/5)*(.13 if a%2==0 else .055)) for a in range(10)];me=bpy.data.meshes.new('st');me.from_pydata(ang,[],[tuple(range(10))]);me.materials.append(mat('ST',(1.,.70,.05),.6));o=bpy.data.objects.new('st',me);s.collection.objects.link(o);o.location=(xs,ys,zs_);anim3(o,lambda t,xs=xs:dict(rot=(.2*math.sin(5*t+xs*9),0,1.3*math.sin(2.2*t+xs*7))));box((xs,ys,zs_+.6),(.004,.004,1.),str_,0)
        paper=mat('PAP',(.93,.90,.80),.9);sparks(yd,t0+.22,34,paper,2.,(1.,4.5),3.,1.5,.020)
    light((-.9,-2.6,2.6),(0,0,1.3),45,(1,.93,.80),1.2,True)
    EXPO=.15
else:
    WN.nodes['Background'].inputs[0].default_value=(.02,.025,.04,1);WN.nodes['Background'].inputs[1].default_value=1.;volume(.007,an=.5)
    wh=rough_noise(mat('WH',(.42,.45,.52),.25,0,coat=.6),4,.16,.34);dk=rough_noise(mat('DK',(.025,.027,.032),.3,.6),5,.18,.42);gd=rough_noise(mat('GD',(1.,.56,.14),.18,1),6,.12,.30);st=rough_noise(mat('ST',(.50,.52,.56),.3,1),7,.20,.42,.25,220,.0008);led=mat('LED',(1,1,1),.5,emit=6,ecol=(.55,.76,1));warm=mat('LEDW',(1,1,1),.5,emit=7,ecol=(1,.58,.20));red=mat('RED',(1,.02,.01),.4,emit=30,ecol=(1,.03,.01));hz=mat('HZ',(.95,.62,.02),.35);blk=mat('BL',(.015,.015,.015),.4)
    fl=mat('FL',(.018,.019,.023),.08,0,coat=1.);rough_noise(fl,2.2,.035,.16);WX,HT,ST=2.05,4.1,3.85
    box((0,-40,-.05),(4.4,130,.1),fl,0);y=14.;k=0
    while y>-82:
        for sx in(-1,1):
            X=sx*WX;box((sx*(WX+.16),y,1.0),(.2,ST-.24,1.75),wh,.03,seg=3);box((sx*(WX+.16),y,2.72),(.2,ST-.24,1.45),wh,.03,seg=3);box((sx*(WX+.13),y,1.93),(.16,ST-.2,.07),led,0);box((sx*(WX+.10),y,.10),(.2,ST,.16),gd,.02)
            box((sx*(WX+.05),y,1.0),(.05,1.15,1.05),dk,.02);[box((sx*(WX+.018),y-.42+.21*q,1.0),(.012,.07,.72),gd if q%2 else st,.006) for q in range(5)]
            R_=y-ST/2;box((sx*(WX-.02),R_,2.05),(.40,.34,4.1),dk,.05,seg=3);box((sx*(WX-.235),R_,2.05),(.03,.09,3.7),warm,0);box((sx*(WX-.06),R_-.18,2.05),(.34,.03,3.9),gd,.008);box((sx*1.0,y,.004),(.05,ST*.55,.012),led,0)
        box((0,R_,HT-.06),(4.4,.34,.40),dk,.05,seg=3);box((0,R_,HT-.275),(3.6,.09,.03),warm,0);box((0,y,HT+.15),(4.4,ST-.3,.1),wh,.02);box((0,y,HT+.07),(.34,ST*.8,.05),led,0)
        y-=ST;k+=1
    for k in range(12):   # blast doors slam behind him
        yd=DOOR0-DSTEP*k+DSTEP-.65;t0=tpass(yd)+.10
        for sx in(-1,1):
            P0_=[];rt=bpy.data.objects.new('DR',None);s.collection.objects.link(rt)
            P0_.append(box((sx*.95,0,1.95),(1.9,.26,3.9),st,.03,seg=3));P0_.append(box((sx*1.0,-.15,1.95),(1.35,.06,3.3),dk,.03));P0_+=[box((sx*1.0,-.19,q),(1.2,.05,.10),gd,.015) for q in(.55,1.1,2.8,3.35)]
            for q in range(13):P0_.append(box((sx*.07,-.145,.16+q*.30),(.13,.03,.15),hz if q%2 else blk,0,(0,.0,0)))
            bpy.ops.mesh.primitive_cylinder_add(radius=.66,depth=.12,vertices=96,location=(0,-.19,1.95),rotation=(math.pi/2,0,0));c=bpy.context.object;c.data.materials.append(gd);bm=bmesh.new();bm.from_mesh(c.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(-sx,0,0),clear_outer=True);bmesh.ops.holes_fill(bm,edges=bm.edges);bm.to_mesh(c.data);bm.free();P0_.append(c)
            bpy.ops.mesh.primitive_torus_add(major_radius=.50,minor_radius=.022,location=(0,-.26,1.95),rotation=(math.pi/2,0,0),major_segments=96);c=bpy.context.object;c.data.materials.append(red);bm=bmesh.new();bm.from_mesh(c.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(-sx,0,0),clear_outer=True);bm.to_mesh(c.data);bm.free();P0_.append(c)
            for o in P0_:o.parent=rt
            def fn(t,sx=sx,t0=t0,yd=yd):
                u=np.clip((t-t0)/.26,0,1);a=1-u*u;b=.012*math.exp(-14*(t-t0-.26))*math.cos(70*(t-t0)) if t>t0+.26 else 0;return dict(loc=(sx*(1.88*a+abs(b)),yd,0))
            anim3(rt,fn)
        sp=mat('SP%d'%k,(1,.5,.1),.5,emit=45,ecol=(1,.42,.08));sparks(yd,t0+.25,80,sp,1.2,(2.5,8.),9.8,.95,.011)
        for sx in(-1,1):   # red alarm lamp on the frame
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.07,location=(sx*1.62,yd-.42,3.45));bpy.context.object.data.materials.append(red)
        l=bpy.data.lights.new('A','POINT');l.color=(1,.05,.02);l.shadow_soft_size=.1;o=bpy.data.objects.new('A',l);s.collection.objects.link(o);o.location=(0,yd-.7,3.3);LAMP=l;KEY.append((l,lambda t,t0=t0:dict(energy=float(260*np.clip((t-t0+.3)/.1,0,1)*(.35+.65*(math.sin((t-t0)*15)>0))))))
    light((-1.3,-2.5,2.9),(0,0,1.45),75,(1,.93,.84),1.,True);light((1.5,-1.6,1.0),(0,0,1.3),16,(.65,.82,1),.9,True);light((0,1.9,3.3),(0,0,1.6),70,(1,.75,.45),.7,True)
    EXPO=.0
sp_=bpy.data.lights.new('MK','SPOT');sp_.energy=14 if WLD=='gold' else 6;sp_.spot_size=.22;sp_.spot_blend=.8;sp_.color=(1,.92,.78);sp_.shadow_soft_size=.15;o=bpy.data.objects.new('MK',sp_);s.collection.objects.link(o);o.rotation_euler=Vector((.25,.75,-.55)).to_track_quat('-Z','Y').to_euler();anim3(o,lambda t:dict(loc=(-.45,manY(t)-1.1,2.35)))
# dust under the shoes
dust=mat('DU',(.62,.55,.46) if WLD=='card' else (.55,.6,.7),.9)
# ---------------- camera runs backwards in front of him
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;c.sensor_fit='VERTICAL';c.sensor_height=36;c.lens=30;c.clip_start=.03;c.dof.use_dof=True;c.dof.aperture_fstop=5.
def camf(t):
    k=lambda a,b,f,p:a*math.sin(f*t*6.283+p);x=.42*math.sin(t*.9+.4)+k(.012,0,2.9,0);y=manY(t)-2.30-.22*math.sin(t*1.1)+k(.012,0,3.3,1);z=.82+.10*math.sin(t*.8+1)+k(.014,0,3.,2)
    hit=0
    for q in range(12):
        t0=tpass(DOOR0-DSTEP*q+DSTEP-.65)+.36
        if t>t0:hit+=.016*math.exp(-9*(t-t0))*math.sin(60*(t-t0))
    z+=hit*(1 if WLD=='gold' else .35);p=Vector((x,y,z));tg=Vector((.02,manY(t)+.1,1.24));return dict(loc=p,rot=(tg-p).to_track_quat('-Z','Y').to_euler())
anim3(co,camf);c.dof.focus_distance=2.35
s.render.engine='CYCLES';s.cycles.samples=SP;s.cycles.use_denoising=True;s.cycles.max_bounces=6;s.cycles.volume_bounces=0;s.cycles.transparent_max_bounces=12;s.cycles.sample_clamp_indirect=4;s.cycles.sample_clamp_direct=30;s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=int(SC*100);s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Punchy';s.view_settings.exposure=EXPO;s.render.use_motion_blur=True;s.render.motion_blur_shutter=.42;s.render.image_settings.file_format='PNG' if WLD=='man' else 'JPEG';s.render.image_settings.color_mode='RGBA' if WLD=='man' else 'RGB';s.render.image_settings.quality=95;s.render.fps=FPS
s.cycles.volume_step_rate=4
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
TMP=f'/tmp/pc_{WLD}_{os.getpid()}/';os.makedirs(TMP,exist_ok=True)
for f in FR:
    ts=[f/FPS+d/FPS for d in(-1,0,1)];PO=[pose(t) for t in ts]
    for k in SK:
        A=[skin(BASE[k]+flow(k,BASE[k],ph),WW[k],R,P) for R,P,ph in PO];p=TMP+f'{k}_{f}.pc2';pc2(p,A);G[k].modifiers['mc'].filepath=p
    hb=BI['head']
    def key(o,a,v,i):setattr(o,a,v);o.keyframe_insert(a,frame=i+1)
    for i,(R,P,ph) in enumerate(PO):
        M=np.eye(4);M[:3,:3]=R[hb]@R0[hb].T;M[:3,3]=P[hb]-M[:3,:3]@P0[hb];M=Matrix(M.tolist());key(E_,'location',M.to_translation(),i);key(E_,'rotation_euler',M.to_euler(),i)
        for o,fn in KEY:
            d=fn(ts[i])
            for a,b in(('loc','location'),('rot','rotation_euler'),('scale','scale'),('energy','energy')):
                if a in d:key(o,b,d[a],i)
    s.frame_set(2);s.render.filepath=os.path.abspath(f'{OUT}/{WLD}_{f:04d}.'+('png' if WLD=='man' else 'jpg'));import time;T0=time.time();bpy.ops.render.render(write_still=True);print('Z',WLD,f,round(time.time()-T0),flush=True)
    for k in SK:os.remove(TMP+f'{k}_{f}.pc2')
