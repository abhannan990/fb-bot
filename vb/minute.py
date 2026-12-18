import os
"""Villers-Bocage 1-minute story: 3D shots (each its own local frame range 1..N at 24 fps, every value keyframed).
Shots: m_street m_crew m_cafe m_pan m_hill m_hill2 m_fire m_hit m_bounce. Built inside vb/town.py (G = its globals)."""
import bpy, math, random
from mathutils import Vector
import t10
FPS = 24
LEN = {"m_street": 82, "m_crew": 58, "m_cafe": 127, "m_pan": 108, "m_hill": 77, "m_hill2": 77, "m_fire": 65, "m_hit": 86, "m_bounce": 98, "m_sight": 48}
H = 40.0; TX, TY = 176.0, 6.0
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def hz0(x, y):
    return H * sm((x - 100) / 130) + 1.6 * math.sin(x * 0.07 + 1.3) * math.sin(y * 0.09) * sm((x - 105) / 40)
def hz(x, y):   # hill height east of town, with a flat terrace where the Tiger waits
    w = sm((math.hypot(x - TX, y - TY) - 6) / 6); return hz0(x, y) * w + hz0(TX, TY) * (1 - w)

# ---------- scenery ----------
def hill(G):
    import bmesh
    bm = bmesh.new(); nx, ny = 120, 110; x0, x1, y0, y1 = 98, 340, -130, 130; V = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; y = y0 + (y1 - y0) * j / ny; V.append(bm.verts.new((x, y, hz(x, y) + 0.03)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; bm.faces.new((V[a], V[a + 1], V[a + nx + 2], V[a + nx + 1]))
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new("hill"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("hill", me); bpy.context.collection.objects.link(o)
    hg = G["pbr"]("hillgrass", "leafy_grass", 1.2, (0.42, 0.56, 0.3)); o.data.materials.append(hg)
    gr = bpy.data.objects.get("ground")
    if gr: gr.data.materials.clear(); gr.data.materials.append(hg)
    random.seed(31)
    for k in range(70):   # woods on the slope, with a clearing round the Tiger at (176, 6)
        x = random.uniform(118, 300); y = random.uniform(-90, 90)
        if (x - 176) ** 2 + (y - 6) ** 2 < 9 ** 2 or (x < 176 and abs(y - 6) < 9): continue   # clearing + view corridor down to the town
        e = G["real_tree"](x, y, random.uniform(11, 17)); e.location.z = hz(x, y) - 0.3
    for k in range(160):   # bushes and young trees break up the bare slope
        x = random.uniform(112, 260); y = random.uniform(-70, 70)
        if (x - 176) ** 2 + (y - 6) ** 2 < 8 ** 2 or (x < 172 and abs(y - 6) < 4): continue
        e = G["real_tree"](x, y, random.uniform(2.2, 5.0)); e.location.z = hz(x, y) - 0.4
    for o in [o for o in bpy.data.objects if o.name.startswith("treeinst") and 68 < o.location.x < 130 and abs(o.location.y) < 32]: bpy.data.objects.remove(o)   # town trees that hid the hill
    for (x, y) in ((168, 16), (171, -5), (184, 15), (186, -4)):   # trees framing the Tiger
        e = G["real_tree"](x, y, random.uniform(12, 15)); e.location.z = hz(x, y) - 0.3
    return o

def tiger(G, loc, rotz=math.radians(-90), slope=True):
    tg = G["load_glb"]("tiger1_miron", 6.3, loc, rotz); bpy.context.view_layer.update(); root = tg.children[0]
    tur = next(o for o in bpy.data.objects if o.name.startswith("Object471_turret"))
    piv = bpy.data.objects.new("turret_pivot", None); bpy.context.collection.objects.link(piv); piv.parent = root; piv.location = (0.015, 0.03, 2.0)
    bpy.context.view_layer.update(); mw = tur.matrix_world.copy(); tur.parent = piv; tur.matrix_world = mw
    wheels = t10.split_wheels(root)
    return tg, piv, tur, wheels

def muzzle(tur, piv):
    bpy.context.view_layer.update(); mw = tur.matrix_world; pw = piv.matrix_world.translation
    far = max((mw @ v.co for v in tur.data.vertices), key=lambda p: (p - pw).length); d = (far - pw); d.z = 0
    if os.environ.get("MZDBG"):
        print("MZ", far, d, pw)
        for o in bpy.data.objects:
            if o.type == "MESH" and o.name.startswith("Object"):
                ps = [o.matrix_world @ Vector(c) for c in o.bound_box]; print("OB", o.name, min(p.x for p in ps), max(p.x for p in ps), min(p.z for p in ps), max(p.z for p in ps), o.parent.name if o.parent else None)
    return far, d.normalized()

def emis(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    N.remove(N["Principled BSDF"]); e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*col, 1); e.inputs["Strength"].default_value = strength
    L.new(e.outputs[0], N["Material Output"].inputs["Surface"]); return m, e

def burst(base, d, length, rad, seed, name="burst"):
    """muzzle flame tongue: cone along d with an emissive, noise-cut (spiky) surface; scale (0,0,0) = hidden"""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=rad * 0.18, radius2=rad, depth=length)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, length / 2)); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = base; o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()
    m = bpy.data.materials.new(name + "m"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.remove(N["Principled BSDF"])
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (3.0, 3.0, 0.6); mp.inputs["Location"].default_value = (seed, seed * 1.3, 0)
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 6; nz.inputs["Distortion"].default_value = 1.2; L.new(mp.outputs[0], nz.inputs["Vector"])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    fz = N.new("ShaderNodeMapRange"); L.new(sep.outputs[2], fz.inputs[0]); fz.inputs[1].default_value = 0; fz.inputs[2].default_value = length; fz.inputs[3].default_value = 0.3; fz.inputs[4].default_value = -0.5
    ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; L.new(nz.outputs["Fac"], ad.inputs[0]); L.new(fz.outputs[0], ad.inputs[1])
    th = N.new("ShaderNodeMapRange"); th.clamp = True; L.new(ad.outputs[0], th.inputs[0]); th.inputs[1].default_value = 0.5; th.inputs[2].default_value = 0.6
    cr = N.new("ShaderNodeValToRGB"); L.new(th.outputs[0], cr.inputs[0]); E_ = cr.color_ramp.elements
    E_[0].position = 0.0; E_[0].color = (1.0, 0.25, 0.02, 1); E_[1].position = 1.0; E_[1].color = (1.0, 0.92, 0.65, 1); E_.new(0.5).color = (1.0, 0.55, 0.1, 1)
    em = N.new("ShaderNodeEmission"); L.new(cr.outputs[0], em.inputs["Color"]); em.inputs["Strength"].default_value = 3.5; em.name = "bem"
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(th.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs["Surface"]); me.materials.append(m); o.scale = (0, 0, 0); return o

SPARK = None
def sparks(origin, n, t0, seed, normal=(0, 0, 1), speed=(6, 14), life=(0.2, 0.55), spread=1.0):
    """list of (obj, path) spark streaks; keyed later by key_sparks(t)"""
    global SPARK
    if SPARK is None: SPARK = emis("spark", (1.0, 0.38, 0.08), 9)[0]
    rng = random.Random(seed); out = []
    me = bpy.data.meshes.new("sp"); import bmesh; bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=5, radius1=0.008, radius2=0.003, depth=0.12); bm.to_mesh(me); bm.free(); me.materials.append(SPARK)
    nv = Vector(normal).normalized()
    for k in range(n):
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized() * spread + nv
        d.normalize(); v = d * rng.uniform(*speed); o = bpy.data.objects.new("spark", me); bpy.context.collection.objects.link(o)
        out.append((o, Vector(origin), v, t0 + rng.uniform(0, 0.03), rng.uniform(*life)))
    return out

