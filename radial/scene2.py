import bpy,bmesh,sys,math,mathutils,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import tl2 as tl
A=dict(x.split('=',1) for x in sys.argv[sys.argv.index('--')+1:]); V=mathutils.Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.use_scripts_auto_execute=True
sc=bpy.context.scene; COL=sc.collection
R,L,RK,BORE=0.70,2.62,0.62,0.635
D=math.radians
def d(a): return (math.sin(a),math.cos(a))
def mat(name,col,rough,met,bump=0.0,bs=30,var=0.15,coat=0.0,bev=0.02):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; l=nt.links.new
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=met; b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat
    tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.3; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=0.65; l(tc.outputs['Object'],n.inputs['Vector'])
    mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0.3; mr.inputs['From Max'].default_value=0.7; mr.inputs['To Min'].default_value=max(0.05,rough-var); mr.inputs['To Max'].default_value=min(1,rough+var); l(n.outputs['Fac'],mr.inputs['Value']); l(mr.outputs[0],b.inputs['Roughness'])
    ao=nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples=2; ao.inputs['Distance'].default_value=0.35
    mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(col[0]*.45,col[1]*.42,col[2]*.38,1); mx.inputs[7].default_value=(*col,1)
    l(ao.outputs['AO'],mx.inputs[0]); l(mx.outputs[2],b.inputs['Base Color'])
    bv=nt.nodes.new('ShaderNodeBevel'); bv.samples=2; bv.inputs['Radius'].default_value=bev
    if bump:
        n2=nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=bs; n2.inputs['Detail'].default_value=4; l(tc.outputs['Object'],n2.inputs['Vector'])
        bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=0.02; l(n2.outputs['Fac'],bp.inputs['Height']); l(bv.outputs[0],bp.inputs['Normal']); l(bp.outputs[0],b.inputs['Normal'])
    else: l(bv.outputs[0],b.inputs['Normal'])
    return m
RED=mat('cut',(0.40,0.008,0.006),0.55,0.0,0.05,60,0.08,0.0); RED.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.18
CAST=mat('cast',(0.50,0.51,0.50),0.42,0.85,0.55,38)
ENAM=mat('enamel',(0.035,0.040,0.043),0.32,0.25,0.15,40,0.1,0.3)
BLUE=mat('case',(0.13,0.17,0.17),0.45,0.15,0.6,34,0.12,0.15)
STEEL=mat('steel',(0.62,0.62,0.63),0.20,1.0,0.0)
POL=mat('polished',(0.82,0.83,0.85),0.11,1.0,0.0,var=0.06)
DARK=mat('dark',(0.10,0.10,0.105),0.33,0.9,0.1)
ALU=mat('piston',(0.78,0.77,0.74),0.27,1.0,0.08,50)
BRASS=mat('brass',(0.83,0.52,0.17),0.22,1.0)
WHITE=mat('ceramic',(0.85,0.83,0.78),0.2,0.0)
RUB=mat('lead',(0.42,0.16,0.02),0.45,0.0)
def obj(name,me,m=None,par=None):
    o=bpy.data.objects.new(name,me); COL.objects.link(o)
    if m: me.materials.clear(); me.materials.append(m)
    if par: o.parent=par
    return o
