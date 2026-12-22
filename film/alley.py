import bpy,math,random,os
import numpy as np
from mathutils import Vector
R=random.Random(7); TEX='/home/user/st/tex/'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(n,c,rough=.8,var=.0,emit=0,noise=0,metal=0,rand=0,wet=0):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    col=(*c,1); b.inputs['Base Color'].default_value=col
    if noise or rand:
        nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=noise or 3; nz.inputs['Detail'].default_value=5
        tc=t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'],nz.inputs['Vector'])
        rp=t.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation='EASE'
        rp.color_ramp.elements[0].position=.38; rp.color_ramp.elements[1].position=.62
        rp.color_ramp.elements[0].color=(*[x*(1-var) for x in c],1); rp.color_ramp.elements[1].color=(*[min(1,x*(1+var)) for x in c],1)
        t.links.new(nz.outputs['Fac'],rp.inputs['Fac']); out=rp.outputs['Color']
        if rand:
            at=t.nodes.new('ShaderNodeAttribute'); at.attribute_name='tone'
            mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1
            t.links.new(out,mx.inputs['A']); t.links.new(at.outputs['Color'],mx.inputs['B']); out=mx.outputs['Result']
        t.links.new(out,b.inputs['Base Color'])
        if wet:
            r2=t.nodes.new('ShaderNodeMapRange'); r2.inputs[1].default_value=.42; r2.inputs[2].default_value=.58; r2.inputs[3].default_value=.08; r2.inputs[4].default_value=rough
            t.links.new(nz.outputs['Fac'],r2.inputs['Value']); t.links.new(r2.outputs['Result'],b.inputs['Roughness'])
    if emit: b.inputs['Emission Color'].default_value=col; b.inputs['Emission Strength'].default_value=emit
    return m
INK=None
def ink(o,w=.008):
    global INK
    if INK is None:
        INK=bpy.data.materials.new('INK'); INK.use_nodes=True; t=INK.node_tree; t.nodes.clear()
        o_=t.nodes.new('ShaderNodeOutputMaterial'); mx=t.nodes.new('ShaderNodeMixShader'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); em=t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(.012,.008,.022,1)
        g=t.nodes.new('ShaderNodeNewGeometry'); lp=t.nodes.new('ShaderNodeLightPath'); mu=t.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'
        # hull normals flipped: visible only when its original outside faces away, camera rays only
        iv=t.nodes.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1
        t.links.new(g.outputs['Backfacing'],iv.inputs[1]); t.links.new(iv.outputs[0],mu.inputs[0]); t.links.new(lp.outputs['Is Camera Ray'],mu.inputs[1])
        t.links.new(mu.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(em.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o_.inputs[0])
    if INK.name not in [m.name for m in o.data.materials if m]: o.data.materials.append(INK)
    s=o.modifiers.new('ink','SOLIDIFY'); s.thickness=w; s.offset=1; s.use_flip_normals=True; s.use_rim=False; s.material_offset=len(o.data.materials)-1; return o
def boxes(name,B,m,bev=.006,inkw=0):
    """B: list of (cx,cy,cz,sx,sy,sz,rotz,tone)"""
    q=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); F=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
    V=[];Fc=[];T=[]
    for i,b in enumerate(B):
        v=q*b[3:6]; a=b[6] if len(b)>6 else 0; c,s=math.cos(a),math.sin(a); v=np.stack([v[:,0]*c-v[:,1]*s,v[:,0]*s+v[:,1]*c,v[:,2]],1)+b[:3]; V.append(v);Fc.append(F+8*i); T+= [b[7] if len(b)>7 else 1]*8
    me=bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(),[],np.concatenate(Fc).tolist())
    at=me.color_attributes.new('tone','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.repeat(np.array(T)[:,None],4,1).astype('f4').ravel())
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    if bev: d=o.modifiers.new('b','BEVEL'); d.width=bev; d.segments=2
    if inkw: ink(o,inkw)
    return o
def lathe(n,pts,m,loc=(0,0,0),seg=28,inkw=.008):
    V=[];F=[]
    for r,z in pts:
        for i in range(seg): a=i*math.tau/seg; V.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(pts)-1):
        for i in range(seg): k=(i+1)%seg; F.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    me=bpy.data.meshes.new(n); me.from_pydata(V,[],F); me.materials.append(m); o=bpy.data.objects.new(n,me); o.location=loc; bpy.context.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    if inkw: ink(o,inkw)
    return o