def key_sparks(S, t):
    for o, p0, v, ts, lf in S:
        u = t - ts
        if 0 <= u <= lf:
            p = p0 + v * u + Vector((0, 0, -4.9 * u * u)); vel = v + Vector((0, 0, -9.8 * u))
            o.location = p; o.rotation_euler = vel.to_track_quat("Z", "Y").to_euler(); s = 1 - 0.6 * u / lf; o.scale = (s, s, 1 + 0.04 * vel.length)
        else: o.location = p0; o.scale = (0, 0, 0)
        o.keyframe_insert("location"); o.keyframe_insert("rotation_euler"); o.keyframe_insert("scale")

def flash_light(loc, col=(1, 0.75, 0.45)):
    bpy.ops.object.light_add(type="POINT", location=loc); L = bpy.context.object; L.data.color = col; L.data.shadow_soft_size = 0.6; L.data.energy = 0; return L

def fireball(loc, r, seed):
    """expanding emissive/smoky volume sphere; keyed by key_fireball"""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=loc); o = bpy.context.object
    m = bpy.data.materials.new("fire_ball%d" % seed); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    N.remove(N["Principled BSDF"]); vol = N.new("ShaderNodeVolumePrincipled"); L.new(vol.outputs[0], N["Material Output"].inputs["Volume"])
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.2; nz.inputs["Detail"].default_value = 6; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L.new(tc.outputs["Object"], ln.inputs[0])
    fo = N.new("ShaderNodeMapRange"); L.new(ln.outputs["Value"], fo.inputs[0]); fo.inputs[1].default_value = 0.3; fo.inputs[2].default_value = 1.0; fo.inputs[3].default_value = 0.35; fo.inputs[4].default_value = -0.4
    ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; L.new(nz.outputs["Fac"], ad.inputs[0]); L.new(fo.outputs[0], ad.inputs[1])
    th = N.new("ShaderNodeMapRange"); L.new(ad.outputs[0], th.inputs[0]); th.inputs[1].default_value = 0.45; th.inputs[2].default_value = 0.8; th.clamp = True
    em = N.new("ShaderNodeMath"); em.operation = "MULTIPLY"; em.name = "emk"; L.new(th.outputs[0], em.inputs[0]); em.inputs[1].default_value = 30; L.new(em.outputs[0], vol.inputs["Emission Strength"])
    dn = N.new("ShaderNodeMath"); dn.operation = "MULTIPLY"; dn.name = "dnk"; L.new(th.outputs[0], dn.inputs[0]); dn.inputs[1].default_value = 3; L.new(dn.outputs[0], vol.inputs["Density"])
    vol.inputs["Color"].default_value = (0.03, 0.028, 0.026, 1)
    cr = N.new("ShaderNodeValToRGB"); L.new(th.outputs[0], cr.inputs[0]); E_ = cr.color_ramp.elements
    E_[0].position = 0.0; E_[0].color = (0.9, 0.12, 0.01, 1); E_[1].position = 1.0; E_[1].color = (1.0, 0.82, 0.45, 1); E_.new(0.5).color = (1.0, 0.42, 0.06, 1)
    L.new(cr.outputs[0], vol.inputs["Emission Color"]); vol.inputs["Absorption Color"].default_value = (0.0, 0.0, 0.0, 1)
    o.data.materials.append(m); o.scale = (0.01,) * 3; o["r"] = r; return o

