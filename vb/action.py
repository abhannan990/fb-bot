"""Villers-Bocage full video, chapter 6/6b action shots a_* (the morning ambush). Built inside vb/town.py (G = its globals); FX timeline keyed per frame.
Scene: the west country road (x < -70, column_road) with the column of carriers and tanks, a hedge on the north side, a barn."""
import bpy, math, random
from mathutils import Vector
import minute as M, full as F
FPS = 24
LEN = {"a_alongside": 120, "a_firefly": 120, "a_rampage": 156, "a_run": 96, "a_reverse": 120, "a_wrecks": 132, "a_barn": 108, "a_stalk": 144}
sm = M.sm

class FX:
    """explosions, muzzle bursts, spark hits and fires that grow after a hit; everything keyed by key(t)"""
    def __init__(s): s.fb = []; s.fl = []; s.sp = []; s.deb = []; s.bursts = []; s.grow = []
    def boom(s, p, t0, r=2.2, seed=1, fire=True, big=1.0):
        p = Vector(p); b = M.fireball(p + Vector((0, 0, 0.6)), r * big, seed); s.fb.append((b, t0))
        b2 = M.fireball(p + Vector((0.5, 0.3, 0.2)), r * 0.65 * big, seed + 50); s.fb.append((b2, t0 + 0.05))
        s.deb += M.debris(p + Vector((0, 0, 0.6)), int(18 * big), t0, seed + 3)
        L = M.flash_light(p + Vector((0, 0, 2.5)), (1, 0.6, 0.25)); s.fl.append((L, t0, 14000 * big, 0.12))
        if fire: s.fire(p, t0 + 0.25, seed, big)
    def fire(s, p, t0, seed, big=1.0):
        p = Vector(p); f = F_G["flames"]((p.x, p.y, max(p.z, 1.3)), 0.8 * big, 3.0 * big, seed); sk = F_G["smoke"]((p.x, p.y, max(p.z, 1.3) + 0.5), 1.4 * big, 18, 1.1, 0.03, seed)
        lt = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "POINT"][-1]; s.grow.append((f, sk, lt, t0, lt.data.energy))
    def burst(s, p, d, t0, seed=1, big=1.0):
        p = Vector(p); d = Vector(d).normalized(); side = Vector((-d.y, d.x, 0.15))
        cones = [M.burst(p, d, 2.8 * big, 0.75 * big, seed), M.burst(p + d * 0.05, side, 1.1 * big, 0.4 * big, seed + 1), M.burst(p + d * 0.05, -side + Vector((0, 0, 0.3)), 1.1 * big, 0.4 * big, seed + 2)]
        s.bursts.append((cones, t0)); L = M.flash_light(p + d * 0.8); s.fl.append((L, t0, 7000 * big ** 3, 0.06))
        sm_ = M.fireball(p + d * 1.6, 1.6 * big, seed + 9); sm_["e0"] = 6; sm_["dec"] = 0.1; sm_["d0"] = 1.2 * big; sm_["ddec"] = 1.2; s.fb.append((sm_, t0 + 0.03))
    def hit(s, p, t0, normal=(0, 0, 1), seed=1):
        s.sp += M.sparks(Vector(p), 40, t0, seed, normal=normal, speed=(6, 15), life=(0.15, 0.5)); L = M.flash_light(Vector(p) + Vector(normal) * 0.6); s.fl.append((L, t0, 5000, 0.06))
    def key(s, t):
        for o, t0 in s.fb: M.key_fireball(o, t, t0)
        for L, t0, e, d in s.fl:
            u = t - t0; L.data.energy = 0 if u < 0 else e * math.exp(-u / d); L.data.keyframe_insert("energy")
        M.key_sparks(s.sp, t); M.key_debris(s.deb, t)
        for cones, t0 in s.bursts:
            u = t - t0; k = 0 if u < 0 or u >= 3.5 / FPS else (0.75 + 0.5 * min(1, u * FPS / 2.0))
            for c in cones: c.scale = (k, k, k); c.keyframe_insert("scale")
        for f, sk, lt, t0, e in s.grow:
            u = t - t0; g = 0.01 if u < 0 else min(1.0, 0.15 + u / 0.9); f.scale = (g,) * 3; sk.scale = (0.01,) * 3 if u < 0.2 else (min(1.0, (u - 0.2) / 2.0) + 0.01,) * 3
            f.keyframe_insert("scale"); sk.keyframe_insert("scale"); lt.data.energy = 0 if u < 0 else e * g; lt.data.keyframe_insert("energy")