def tube(n,pts,r,m,inkw=.006):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    c.bevel_depth=r; c.bevel_resolution=4; o=bpy.data.objects.new(n,c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def light(kind,loc,col,e,size=.3,rot=None,name='L'):
    l=bpy.data.lights.new(name,kind); l.color=col; l.energy=e
    if kind=='AREA': l.size=size
    elif kind!='SUN': l.shadow_soft_size=size
    o=bpy.data.objects.new(name,l); o.location=loc; bpy.context.collection.objects.link(o)
    if rot: o.rotation_euler=rot
    return o
def wall(name,m,mo,axis,at,a0,a1,h,holes=()):
    """brick wall in plane axis='x' (x=at, runs along y) or 'y'"""
    B=[];L=.25;H=.085;d=.1
    for r in range(int(h/H)):
        off=(r%2)*L/2
        for i in range(int((a1-a0)/L)+2):
            a=a0+i*L-off; z=(r+.5)*H
            if any(x0-.1<a<x1+.1 and z0<z<z1 for x0,x1,z0,z1 in holes): continue
            if R.random()<.012: continue
            j=R.uniform(-.008,.012); t=R.choice([.62,.75,.85,.9,1,1,1.1,1.2]); s=(d,L-.014,H-.014) if axis=='x' else (L-.014,d,H-.014)
            B.append(((at+j,a,z) if axis=='x' else (a,at+j,z))+s+(R.uniform(-.01,.01),t))
    boxes(name,B,m,.007)
    k=at+(.03 if at>0 else -.03) if axis=='x' else at+.03
    c=(a0+a1)/2
    boxes(name+'_m',[((k,c,h/2,.09,a1-a0,h) if axis=='x' else (c,k,h/2,a1-a0,.09,h))],mo,0)
def window(side,at,y,z,w,h,lit,M):
    s=-1 if side>0 else 1; f=lambda d,yy,zz,sx,sy,sz:(at+s*d,yy,zz,sx,sy,sz)
    boxes('gl',[f(-.02,y,z,.02,w,h)],M['lit'] if lit else M['glass'],0)
    fr=[f(.06,y,z+h/2+.04,.14,w+.2,.1),f(.1,y,z-h/2-.05,.26,w+.3,.09)]+[f(.05,y+k*(w/2+.04),z,.12,.09,h+.1) for k in(-1,1)]+[f(.02,y,z,.05,.045,h),f(.02,y,z+.05,.05,w,.045)]
    boxes('fr',fr,M['trim'],.01,.007)
def build():
    reset(); global INK; INK=None
    M=dict(brick=mat('brick',(.30,.105,.075),.75,.35,noise=2.2,rand=1),brick2=mat('brick2',(.17,.13,.19),.75,.3,noise=2.2,rand=1),mortar=mat('mortar',(.035,.028,.045),.95),
     cob=mat('cob',(.115,.12,.17),.42,.35,noise=1.1,rand=1,wet=1),gap=mat('gap',(.012,.013,.025),.12),trim=mat('trim',(.10,.16,.17),.55,.25,noise=6),glass=mat('glass',(.03,.05,.10),.06),
     lit=mat('lit',(1,.62,.24),.6,emit=2.6),wood=mat('wood',(.33,.17,.075),.7,.4,noise=5,rand=1),metal=mat('metal',(.20,.23,.27),.35,.4,noise=7,metal=.7),dark=mat('dark',(.03,.035,.05),.45,metal=.5),
     paper=mat('paper',(.62,.52,.36),.9,.15,noise=4),cloth=mat('cloth',(.55,.10,.09),.9,.2,noise=3),cloth2=mat('cloth2',(.62,.58,.50),.9,.1,noise=3),leaf=mat('leaf',(.05,.14,.06),.6,.4,noise=8))
    X=1.75
    wall('WL',M['brick'],M['mortar'],'x',-X,-5,7.2,7.5,[(1.55,2.65,1.35,2.75),(4.3,5.3,3.6,4.9)])
    wall('WR',M['brick2'],M['mortar'],'x',X,-5,7.2,7.5,[(3.4,4.4,0,2.25),(.6,1.7,2.9,4.2),(4.6,5.6,3.9,5.1)])
    wall('WE',M['brick'],M['mortar'],'y',7.2,-2,2,7.5,[(-.75,.55,3.1,4.6)])
    window(-1,-X,2.1,2.05,1.0,1.3,True,M); window(-1,-X,4.8,4.25,.95,1.2,False,M); window(1,X,1.15,3.55,1.0,1.2,True,M); window(1,X,5.1,4.5,.95,1.1,False,M)
    # end window
    boxes('ge',[(-.1,7.2,3.85,1.2,.02,1.4)],M['lit'],0); boxes('fe',[(-.1,7.1,4.6,1.45,.14,.1),(-.1,7.06,3.1,1.55,.24,.09),(-.75,7.1,3.85,.09,.12,1.5),(.55,7.1,3.85,.09,.12,1.5),(-.1,7.14,3.85,.045,.05,1.4),(-.1,7.14,3.95,1.2,.05,.045)],M['trim'],.01,.007)
    # door right
    boxes('door',[(X+.03,3.75+i*.2,1.1,.06,.19,2.15,0,R.uniform(.7,1.1)) for i in range(4)],M['wood'],.008,.005); boxes('df',[(X-.02,3.6,1.12,.16,.1,2.3),(X-.02,4.5,1.12,.16,.1,2.3),(X-.02,4.05,2.3,.2,1.1,.12),(X-.2,4.05,.08,.45,1.1,.16)],M['trim'],.012,.007)
    # cobbles
    B=[]
    for r in range(82):
        for i in range(24):
            x=-1.75+i*.152+(r%2)*.076+R.uniform(-.008,.008); y=-4.8+r*.148; dip=.03*math.cos(x/1.75*math.pi/2)
            B.append((x,y,-.035-dip+R.uniform(-.008,.008),.138,.132,.09,R.uniform(-.06,.06),R.choice([.55,.7,.85,1,1.15,1.35])))
    boxes('cob',B,M['cob'],.028); boxes('gap',[(0,1,-.066,3.7,12.6,.06)],M['gap'],0)
    # props
    def crate(x,y,z,s,rot):
        c,sn=math.cos(rot),math.sin(rot); b=[]
        def ad(u,v,w,a,d,e,t=1): b.append((x+u*c-v*sn,y+u*sn+v*c,z+w,a,d,e,rot,t))
        for k in range(4):
            w=(k+.5)*s/4
            for g in(-1,1): ad(0,g*s/2,w,s,.02,s/4-.012,R.uniform(.7,1.2)); ad(g*s/2,0,w,.02,s,s/4-.012,R.uniform(.7,1.2))
        for g in(-1,1):
            for h in(-1,1): ad(g*s/2,h*s/2,s/2,.06,.06,s+.02,.8)
        boxes('crate',b,M['wood'],.005,.005)
    crate(-1.32,3.9,0,.62,.12); crate(-1.38,3.85,.63,.5,-.2); crate(-1.25,4.75,0,.7,.3); crate(1.28,6.4,0,.7,.1)
    def bin_(x,y,k=1,lid=0):
        lathe('bin',[(0,.02),(.25*k,.02),(.27*k,.06),(.29*k,.3),(.305*k,.32),(.29*k,.34),(.31*k,.62),(.325*k,.64),(.31*k,.66),(.33*k,.82),(.35*k,.84),(.35*k,.86)],M['metal'],(x,y,0),inkw=.008)
        l=lathe('lid',[(.37*k,0),(.37*k,.03),(.3*k,.07),(.1*k,.1),(.09*k,.13),(0,.14)],M['metal'],(x,y,.87),inkw=.008); l.rotation_euler=(lid,lid*.6,0)
    bin_(1.32,2.3,1,.10); bin_(1.36,3.05,.86,0)
    for x,y0 in((-X+.1,.95),(X-.1,5.9)):
        tube('pipe',[(x,y0,7.4),(x,y0,.35),(x-math.copysign(.12,x),y0,.12)],.055,M['dark']); boxes('br',[(x,y0,z,.13,.15,.05) for z in(1,2.6,4.2,5.8)],M['metal'],.01,.005)
    # wall lamp
    lx,ly,lz=-X+.55,3.35,3.15
    tube('arm',[(-X,ly,lz+.1),(-X+.2,ly,lz+.33),(lx,ly,lz+.36),(lx,ly,lz+.2)],.022,M['dark']); lathe('shade',[(.03,.24),(.07,.2),(.24,.06),(.25,.04)],M['dark'],(lx,ly,lz-.02)); lathe('bulb',[(0,-.09),(.06,-.07),(.085,0),(.05,.09),(0,.1)],mat('bulb',(1,.72,.36),.5,emit=22),(lx,ly,lz+.03),inkw=0)
    # laundry
    tube('line',[(X*(-1+2*i/14),5.4,4.75-.35*math.sin(math.pi*i/14)) for i in range(15)],.008,M['dark'])
    for x,w,h,m in((-.95,.5,.62,'cloth2'),(-.25,.42,.75,'cloth'),(.55,.6,.55,'cloth2')):
        V=[];F=[];n=14;k=10;z0=4.75-.35*math.sin(math.pi*(x+X)/(2*X))
        for j in range(k+1):
            for i in range(n+1): u=i/n; v=j/k; V.append((x+(u-.5)*w,5.4+.05*v*math.sin(u*15+x*9)+.1*v*v,z0-v*h-.02*math.sin(u*6)*v))
        for j in range(k):
            for i in range(n): a=j*(n+1)+i; F.append((a,a+1,a+n+2,a+n+1))
        me=bpy.data.meshes.new('cl');me.from_pydata(V,[],F);me.materials.append(M[m]);o=bpy.data.objects.new('cl',me);bpy.context.collection.objects.link(o)
        for p in me.polygons:p.use_smooth=True
        s=o.modifiers.new('t','SOLIDIFY');s.thickness=.012; ink(o,.007)
    boxes('post',[(-X+.07,.1,1.75,.006,.5,.7),(-X+.075,3.0,1.6,.006,.36,.5),(X-.07,1.5,1.65,.006,.46,.62)],M['paper'],0)
    # light
    w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.055,.085,.22,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    light('POINT',(lx,ly,lz-.12),(1,.62,.28),190,.09,name='lamp')
    light('AREA',(.4,-3.2,5.6),(.42,.55,1),150,2.2,(math.radians(52),0,.08),'moon')
    light('AREA',(.2,6.7,6.4),(.35,.5,1),190,1.6,(math.radians(-38),0,0),'rim')
    light('POINT',(-1.35,2.1,2.05),(1,.6,.25),22,.35,name='winl')
    return M
def cam(loc,tgt,lens=35,fstop=2.8):
    c=bpy.data.cameras.new('C'); o=bpy.data.objects.new('C',c); bpy.context.collection.objects.link(o); o.location=loc; d=Vector(tgt)-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36
    c.dof.use_dof=True; c.dof.focus_distance=d.length; c.dof.aperture_fstop=fstop; bpy.context.scene.camera=o; return o
def setup(w=1080,h=1920,pct=50,spp=32):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=5; s.cycles.transparent_max_bounces=12; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=pct; s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.5
def shot(p): bpy.context.scene.render.filepath=p; bpy.context.scene.render.image_settings.file_format='JPEG'; bpy.context.scene.render.image_settings.quality=93; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    build(); setup(); cam((.15,-2.6,1.25),(0,3.2,1.75),30); import time; t=time.time(); shot('/home/user/bl/a1.jpg'); print('T',time.time()-t); bpy.ops.wm.save_as_mainfile(filepath='/home/user/bl/alley.blend')
