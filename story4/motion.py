"""13 Dec 'increase quality of animation': a motion pass for every story4 reel (env MOTION=1).

Global, after each shot is built (reel.py -> apply()):
  - soft, lumpy, see-through smoke puffs that turn slowly (were faceted grey balls)
  - fire / flashes as glowing fireballs: hot core, orange edge that fades out (were flat orange solids)
  - handheld camera: small organic drift on every camera (noise modifier, scaled by lens)
Per scene (helpers): rock() = damped hit / recoil wobble added on top of existing animation,
spall() = metal chunks with gravity and floor bounce.
Cheap in Cycles: no volumes, only shader alpha + a displace modifier."""
import bpy, math, random
from mathutils import Vector
from story4 import kit as K

F = lambda t: 1 + int(round(t * K.FPS))
SMOKE = ('smoke', 'smk', 'gunsmoke', 'steam', 'puff', 'dust')
FIRE = ('fire', 'flash', 'mflash', 'hitflash', 'blast', 'fireball')


def _base_col(o, default):
    for sl in o.material_slots:
        m = sl.material
        if m and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    c = n.inputs['Base Color'].default_value; return (c[0], c[1], c[2])
    return default


def smoke_mat(col):
    key = 'msmoke_%02d%02d%02d' % tuple(int(c * 99) for c in col)
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = 1.0
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(lw.outputs['Facing'], inv.inputs[1])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6; L.new(inv.outputs[0], pw.inputs[0])
    rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = 0.42; rp.color_ramp.elements[1].position = 0.62
    L.new(nz.outputs['Fac'], rp.inputs['Fac'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L.new(pw.outputs[0], mul.inputs[0]); L.new(rp.outputs['Color'], mul.inputs[1])
    a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; a.inputs[1].default_value = 0.9; L.new(mul.outputs[0], a.inputs[0])
    L.new(a.outputs[0], b.inputs['Alpha'])
    # darker, richer lumps: mix the colour a little by the noise
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (*[c * 0.55 for c in col], 1); mx.inputs['B'].default_value = (*col, 1)
    L.new(nz.outputs['Fac'], mx.inputs['Factor']); L.new(mx.outputs['Result'], b.inputs['Base Color'])
    return m


def fire_mat():
    if 'mfireball' in bpy.data.materials: return bpy.data.materials['mfireball']
    m = bpy.data.materials.new('mfireball'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N): N.remove(n)
    out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission'); tr = N.new('ShaderNodeBsdfTransparent'); mix = N.new('ShaderNodeMixShader')
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 4.0; nz.inputs['Detail'].default_value = 5
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    w = nz.inputs['W']; w.default_value = 0.0; w.keyframe_insert('default_value', frame=1)           # flames churn
    w.default_value = 40.0; w.keyframe_insert('default_value', frame=1 + 20 * K.FPS)
    for fc in K.fcurves(m.node_tree):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; L.new(lw.outputs['Facing'], inv.inputs[1])
    heat = N.new('ShaderNodeMath'); heat.operation = 'MULTIPLY'; L.new(inv.outputs[0], heat.inputs[0]); L.new(nz.outputs['Fac'], heat.inputs[1])
    h2 = N.new('ShaderNodeMath'); h2.operation = 'MULTIPLY'; h2.inputs[1].default_value = 1.5; h2.use_clamp = True; L.new(heat.outputs[0], h2.inputs[0])
    rp = N.new('ShaderNodeValToRGB'); E = rp.color_ramp.elements
    E[0].position = 0.0; E[0].color = (0.35, 0.03, 0.0, 1); E[1].position = 1.0; E[1].color = (1.0, 0.62, 0.18, 1)
    e = E.new(0.45); e.color = (1.0, 0.35, 0.03, 1); e = E.new(0.75); e.color = (1.0, 0.5, 0.08, 1)
    L.new(h2.outputs[0], rp.inputs['Fac']); L.new(rp.outputs['Color'], em.inputs['Color'])
    st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY_ADD'; st.inputs[1].default_value = 5.0; st.inputs[2].default_value = 1.0
    L.new(h2.outputs[0], st.inputs[0]); L.new(st.outputs[0], em.inputs['Strength'])
    al = N.new('ShaderNodeMath'); al.operation = 'MULTIPLY'; al.inputs[1].default_value = 1.6; al.use_clamp = True; L.new(heat.outputs[0], al.inputs[0])
    L.new(al.outputs[0], mix.inputs['Fac']); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs['Surface'])
    return m


def _puff_mesh(name, subdiv):
    if name in bpy.data.meshes: return bpy.data.meshes[name]
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def _lumpy(o, strength, seed):
    tx = bpy.data.textures.get('lumps') or bpy.data.textures.new('lumps', 'CLOUDS')
    tx.noise_scale = 0.55; tx.noise_depth = 2
    md = o.modifiers.new('lumps', 'DISPLACE'); md.texture = tx; md.strength = strength; md.texture_coords = 'OBJECT'
    md.mid_level = 0.5


def _radius(o):
    me = o.data
    if not me.vertices: return 1.0
    return max(v.co.length for v in me.vertices)


def soften(o, kind, seed):
    """swap a faceted puff/flame for a smooth lumpy sphere with a soft shader, same size + same keyframes"""
    if o.type != 'MESH' or o.get('motion_done'): return
    r = _radius(o); col = _base_col(o, (0.3, 0.3, 0.3))
    if kind == 'smoke':
        me = _puff_mesh('puff_r%.3f' % r, 3)
        if not me.get('scaled'):
            from mathutils import Matrix
            me.transform(Matrix.Scale(r, 4)); me['scaled'] = 1
        o.data = me; o.data.materials.clear(); o.data.materials.append(smoke_mat(col)); _lumpy(o, 0.7 * r, seed)
        rnd = random.Random(seed); ax = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized()
        sc = bpy.context.scene; fr = (sc.frame_start, max(sc.frame_end, sc.frame_start + 1))
        if not (o.animation_data and o.animation_data.action and any(fc.data_path == 'rotation_euler' for fc in K.fcurves(o))):
            spin = rnd.uniform(0.6, 1.4)                # slow churn: puffs turn as they rise
            for f in fr: o.rotation_euler = tuple(ax * spin * (f / K.FPS)); o.keyframe_insert('rotation_euler', frame=f)
            for fc in K.fcurves(o):
                if fc.data_path == 'rotation_euler':
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
                    fc.extrapolation = 'LINEAR'
    else:
        if o.name.startswith('fire'):                     # flame tongue: keep the pointed cone, round it + lumps (a sphere read as an egg)
            sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = sub.render_levels = 2
            o.data.materials.clear(); o.data.materials.append(fire_mat()); _lumpy(o, 0.6 * r, seed)
        else:
            me = _puff_mesh('ball_r%.3f' % r, 3)
            if not me.get('scaled'):
                from mathutils import Matrix
                me.transform(Matrix.Scale(r, 4)); me['scaled'] = 1
            o.data = me; o.data.materials.clear(); o.data.materials.append(fire_mat()); _lumpy(o, 0.6 * r, seed)
    o.visible_shadow = False                      # soft smoke / fire must not cast hard black shadows
    o['motion_done'] = 1


def handheld(c, strength=0.006):
    """organic drift on a camera's rotation (on top of its keys); weaker on long lenses"""
    s = strength * min(1.0, 30.0 / max(c.data.lens, 1.0))
    if not (c.animation_data and c.animation_data.action):
        c.keyframe_insert('rotation_euler', frame=1)
    for fc in K.fcurves(c):
        if fc.data_path == 'rotation_euler' and not any(m.type == 'NOISE' for m in fc.modifiers):
            m = fc.modifiers.new('NOISE'); m.scale = 22.0; m.strength = s * (0.6 if fc.array_index == 1 else 1.0); m.phase = 3.7 * (fc.array_index + 1)


def apply():
    sc = bpy.context.scene
    if __import__('os').environ.get('MOTION_DBG'):
        import collections
        c = collections.Counter(o.name.split('.')[0] for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render)
        print('dbg names', sorted(c.items()), flush=True)
        print('dbg mats', sorted({m.name.split('.')[0] for m in bpy.data.materials}), flush=True)
    for i, o in enumerate(list(bpy.data.objects)):
        if o.hide_render: continue
        nm = o.name.lower()
        if nm.startswith(SMOKE): soften(o, 'smoke', i)
        elif nm.startswith(FIRE) and not (nm.startswith('fire') and o.parent):   # flames inside x-ray hulls stay solid orange (washed out behind glass)
            soften(o, 'fire', i)
    if sc.camera: handheld(sc.camera)
    detail()


# ------------------------------------------------------------------ helpers scenes call
def rock(o, path, idx, t_hit, amp, freq=2.4, damp=3.2, dur=1.6, step=1):
    """add a damped wobble (hit, recoil, suspension) on top of whatever o already does"""
    fc = next((c for c in K.fcurves(o) if c.data_path == path and c.array_index == idx), None)
    base = (lambda f: fc.evaluate(f)) if fc else (lambda f, v=getattr(o, path)[idx]: v)
    vals = []
    for f in range(F(t_hit) - 1, F(t_hit + dur) + 1, step):
        t = max(0.0, (f - F(t_hit)) / K.FPS)
        off = 0.0 if f < F(t_hit) else amp * math.exp(-damp * t) * math.cos(2 * math.pi * freq * t) * min(1.0, t * K.FPS / 1.5 + 0.35)
        vals.append((f, base(f) + off))
    for f, v in vals:
        a = getattr(o, path); a[idx] = v; o.keyframe_insert(path, index=idx, frame=f)


def spall(parent, local_pt, t0, inward=(0, 1, 0.3), n=14, floor=0.25, seed=7, size=0.05):
    """dark metal chunks punched inward: gravity, one bounce on the floor, tumbling (tank space, parented)"""
    rnd = random.Random(seed); m = bpy.data.materials.get('spallm') or K.mat('spallm', (0.08, 0.07, 0.06), 0.6, 0.5, emit=(1.0, 0.35, 0.05), es=3.0)
    base = Vector(inward).normalized()
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=size * rnd.uniform(0.6, 1.4), location=local_pt)
        c = bpy.context.object; c.name = 'spall'; c.data.materials.append(m); c.parent = parent; c['no_ink'] = 1
        c.scale = (rnd.uniform(0.6, 1.4), rnd.uniform(0.5, 1.0), rnd.uniform(0.4, 0.9))
        v = (base + Vector((rnd.gauss(0, .45), rnd.gauss(0, .45), rnd.gauss(0, .35)))).normalized() * rnd.uniform(2.0, 4.5)
        p = Vector(local_pt); w = Vector((rnd.uniform(-20, 20), rnd.uniform(-20, 20), rnd.uniform(-20, 20))); rot = Vector((0, 0, 0))
        c.hide_render = True; c.keyframe_insert('hide_render', frame=max(1, F(t0) - 1)); c.hide_render = False; c.keyframe_insert('hide_render', frame=F(t0))
        dt = 1.0 / K.FPS
        for k in range(int(1.2 * K.FPS)):
            c.location = p; c.rotation_euler = tuple(rot)
            c.keyframe_insert('location', frame=F(t0) + k); c.keyframe_insert('rotation_euler', frame=F(t0) + k)
            v.z -= 9.8 * dt; p = p + v * dt; rot += w * dt
            if p.z < floor and v.z < 0: p.z = floor; v = Vector((v.x * 0.5, v.y * 0.5, -v.z * 0.35)); w *= 0.5