F_G = None

def fwd(holder):   # Sketchfab tanks here face -x at rotz 0
    r = holder.rotation_euler.z; return Vector((-math.cos(r), -math.sin(r), 0))
def gun_tip(holder, h_min=1.4):
    """muzzle of a tank model: the vertex furthest forward above h_min (the gun barrel)"""
    bpy.context.view_layer.update(); d = fwd(holder); best = None
    for o in holder.children_recursive:
        if o.type != "MESH": continue
        mw = o.matrix_world
        for v in o.data.vertices:
            p = mw @ v.co
            if p.z > h_min and (best is None or p.dot(d) > best.dot(d)): best = p
    return best, d

def hedge_row(G, y, x0, x1, seed=3, low=False):
    rng = random.Random(seed); x = x0
    while x < x1:
        for row in (-0.6, 0.0, 0.6): G["real_tree"](x + rng.uniform(-0.4, 0.4) + row, y + row + rng.uniform(-0.2, 0.2), rng.uniform(2.2, 2.8) if low else rng.uniform(3.0, 4.2)).location.z = rng.uniform(-0.9, -0.5) if low else rng.uniform(-0.4, 0.1)
        x += rng.uniform(0.9, 1.3)
    for k in range(0 if low else int((x1 - x0) / 9)): G["real_tree"](rng.uniform(x0, x1), y + rng.uniform(-0.8, 0.8), rng.uniform(10, 15))

def road_scene(G, carriers=7, x0=-90.0, gap=9.0):
    """the column halted on the country road: universal carriers / half-tracks nose to tail on the south half of the road"""
    F.column_road(G); hedge_row(G, 7.5, -200, -72, low=True); hedge_row(G, -7.5, -200, -72, seed=9, low=True)
    out = []
    for k in range(carriers):
        h = G["load_glb"]("carrier", 3.75, (x0 - gap * k, -1.4 + 0.15 * (k % 2), 0), math.pi + 0.04 * ((k * 5) % 3 - 1)); out.append(h)
    return out