def smooth(me,ang=35):
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=D(ang))
def lathe(name,prof,m,seg=96,axis='Z',par=None):
    bm=bmesh.new(); rings=[]
    for r,z in prof:
        if r<1e-6: rings.append([bm.verts.new((0,0,z))])
        else: rings.append([bm.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z)) for i in range(seg)])
    P=len(prof)
    closed=not(prof[0][0]<1e-6 and prof[-1][0]<1e-6)
    for a in range(P if closed else P-1):
        A1,B1=rings[a],rings[(a+1)%P]
        for i in range(seg):
            k=(i+1)%seg
            if len(A1)==1 and len(B1)==1: continue
            if len(A1)==1: bm.faces.new((A1[0],B1[k],B1[i]))
            elif len(B1)==1: bm.faces.new((A1[i],A1[k],B1[0]))
            else: bm.faces.new((A1[i],A1[k],B1[k],B1[i]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if axis=='Y': me.transform(mathutils.Matrix.Rotation(D(90),4,'X'))
    smooth(me); return obj(name,me,m,par)
def cyl(name,r,z0,z1,m,axis='Z',par=None,seg=64,ch=0.03):
    ch=min(ch,r*.4,abs(z1-z0)*.4)
    return lathe(name,[(0,z0),(r-ch,z0),(r,z0+ch),(r,z1-ch),(r-ch,z1),(0,z1)],m,seg,axis,par)
def extr(name,pts,y0,y1,m,par=None,bev=0.03):
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,y0,z)) for x,z in pts]); g=bmesh.ops.extrude_face_region(bm,geom=[f])
    bmesh.ops.translate(bm,verts=[v for v in g['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,y1-y0,0)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bev:
        ed=[e for e in bm.edges if abs(e.verts[0].co.y-e.verts[1].co.y)<1e-6]
        bmesh.ops.bevel(bm,geom=ed,offset=bev,segments=2,affect='EDGES',profile=0.6)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); smooth(me,40); return obj(name,me,m,par)
def tube(name,pts,r,m,par=None,cyclic=False,res=8):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True; sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.order_u=min(4,len(pts)); sp.use_endpoint_u=True; sp.use_cyclic_u=cyclic; sp.resolution_u=10
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    o=bpy.data.objects.new(name,cu); COL.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); smooth(me,50); return obj(name,me,m,par)
def cut(o,tools):
    for t in sorted(tools,key=lambda t:t.name.split('.')[0]!='front'):
        if t.data.materials and t.data.materials[0].name not in [m.name for m in o.data.materials]: o.data.materials.append(t.data.materials[0])
        md=o.modifiers.new('b','BOOLEAN'); md.operation='DIFFERENCE'; md.solver='EXACT'; md.object=t; md.material_mode='TRANSFER'
        dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
        print('cut',o.name,t.name,len(me.polygons))
    smooth(me,35)
def box(name,a,b,m):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.transform(mathutils.Matrix.Translation((V(a)+V(b))/2)@mathutils.Matrix.Diagonal((*(V(b)-V(a)),1))); return obj(name,me,m)
def drop(*os_):
    for o in os_: bpy.data.objects.remove(o)
CR0=1.95
def fins(z0,z1,step,ri,ro,th=0.032):
    p=[]; z=z0
    while z<z1-1e-6:
        p+=[(ri,z),(ri,z+step-th-0.012),(ro,z+step-th),(ro,z+step-0.012)]; z+=step
    return p+[(ri,z1)]
barrel=lathe('barrel',[(0,1.93),(0.72,1.93),(0.78,2.12),(0.78,2.20),(0.76,2.22)]+fins(2.24,3.60,0.098,0.76,0.98)+[(0.80,3.66),(0,3.66)],ENAM)
bore=cyl('bore',BORE,1.3,4.4,POL,ch=0.001,seg=96); front=box('front',(-9,-9,-9),(9,0,9),RED)
cut(barrel,[bore,front])
prof=[(0,3.55),(0.90,3.55)]+fins(3.58,5.02,0.120,0.90,1.10,0.04)+[(0.62,5.06),(0,5.06)]
head=lathe('head',prof,CAST)
dome=lathe('dome',[(0,3.3),(BORE,3.3),(BORE,3.72)]+[(BORE*math.cos(D(a)),3.72+0.50*math.sin(D(a))) for a in range(10,90,8)]+[(0,4.22)],DARK)
VA=D(33)
def vaxis(sx): return V((sx*math.sin(VA),0,math.cos(VA)))
VS={sx:V((sx*0.335,0,4.105)) for sx in(-1,1)}
ports=[]
for sx in(-1,1):
    a=vaxis(sx); s0=VS[sx]
    ports.append(tube('port',[s0-a*.10,s0+a*.12,s0+a*.34+V((sx*.05,.05,0)),V((sx*.86,.22,4.50)),V((sx*1.7,.42,4.44))],0.215,DARK))
plugh=tube('plugh',[(0,0.2,3.95),(0,1.6,4.25)],0.10,DARK)
cut(head,[dome]+ports+[plugh,front])
rb=[]
for sx in(-1,1):
    a=vaxis(sx); q=mathutils.Matrix.Translation(VS[sx])@a.to_track_quat('Z','Y').to_matrix().to_4x4()
    o=lathe('rbox',[(0,.60),(.36,.60),(.40,.66),(.40,1.16),(.33,1.25),(0,1.25)],BLUE); inn=lathe('rin',[(0,.67),(.32,.67),(.32,1.13),(.27,1.18),(0,1.18)],DARK)
    o.data.transform(q); inn.data.transform(q); cut(o,[inn,front]); drop(inn); rb.append(o)
VALVE={}
vme=lathe('valve',[(0,-.035),(.245,-.035),(.26,0),(.245,.03),(.10,.12),(.05,.22),(.05,1.05),(0,1.05)],POL,64).data
spr=[]
for i in range(6*14+1): t=i/14; spr.append((.17*math.cos(2*math.pi*t),.17*math.sin(2*math.pi*t),.66+.058*t))
sme=tube('spring',spr,.022,BRASS,res=3).data; retm=cyl('ret',.21,1.0,1.06,STEEL).data
drop(*[o for o in list(bpy.data.objects) if o.name.split('.')[0] in('valve','spring','ret')])
pipes=[]
for sx,m in((-1,DARK),(1,CAST)):
    pipes.append(tube('pipe',[(sx*1.02,.255,4.49),(sx*1.18,.40,4.46),(sx*1.25,.9,4.2),(sx*1.12,1.6,3.6)],.235,m)); pipes.append(tube('flange',[(sx*1.03,.26,4.49),(sx*1.09,.31,4.48)],.30,STEEL))
plug=[tube('plug',[(0,.42,3.99),(0,.9,4.10)],.085,WHITE),tube('plugb',[(0,.40,3.985),(0,.56,4.02)],.115,STEEL),tube('tip',[(0,.30,3.965),(0,.44,3.995)],.02,BRASS)]
prod=[tube('prt',[(sx*.52,.12+.3,2.0),(sx*.60,.42,3.4),(sx*.70,.30,4.62)],.06,POL) for sx in(-1,1)]
ch=box('chan',(-.10,-.004,4.16),(.10,.0,5.075),DARK)
CP=[ch,barrel,head]+rb+pipes+plug+prod
drop(bore,dome,plugh,*ports)
pp=[(0,.50),(.612,.50),(.625,.48)]
for z in(.40,.31,.22): pp+=[(.625,z),(.60,z-.004),(.60,z-.04),(.625,z-.044)]
pp+=[(.625,-.42),(.60,-.44),(.53,-.44),(.53,.20),(0,.24)]
pis=lathe('pis',pp,ALU); pin=cyl('pinh',.15,-1,1,STEEL,'Y'); slot=box('slot',(-.24,-.9,-.6),(.24,.9,.19),DARK);  cut(pis,[slot,pin]); drop(pin,slot); pinm=lathe('pin',[(.07,-.56),(.145,-.56),(.145,.56),(.07,.56)],POL,48,'Y');  ring=[lathe('ring',[(.60,z-.042),(.634,z-.042),(.634,z-.002),(.60,z-.002)],DARK) for z in(.40,.31,.22)]
PP=[pis,pinm]+ring
def rod(name,l,r0,r1,w0,w1,y):
    o=[]
    web=[(-w0*.95,r0*.7),(w0*.95,r0*.7),(w1*.95,l-r1*.7),(-w1*.95,l-r1*.7)]; o.append(extr(name,web,-y*.35,y*.35,STEEL,bev=0))
    for s in(-1,1): o.append(extr(name,[(s*w0,r0*.6),(s*w1,l-r1*.6),(s*(w1-.05),l-r1*.6),(s*(w0-.06),r0*.6)][::s],-y,y,STEEL,bev=.012))
    for z,r,h in((0,r0,.10),(l,r1,.145)):
        q=lathe(name,[(h,-y*1.15),(r-.02,-y*1.15),(r,-y*1.05),(r,y*1.05),(r-.02,y*1.15),(h,y*1.15)],STEEL,56,'Y'); q.data.transform(mathutils.Matrix.Translation((0,0,z))); o.append(q)
        q=lathe(name,[(h-.035,-y*1.2),(h+.005,-y*1.2),(h+.005,y*1.2),(h-.035,y*1.2)],BRASS,48,'Y'); q.data.transform(mathutils.Matrix.Translation((0,0,z))); o.append(q)
    return o
def join(objs,name):
    for o in bpy.context.selected_objects: o.select_set(False)
    bm=bmesh.new(); mats=[]
    for o in objs:
        off=[]
        for m in o.data.materials:
            if m not in mats: mats.append(m)
            off.append(mats.index(m))
        n=len(bm.faces); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
        for f in bm.faces[n:]: f.material_index=off[f.material_index] if off else 0
    me=bpy.data.meshes.new(name);
    for m in mats: me.materials.append(m)
    bm.to_mesh(me); bm.free(); drop(*objs); return me
cylm=join(CP,'CYL'); pism=join(PP,'PIS'); artm=join(rod('art',L-RK,.20,.24,.155,.125,.13),'ART')
mr=rod('mas',L,.5,.25,.24,.15,.17)[:3]+rod('mas2',L,.2,.25,.16,.14,.17)[5:7]
mr.append(lathe('big',[(.40,-.30),(.83,-.30),(.86,-.27),(.86,-.17),(.42,-.17)],STEEL,96,'Y')); mr.append(lathe('big2',[(.40,.17),(.86,.17),(.86,.27),(.83,.30),(.40,.30)],STEEL,96,'Y')); mr.append(lathe('hub',[(.385,-.33),(.46,-.33),(.46,.33),(.385,.33)],BRASS,72,'Y'))
for k in range(1,9):
    q=cyl('kp',.095,-.345,.32,POL,'Y'); a=D(40*k); q.data.transform(mathutils.Matrix.Translation((RK*math.sin(a),0,RK*math.cos(a)))); mr.append(q)
masm=join([o for o in mr if o],'MAS')
for o in [o for o in bpy.data.objects if o.name.startswith('mas') ]: drop(o)
ENG=bpy.data.objects.new('ENG',None); COL.objects.link(ENG)
def ngon(r,n=9,off=20): return [(r*math.sin(D(off+360/n*i)),r*math.cos(D(off+360/n*i))) for i in range(n)]
case=extr('case',ngon(2.10/math.cos(D(20))*1.0),-.95,1.05,BLUE,bev=.05); hole=lathe('hole',[(0,-3),(1.60,-3),(1.60,.72),(1.5,.80),(0,.80)],DARK,128,'Y'); hole.data.transform(mathutils.Matrix.Scale(-1,4,(0,1,0)))
hole.data.flip_normals()
bh=[]
for k in range(9):
    b=cyl('bh',.66,1.2,3,DARK,ch=.001); b.data.transform(mathutils.Matrix.Rotation(D(40*k),4,'Y')); bh.append(b)
cut(case,[hole]+bh+[front]); drop(hole,*bh); case.parent=ENG
drop(front)
rear=lathe('rear',[(0,-1.05),(2.0,-1.05),(2.35,-1.35),(2.75,-1.4),(2.85,-1.55),(2.85,-2.0),(2.7,-2.1),(0,-2.1)],CAST,144,'Y',ENG)
for i in range(18): q=cyl('bolt',.07,-.93,-.80,STEEL,'Y',ENG,6,.01); a=D(20*i+10); q.location=(1.42*math.sin(a),0,1.42*math.cos(a))
lathe('mainb',[(.42,-.95),(.95,-.95),(.95,-.62),(.90,-.58),(.42,-.58)],STEEL,96,'Y',ENG)
lathe('mainb2',[(.62,-.70),(.80,-.70),(.80,-.565),(.62,-.565)],BRASS,96,'Y',ENG)
tube('mring',[(4.0*math.sin(D(i*10)),1.75,4.0*math.cos(D(i*10))) for i in range(36)],.13,DARK,ENG,True)
tube('igr',[(2.55*math.sin(D(i*10)),1.0,2.55*math.cos(D(i*10))) for i in range(36)],.09,BRASS,ENG,True)
for k in range(9):
    a=D(40*k); c,s_=math.cos(a),math.sin(a)
    def w(x,y,z): return (x*c+z*s_,y,-x*s_+z*c)
    tube('lead',[w(.25,1.0,2.55),w(.3,1.25,3.1),w(.1,1.35,3.8),w(0,.9,4.10)],.045,RUB,ENG)
    o=obj('cyl%d'%k,cylm,par=ENG); o.rotation_euler=(0,a,0)
CRK=bpy.data.objects.new('CRK',None); COL.objects.link(CRK); CRK.parent=ENG
def disc(cx,r,n0,n1,step=8): return [(r*math.sin(D(t)),cx+r*math.cos(D(t))) for t in range(n0,n1+1,step)]
cheek=disc(R,.50,-90,90,10)+[(.62,-.2)]+[(1.32*math.sin(D(t)),1.32*math.cos(D(t))) for t in range(112,249,8)]+[(-.62,-.2)]
extr('cheek',cheek,.36,.56,STEEL,CRK,.03)
cw=[(1.36*math.sin(D(t)),1.36*math.cos(D(t))) for t in range(118,243,5)]+[(.62*math.sin(D(t)),.62*math.cos(D(t))) for t in range(235,124,-10)]
extr('cw',cw,.33,.60,DARK,CRK,.04)
for t in(140,180,220): q=cyl('cwb',.09,-.30,-.40,POL,'Y',CRK,6,.015); q.location=(1.0*math.sin(D(t)),.0,1.0*math.cos(D(t)))
q=lathe('pinc',[(.14,-.5),(.385,-.5),(.385,.40),(.35,.43),(.14,.43)],POL,96,'Y',CRK); q.location=(0,0,R)
q=lathe('nut',[(.0,.34),(.13,.34),(.13,.36),(.15,.36),(.15,.30),(0,.30)],DARK,48,'Y',CRK); q.location=(0,0,R)
def phase(j,b): return ((tl.s(b)-(5*j)%9)%9)*80
def kin(b):
    al=D(80*tl.s(b)); C=(R*math.sin(al),R*math.cos(al)); z1=C[1]+math.sqrt(L*L-C[0]**2); ph=math.atan2(-C[0],z1-C[1]); return al,C,z1,ph
_c={}
def K(f):
    v=_c.get(f)
    if v is None:
        if len(_c)>400: _c.clear()
        b=tl.t(f); al,C,z1,ph=kin(b); P=[(0.0,z1,C[0],C[1],ph)]
        for k in range(1,9):
            t=D(40*k); kx,kz=C[0]+RK*math.sin(ph+t),C[1]+RK*math.cos(ph+t); u=(math.sin(t),math.cos(t)); al_=kx*u[0]+kz*u[1]; pe=kx*u[1]-kz*u[0]
            h=al_+math.sqrt((L-RK)**2-pe*pe); px,pz=u[0]*h,u[1]*h; P.append((px,pz,kx,kz,math.atan2(px-kx,pz-kz)))
        if tl.SNAP<=b<tl.C_SLOW:
            u=d(D(200)); q=P[5]; h0=HC; P[5]=(u[0]*h0,u[1]*h0,q[2],q[3],math.atan2(u[0]*h0-q[2],u[1]*h0-q[3]))
        lift=[]
        for k in range(9):
            p=phase(k,b)
            e=math.sin(math.pi*(p-135)/250)**2 if 135<p<385 else 0
            q=(p-335)%720; i=math.sin(math.pi*q/250)**2 if q<250 else 0
            lift.append((i,e))
        v=_c[f]=(al,P,lift)
    return v
def pinh(b,k):
    al,C,z1,ph=kin(b); t=D(40*k); kx,kz=C[0]+RK*math.sin(ph+t),C[1]+RK*math.cos(ph+t); u=(math.sin(t),math.cos(t)); al_=kx*u[0]+kz*u[1]; pe=kx*u[1]-kz*u[0]
    return al_+math.sqrt((L-RK)**2-pe*pe)
HC=pinh(tl.WALL+.0001,5)
dn=bpy.app.driver_namespace
dn['ca']=lambda f:K(f)[0]
dn['kp']=lambda f,k,i:K(f)[1][k][i]
dn['vl']=lambda f,k,i,c:K(f)[2][k][i]*c
def drv(o,path,i,ex): fc=o.driver_add(path,i); fc.driver.type='SCRIPTED'; fc.driver.expression=ex
drv(CRK,'rotation_euler',1,'ca(frame)')
MOV=[CRK]
for k in range(9):
    o=obj('pis%d'%k,pism,par=ENG); o.rotation_euler=(0,D(40*k),0); drv(o,'location',0,f'kp(frame,{k},0)'); drv(o,'location',2,f'kp(frame,{k},1)'); MOV.append(o)
    r=obj('rod%d'%k,artm if k else masm,par=ENG); drv(r,'location',0,f'kp(frame,{k},2)'); drv(r,'location',2,f'kp(frame,{k},3)'); drv(r,'rotation_euler',1,f'kp(frame,{k},4)'); MOV.append(r)
    cp=bpy.data.objects['cyl%d'%k]
    for i,sx in((0,1),(1,-1)):
        a=vaxis(sx); h=bpy.data.objects.new('vh',None); COL.objects.link(h); h.parent=cp; h.location=VS[sx]; h.rotation_euler=a.to_track_quat('Z','Y').to_euler()
        vo=obj('valve%d%d'%(k,i),vme,par=h); drv(vo,'location',2,f'vl(frame,{k},{i},-0.17)'); re=obj('retn',retm,par=vo); MOV+=[vo,re]
        so=obj('spr',sme,par=h); drv(so,'scale',2,f'1-vl(frame,{k},{i},0.16)')
GAS=[]
gm0=bpy.data.materials.new('gas'); gm0.use_nodes=True; nt=gm0.node_tree; nt.nodes.clear(); l=nt.links.new
out=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); em.name='em'; tr=nt.nodes.new('ShaderNodeBsdfTransparent'); adds=nt.nodes.new('ShaderNodeAddShader'); l(tr.outputs[0],adds.inputs[0]); l(em.outputs[0],adds.inputs[1]); l(adds.outputs[0],out.inputs['Surface'])
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.name='mp'; l(tc.outputs['Object'],mp.inputs[0]); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3.4; no.inputs['Detail'].default_value=7; no.inputs['Roughness'].default_value=.58; no.inputs['Distortion'].default_value=1.3; l(mp.outputs[0],no.inputs['Vector'])
rp=nt.nodes.new('ShaderNodeValToRGB'); rp.name='rp'; sz=nt.nodes.new('ShaderNodeSeparateXYZ'); l(tc.outputs['Object'],sz.inputs[0]); mz=nt.nodes.new('ShaderNodeMath'); mz.name='mz'; mz.operation='MULTIPLY_ADD'; mz.inputs[1].default_value=.0; mz.inputs[2].default_value=0; l(sz.outputs['Z'],mz.inputs[0]); ad=nt.nodes.new('ShaderNodeMath'); ad.operation='ADD'; l(no.outputs['Fac'],ad.inputs[0]); l(mz.outputs[0],ad.inputs[1]); l(ad.outputs[0],rp.inputs[0]); l(rp.outputs[0],em.inputs['Color'])
bm=bmesh.new()
for y in(.06,.24,.42):
    w=math.sqrt(.62**2-y*y); bm.faces.new([bm.verts.new(p) for p in((-w,y,0),(w,y,0),(w,y,1),(-w,y,1))])