def debris(origin, n, t0, seed, up=(0, 0, 1)):
    """dark chunks thrown out of an explosion (keyed like sparks, but tumbling and slower)"""
    rng = random.Random(seed); out = []; m = bpy.data.materials.new("debris"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.03, 0.028, 0.025, 1)
    for k in range(n):
        bpy.ops.mesh.primitive_cube_add(size=1, location=origin); o = bpy.context.object; o.data.materials.append(m)
        sz = rng.uniform(0.04, 0.16); o["sz"] = (sz, sz * rng.uniform(0.4, 1.2), sz * rng.uniform(0.2, 0.8))
        d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), abs(rng.gauss(0, 1)) + 0.6)).normalized() + Vector(up) * 0.5
        out.append((o, Vector(origin), d.normalized() * rng.uniform(5, 13), t0, rng.uniform(1.0, 1.8), Vector((rng.uniform(-14, 14), rng.uniform(-14, 14), rng.uniform(-14, 14)))))
    return out

def key_debris(D, t):
    for o, p0, v, ts, lf, w in D:
        u = t - ts
        if 0 <= u <= lf:
            p = p0 + v * u + Vector((0, 0, -4.9 * u * u)); p.z = max(p.z, 0.05); o.location = p; o.rotation_euler = (w.x * u, w.y * u, w.z * u); o.scale = o["sz"]
        else: o.location = p0; o.scale = (0, 0, 0)
        o.keyframe_insert("location"); o.keyframe_insert("rotation_euler"); o.keyframe_insert("scale")

