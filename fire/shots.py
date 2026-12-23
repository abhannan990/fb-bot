import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sc import *
import json
FPS=24
# global timeline: shot -> (start,end)
TL={'s1':(0,2.6),'s2':(2.6,4.7),'s3':(4.7,6.3),'s4':(6.3,8.0),'s5':(8.0,10.2),'s6':(10.2,13.4),'s7':(13.4,16.5)}
SLAM=[3.9,5.0,5.7,6.6,7.0,7.4,8.35,8.85]
def ease(a,b,t): x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def n1(t,s): return math.sin(t*1.7+s)*.5+math.sin(t*3.1+s*2.3)*.3+math.sin(t*7.3+s*1.1)*.2
def hit(t,t0,d=.35): return math.exp(-(t-t0)/d*3) if t>=t0 else 0
def fl(t): return 1+.35*n1(t*6,1)+.22*n1(t*13,4)
# lights
sky=light('sky','AREA',(-.66,1.0,3.2),(-.66,.3,2.5),(.72,.86,1),1000,.9)
fire=light('fire','AREA',(-.1,1.25,1.0),(-.5,-.6,1.7),(1,.31,.05),60,.5)
lamp=light('lamp','POINT',(.32,-.55,2.28),None,(1,.66,.34),2.2,.025)
S.view_settings.exposure=.85
fill=light('fill','POINT',(-.42,-.25,1.98),None,(.6,.74,1),2.0,.12)
def emi(name,col,e,noise=False):
    m=D.materials.new(name);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');x=t.nodes.new('ShaderNodeEmission');t.links.new(x.outputs[0],o.inputs[0]);x.inputs[0].default_value=(*col,1);x.inputs[1].default_value=e
    if noise:
        g=t.nodes.new('ShaderNodeNewGeometry');mp=t.nodes.new('ShaderNodeMapping');mp.name='mp';mp.inputs['Scale'].default_value=(5,5,2.6);nz=t.nodes.new('ShaderNodeTexNoise');nz.name='nz';nz.noise_dimensions='4D';nz.inputs['Detail'].default_value=5;nz.inputs['Distortion'].default_value=1.2
        r=t.nodes.new('ShaderNodeValToRGB');e0,e1=r.color_ramp.elements;e0.position=.42;e0.color=(0,0,0,1);e1.position=.74;e1.color=(1,.62,.2,1);k=r.color_ramp.elements.new(.56);k.color=(1,.13,.008,1)
        t.links.new(g.outputs['Position'],mp.inputs[0]);t.links.new(mp.outputs[0],nz.inputs['Vector']);t.links.new(nz.outputs['Fac'],r.inputs[0]);t.links.new(r.outputs[0],x.inputs[0])
    return m,x
def plane(name,verts,m):
    e=D.meshes.new(name);e.from_pydata(verts,[],[(0,1,2,3)]);o=D.objects.new(name,e);e.materials.append(m);S.collection.objects.link(o);return o
fm,fx=emi('flame',(1,.3,.05),0,True)
plane('flame',[(-1.2,1.62,.45),(1.2,1.62,.45),(1.2,1.62,1.6),(-1.2,1.62,1.6)],fm)
sm_,sx=emi('skyp',(.62,.74,.9),2.2)
skyp=plane('skyp',[(-3,2.6,2.3),(2,2.6,2.3),(2,2.6,5),(-3,2.6,5)],sm_)
# thrown charge on the roof
bpy.ops.mesh.primitive_cylinder_add(radius=.075,depth=.2,vertices=40);ch=bpy.context.object
bpy.ops.object.modifier_add(type='BEVEL');ch.modifiers[0].width=.01
cm=D.materials.new('ch');cm.use_nodes=True;cb=cm.node_tree.nodes['Principled BSDF'];cb.inputs['Base Color'].default_value=(.05,.06,.035,1);cb.inputs['Roughness'].default_value=.5;ch.data.materials.append(cm)
for dx in(-.05,.05):
    bpy.ops.mesh.primitive_torus_add(major_radius=.077,minor_radius=.006,location=(0,0,dx));r=bpy.context.object;r.data.materials.append(cm);r.parent=ch