gme=bpy.data.meshes.new('gas'); bm.to_mesh(gme); bm.free(); gme.materials.append(gm0)
for k in range(9):
    m=gm0.copy(); g=obj('gas%d'%k,gme.copy(),m,ENG); g.rotation_euler=(0,D(40*k),0); lt=bpy.data.lights.new('fl%d'%k,'POINT'); lt.color=(1,.42,.10); lt.shadow_soft_size=.25; lo=bpy.data.objects.new('fl%d'%k,lt); COL.objects.link(lo); lo.parent=ENG; lo.visible_camera=False; lo.visible_glossy=False; u=d(D(40*k)); lo.location=(u[0]*3.95,-.12,u[1]*3.95)
    sk=[]
    for q in range(2):
        import random; rr=random.Random(k*7+q); pts=[(0+rr.uniform(-.03,.03)*(0<i<6),.36-.075*i if q else .36-.06*i,3.95+rr.uniform(-.07,.07)*(i>0)-.03*i) for i in range(7)]
        sk.append(tube('sp%d'%k,pts,.014,None or EMB if 'EMB' in globals() else None,ENG) if False else pts)
    g.visible_shadow=False; g.visible_diffuse=False; GAS.append((g,m,lt,sk))
spm=bpy.data.materials.new('spark'); spm.use_nodes=True; nt=spm.node_tree; nt.nodes.clear(); o_=nt.nodes.new('ShaderNodeOutputMaterial'); e_=nt.nodes.new('ShaderNodeEmission'); e_.inputs[0].default_value=(.55,.75,1,1); e_.inputs[1].default_value=90; nt.links.new(e_.outputs[0],o_.inputs[0])
SPK=[]
for k,(g,m,lt,sk) in enumerate(GAS):
    os_=[]
    for pts in sk: o=tube('spk',pts,.016,spm,ENG,res=2); o.rotation_euler=(0,D(40*k),0); os_.append(o)
    SPK.append(os_)