# ------------------------------------------------------------------ 13 Dec 'detailing is missing': surface detail in the smooth style
WEAR = ('olive', 'glacis', 'enemy', 'st_olive', 'sightbox', 'rackframe', 'helmet', 'suit', 'belt', 'pocket', 'steel', 'hullc', 'metal')
TRACK = ('track', 'st_track', 'rub', 'st_rub')
BOLTED = ('hull', 'turret', 'glacis', 'fender', 'mantlet')


def _principled(m):
    return next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m and m.use_nodes else None


def weather(m, scale=1.0, wear=1.0):
    """grime blotches, darker lower half, scuffed light edges, fine surface bump: on top of the flat colour"""
    b = _principled(m)
    if not b or m.get('weathered') or b.inputs['Base Color'].is_linked: return
    nt = m.node_tree; N = nt.nodes; L = nt.links; c = tuple(b.inputs['Base Color'].default_value)[:3]
    tc = N.new('ShaderNodeTexCoord')
    n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 3.0 * scale; n1.inputs['Detail'].default_value = 8; n1.inputs['Roughness'].default_value = 0.6
    L.new(tc.outputs['Object'], n1.inputs['Vector'])
    r1 = N.new('ShaderNodeValToRGB'); r1.color_ramp.elements[0].position = 0.42; r1.color_ramp.elements[1].position = 0.62
    L.new(n1.outputs['Fac'], r1.inputs['Fac'])
    sep = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.2; mr.inputs['From Max'].default_value = 1.2
    L.new(sep.outputs['Z'], mr.inputs['Value'])
    dirt = N.new('ShaderNodeMath'); dirt.operation = 'MULTIPLY'; L.new(r1.outputs['Color'], dirt.inputs[0]); L.new(mr.outputs['Result'], dirt.inputs[1])
    dk = N.new('ShaderNodeMix'); dk.data_type = 'RGBA'; dk.inputs['A'].default_value = (c[0] * 0.55, c[1] * 0.5, c[2] * 0.42, 1); dk.inputs['B'].default_value = (*c, 1)
    L.new(dirt.outputs[0], dk.inputs['Factor'])
    geo = N.new('ShaderNodeNewGeometry')
    ew = N.new('ShaderNodeMapRange'); ew.inputs['From Min'].default_value = 0.52; ew.inputs['From Max'].default_value = 0.6
    L.new(geo.outputs['Pointiness'], ew.inputs['Value'])
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 25.0 * scale; n2.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Object'], n2.inputs['Vector'])
    ewm = N.new('ShaderNodeMath'); ewm.operation = 'MULTIPLY'; ewm.inputs[1].default_value = 1.2 * wear; ewm.use_clamp = True
    e2 = N.new('ShaderNodeMath'); e2.operation = 'MULTIPLY'; L.new(ew.outputs['Result'], e2.inputs[0]); L.new(n2.outputs['Fac'], e2.inputs[1]); L.new(e2.outputs[0], ewm.inputs[0])
    lt = N.new('ShaderNodeMix'); lt.data_type = 'RGBA'; lt.inputs['B'].default_value = (min(1, c[0] * 1.7 + 0.08), min(1, c[1] * 1.7 + 0.08), min(1, c[2] * 1.6 + 0.07), 1)
    L.new(dk.outputs['Result'], lt.inputs['A']); L.new(ewm.outputs[0], lt.inputs['Factor']); L.new(lt.outputs['Result'], b.inputs['Base Color'])
    rr = N.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.45; rr.inputs['To Max'].default_value = 0.9
    L.new(n1.outputs['Fac'], rr.inputs['Value']); L.new(rr.outputs['Result'], b.inputs['Roughness'])
    n3 = N.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 60.0 * scale; n3.inputs['Detail'].default_value = 3
    L.new(tc.outputs['Object'], n3.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; L.new(n3.outputs['Fac'], bp.inputs['Height'])
    if not b.inputs['Normal'].is_linked: L.new(bp.outputs['Normal'], b.inputs['Normal'])
    m['weathered'] = 1


def track_links(m):
    """grooved links rolling along the track: wave bands as bump + dark grooves"""
    b = _principled(m)
    if not b or m.get('weathered'): return
    nt = m.node_tree; N = nt.nodes; L = nt.links; c = tuple(b.inputs['Base Color'].default_value)[:3]
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
    wv.inputs['Scale'].default_value = 1.1; wv.wave_profile = 'SAW'; L.new(tc.outputs['Object'], wv.inputs['Vector'])
    rp = N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = 0.15; rp.color_ramp.elements[1].position = 0.3
    L.new(wv.outputs['Fac'], rp.inputs['Fac'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (c[0] * 0.35, c[1] * 0.35, c[2] * 0.35, 1)
    mx.inputs['B'].default_value = (min(1, c[0] * 1.5 + 0.06), min(1, c[1] * 1.5 + 0.06), min(1, c[2] * 1.5 + 0.06), 1)
    L.new(rp.outputs['Color'], mx.inputs['Factor']); L.new(mx.outputs['Result'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; L.new(rp.outputs['Color'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Metallic'].default_value = 0.4; m['weathered'] = 1


def sand(m):
    """wind ripples + colour drift on the desert ground"""
    b = _principled(m)
    if not b or m.get('weathered'): return
    nt = m.node_tree; N = nt.nodes; L = nt.links
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 0.35
    wv.inputs['Distortion'].default_value = 6.0; wv.inputs['Detail'].default_value = 3; L.new(tc.outputs['Object'], wv.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; L.new(wv.outputs['Fac'], bp.inputs['Height'])
    if not b.inputs['Normal'].is_linked: L.new(bp.outputs['Normal'], b.inputs['Normal'])
    if not b.inputs['Base Color'].is_linked:
        c = tuple(b.inputs['Base Color'].default_value)[:3]
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.08; nz.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], nz.inputs['Vector'])
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (c[0] * 0.8, c[1] * 0.76, c[2] * 0.7, 1); mx.inputs['B'].default_value = (min(1, c[0] * 1.1), min(1, c[1] * 1.08), min(1, c[2] * 1.05), 1)
        L.new(nz.outputs['Fac'], mx.inputs['Factor']); L.new(mx.outputs['Result'], b.inputs['Base Color'])
    m['weathered'] = 1


def bolts(o, spacing=0.28, r=0.028):
    """rows of bolt heads along the top edges of armour plates (box-like parts only)"""
    if o.get('bolted') or len(o.data.vertices) > 400: return
    vs = [v.co for v in o.data.vertices]; lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs))); d = hi - lo
    if min(d.x, d.y) < 0.35: return
    m = o.active_material; inset = 0.07
    import bmesh
    me = bpy.data.meshes.get('boltmesh')
    if not me:
        me = bpy.data.meshes.new('boltmesh'); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=5, radius=1.0); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
    z = hi.z
    pts = []
    for y in (lo.y + inset, hi.y - inset):
        n = max(2, int((d.x - 2 * inset) / spacing)); pts += [Vector((lo.x + inset + (d.x - 2 * inset) * k / n, y, z)) for k in range(n + 1)]
    for x in (lo.x + inset, hi.x - inset):
        n = max(2, int((d.y - 2 * inset) / spacing)); pts += [Vector((x, lo.y + inset + (d.y - 2 * inset) * k / n, z)) for k in range(1, n)]
    # keep only points that really sit on the surface (ray down onto the part)
    for p in pts:
        ok, loc, nrm, _ = o.ray_cast(p + Vector((0, 0, 0.5)), Vector((0, 0, -1)))
        if not ok or nrm.z < 0.6: continue
        b = bpy.data.objects.new('bolt', me); bpy.context.scene.collection.objects.link(b); b.parent = o; b.location = loc
        b.scale = (r / max(o.scale.x, 1e-6), r / max(o.scale.y, 1e-6), r * 0.45 / max(o.scale.z, 1e-6))
        if m: b.data.materials.clear() if not b.data.materials else None; b.active_material = m
        b['no_ink'] = 1; b['motion_done'] = 1; b.hide_render = o.hide_render
    o['bolted'] = 1


def detail():
    for m in list(bpy.data.materials):
        nm = m.name.split('.')[0].lower()
        if nm.startswith(TRACK): track_links(m)
        elif nm.startswith(WEAR): weather(m)
        elif nm in ('g1', 'g2', 'ground', 'sand'): sand(m)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.split('.')[0].lower() in ('ground',):
            for sl in o.material_slots:
                if sl.material: sand(sl.material)
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and not o.hide_render and o.name.split('.')[0].lower().startswith(BOLTED):
            mats = [sl.material.name.lower() for sl in o.material_slots if sl.material]
            if any('xray' in x for x in mats): continue
            bolts(o)
