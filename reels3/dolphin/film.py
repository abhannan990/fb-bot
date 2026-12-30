"""moving shots: python film.py SHOT frame,frame,... outdir [percent] [spp]   (24 fps, world rebuilt per frame, everything is a function of time)"""
import bpy, sys, math, time, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector
import sea, animals, still
V = Vector; FPS = 24
def ease(x): x = max(0, min(1, x)); return x*x*(3-2*x)
def lerp(a, b, x): return V(a).lerp(V(b), x)
def snow(S, n, size, box=(9, 9, 5)):
    """specks fixed in the world, wrapped into a box round the camera so they stream past"""
    import random; r = random.Random(7); C = bpy.context.scene.camera.matrix_world.translation; fw = -(bpy.context.scene.camera.matrix_world.to_3x3().col[2])
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); b = bpy.context.object; b.hide_render = True
    m = bpy.data.materials.new('snow'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (.9, .95, .85, 1); p.inputs['Emission Color'].default_value = sea.rgb(S.L['up']); p.inputs['Emission Strength'].default_value = .3; S.wrap(m); b.data.materials.append(m)
    c = C + fw*box[0]*.5
    for i in range(n):
        q = V([r.uniform(0, k) for k in box]) + V((math.sin(S.t*.4+i), math.cos(S.t*.35+i*2), math.sin(S.t*.3+i*3)))*.04; k = size*r.uniform(.4, 1.2)
        q = V([c[j] - box[j]/2 + ((q[j]-c[j]) % box[j]) for j in range(3)])
        if q.z > -.05 or (q-C).length < 1.3: continue
        o = bpy.data.objects.new('sn', b.data); o.location = q; o.scale = (k,)*3; o.visible_shadow = False; bpy.context.collection.objects.link(o)
def swim(S, path, t, beat, ph=0, amp=1.4, scale=1, roll=0, extra=None, heave=.018, **k):
    """swim along path(t); the body pitches and rises a little against each tail beat, turns lean into the curve"""
    p, q = V(path(t)), V(path(t+.12)); w = 2*math.pi*(t*beat+ph); d = animals.Dolphin(S, **k); ex = dict(extra or {})
    a, b = V(path(t+.35))-q, q-p; turn = math.atan2(b.x*a.y-b.y*a.x, b.x*a.x+b.y*a.y) if b.length > 1e-5 else 0
    d.pose(t*beat+ph, amp, ex); dr = (q-p).normalized() if b.length > 1e-5 else V((0, -1, 0)); dr.z += .035*math.cos(w)*amp
    return d.place(p+V((0, 0, heave*math.sin(w)*scale*amp)), dr, roll-math.degrees(turn)*.9, scale)
def lids(S, d, left, right):
    """eyelids: 0 open .. 1 shut, a skin shell rolled down over each eye"""
    e = next(o for o in d.mesh if any('Eye' in m.name for m in o.data.materials)); skin = next(o for o in d.mesh if o is not e).data.materials[0]
    dg = bpy.context.evaluated_depsgraph_get(); ev = e.evaluated_get(dg); P = [ev.matrix_world @ v.co for v in ev.data.vertices]; inv = d.root.matrix_world.inverted(); Q = [inv @ p for p in P]
    for side, shut in ((1, left), (-1, right)):
        L = [q for q in Q if q.x*side > 0]; c = sum(L, V())/len(L); lo = [min(q[i] for q in L) for i in range(3)]; hi = [max(q[i] for q in L) for i in range(3)]; R = max(hi[i]-lo[i] for i in (1, 2))/2
        print('EYE', side, [round(x, 3) for x in c], round(R, 4))

def A(t):   # 4:52 AM. mother and calf hang under the surface, camera drifts in towards her head
    x = ease(t/7); cam = lerp((3.5, -1.2, -1.95), (2.35, -1.75, -1.55), x); aim = lerp((0, -.2, -1.45), (0, -.75, -1.38), x)
    S = still.start('night', 2+t, cam+V((.02*math.sin(t*.7), 0, .03*math.sin(t*.5))), aim, 38, exp=.6, res=(1920, 1080))
    swim(S, lambda u: (0, -.10*u, -1.3+.03*math.sin(u*.8)), t, .28, .1, .45); swim(S, lambda u: (.64, .20-.10*u, -1.62+.03*math.sin(u*.8+.7)), t, .42, .5, .8, .5, calf=True)
    S.rays((0, 2, 0), 12, 8, .03); snow(S, 700, .0022)
def B(t):   # the free ride: camera swims backwards with them
    v = 1.35; y = -v*t; x = ease(t/6); cam = lerp((3.7, -2.6, -2.95), (3.0, -1.55, -2.45), x)+V((0, y, .03*math.sin(t*.8)))
    S = still.start('day', 5+t, cam, V((.15, -.1+y, -2.15)), 38, res=(1920, 1080))
    swim(S, lambda u: (.05*math.sin(u*.6), -v*u, -2.05+.05*math.sin(u*.7)), t, .85, .3, tone=.86); swim(S, lambda u: (.64+.05*math.sin(u*.6), .20-v*u, -2.32+.05*math.sin(u*.7+.5)), t, 1.25, .7, 1.4, .5, calf=True, tone=.9)
    S.rays((0, -2, 0), 22, 13, .035); snow(S, 700, .0022)
def C(t):   # the shape: it slides out of the haze past the calf, who stops and backs off
    sea.LOOKS['danger']['k'] = .092
    S = still.start('danger', 3+t, V((1.55, 2.4, -2.55))+V((.0, -.10*t, .02*math.sin(t))), lerp((.25, -1.6, -2.55), (-.05, -1.4, -2.5), ease(t/6)), 34, res=(1920, 1080))
    swim(S, lambda u: (1.05-.03*u, .25-.20*u+.012*u*u, -2.85), t, .8, .4, 1.1, .5, calf=True)
    g = lambda u: V((-.8-.5*(7-u)-.05*(7-u)**2, -2.74-.3*(7-u)-.08*(7-u)**2, -2.2+.02*(7-u))); k = animals.Tiger(S, 4.0); k.pose(t*.42, 1.5); k.place(g(t), g(t+.1)-g(t)+V((.02, -.012, 0)))
    S.rays((0, -3, 0), 14, 10, .02); snow(S, 800, .0022)
LEN = {'A': 7, 'B': 6, 'C': 7}
if __name__ == '__main__':
    n, fr, out = sys.argv[1:4]; pc = int(sys.argv[4]) if len(sys.argv) > 4 else 100; spp = int(sys.argv[5]) if len(sys.argv) > 5 else 16; os.makedirs(out, exist_ok=True)
    for f in map(int, fr.split(',')):
        t0 = time.time(); globals()[n](f/FPS); sc = bpy.context.scene; sc.render.resolution_percentage = pc; sc.cycles.samples = spp; sc.cycles.seed = f; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 96
        sc.render.filepath = f'{out}/{n}_{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('done', n, f, round(time.time()-t0), flush=True)