def ramp(m,stops):
    cr=m.node_tree.nodes['rp'].color_ramp
    while len(cr.elements)>1: cr.elements.remove(cr.elements[-1])
    for i,(p,c) in enumerate(stops):
        e=cr.elements[0] if i==0 else cr.elements.new(p); e.position=p; e.color=(*c,1)
COLD=[(.38,(0,0,0)),(.55,(.0,.045,.12)),(.75,(.01,.24,.46))]
HOT=[(.40,(0,0,0)),(.50,(.22,.03,0)),(.60,(.75,.24,.0)),(.74,(1,.56,.03)),(.95,(1.25,1.05,.28))]
SMK=[(.40,(0,0,0)),(.6,(.07,.05,.04)),(.8,(.22,.18,.15))]
def setgas(f):
    b=tl.t(f); al,P,lift=K(f)
    for k,(g,m,lt,sk) in enumerate(GAS):
        for o in SPK[k]: o.hide_render=True
        g.hide_render=not tl.fast(b); lt.energy=0
        if not tl.fast(b): continue
        u=d(D(40*k)); h=P[k][0]*u[0]+P[k][1]*u[1]+.50; hh=max(.03,4.24-h)
        g.location=(u[0]*h,0,u[1]*h); g.scale=(1,1,hh)
        em=m.node_tree.nodes['em']; mp=m.node_tree.nodes['mp']; mp.inputs['Location'].default_value=(k*3.1,b*.7,-b*1.4+k); mp.inputs['Scale'].default_value=(1,1,hh)
        pul=.55+.75*math.exp(-((b-tl.C_END)*2%1)*5); fl=.6+.4*math.sin(f*2.1+k*2.4); ramp(m,HOT); em.inputs[1].default_value=1.25*pul*fl; lt.energy=150*pul*fl