def key_fireball(o, t, t0):
    u = t - t0; m = o.active_material; N = m.node_tree.nodes; r = o["r"]
    if u < 0: s = 0.01; e = 0; d = 0
    else: s = r * (0.3 + 0.7 * (1 - math.exp(-u / 0.16))) * (1 + 0.35 * u); e = o.get("e0", 22) * math.exp(-u / o.get("dec", 0.11)); d = o.get("d0", 2.2) * min(1, u / 0.08) * math.exp(-u / o.get("ddec", 1.3))
    o.scale = (s, s, s * 1.1); o.location.z = o.get("z0", o.location.z) + 0.6 * max(u, 0); o["z0"] = o.get("z0", o.location.z)
    N["emk"].inputs[1].default_value = e; N["dnk"].inputs[1].default_value = d
    o.keyframe_insert("scale"); o.keyframe_insert("location"); N["emk"].inputs[1].keyframe_insert("default_value"); N["dnk"].inputs[1].keyframe_insert("default_value")

def fx_nodes():
    out = []
    for m in bpy.data.materials:
        if m.name.startswith(("smoke", "fire", "dust")) and not m.name.startswith("fire_ball") and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "TEX_NOISE": n.noise_dimensions = "4D"; out.append((m.name, n))
                if n.type == "MAPPING": out.append((m.name, n))
    return out

def key_fx(nodes, t, lights=()):
    for name, n in nodes:
        fire = name.startswith("fire")
        if n.type == "TEX_NOISE": n.inputs["W"].default_value = t * (1.4 if fire else 0.12); n.inputs["W"].keyframe_insert("default_value")
        else:
            loc = list(n.inputs["Location"].default_value)
            if "z0" not in n: n["z0"] = loc[2]
            loc[2] = n["z0"] - t * (2.6 if fire else 0.55 if name.startswith("smoke") else 0.0)
            n.inputs["Location"].default_value = loc; n.inputs["Location"].keyframe_insert("default_value")
    for i, L in enumerate(lights):
        L.data.energy = L["e0"] * (0.78 + 0.14 * math.sin(t * 17 + i) + 0.08 * math.sin(t * 41 + 2 * i)); L.data.keyframe_insert("energy")

def fire_lights():
    out = []
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.data.type == "POINT" and o.data.energy > 0 and "e0" not in o: o["e0"] = o.data.energy; out.append(o)
    return out

def burning(G, loc, rotz, seed, big=True):
    G["load_glb"]("cromwell", 6.4, loc, rotz)
    if big: G["flames"]((loc[0] - 0.6, loc[1] - 0.2, 1.7), 0.8, 3.2, seed); G["smoke"]((loc[0] - 0.6, loc[1] - 0.2, 2.2), 1.5, 20, 1.2, 0.03, seed)
    else: G["smoke"]((loc[0], loc[1], 1.6), 1.1, 16, 0.8, 0.05, seed)

def shake(t, t0, amp):
    u = t - t0
    if u < 0: return Vector((0, 0, 0))
    a = amp * math.exp(-u / 0.25); return Vector((a * math.sin(u * 71), a * 0.6 * math.sin(u * 53 + 1), a * math.sin(u * 61 + 2)))

def finish(cam, cam_d, objs):
    for idb in objs:
        ad = getattr(idb, "animation_data", None)
        if ad and ad.action:
            for fc in t10.fcurves(ad.action):
                for k in fc.keyframe_points: k.interpolation = "LINEAR"