def build(G, shot):
    global F_G
    F_G = G; S = bpy.context.scene; N = LEN[shot]; S.render.fps = FPS; S.frame_start = 1; S.frame_end = N
    look, cam, cam_d, load_glb, _sol = G["look"], G["cam"], G["cam_d"], G["load_glb"], G["_sol"]
    F.morning(G, elev=34, az=200, energy=6.5, bg=1.3); fx = FX(); tg = piv = tur = None; wheels = []; extra = {}
    if shot in ("a_alongside", "a_firefly", "a_rampage", "a_run", "a_wrecks", "a_barn", "a_stalk"): cars = road_scene(G, carriers=0 if shot == "a_stalk" else 7)
    if shot == "a_alongside":   # from the column: the Tiger running alongside, fifty yards away, beyond the hedge
        tg, piv, tur, wheels = M.tiger(G, (-96, 22, 0)); M.asol(M.clip("vb_radio", "vb_point"), (-101.2, 1.9, 0), math.pi - 0.5, start=-10, name="oconnor")
        rng = random.Random(4)
        for k in range(26): G["real_tree"](rng.uniform(-200, -40), rng.uniform(38, 70), rng.uniform(10, 17))
    if shot == "a_firefly":   # the Firefly is hit and burns across the road
        ff = load_glb("firefly", 6.2, (-105, 0.2, 0), math.radians(205)); fx.boom((-105, 0.2, 1.2), 0.35, 2.4, seed=4)
        fx.hit((-103.6, -0.6, 1.6), 0.32, (1, -0.3, 0.4), 5)
    if shot == "a_rampage":   # the Tiger drives alongside the column, firing again and again
        tg, piv, tur, wheels = M.tiger(G, (-80, 4.0, 0)); piv.rotation_euler.z = math.radians(-80)
        extra["shots"] = []
        for k in range(4):
            tt = 0.7 + 1.25 * k; target = cars[min(k + 1, len(cars) - 1)].location if False else Vector((-90 - 9.0 * k, -1.4, 0.9))
            extra["shots"].append((tt, target)); fx.boom(target, tt + 0.08, 2.0, seed=10 + k)
    if shot == "a_run":   # men jump from their vehicles and run for the ditches and doorways
        fx.fire((-90, -1.4, 1.2), 0.0, 21, 0.9); fx.fire((-99, -1.25, 1.2), 0.0, 22, 0.9)
        for k, (x, y, rz, cl, st) in enumerate(((-98.5, -3.2, 1.9, "vb_duckrun", 1), (-100.5, -2.6, 1.6, "vb_run2", -6), (-97.0, -4.0, 2.1, "vb_run2", -14))):
            M.asol(M.clip(cl, "vb_duckrun", "fb_sprint"), (x, y, 0), rz, start=st, name="run%d" % k)
    if shot == "a_reverse":   # a Cromwell reverses away painfully slowly, fires twice, is hit
        F.column_road(G); cr = load_glb("cromwell", 6.4, (-20, -0.3, 0), math.pi); extra["cr"] = cr
        tg, piv, tur, wheels = M.tiger(G, (30, 1.0, 0))
        tip, d = gun_tip(cr); fx.burst(tip, d, 1.1, 31); fx.burst(tip, d, 2.6, 32)
        fx.boom(Vector((-20, -0.3, 1.0)), 4.05, 2.4, seed=33)
        mz, dv = M.muzzle(tur, piv); fx.burst(mz, dv, 3.95, 34)
    if shot == "a_wrecks":   # from above: the whole road a line of burning wrecks
        for k in range(6): fx.fire((-90 - 9.0 * k, -1.4, 1.0), -3.0 - k, 40 + k, 0.9 + 0.2 * (k % 2))
        load_glb("firefly", 6.2, (-150, 0.2, 0), math.radians(205)); fx.fire((-150, 0.2, 1.5), -2.0, 49, 1.2)
    if shot in ("a_barn", "a_stalk"):   # Captain Dyas: his Cromwell hidden behind a barn; he follows the Tiger to hit its thin back
        wood = G["pbr"]("barnw", "rough_pine_door", 1.0, (0.55, 0.45, 0.38)); roof = G["pbr"]("barnr", "ceramic_roof_01", 1.0)
        G["box"]("barn", (9, 7, 5.5), (-128, -12.5, 2.75), wood); G["prism"]("barnroof", 9.4, 7.6, 2.4, (-128, -12.5, 5.5), roof) if "prism" in G else None
        dy = load_glb("cromwell", 6.4, (-128, -6.6, 0), math.radians(90) if shot == "a_barn" else 0.0); extra["dy"] = dy
        tg, piv, tur, wheels = M.tiger(G, (-118, 1.5, 0))
        if shot == "a_stalk":
            dy.rotation_euler.z = 0.0; dy.location = (-107, -0.4, 0); tg.location = (-118, 0.6, 0)
            tip, d = gun_tip(dy); fx.burst(tip + Vector((-0.6 * 1.2, 0, 0)), Vector((-1, 0.03, 0)), 1.2, 71, 0.7); fx.hit(Vector((-114.9 + -0.8 * 1.25, 0.6, 1.5)), 1.3, (1, 0, 0.3), 72)
            fx.burst(tip + Vector((-0.6 * 2.3, 0, 0)), Vector((-1, 0.02, 0)), 2.3, 73, 0.7); fx.hit(Vector((-114.9 - 0.8 * 2.35, 0.9, 1.2)), 2.4, (1, 0, 0.3), 74)
            extra["fire_back"] = 4.6
    nodes = M.fx_nodes(); lights = M.fire_lights()
    for f in range(1, N + 1):
        t = (f - 1) / FPS; S.frame_set(f); sh = Vector((0, 0, 0))
        if shot == "a_alongside":
            x = -96 - 2.6 * t; tg.location = (x, 22, 0.012 * math.sin(t * 9)); tg.keyframe_insert("location")
            for w, r in wheels: w.rotation_euler.x = (-96 - x) / r; w.keyframe_insert("rotation_euler")
            c = Vector((-103.0 - 0.9 * t, -1.6, 2.3)); look(c, Vector((x + 1.5, 22, 2.0)), 32, 5.6, (Vector((x, 22, 2)) - c).length)
        elif shot == "a_firefly":
            sh = M.shake(t, 0.35, 0.08); u = t / (N / FPS); c = Vector((-93.0 - 1.2 * u, 2.6, 2.6)) + sh; look(c, Vector((-105, -0.2, 1.8)), 34, 5.6, 12.3)
        elif shot == "a_rampage":
            x = -80 - 3.2 * t; tg.location = (x, 4.0, 0.012 * math.sin(t * 9)); tg.keyframe_insert("location")
            for w, r in wheels: w.rotation_euler.x = (-80 - x) / r; w.keyframe_insert("rotation_euler")
            rec = 0
            for tt, tgt in extra["shots"]:
                u = t - tt; rec += -0.03 * math.exp(-max(u, 0) / 0.18) * math.sin(max(u, 0) * 18) if u >= 0 else 0
                if f == 1:
                    S.frame_set(1); tg.location = (-80 - 3.2 * tt, 4.0, 0); bpy.context.view_layer.update(); mz, dv = M.muzzle(tur, piv)
                    d3 = (tgt - mz).normalized(); fx.burst(mz, d3, tt, 60 + int(tt * 10)); tg.location = (x, 4.0, 0)
            tg.rotation_euler = (rec, 0, math.radians(-90)); tg.keyframe_insert("rotation_euler")
            sh = sum((M.shake(t, tt, 0.05) for tt, _ in extra["shots"]), Vector((0, 0, 0)))
            c = Vector((x + 8.5, 5.6, 4.6)) + sh; look(c, Vector((x - 12, -1.0, 0.8)), 26, None)
        elif shot == "a_run":
            u = t / (N / FPS); c = Vector((-86.0 + 0.6 * u, -5.4, 1.7)); look(c, Vector((-98, -2.6, 1.0)), 30, 5.6, 12.5)
        elif shot == "a_reverse":
            cr = extra["cr"]; x = -20 - 0.6 * min(t, 4.05); cr.location = (x, -0.3, 0.008 * math.sin(t * 13)); cr.keyframe_insert("location")
            sh = M.shake(t, 1.1, 0.03) + M.shake(t, 2.6, 0.03) + M.shake(t, 4.05, 0.09)
            c = Vector((-9.0 - 0.3 * t, -2.8, 1.5)) + sh; look(c, Vector((x - 1.0, -0.3, 1.6)), 32, 4.0, 11)
        elif shot == "a_wrecks":
            u = sm(t / (N / FPS)); c = Vector((-70 + 0.0 * u, 16 - 4 * u, 26 - 4 * u)); look(c, Vector((-105 - 20 * u, -1, 0)), 30, None)
        elif shot == "a_barn":   # the Tiger rolls right past the hidden Cromwell
            x = -112 - 3.0 * t; tg.location = (x, 1.5, 0.012 * math.sin(t * 9)); tg.keyframe_insert("location")
            for w, r in wheels: w.rotation_euler.x = (-112 - x) / r; w.keyframe_insert("rotation_euler")
            c = Vector((-131.5, -7.5, 1.9)); look(c, Vector((-122 - 1.5 * t, 1.5, 1.6)), 32, 4.0, 10)
        elif shot == "a_stalk":   # Dyas creeps up behind the Tiger and fires at its back; the turret swings round
            dy = extra["dy"]; xd = -107 - 0.6 * min(t, 4.6); dy.location = (xd, -0.4, 0.008 * math.sin(t * 13)); dy.keyframe_insert("location")
            xt = -118 - 0.8 * min(t, 2.6); tg.location = (xt, 0.6, 0.01 * math.sin(t * 9)); tg.keyframe_insert("location")
            for w, r in wheels: w.rotation_euler.x = (-118 - xt) / r; w.keyframe_insert("rotation_euler")
            yaw = math.pi * sm((t - 2.9) / 1.5); piv.rotation_euler.z = yaw; piv.keyframe_insert("rotation_euler")
            if f == 1:
                S.frame_set(1); piv.rotation_euler.z = math.pi; tg.location = (-118 - 0.8 * 2.6, 0.6, 0); bpy.context.view_layer.update(); mz, dv = M.muzzle(tur, piv)
                fx.burst(mz, (Vector((xd - 4.6 * 0.6, -0.4, 1.8)) - mz).normalized(), extra["fire_back"], 75, 1.2); piv.rotation_euler.z = 0; tg.location = (xt, 0.6, 0)
            sh = M.shake(t, 1.2, 0.03) + M.shake(t, 2.3, 0.03) + M.shake(t, 4.6, 0.12)
            c = Vector((xd + 5.5, -2.4, 2.9)) + sh; look(c, Vector((xt + 1.0, 0.4, 1.5)), 34, 5.6, (Vector((xt, 0.6, 1.6)) - c).length)
        fx.key(t); M.key_fx(nodes, t, lights)
        cam.keyframe_insert("location"); cam.keyframe_insert("rotation_euler"); cam_d.keyframe_insert("lens")
        if cam_d.dof.use_dof: cam_d.dof.keyframe_insert("focus_distance")
    M.finish(cam, cam_d, [o for o in bpy.data.objects])