# ---------- oil
OIL=mat('oil',(.30,.080,.002),.07,0.0,0,0,.03,1.0,0.0); q=OIL.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(.75,.19,.004,1); q.inputs['Emission Strength'].default_value=.17
nt=OIL.node_tree; g_=nt.nodes.new('ShaderNodeNewGeometry'); x_=nt.nodes.new('ShaderNodeSeparateXYZ'); m_=nt.nodes.new('ShaderNodeMapRange'); m_.inputs['From Min'].default_value=-4.35; m_.inputs['From Max'].default_value=-2.75; r_=nt.nodes.new('ShaderNodeValToRGB'); r_.color_ramp.elements[0].color=(.05,.007,.0005,1); r_.color_ramp.elements[1].color=(.42,.115,.003,1)
nt.links.new(g_.outputs['Position'],x_.inputs[0]); nt.links.new(x_.outputs['Z'],m_.inputs['Value']); nt.links.new(m_.outputs[0],r_.inputs[0]); nt.links.new(r_.outputs[0],q.inputs['Base Color']); nt.links.new(r_.outputs[0],q.inputs['Emission Color']); q.inputs['Emission Strength'].default_value=.24
OB=[(k,obj('oil%d'%k,bpy.data.meshes.new('oil%d'%k),OIL,ENG)) for k in(4,5)]
def dome_(x): return 3.72+.50*math.sqrt(max(0,1-(x/.632)**2))
XS=[-.628+1.256*i/40 for i in range(41)]
def low(k,lv,x,crown,t):
    a=D(40*k); return max(crown,(lv+x*math.sin(a))/math.cos(a)+.008*math.sin(9*x+t*7))
def areaof(k,lv,crown): return sum(max(0,dome_(x)-low(k,lv,x,crown,0)) for x in XS)*1.256/41
def level(k,A_,crown):
    lo,hi=-4.6,-1.5
    for _ in range(26):
        m=(lo+hi)/2
        if areaof(k,m,crown)<A_: lo=m
        else: hi=m
    return lo