loader(-.64,.30,.42)
rotb('Head_',(1,0,0),-22)
hd=bone('Head_');hq=hd.rotation_quaternion.copy()
def pose(s,t):
    """everything as a function of global time t"""
    k=min((abs(t-x),x) for x in SLAM)[1]
    # push cycle: pull back 0.18 s before each slam, strike, hold
    def push(t):
        v=0
        for x in SLAM:
            if x-.24<t<x: v=max(v,ease(x-.24,x-.10,t)*(1-ease(x-.07,x,t)))
        return v
    p=push(t);jolt=sum(hit(t,x,.16) for x in SLAM)
    raise_=ease(2.7,3.35,t)
    drop=ease(10.9,12.3,t)
    zt=2.425
    for sd,x0,ph in(('Right',-.755,0),('Left',-.525,1.3)):
        up=V((x0,.24,zt-.13*p+.004*n1(t*5,ph)));low=V((x0*1.02-.02*(1 if sd=='Right' else -1),.02,1.55))
        q=low.lerp(up,raise_);rest=V((x0+(-.10 if sd=='Right' else .10),.10,1.66+.015*n1(t*2,ph)));T[sd].location=q.lerp(rest,drop) if t>10 else q
        T[sd].keyframe_insert('location',frame=t*FPS)
    top.location=(-.64,.30,.42+.012*(1-p)*raise_-.03*p-.05*drop+.006*math.sin(t*5.2)*(t>10));top.keyframe_insert('location',frame=t*FPS)
    hd.rotation_quaternion=hq@mathutils.Quaternion((1,0,0),math.radians(-4*n1(t,2)+22*ease(11.2,12.6,t)));hd.keyframe_insert('rotation_quaternion',frame=t*FPS)
    lid(8+1.3*jolt);LID.keyframe_insert('rotation_euler',frame=t*FPS)
    on=ease(.9,1.35,t)*(1-ease(9.35,10.15,t));grow=1+.9*ease(2,8,t)
    F=on*grow*fl(t)*(1+1.2*hit(t,.95,.5))
    fire.data.energy=55*F;fire.data.keyframe_insert('energy',frame=t*FPS)
    fx.inputs[1].default_value=9*F;fm.node_tree.nodes['Emission'].inputs[1].keyframe_insert('default_value',frame=t*FPS)
    fm.node_tree.nodes['nz'].inputs['W'].default_value=t*2.2;fm.node_tree.nodes['mp'].inputs['Location'].default_value=(0,0,-t*2.4)
    lamp.data.energy=9*(1 if t<.5 else (0.15+.85*(math.sin(t*61)>.3))*(t<1.0));lamp.data.keyframe_insert('energy',frame=t*FPS)
    # charge: lands at 13.9 right of the hatch, rolls, stops over the gap 14.95
    if t<13.88: ch.location=(.6,.47,3.2)
    else:
        r=1-(1-min(1,(t-13.88)/1.1))**2;x=.10+(-.69-.10)*r;b=abs(math.cos((t-13.88)*9))*.05*math.exp(-(t-13.88)*5)
        ch.location=(x,.47,2.505+.075+b);ch.rotation_euler=(math.radians(90),(x/.075),0)
    ch.keyframe_insert('location',frame=t*FPS);ch.keyframe_insert('rotation_euler',frame=t*FPS)
    boom=t>=16.3
    sky.data.energy=1000 if not boom else 60000;sx.inputs[1].default_value=2.2 if not boom else 200;sky.data.keyframe_insert('energy',frame=t*FPS)
    # cameras
    u=(t-TL[s][0])/(TL[s][1]-TL[s][0]);sh=sum(hit(t,x,.22) for x in SLAM)*.010+hit(t,.5,.5)*.05+hit(t,13.9,.15)*.004+(t>=16.3)*.05
    a,b,l={'s1':((-.72+.05*u,-.80+.16*u,1.33),(-.06,1.5,1.08),18),
     's2':((-.52,-.62+.10*u,1.86),(-.63,.35,2.27),23),
     's3':((-.34+.02*u,.60,2.27),(-.67,.25,2.43),24),
     's4':((-.62,.10,1.95+.05*u),(-.655,.24,2.5),16),
     's5':((-.30,.98-.08*u,1.76),(-.66,.15,2.40),21),
     's6':((-.68,-.56+.13*ease(0,1,u),1.98),(-.63,.32,2.13-.02*u),27),
     's7':((-.60,-.10+.05*u,2.24),(-.665,.44,2.545),30)}[s]
    a=V(a)+V((n1(t*1.3,3),n1(t*1.1,7),n1(t*1.6,11)))*.008+V((math.sin(t*83),math.sin(t*71+1),math.sin(t*97+2)))*sh
    b=V(b)+V((math.sin(t*67),0,math.sin(t*89)))*sh*1.4
    cam(a,b,l,roll=.6*n1(t*.9,5)+math.sin(t*77)*sh*60)
    CO.keyframe_insert('location',frame=t*FPS);CO.keyframe_insert('rotation_euler',frame=t*FPS)
def frame(s,i,path,w,h,spp):
    t=TL[s][0]+i/FPS;f=t*FPS
    for o in(CO,LID,A,top,ch,T['Left'],T['Right'],fire.data,lamp.data,sky.data,fm.node_tree): o.animation_data_clear()
    for d in(-.5,.5,0): pose(s,t+d/FPS)
    S.frame_set(int(f+1e-6),subframe=max(0,f-int(f+1e-6)))
    S.render.use_motion_blur=True;S.render.motion_blur_shutter=.45
    body.hide_render=tq.hide_render=(s=='s7')
    S.cycles.seed=int(f)
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update();p=wc(S,CO,V((-.66,.42,2.53)))
    render(path,w,h,spp);return [round(p.x,4),round(1-p.y,4),round(p.z,3)]
def nfr(s): return int(round((TL[s][1]-TL[s][0])*FPS))
if __name__=='__main__':
    out,w,h,spp=sys.argv[1],*map(int,sys.argv[2:5]);os.makedirs(out,exist_ok=True)
    for it in sys.argv[5].split(','):
        s,i=it.split(':');i=int(i);q=frame(s,i,f'{out}/{s}_{i:03d}.png',w,h,spp);json.dump(q,open(f'{out}/{s}_{i:03d}.json','w'))