def asol(clip, loc, rotz, start=1, speed=1.0, frm=None, name="sol"):
    """animated soldier; rotz as for the static soldier (mesh faces -y at 0)"""
    import soldier
    rifle = "hand" if clip in ("fb_sprint", "walk_in", "vb_duckrun", "vb_dive", "scared", "st_duck", "sneak", "vb_climbdown") else "back"
    try: return soldier.make({}, clip, loc, rotz - math.pi / 2, start=start, speed=speed, frm=frm, name=name, rifle=rifle)
    except FileNotFoundError: return None
def clip(*names):
    import soldier
    for n in names:
        try: soldier.bvh_path(n); return n
        except FileNotFoundError: pass

# ---------- shots ----------
def build(G, shot):
    S = bpy.context.scene; N = LEN[shot]; S.render.fps = FPS; S.frame_start = 1; S.frame_end = N
    look, cam, cam_d, load_glb, _sol = G["look"], G["cam"], G["cam_d"], G["load_glb"], G["_sol"]
    anim = []; sp = []; fb = []; flashes = []; deb = []; tg = piv = tur = None; wheels = []; x_of = None
    if shot in ("m_pan", "m_hill", "m_hill2"): hill(G)
    if shot == "m_crew":   # medium shot: crewman by his Cromwell (as the approved still)
        load_glb("cromwell", 6.4, (4, -1.0, 0), math.radians(-20)); load_glb("cromwell", 6.4, (15, -1.0, 0), 0); load_glb("cromwell", 6.4, (24.5, -1.0, 0), 0)
        _sol((0.9, 0.9, 0), -2.2)
        bpy.ops.object.light_add(type="AREA", location=(-2.0, 2.6, 2.2)); al = bpy.context.object; al.data.size = 3; al.data.energy = 260; al.data.color = (1, 0.92, 0.82)
        al.rotation_euler = (Vector((0.9, 0.9, 1.6)) - al.location).to_track_quat("-Z", "Y").to_euler()
    if shot in ("m_street", "m_cafe", "m_pan"):   # the column parked, crews out
        for xx, yy, rz in ((4, -1.0, 0), (13.5, -1.0, 0), (23, -1.0, 0), (32.5, -1.0, 0.05), (42, -1.1, -0.04), (51.5, -1.0, 0)): load_glb("cromwell", 6.4, (xx, yy, 0), rz)
        CL = [clip("explain"), clip("br_shrug"), clip("vb_smoke", "ch_ask"), clip("vb_point", "fb_point"), clip("ck_drink"), clip("bw_look")]
        for k, (sx, sy, rz) in enumerate((((0.6, -2.7, 1.9), (2.4, -3.0, -2.3)) if shot != "m_cafe" else ()) + ((10.5, -2.8, 1.4), (17.5, 1.1, 3.3), (27, -3.1, 1.2), (36.5, 1.2, 2.9))):
            if k < 4: asol(CL[k % len(CL)], (sx, sy, 0.08 if abs(sy) > 2.5 else 0), rz, start=1 - 13 * k, name="st%d" % k)
            else: _sol((sx, sy, 0.08 if abs(sy) > 2.5 else 0), rz)
    if shot == "m_cafe":
        for k, ((sx, sy, rz), cn) in enumerate(zip(((7.6, -3.5, 2.6), (8.7, -3.2, -0.5), (10.2, -3.55, 1.7)), (clip("ck_drink"), clip("explain"), clip("vb_smoke", "br_shrug")))):
            asol(cn, (sx, sy, 0.08), rz, start=1 - 17 * k, name="cafe%d" % k)
    if shot in ("m_hill", "m_hill2"):
        z = hz(TX, TY); tg, piv, tur, wheels = tiger(G, (TX, TY, z)); pass
        G["smoke"]((40, 0, 0), 6, 18, 0.12, 0.35, 21)   # morning haze over the town
    if shot in ("m_fire", "m_bounce"):
        tg, piv, tur, wheels = tiger(G, (34, 1.0, 0))
    if shot == "m_sight":   # Wittmann's view through the gunsight: telephoto down the street onto a Cromwell
        load_glb("cromwell", 6.4, (20, -2.5, 0), math.radians(200)); burning(G, (6, -2.2, 0), math.radians(172), 6, big=False)
        for (sx, sy, rz) in ((17.2, -4.2, 1.2), (18.4, -4.4, 2.0)): _sol((sx, sy, 0.08), rz)
    if shot == "m_fire":
        load_glb("cromwell", 6.4, (20, -2.5, 0), math.radians(200)); burning(G, (6, -2.2, 0), math.radians(172), 6, big=False)
    if shot == "m_hit":
        load_glb("cromwell", 6.4, (20, -2.5, 0), math.radians(200)); burning(G, (6, -2.2, 0), math.radians(172), 6, big=False)
        fl = G["flames"]((19.4, -2.7, 1.7), 0.8, 3.2, 2); smk = G["smoke"]((19.4, -2.7, 2.2), 1.5, 20, 1.2, 0.03, 2)
        flg = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "POINT"][-1]
        HIT = Vector((22.6, -2.2, 1.25)); sp = sparks(HIT, 45, 0.35, 5, normal=(1, 0.2, 0.4), speed=(5, 13)); f1 = flash_light(HIT + Vector((0.6, 0, 0.3)))
        ball = fireball((19.6, -2.6, 2.4), 2.4, 1); fb.append((ball, 0.48)); flashes.append((f1, 0.35, 9000))
        b2 = fireball((20.4, -2.1, 1.8), 1.5, 7); fb.append((b2, 0.52)); deb = debris(Vector((19.8, -2.5, 2.0)), 26, 0.48, 3)
        asol(clip("vb_duckrun", "scared"), (15.0, 1.7, 0), 1.27, start=2, name="panic1")
        f2 = flash_light((19.6, -2.6, 3.0), (1, 0.55, 0.2)); flashes.append((f2, 0.48, 7000))
    if shot == "m_bounce":
        burning(G, (20, -2.5, 0), math.radians(200), 2); burning(G, (6, -2.2, 0), math.radians(172), 6, big=False)
    if shot in ("m_bounce",): dust = t10.dust_trail()
    lights = fire_lights(); nodes = fx_nodes()
    hits = []
    for f in range(1, N + 1):
        t = (f - 1) / FPS; S.frame_set(f); sh = Vector((0, 0, 0))
        if shot == "m_street":
            c = Vector((-7 + 0.55 * t, 1.6 - 0.05 * t, 1.65)); look(c, (12 + 0.4 * t, -1.0, 1.4), 40, 2.8, 12)
        elif shot == "m_crew":
            u = t / 2.4; c = Vector((-2.6 + 0.35 * u, 3.0 - 0.3 * u, 1.55 + 0.02 * math.sin(t * 2))); look(c, (1.0, 0.6, 1.5), 65 + 6 * u, 2.0, (Vector((0.9, 0.9, 1.5)) - c).length)
        elif shot == "m_cafe":
            u = t / 5.3; c = Vector((-1.6 + 0.9 * u, -3.0, 1.5)); look(c, (9.2 + 0.4 * u, -3.75, 1.75), 35, 2.8, (Vector((8.6, -3.4, 1.3)) - c).length)
        elif shot == "m_pan":
            u = sm((t - 0.7) / 3.4); a = Vector((20, 0.0, 1.6)); b = Vector((TX, TY, hz(TX, TY) + 6)); tgt = a.lerp(b, u)
            c = Vector((-2.0, 0.6, 1.7 + 0.4 * u)); look(c, tgt, 35 + 20 * u, None)
        elif shot == "m_hill":
            z = hz(176, 6); u = t / 3.2; cx, cy = 176 + 10 - 2.0 * u, 6 + 2.0 - 0.3 * u; cz = max(z + 4.4 - 0.4 * u, hz(cx, cy) + 2.4); c = Vector((cx, cy, cz)); look(c, (176 - 40, 3, cz - 15.5), 35, 5.6, (Vector((176, 6, z + 2)) - c).length)
        elif shot == "m_hill2":
            z = hz(176, 6); u = t / 3.2; c = Vector((176 - 8.5 + 1.0 * u, 6 - 3.6 + 0.4 * u, z + 0.9)); tgtv = Vector((176, 6, z + 2.4)); look(c, tgtv, 40, 3.5, (tgtv - c).length)
            yaw = math.radians(38) * (1 - sm((t - 0.5) / 2.2)); piv.rotation_euler = (0, 0, yaw); piv.keyframe_insert("rotation_euler")
        elif shot == "m_fire":
            T0 = 0.75
            if f == 1:
                mz, dv = muzzle(tur, piv); MZ = mz
                fm, fe = emis("muzzle", (1.0, 0.55, 0.2), 0)
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=mz + dv * 1.1); ms = bpy.context.object; ms.scale = (2.2, 0.75, 0.75); ms.rotation_euler.z = math.atan2(dv.y, dv.x); ms.data.materials.append(fm)
                side = []   # muzzle blast = volumes only (solid emissive shapes read as cartoon blobs); the Tiger's muzzle brake throws flame sideways
                for k, (off, rr, e0) in enumerate(((dv * 0.8, 0.9, 26), (dv * 2.0, 1.2, 18), (dv * 0.1 + Vector((-dv.y, dv.x, 0)) * 0.55, 0.5, 24), (dv * 0.1 + Vector((dv.y, -dv.x, 0)) * 0.55, 0.5, 24))):
                    v = fireball(mz + off, rr, 30 + k); v["e0"] = e0; v["dec"] = 0.045; v["d0"] = 1.2; v["ddec"] = 0.6; fb.append((v, T0))
                burs = [burst(mz, dv, 2.8, 0.75, 1), burst(mz + dv * 0.05, Vector((-dv.y, dv.x, 0.15)), 1.1, 0.4, 2), burst(mz + dv * 0.05, Vector((dv.y, -dv.x, 0.15)), 1.1, 0.4, 3)]
                fl3 = flash_light(mz + dv * 0.8); flashes.append((fl3, T0, 7000)); mb = fireball(mz + dv * 1.6, 1.6, 11); mb["e0"] = 6; mb["dec"] = 0.1; mb["d0"] = 2.4; mb["ddec"] = 1.2; fb.append((mb, T0 + 0.03))
                deb = debris(Vector((mz.x + dv.x * 2.5, mz.y, 0.1)), 14, T0, 12)  # ground grit kicked up by the blast
                ring = G["smoke"]((mz.x + dv.x * 1.6, mz.y, mz.z - 0.8), 0.45, 1.6, 0.35, 0.5, 17); ring.scale = (0.01,) * 3
                sp = sparks(mz + dv * 0.3, 25, T0, 9, normal=dv, speed=(8, 20), life=(0.08, 0.25), spread=0.5)
            on = 0 <= t - T0 < 3.5 / FPS; fe.inputs["Strength"].default_value = 40 if on else 0; fe.inputs["Strength"].keyframe_insert("default_value"); ms.scale = (0, 0, 0); ms.keyframe_insert("scale")
            uu = t - T0
            for bi, bo in enumerate(burs):
                k_ = 0 if uu < 0 or uu >= 3.5 / FPS else (0.75 + 0.5 * min(1, uu * FPS / 2.0))
                bo.scale = (k_, k_, k_); bo.keyframe_insert("scale")
            u = t - T0; ring.scale = (0.0,) * 3 if True else (1 + 1.0 * min(u, 1.2), 1 + 1.0 * min(u, 1.2), 1 + 0.6 * min(u, 1.2)); ring.location.x = mz.x + dv.x * (1.6 + 1.5 * max(u, 0)); ring.keyframe_insert("scale"); ring.keyframe_insert("location")
            rec = -0.035 * math.exp(-max(u, 0) / 0.18) * math.sin(max(u, 0) * 18) if u >= 0 else 0
            tg.rotation_euler = (0, rec, math.radians(-90)); tg.keyframe_insert("rotation_euler")
            sh = shake(t, T0, 0.05)
            if os.environ.get("FIRECAM") == "side": c = Vector((26.5, 3.7, 2.5)) + sh; look(c, (30.2, 0.6, 1.8), 20, 4.0, 5.0)
            else: c = Vector((24.8, 3.3, 0.95)) + sh; look(c, (31.5, 0.7, 2.0), 32, 4.0, 8)
        elif shot == "m_sight":
            u = sm(t / 1.25); tgt = Vector((17.5, 0.3, 1.9)).lerp(Vector((20.3, -2.45, 1.35)), u)
            sw = Vector((0, 0.03 * math.sin(t * 3.1), 0.02 * math.sin(t * 4.3))) * (1 - u)
            sh = shake(t, 1.5, 0.05); c = Vector((31.0, 1.35, 2.15)) + sh; look(c, tgt + sw + sh * 4, 95, None)
        elif shot == "m_hit":
            sh = shake(t, 0.35, 0.06) + shake(t, 0.48, 0.04); c = Vector((9.0 + 0.25 * t, 2.2, 1.3)) + sh; look(c, (20, -2.4, 1.8), 40, 4.0, 11.5)
            u = t - 0.55; s = 0.01 if u < 0 else min(1, u / 1.0)
            fl.scale = (max(s, 0.01),) * 3; smk.scale = (max(min(1, (t - 0.6) / 2.0), 0.01),) * 3 if t > 0.6 else (0.01,) * 3
            fl.keyframe_insert("scale"); smk.keyframe_insert("scale"); flg.data.energy = 2500 * s; flg.data.keyframe_insert("energy")
        elif shot == "m_bounce":
            x = 37.0 - 1.6 * t; tg.location = (x, 1.0, 0.01 * math.sin(t * 9)); tg.keyframe_insert("location")
            for w, r in wheels: w.rotation_euler.x = (37.0 - x) / r; w.keyframe_insert("rotation_euler")
            dust["tx"].outputs[0].default_value = x; dust["tx"].outputs[0].keyframe_insert("default_value")
            if f == 1:
                for k, (th, dy, dz) in enumerate(((0.55, -0.5, 1.25), (1.75, 0.4, 2.15), (2.95, 0.9, 1.0))):
                    xh = 37.0 - 1.6 * th - 3.12; P = Vector((xh, 1.0 + dy, dz))
                    hits.append((th, P)); sp += sparks(P, 40, th, 40 + k, normal=(-1, 0.3, 0.6), speed=(6, 15), life=(0.15, 0.5))
                    L = flash_light(P + Vector((-0.7, 0, 0.2))); flashes.append((L, th, 5000))
                    tm, _ = emis("tracer%d" % k, (1, 0.8, 0.5), 60); bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=1.6, location=P); tr = bpy.context.object; tr.data.materials.append(tm)
                    dvec = Vector((-0.35, 0.5 if k != 1 else -0.4, 0.8)).normalized(); tr.rotation_euler = dvec.to_track_quat("Z", "Y").to_euler(); tr["d"] = list(dvec); tr["th"] = th; tr["P"] = list(P); anim.append(tr)
            for tr in anim:
                u = t - tr["th"]; d = Vector(tr["d"]); P = Vector(tr["P"])
                tr.location = P + d * (55 * u) if 0 <= u < 0.15 else P; tr.scale = (1, 1, 1) if 0 <= u < 0.15 else (0, 0, 0)
                tr.keyframe_insert("location"); tr.keyframe_insert("scale")
            sh = sum((shake(t, th, 0.02) for th, P in hits), Vector((0, 0, 0)))
            c = Vector((x - 6.8, 3.25, 1.0)) + sh; tgtv = Vector((x - 2.2, 0.9, 1.6)); look(c, tgtv, 30, 4.0, (tgtv - c).length)
        for L, t0, e in flashes:
            u = t - t0; L.data.energy = 0 if u < 0 else e * math.exp(-u / 0.06); L.data.keyframe_insert("energy")
        for o, t0 in fb: key_fireball(o, t, t0)
        key_sparks(sp, t); key_fx(nodes, t, lights); key_debris(deb, t)
        cam.keyframe_insert("location"); cam.keyframe_insert("rotation_euler"); cam_d.keyframe_insert("lens")
        if cam_d.dof.use_dof: cam_d.dof.keyframe_insert("focus_distance")
    finish(cam, cam_d, [o for o in bpy.data.objects])