AFULL=areaof(5,9,HC+.50)
def setoil(f):
    t=tl.t(f); al,P,lift=K(f); LV={}
    for k,o in OB:
        u=d(D(40*k)); crown=P[k][0]*u[0]+P[k][1]*u[1]+.505; A_=AFULL*tl.fill(t)*(1 if k==5 else .8); o.hide_render=A_<.004
        lv=level(k,A_,crown); LV[k]=(lv,crown)
        if o.hide_render: continue
        bm=bmesh.new(); R0=[]
        for x in XS:
            z1=dome_(x); z0=min(z1-.002,low(k,lv,x,crown,t)); R0.append([bm.verts.new(p) for p in((x,.012,z0),(x,.012,z1),(x,.60,z0))])
        for p,q in zip(R0,R0[1:]): bm.faces.new((p[0],q[0],q[1],p[1])); bm.faces.new((p[2],q[2],q[0],p[0]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth() if False else None; o.rotation_euler=(0,D(40*k),0)
    for k,i,o in DR:
        c=.75; q=(t-tl.C_OIL+.35+i*c/6)/c; q-=int(q); on=tl.C_OIL-.1<t<tl.C_HIT-.12 ; lv,crown=LV[k]; sd=-1 if k==5 else 1
        x=sd*.592
        if i%2: z=1.72+(crown-1.35-1.72)*q*q; y=.03+.02*(i%3)            # crankcase to the back of the piston
        else:
            zl=low(k,lv,x,crown,t); z=crown+.03+(max(crown+.06,zl)-crown)*q*q; y=.03
        o.hide_render=not on; a=D(40*k); o.location=(x*math.cos(a)+z*math.sin(a),y,-x*math.sin(a)+z*math.cos(a)); o.rotation_euler=(0,a,0); o.scale=(1,1,1.6+3.2*q)
    # spark plug out, oil runs out
    p=tl.plug(t); z=1.5*p**1.4; a=D(200)
    for k,o in FP:
        q=z if k==5 else 0; aa=D(40*k); o.location=(q*math.sin(aa),-.02-.5*min(1,q),q*math.cos(aa)); o.rotation_euler=mathutils.Euler((0,aa,0)).to_matrix().to_4x4().to_euler(); 
        if k==5 and tl.DRAIN-.1<t<tl.C_LAST: w=t-tl.DRAIN+.1; o.location=o.location+V((-1.6*w,-.6*w,-9*w*w))
        if k==5: PS.rotation_euler=(0,0,-14*p)
    on=tl.DRAIN<=t<tl.DRAIN+1.55 and t>=tl.C_SLOW; ST.hide_render=not on
    if on:
        z0=dome_(0)-.1; n=26; pts=[]; ln=ease((t-tl.DRAIN)/.28); end=ease((t-tl.DRAIN-1.25)/.3)
        A0=V((math.sin(a)*z0,-.03,math.cos(a)*z0)); A1=V((math.sin(a)*5.15,-.06,math.cos(a)*5.15)); vd=(A1-A0).normalized()
        for i in range(n+1):
            w=i/n
            if w<end or w>max(ln,.05): continue
            if w<.3: p_=A0.lerp(A1,w/.3)
            else: e=(w-.3)/.7; p_=A1+vd*(1.1*e)+V((0,-.05*e,-4.4*e*e))
            pts.append((p_,.085*(1-.35*w)*(1+.16*math.sin(w*23-t*40))))
        ST.data.clear_geometry()
        if len(pts)>2:
            bm=bmesh.new(); rr=[]
            for i,(p_,r) in enumerate(pts):
                T=(pts[min(i+1,len(pts)-1)][0]-pts[max(i-1,0)][0]).normalized(); X=T.cross(V((0,1,0))).normalized(); Y=T.cross(X)
                rr.append([bm.verts.new(p_+(X*math.cos(j*math.pi/6)+Y*math.sin(j*math.pi/6))*r) for j in range(12)])
            for A_,B_ in zip(rr,rr[1:]):
                for j in range(12): bm.faces.new((A_[j],A_[(j+1)%12],B_[(j+1)%12],B_[j]))
            bm.faces.new(rr[0]); bm.faces.new(rr[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(ST.data); bm.free(); ST.data.polygons.foreach_set('use_smooth',[True]*len(ST.data.polygons))
    # broken rod
    br=tl.SNAP<=t<tl.C_SLOW; bpy.data.objects['rod5'].hide_render=br
    for o in HR: o.hide_render=not br
    if br:
        q=P[5]; A_=V((q[2],0,q[3])); B_=V((q[0],0,q[1])); c=B_-A_; l=c.length; H=(L-RK)/2; h=math.sqrt(max(0,H*H-l*l/4)); nrm=V((c.z,0,-c.x)).normalized()*BSIDE
        M=(A_+B_)/2+nrm*h; BRK[:]=[M.x,-.46,M.z]; g=.17*min(1,(t-tl.SNAP)/.2); M1=M+nrm*g; M2=M-nrm*g*.7
        for o,p0,p1 in((HR[0],A_,M1),(HR[1],M2,B_)):
            v=p1-p0; an=math.atan2(v.x,v.z); o.rotation_euler=(0,an,0); o.location=A_ if o is HR[0] else B_-V((math.sin(an),0,math.cos(an)))*(L-RK)
            o.location.y-=.46*min(1,(t-tl.SNAP)/.1)
    ha=-2*math.pi*tl.turns(t); HK.rotation_euler=(0,ha,0)
BSIDE=-1; BRK=[0,0,0]
dme=bpy.data.meshes.new('drop'); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=.042); bm.to_mesh(dme); bm.free(); smooth(dme,80); dme.materials.append(OIL)
DR=[(k,i,obj('dr%d%d'%(k,i),dme,par=ENG)) for k in(4,5) for i in range(6)]
OILS=mat('oils',(.42,.115,.003),.07,0.0,0,0,.03,1.0,0.0); q=OILS.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value=(.42,.115,.003,1); q.inputs['Emission Strength'].default_value=.30
ST=obj('stream',bpy.data.meshes.new('stream'),OILS,ENG)
fp=[lathe('fp',[(0,4.20),(.035,4.20),(.035,4.28),(.085,4.28),(.085,4.62),(.16,4.64),(.16,4.82),(.10,4.84),(.10,4.86),(0,4.86)],STEEL,32),lathe('fp',[(0,4.85),(.085,4.85),(.085,5.25),(.06,5.30),(0,5.30)],WHITE,32),cyl('fp',.045,5.28,5.40,BRASS)]
fpm=join(fp,'FP'); FP=[]
for k in range(9):
    e=bpy.data.objects.new('fpe%d'%k,None); COL.objects.link(e); e.parent=ENG; q=obj('fpm%d'%k,fpm,par=e)
    if k==5: PS=q
    FP.append((k,e))
def half(sg):
    bm=bmesh.new(); bm.from_mesh(artm); z=(L-RK)/2
    for v in bm.verts:
        pass
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,z),plane_no=(.35,0,sg),clear_inner=True); ed=[e for e in bm.edges if e.is_boundary]; bmesh.ops.holes_fill(bm,edges=ed)
    me=bpy.data.meshes.new('half'); [me.materials.append(m) for m in artm.materials]; bm.to_mesh(me); bm.free(); return obj('half',me,par=ENG)
HR=[half(-1),half(1)]
# ---------- the hand crank at the back of the tank
HK=bpy.data.objects.new('HK',None); COL.objects.link(HK); HZ=float(A.get('hz','-2.0')); HK.location=(0,0,HZ)
CRKM=mat('crankm',(.30,.30,.29),.34,.9,.2,50,.12); GRIP=mat('grip',(.075,.034,.014),.5,0,.3,30)
HN=[tube('hcr',[(0,8.0,0),(0,12.6,0),(0,14.6,0),(0,15.2,-.15),(0,15.3,-.8),(0,15.3,-3.2),(0,15.35,-3.9),(0,15.9,-4.1),(0,16.6,-4.1),(0,20.0,-4.1)],.30,CRKM,HK)]
q=cyl('hgr',.50,16.6,20.4,GRIP,'Y',HK,ch=.15); q.data.transform(mathutils.Matrix.Scale(-1,4,(0,1,0))); q.data.flip_normals(); q.location=(0,0,-4.1); HN.append(q)
q=lathe('hpl',[(.34,8.2),(1.0,8.2),(1.0,9.3),(.85,9.45),(.34,9.45)],CRKM,48,'Y'); q.data.transform(mathutils.Matrix.Scale(-1,4,(0,1,0))); q.data.flip_normals(); q.location=(0,0,HZ); HN.append(q)
def area(loc,to,size,en,col,sy=None):
    a=bpy.data.lights.new('a','AREA'); a.energy=en; a.color=col; a.size=size
    if sy: a.shape='RECTANGLE'; a.size_y=sy
    o=bpy.data.objects.new('a',a); COL.objects.link(o); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); return o
