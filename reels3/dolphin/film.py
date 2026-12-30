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
def swim(S, path, t, beat, ph=0, amp=1.4, scale=1, roll=0, extra=None, heave=.018, face=None, **k):
    """swim along path(t); the body pitches and rises a little against each tail beat, turns lean into the curve"""
    p, q = V(path(t)), V(path(t+.12)); w = 2*math.pi*(t*beat+ph); d = animals.Dolphin(S, **k); ex = dict(extra or {})
    a, b = V(path(t+.35))-q, q-p; turn = math.atan2(b.x*a.y-b.y*a.x, b.x*a.x+b.y*a.y) if b.length > 1e-5 else 0
    d.pose(t*beat+ph, amp, ex); dr = (q-p).normalized() if b.length > 1e-5 else V((0, -1, 0)); dr.z += .035*math.cos(w)*amp
    if face: dr = V(face); dr.z += .035*math.cos(w)*amp; turn = 0   # hovering: look this way, whatever the drift does
    return d.place(p+V((0, 0, heave*math.sin(w)*scale*amp)), dr, roll-math.degrees(turn)*.9, scale)
def lids(S, d, left, right, col='46525b'):
    """eyelids: 0 open .. 1 shut. a half shell over each eyeball that rolls down from above"""
    e = next(o for o in d.mesh if any('Eye' in m.name for m in o.data.materials)); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ev = e.evaluated_get(dg); P = [ev.matrix_world @ v.co for v in ev.data.vertices]; inv = d.root.matrix_world.inverted(); Q = [inv @ p for p in P]
    m = bpy.data.materials.new('lid'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = sea.rgb(col); p.inputs['Roughness'].default_value = .38; S.wrap(m)
    for side, k in ((1, left), (-1, right)):
        if k <= .01: continue
        L = [q for q in Q if q.x*side > 0]; lo = V([min(q[i] for q in L) for i in range(3)]); hi = V([max(q[i] for q in L) for i in range(3)]); c = (lo+hi)/2; r = (hi-lo)/2*1.09; n, h = 24, 16; Vv, F = [], []; a0 = math.radians(92-k*118)   # front edge of the lid: 92 deg = tucked above, -26 = shut
        for i in range(h+1):
            a = a0+(math.radians(150)-a0)*i/h
            for j in range(n+1):
                b = math.pi*j/n; Vv.append(c+V((side*math.sin(b)*math.cos(a)*r.x, -math.cos(b)*r.y, math.sin(b)*math.sin(a)*r.z)))
        for i in range(h):
            for j in range(n): F.append((i*(n+1)+j, i*(n+1)+j+1, (i+1)*(n+1)+j+1, (i+1)*(n+1)+j))
        me = bpy.data.meshes.new('lid'); me.from_pydata(Vv, [], F); me.materials.append(m); o = bpy.data.objects.new('lid', me); bpy.context.collection.objects.link(o); o.matrix_world = d.root.matrix_world
        for q in me.polygons: q.use_smooth = True
        t = o.modifiers.new('s', 'SOLIDIFY'); t.thickness = .0016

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
def talkdata():
    import json; return json.load(open(os.path.join(HERE, 'talk.json')))
def T(t):   # 4:52 AM, the wake-up talk. cuts and jaw movement come from talk.json (made from the recorded voices)
    J = talkdata(); C = J['cuts']; i = max(k for k, c in enumerate(C) if t >= c[0]-1e-6); a, n = C[i][0], C[i][1]; b = C[i+1][0] if i+1 < len(C) else J['len']; x = ease((t-a)/(b-a)); lin = (t-a)/(b-a)
    f = min(int(round(t*FPS)), len(J['jaw']['echo'])-1); je, jp = J['jaw']['echo'][f], J['jaw']['pip'][f]; up = ease((t-J['up'])/3.2); u = max(0, t-J['up'])
    sea.UP[:] = [.2, .5, .2] if n == 'rise' else [1, 1, 0]
    sea.LOOKS['night'].update(sun=2.5, amb=.8, k=.040)
    E = lambda q: V((.02*math.sin(q*.5), -.06*q-.55*max(0, q-J['up'])**1.35*.5, -1.95+.03*math.sin(q*.8)+.42*max(0, q-J['up'])**1.2*.55)); P = lambda q: E(q-.25)+V((.80+.03*math.sin(q*.7), -.30, -.20+.02*math.sin(q*1.3)))
    e, p = E(t), P(t); eye, peye = e+V((.10, -.97, -.13)), p+V((.05, -.52, -.07))
    cam, aim, lens = {'two': (e+lerp((3.3, -2.3, -.15), (2.75, -2.15, -.10), x), e+V((.45, -.62, -.14)), 40), 'echo': (eye+lerp((1.18, -.66, .04), (1.02, -.62, .03), x), eye+V((0, -.03, -.005)), 40), 'pip': (peye+lerp((.98, -.62, .05), (.86, -.58, .04), x), peye+V((0, .01, .0)), 40),
        'echo2': (eye+lerp((.72, -.62, .05), (.62, -.52, .04), x), eye+V((0, -.06, .0)), 42), 'front': (e+lerp((.75, -3.1, -.25), (.62, -2.75, -.22), x), e+V((.36, -.8, -.17)), 38), 'rise': (E(J['up'])+V((2.9, -2.4, -1.15)), lerp(E(t)+V((.4, -.6, -.1)), E(t)+V((.4, -.8, .1)), x), 30)}[n]
    S = still.start('night', 2+t, cam+V((.012*math.sin(t*.9), 0, .014*math.sin(t*.7))), aim, lens, exp=.75, res=(1920, 1080), fstop=2.4 if n in ('echo', 'pip', 'echo2') else None, focus=((peye if n == 'pip' else eye)-cam).length)
    nod = lambda j: 1.0*j   # the head works a little with every word
    m = swim(S, E, t, .28, .1, .32+.6*up, face=(.03*math.sin(t*.4), -1, .02+.62*up), extra={'jaw': (-je, 0, 0), 'spine.003': (nod(je)*.25, 0, 0)}); c = swim(S, P, t, .5, .5, .5+.6*up, .5, face=(-.16+.05*math.sin(t*.9)+.1*up, -1, .10+.52*up), extra={'jaw': (-jp*1.15, 0, 0), 'spine.003': (nod(jp)*.3, 0, 0)}, calf=True)
    bl = lambda ts, w=.16: max([0]+[1-abs(t-q)/w for q in ts if abs(t-q) < w]); lids(S, m, max(.42*(1-ease((t-J['wake'])/1.0)), bl(J['blinkE'])), 1-ease((t-J['up']+1.0)/.9)); w = ease((t-J['pipwake'])/.7); lids(S, c, max(1-w, bl(J['blinkP'])), max(1-w, bl(J['blinkP'])), '55626b')
    S.rays((0, -1, 0), 16, 9, .03); snow(S, 700, .0018)
LEN = {'A': 7, 'B': 6, 'C': 7}
if __name__ == '__main__':
    n, fr, out = sys.argv[1:4]; pc = int(sys.argv[4]) if len(sys.argv) > 4 else 100; spp = int(sys.argv[5]) if len(sys.argv) > 5 else 16; os.makedirs(out, exist_ok=True)
    for f in map(int, fr.split(',')):
        t0 = time.time(); globals()[n](f/FPS); sc = bpy.context.scene; sc.render.resolution_percentage = pc; sc.cycles.samples = spp; sc.cycles.seed = f; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 96
        sc.render.filepath = f'{out}/{n}_{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('done', n, f, round(time.time()-t0), flush=True)