area((-9,-13,10),(0,0,0),6,3800,(1,.93,.84)); area((12,-7,1),(0,0,0),2.5,1700,(.62,.80,1),9); area((-11,2,-3),(0,0,1),2,1500,(1,.62,.34),9); area((0,5.5,11),(0,0,0),7,2200,(.75,.88,1))
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; et=nt.nodes.new('ShaderNodeTexEnvironment'); et.image=bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'studio.hdr')); nt.links.new(et.outputs[0],nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value=.42; lp=nt.nodes.new('ShaderNodeLightPath'); b2=nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value=(.001,.0025,.003,1); mw=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'],mw.inputs[0]); nt.links.new(nt.nodes['Background'].outputs[0],mw.inputs[1]); nt.links.new(b2.outputs[0],mw.inputs[2]); nt.links.new(mw.outputs[0],nt.nodes['World Output'].inputs[0])
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2]=D(float(A.get('hr','60'))); nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],et.inputs[0])
bw=box('wall',(-60,9,-40),(60,9.5,40),mat('wall',(.020,.040,.040),.7,0,.25,3)); sl=bpy.data.lights.new('sl','SPOT'); sl.energy=1500; sl.color=(.45,.95,.85); sl.spot_size=D(150); sl.spot_blend=1; sl.shadow_soft_size=2; so_=bpy.data.objects.new('sl',sl); COL.objects.link(so_); so_.location=(0,3.4,.5); so_.rotation_euler=(D(90),0,0)
area((0,-14,-9),(0,0,0),5,350,(1,.9,.8)); area((2.5,-17,5),(0,0,0),7,2300,(1,.97,.93))
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); COL.objects.link(co); sc.camera=co; cam.sensor_fit='HORIZONTAL'; cam.sensor_width=24; tgt=bpy.data.objects.new('t',None); COL.objects.link(tgt)
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def lerp(a,b,x): return tuple(p+(q-p)*x for p,q in zip(a,b))
def pol(r,a,z,c=(0,-14)): return (c[0]+r*math.sin(D(a)),c[1]+r*math.cos(D(a)),z)   # a=0 behind the tank, 180 in front
def setcam(t):
    q=tl
    if t<q.C_CRANK:                                    # round the tank from the gun to the crank
        x=1-(1-min(1,t/2.6))**2.4; y=ease((t-1.6)/(q.C_CRANK-1.6)); a=-138+116*x; c=pol(76-14*x-12*y,a,12-3*x-2*y); l=lerp((0,-15,3.0),(0,2,1.0),x*.6+.4*y); ln=27
    elif t<q.C_OPEN: x=ease((t-q.C_CRANK)/(q.C_OPEN-q.C_CRANK)); c=lerp((-15,42,4.5),(-11,37,3.2),x); l=(0,10,-1.6); ln=33
    elif t<q.C_NINE: x=ease((t-q.C_OPEN)/(q.C_NINE-q.C_OPEN)); c=lerp((-54,-58,16),(-30,-27,7),x); l=lerp((0,-13,2),(0,-1.5,.8),x); ln=30
    elif t<q.C_OIL: x=ease((t-q.C_NINE)/(q.C_OIL-q.C_NINE)); c=lerp((-1.8,-17.2,1.0),(0,-15.4,-.8),x); l=lerp((0,0,-.35),(0,0,-.75),x); ln=29
    elif t<q.C_HIT: x=ease((t-q.C_OIL)/(q.C_HIT-q.C_OIL)); c=lerp((.5,-10.0,-3.2),(-.2,-9.0,-3.5),x); l=lerp((0,0,-3.3),(-.2,0,-3.5),x); ln=30
    elif t<q.C_SLOW: x=ease((t-q.C_HIT)/(q.WALL-q.C_HIT)); c=lerp((-.8,-8.2,-3.3),(-.75,-7.2,-3.4),x); l=lerp((-.8,0,-3.45),(-.75,0,-3.5),x); ln=30
    elif t<q.C_LAST: x=ease((t-q.C_SLOW)/(q.C_LAST-q.C_SLOW)); c=lerp((-.9,-8.0,-3.6),(-1.1,-7.7,-3.9),x); l=lerp((-.9,0,-3.7),(-1.1,0,-4.0),x); ln=30
    elif t<q.C_END: c=(-11,37,3.2); l=(0,10,-1.6); ln=33
    else: x=ease((t-q.C_END)/2.2); y=(t-q.C_END)/4; c=lerp((-32,-40,9),(-53,-72,13),x); c=(c[0]-3*y,c[1]-1*y,c[2]); l=lerp((0,-4,1.5),(0,-17,1.5),x); ln=30
    c=V(c); l=V(l)
    if q.WALL<=t<q.C_SLOW:
        for h,am in((q.WALL,.05),(q.SNAP,.13)):
            if t>=h: w=am*math.exp(-(t-h)*7); f=t*30; c+=V((math.sin(f*2.3),0,math.cos(f*2.9)))*w; l+=V((math.sin(f*2.3),0,math.cos(f*2.9)))*w
    co.location=c; co.rotation_euler=(l-c).to_track_quat('-Z','Y').to_euler(); cam.lens=ln
# ---------- the tank: Sherman by barking_dogo (CC BY), engine bay sliced open with a moving clip
TK=[]; CLIP=[]
if A.get('glb'):
    old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=A['glb']); new=[o for o in bpy.data.objects if o not in old]
    root=bpy.data.objects.new('TANK',None); COL.objects.link(root); root.scale=(19.5,)*3; root.location=(0,-18,1.0)
    for o in new:
        if o.parent is None: o.parent=root
        if o.type=='MESH' and len(o.data.vertices): TK.append(o)
    redm=(.40,.37,.30,1)
    for m in {m for o in TK for m in o.data.materials}:
        nt=m.node_tree; l=nt.links.new; out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); src=out.inputs['Surface'].links[0].from_socket
        g=nt.nodes.new('ShaderNodeNewGeometry'); x=nt.nodes.new('ShaderNodeSeparateXYZ'); l(g.outputs['Position'],x.inputs[0])
        def mt(op,a,b):
            n=nt.nodes.new('ShaderNodeMath'); n.operation=op
            for q,v in((0,a),(1,b)):
                if isinstance(v,(int,float)): n.inputs[q].default_value=v
                else: l(v,n.inputs[q])
            return n
        lo=mt('GREATER_THAN',x.outputs['Y'],-20.0); CLIP.append(lo); hi=mt('LESS_THAN',x.outputs['Y'],6.5); sd=mt('LESS_THAN',x.outputs['X'],1.0)
        k=mt('MULTIPLY',mt('MULTIPLY',mt('MULTIPLY',lo.outputs[0],hi.outputs[0]).outputs[0],sd.outputs[0]).outputs[0],mt('LESS_THAN',x.outputs['Z'],7.2).outputs[0])
        rd=nt.nodes.new('ShaderNodeBsdfPrincipled'); rd.inputs['Base Color'].default_value=redm; rd.inputs['Roughness'].default_value=.4
        mb=nt.nodes.new('ShaderNodeMixShader'); l(g.outputs['Backfacing'],mb.inputs[0]); l(src,mb.inputs[1]); l(rd.outputs[0],mb.inputs[2])
        mc=nt.nodes.new('ShaderNodeMixShader'); l(k.outputs[0],mc.inputs[0]); l(mb.outputs[0],mc.inputs[1]); l(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mc.inputs[2]); l(mc.outputs[0],out.inputs['Surface'])
flo=box('floor',(-1600,-1400,-12.3),(1600,1400,-11.75),mat('floor',(.012,.022,.022),.36,0,0,1.2,.05,.0)); flo.name='floor'
bk=lathe('back',[(420,-40),(420,900),(424,900),(424,-40)],mat('back',(.012,.03,.03),.8,0,0,3),64); nt=bk.data.materials[0].node_tree; g_=nt.nodes.new('ShaderNodeNewGeometry'); x_=nt.nodes.new('ShaderNodeSeparateXYZ'); m_=nt.nodes.new('ShaderNodeMapRange'); m_.inputs['From Min'].default_value=-20; m_.inputs['From Max'].default_value=330; m_.interpolation_type='SMOOTHERSTEP'; m_.inputs['To Min'].default_value=1; m_.inputs['To Max'].default_value=.10; q=nt.nodes['Principled BSDF']; nt.links.new(g_.outputs['Position'],x_.inputs[0]); nt.links.new(x_.outputs['Z'],m_.inputs['Value']); nt.links.new(m_.outputs[0],q.inputs['Emission Strength']); q.inputs['Emission Color'].default_value=(.085,.135,.13,1)
TL=[area((-70,-50,75),(0,-12,0),30,150000,(1,.93,.82)),area((55,-60,20),(0,-12,0),18,60000,(.55,.8,1),40),area((30,70,45),(0,-10,0),25,150000,(.6,.95,.9)),area((-26,-30,12),(0,0,-1),9,16000,(1,.95,.88)),area((-45,75,40),(0,5,0),22,110000,(1,.94,.84)),area((40,50,14),(0,8,0),12,30000,(.55,.8,1),30)]
RT=bpy.data.collections.new('RT')
for o in TK+[flo]: RT.objects.link(o)
for o in bpy.data.objects:
    if o.parent==ENG or (o.parent and o.parent.parent==ENG): RT.objects.link(o)
RC=bpy.data.collections.new('RC')
for o in COL.objects:
    if o.type=='MESH' and o.name not in('wall','floor','back') and o not in TK: RC.objects.link(o)
for o in COL.objects:
    if o.type=='LIGHT' and o.name!='sl' and o not in TL: o.light_linking.receiver_collection=RC
RN=bpy.data.collections.new('RN')
for o in RT.objects:
    if o!=flo: RN.objects.link(o)
for i,o in enumerate(TL): o.light_linking.receiver_collection=RT if i in(0,1,4,5) else RN; o.visible_camera=False
EL=[o for o in COL.objects if o.type=='LIGHT' and o not in TL and o.parent!=ENG]
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.samples=int(A.get('spp','32')); cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=4; cy.volume_bounces=0; cy.transparent_max_bounces=24; cy.sample_clamp_indirect=4; cy.caustics_reflective=False; cy.caustics_refractive=False
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=int(A.get('pct','100')); sc.render.film_transparent=False; sc.view_settings.view_transform=A.get('vt','Khronos_PBR_Neutral').replace('_',' '); sc.view_settings.look='AgX - Medium High Contrast' if A.get('vt','Khronos_PBR_Neutral')=='AgX' else 'None'; sc.view_settings.exposure=float(A.get('ev','0')); sc.render.fps=30; sc.render.use_persistent_data=True
sc.render.image_settings.file_format='PNG'
fr=[] if 'dump' in A else eval(A['frames']) if 'frames' in A else range(int(A['fs']),int(A['fe'])+1)
for q in HN: RT.objects.link(q); RN.objects.link(q)
if 'dump' in A:
    import json
    from bpy_extras.object_utils import world_to_camera_view as wc
    sc.render.resolution_percentage=100; J={}
    for f in range(1,tl.N+1):
        setcam(tl.t(f)); bpy.context.view_layer.update(); J[f]=[[round(q,1) for q in(lambda c:(c.x*1080,(1-c.y)*1920))(wc(sc,co,V((p*u[0],0,p*u[1]))))] for k in range(9) for p,u in((5.6,d(D(40*k))),)]+[[round(q,1) for q in(lambda c:(c.x*1080,(1-c.y)*1920))(wc(sc,co,V((0,0,0))))]]
        if tl.SNAP<=tl.t(f)<tl.C_SLOW: sc.frame_set(f); setoil(f); c_=wc(sc,co,ENG.matrix_world@V(BRK)); J[f].append([round(c_.x*1080,1),round((1-c_.y)*1920,1)])
    json.dump(J,open(A['dump'],'w')); sys.exit()
if 'side' in A:                                        # small side view of the whole tank for the corner picture
    for o in COL.objects:
        if o.type in('MESH','LIGHT') and o not in TK+TL[:2]+TL[3:5]: o.hide_render=True
    for c in CLIP: c.inputs[1].default_value=9
    cam.type='ORTHO'; cam.ortho_scale=62; co.location=(-200,-15,3); co.rotation_euler=(D(90),0,D(-90)); cam.clip_end=5000; sc.render.film_transparent=True; sc.render.resolution_x=900; sc.render.resolution_y=480; sc.render.resolution_percentage=100; sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=A['side']; bpy.ops.render.render(write_still=True); sys.exit()
import time
X=A.get('x','')
if 'vol' in X:
    for g,*_ in GAS: g.hide_render=True
if 'li' in X:
    for g,m,lt,sk in GAS: lt.use_shadow=False
if 'den' in X: cy.use_denoising=False
if 'hdr' in X: wd.node_tree.nodes['Background'].inputs[1].default_value=0
if 'link' in X:
    for o in COL.objects:
        if o.type=='LIGHT': o.light_linking.receiver_collection=None
SHOW0={o.name for o in RT.objects if (o.parent==ENG or (o.parent and o.parent.parent==ENG)) and not o.name.startswith(('oil','dr','stream','half','gas','spk','rod5'))}
for f in fr:
    t0=time.time(); b=tl.t(f); ff=tl.fast(b); setcam(b); tk=tl.mode(b)=='tank'; rear=tk and (b<tl.C_OPEN or tl.C_LAST<=b<tl.C_END)
    for o in TK+TL+[flo,bk]: o.hide_render=not tk
    bw.hide_render=tk; cam.clip_end=5000
    for o in EL: o.hide_render=tk
    for c in CLIP: c.inputs[1].default_value=6.6-26.6*tl.opened(b)
    sc.frame_set(f); setoil(f); setgas(f)
    for o in RT.objects:
        if o.parent==ENG or (o.parent and o.parent.parent==ENG): 
            if rear: o.hide_render=True
            elif o.name in SHOW0: o.hide_render=False
    for o in HN: o.hide_render=not tk
    for o in TL[:2]: o.light_linking.receiver_collection=RN if rear else RT
    TL[4].hide_render=TL[5].hide_render=TL[4].hide_render or not rear
    sc.render.use_motion_blur=ff; sc.render.motion_blur_shutter=.12; st=5
    for o in MOV:
        for q in [o]+list(o.children): q.cycles.use_motion_blur=True; q.cycles.motion_steps=st
    t1=time.time(); sc.render.filepath=A.get('o','/tmp/r_')+'%04d.png'%f; bpy.ops.render.render(write_still=True); print('PH',f,round(t1-t0,1)); print('done',f,round(time.time()-t0,1),flush=True)
