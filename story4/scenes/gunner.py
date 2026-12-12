import os
"""Military Tech Explained: How Does a Tank Gunner Hit a Target While Bouncing at 50 km/h?  (60 s story, STYLIZED)
New rules (12 Dec research): stylized low-poly look (flat shading, bold palette, ink outlines, gradient sky) instead of
photo-real; a human hero in danger (low-poly crew with faces that talk/blink/sweat); weird-question story;
motion every 1-1.5 s (cuts inside beats, tracking, orbits, jolts); real sound design (story json 'sfx').
Physics + tank rig reused from stab.py (ground h(x), hull pitch from the wheels, stabilised gun)."""
import bpy, math, random
from mathutils import Vector
from story4 import kit as K
from story4.scenes import stab as S
from story4.scenes.sub import multi_cam, arrows

YEL = (255, 214, 10)
PAL = {   # flat palette
    'olive': (0.3, 0.36, 0.14), 'olive_dk': (0.07, 0.09, 0.03), 'enemy': (0.22, 0.22, 0.24), 'enemy_dk': (0.08, 0.08, 0.09),
    'track': (0.05, 0.05, 0.05), 'ground': (0.55, 0.38, 0.2), 'ground2': (0.42, 0.28, 0.14), 'rock': (0.35, 0.33, 0.32),
    'skin': (0.78, 0.52, 0.36), 'suit': (0.22, 0.27, 0.12), 'helmet': (0.05, 0.06, 0.04), 'sky_top': (0.12, 0.35, 0.85),
    'sky_low': (0.95, 0.72, 0.45), 'dust': (0.7, 0.55, 0.36), 'steel': (0.25, 0.26, 0.27)}


def flat(name, col, rough=0.8, emit=None, es=0.0):
    m = K.mat(name, col, 0.0, rough, emit=emit, es=es)
    try: m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.15
    except Exception: pass
    return m


def ink():
    """outline material for the inverted-hull trick: black on back faces, invisible on front faces"""
    m = bpy.data.materials.get('ink')
    if m: return m
    m = bpy.data.materials.new('ink'); m.use_nodes = True; nt = m.node_tree; out = nt.nodes['Material Output']
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    geo = nt.nodes.new('ShaderNodeNewGeometry'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.01, 0.01, 0.012, 1); em.inputs['Strength'].default_value = 1.0
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(geo.outputs['Backfacing'], mx.inputs[0])
    nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


def outline(o, w=0.025):
    """inverted hull: an outward shell with flipped normals, only its back faces show (black rim around the shape)"""
    if o.type != 'MESH' or o.get('no_ink') or os.environ.get('NOINK', '1') == '1': return
    if not o.data.materials: o.data.materials.append(flat('base_' + o.name, (0.5, 0.5, 0.5)))
    o.data.materials.append(ink()); idx = len(o.data.materials) - 1
    sd = o.modifiers.new('ink', 'SOLIDIFY'); sd.thickness = w; sd.offset = 1.0; sd.use_flip_normals = True
    sd.material_offset = idx; sd.use_rim = False; sd.use_even_offset = True


def stylize(skip=('ground', 'sky', 'flash', 'tracer', 'blast', 'laser', 'reticle', 'tick', 'slit')):
    """after a shot is built: flat shading + palette remap on the tank parts, ink outlines on solid props"""
    remap = {'olive': PAL['olive'], 'glacis': PAL['olive'], 'track': PAL['track'], 'rub': PAL['track']}
    smooth = os.environ.get('SMOOTH', '0') == '1'
    if smooth: smooth_pass(skip)
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.name.startswith(skip): continue
        if not smooth:
            for p in o.data.polygons: p.use_smooth = False
        for i, sl in enumerate(o.material_slots):
            m = sl.material
            if m and m.name.split('.')[0] in remap and not m.get('styl'):
                nm = flat('st_' + m.name, remap[m.name.split('.')[0]], 0.75); nm['styl'] = True; sl.material = nm
        if o.dimensions.length > 0.15 and not o.name.startswith(('dust', 'chunk', 'smoke', 'arw', 'gyro', 'rotor', 'spoke', 'gimbal', 'bubble')):
            outline(o, 0.02 if o.dimensions.length < 2 else 0.035)


BLOBS = ('smk', 'dust', 'rock', 'cloudp', 'steam', 'bubble', 'drop', 'spark', 'chunk', 'smoke', 'wisp', 'blob', 'head', 'helmet', 'eye', 'pupil', 'hand', 'sweat', 'mouth', 'el')


def smooth_pass(skip=()):
    """SMOOTH=1 look (12 Dec, 'the video is like small boxes'): rounded, soft, toy-like instead of faceted boxes.
    Boxes/cylinders get a 3-segment bevel with hardened normals (crisp but rounded edges, clean caps); blobby
    icosphere shapes (smoke, rocks, clouds, heads) get subdivided; everything is smooth-shaded."""
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.get('smoothed') or o.name.startswith(('ground', 'sky', 'deck', 'seam', 'pave', 'road', 'tarmac', 'bg', 'dust', 'smk', 'smoke', 'steam', 'wisp', 'chunk', 'debris')): continue   # dust/smoke stay faceted (smooth = snowballs)
        o['smoothed'] = 1; me = o.data
        if me.users > 1 and not o.name.startswith(BLOBS): pass
        for p in me.polygons: p.use_smooth = True
        d = sorted(o.dimensions)
        if (o.name.startswith(BLOBS) and (d[2] < 2.0 or o.name.startswith('cloud'))) or len(me.polygons) < 6:
            if len(me.polygons) <= 80 and not any(m.type == 'SUBSURF' for m in o.modifiers):
                sm = o.modifiers.new('round', 'SUBSURF'); sm.levels = 1; sm.render_levels = 2
            continue
        if len(me.vertices) > 300 or d[2] < 1e-4: continue          # already dense/curved (lofts, spheres): smooth shading is enough
        w = max(0.004, min(0.12, 0.12 * max(d[0], 0.02)))
        bv = o.modifiers.new('round', 'BEVEL'); bv.width = w; bv.segments = 3; bv.limit_method = 'ANGLE'
        bv.angle_limit = math.radians(35); bv.harden_normals = True; bv.use_clamp_overlap = True


def world():
    """stylized sky: warm horizon to deep blue, hard sun, no HDRI (fast, clean, readable)"""
    sc = bpy.context.scene; w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])          # world Generated = view direction: Z 0 at the horizon, 1 straight up
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*PAL['sky_low'], 1)
    ramp.color_ramp.elements[1].position = 0.35; ramp.color_ramp.elements[1].color = (*PAL['sky_top'], 1)
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.9
    sc.view_settings.exposure = 0.0
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.0; sun.color = (1.0, 0.9, 0.75); sun.angle = math.radians(2.5 if os.environ.get('SMOOTH', '0') == '1' else 0.6)
    so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(130))


def ground(x0=-600, x1=80, y0=-80, y1=80, step=1.4):
    """faceted low-poly terrain following S.h (same physics), two-tone by facet, low-poly rocks + scrub"""
    import bmesh
    xs = [x0 + i * step for i in range(int((x1 - x0) / step) + 1)]
    ys = sorted({*(y0 + i * 5.0 for i in range(int((y1 - y0) / 5.0) + 1)), *(i * 1.4 for i in range(-5, 6))})
    rnd = random.Random(3)
    me = bpy.data.meshes.new('ground'); bm = bmesh.new()
    vs = [[bm.verts.new((x + (rnd.uniform(-0.3, 0.3) if abs(y) > 8 else 0), y, S.h(x, y) + (rnd.uniform(-0.15, 0.15) if abs(y) > 6 else 0))) for y in ys] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            f = bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1])); f.material_index = rnd.random() < 0.35
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('ground', me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(flat('g1', PAL['ground'], 0.95)); me.materials.append(flat('g2', PAL['ground2'], 0.95))
    if os.environ.get('SMOOTH', '0') == '1':                                   # soft rolling sand, one tone
        for p in me.polygons: p.use_smooth = True; p.material_index = 0
    rk = flat('rock', PAL['rock'], 0.9); sb = flat('scrub', (0.25, 0.3, 0.1), 0.9)
    for k in range(70):
        x = rnd.uniform(x0 + 20, x1 - 5); y = rnd.choice((-1, 1)) * rnd.uniform(5, 70)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd.uniform(0.4, 2.2), location=(x, y, S.h(x, y)))
        r = bpy.context.object; r.name = 'rock'; r.scale = (1.0, rnd.uniform(0.7, 1.3), rnd.uniform(0.5, 0.9))
        r.rotation_euler = (0, 0, rnd.uniform(0, 6.3)); r.data.materials.append(rk if k % 3 else sb)
    return o


def lowpoly_dust(dur, x0, f0=1, every=0.16, seed=2):
    """chunky low-poly dust puffs (flat tan icospheres) thrown up behind both tracks: fast to render"""
    rnd = random.Random(seed); m = flat('dust', PAL['dust'], 1.0); life = 1.3; tb = -1.2
    F = lambda t: f0 + int(round(t * K.FPS))
    while tb < dur:
        for side in (-1, 1):
            x = S.tank_x(tb, x0) + 2.9 + rnd.uniform(-0.3, 0.3); y = side * (1.25 + rnd.uniform(-0.2, 0.3))
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.5, location=(x, y, S.h(x) + 0.3))
            p = bpy.context.object; p.name = 'dust'; p.data.materials.append(m)
            for age, sc in ((0.0, 0.3), (life * 0.4, 1.6), (life, 0.001)):
                t = tb + age
                if t < 0: continue
                p.scale = (sc,) * 3; p.location = (x + age * 2.2, y + side * age * 1.4, S.h(x) + 0.3 + age * 1.3)
                p.keyframe_insert('scale', frame=max(1, F(t))); p.keyframe_insert('location', frame=max(1, F(t)))
            if tb > 0: p.scale = (0.001,) * 3; p.keyframe_insert('scale', frame=max(1, F(tb) - 1))
        tb += every + rnd.uniform(-0.03, 0.03)


S.dust = lowpoly_dust          # every tank_rig in this scene throws low-poly dust


# ------------------------------------------------------------------ low-poly crew (faces that talk, blink, sweat)
def person(parent, loc, face=0.0, scale=1.0, talk=(), sweat=False, shake=1.0, dur=4.0, arms='levers', seed=1):
    """stylized tank crewman: coverall torso, round head, padded helmet, big eyes, mouth that opens on talk=[(t0,t1)]"""
    rnd = random.Random(seed)
    piv = K.empty(loc, rot=(0, 0, face), name='crew'); piv.parent = parent; piv.scale = (scale,) * 3
    suit = flat('suit', PAL['suit']); skin = flat('skin', PAL['skin'], 0.6); helm = flat('helmet', PAL['helmet'], 0.7)
    black = flat('eyeb', (0.01, 0.01, 0.01), 0.3); white = flat('eyew', (0.95, 0.95, 0.95), 0.3)
    body = K.empty((0, 0, 0), name='body'); body.parent = piv
    # 12 Dec 'good animation quality': rounded toy figure (pill torso, neck, nose, brows, ears, two-part arms with
    # elbows + mitten hands, rounded headset) instead of a peg with a ball head and stick arms
    t = K.sphere((0, 0, 0.34), 0.2, suit, name='torso'); t.parent = body; t.scale = (1.0, 0.78, 1.55)
    belt = K.cyl((0, 0, 0.13), 0.152, 0.045, flat('belt', (0.12, 0.1, 0.07), 0.6), v=32, name='belt'); belt.parent = body; belt.scale = (1.0, 0.8, 1.0)
    for sx in (-1, 1):
        pk = K.box((-0.17, sx * 0.08, 0.42), (0.03, 0.08, 0.07), flat('pocket', tuple(c * 0.8 for c in PAL['suit']), 0.8), name='pocket'); pk.parent = body
    nk = K.cyl((0, 0, 0.66), 0.06, 0.1, skin, v=24, name='neck'); nk.parent = body
    col = K.cyl((0, 0, 0.62), 0.11, 0.05, suit, v=32, name='collar'); col.parent = body
    head = K.empty((0, 0, 0.82), name='headpiv'); head.parent = body
    hd = K.sphere((0, 0, 0.0), 0.15, skin, name='head'); hd.parent = head; hd.scale = (0.95, 1.0, 1.08)
    hm = K.sphere((0.012, 0, 0.05), 0.166, helm, name='helmet'); hm.parent = head; hm.scale = (1.0, 1.04, 0.8)
    hm2 = K.sphere((0.0, 0, 0.0), 0.12, helm, name='helmet'); hm2.parent = head; hm2.location = (0.06, 0, 0.0); hm2.scale = (0.9, 1.25, 1.0)
    nose = K.sphere((-0.15, 0, -0.025), 0.024, skin, name='nose'); nose.parent = head; nose.scale = (1.0, 0.9, 1.2); nose['no_ink'] = 1
    brow = flat('brow', (0.08, 0.05, 0.03), 0.6)
    for sx in (-1, 1):                                   # eyes look forward (-X of the piv = face direction after rotation)
        e = K.sphere((-0.125, sx * 0.055, 0.015), 0.032, white, name='eye'); e.parent = head; e['no_ink'] = 1
        p_ = K.sphere((-0.152, sx * 0.055, 0.012), 0.017, black, name='pupil'); p_.parent = head; p_['no_ink'] = 1
        hl = K.sphere((-0.166, sx * 0.055 - 0.006, 0.02), 0.005, white, name='pupil'); hl.parent = head; hl['no_ink'] = 1
        bw = K.sphere((-0.142, sx * 0.058, 0.052), 0.028, brow, name='brow'); bw.parent = head; bw.scale = (0.35, 1.0, 0.25); bw['no_ink'] = 1
        bw.rotation_euler = (sx * 0.15, 0, 0)
        lid = K.sphere((-0.124, sx * 0.055, 0.017), 0.035, skin, name='lid'); lid.parent = head; lid['no_ink'] = 1
        lid.scale = (1.0, 1.0, 0.02); lid.keyframe_insert('scale', index=2, frame=1)           # blink: skin lid closes over the eye
        tb = rnd.uniform(0.4, 1.5)
        while tb < dur:
            for dt, z in ((0, 0.02), (0.05, 1.0), (0.13, 0.02)):
                lid.scale.z = z; lid.keyframe_insert('scale', index=2, frame=1 + int((tb + dt) * K.FPS))
            tb += rnd.uniform(2.2, 4.0)
        ear = K.sphere((0.0, sx * 0.148, -0.01), 0.035, skin, name='ear'); ear.parent = head; ear.scale = (0.7, 0.4, 1.0)
        ph = K.sphere((-0.005, sx * 0.16, -0.0), 0.055, black, name='earcup'); ph.parent = head; ph.scale = (1.0, 0.45, 1.05)
    mic = K.sphere((-0.15, 0.07, -0.08), 0.018, black, name='earcup'); mic.parent = head
    mo = K.sphere((-0.142, 0, -0.07), 0.035, black, name='mouth'); mo.parent = head; mo['no_ink'] = 1
    mo.scale = (0.4, 1.0, 0.18); mo.keyframe_insert('scale', frame=1)
    for t0, t1 in talk:                                   # chatter: mouth opens/closes ~6x a second while the line plays
        f = t0
        while f < t1:
            for dt, s in ((0, 0.18), (0.07, 0.9 if rnd.random() > 0.3 else 0.6), (0.15, 0.25)):
                mo.scale = (0.4, 1.0, s); mo.keyframe_insert('scale', frame=1 + int((f + dt) * K.FPS))
            f += 0.17
    if sweat:
        sw = flat('sweat', (0.7, 0.85, 1.0), 0.05)
        for k in range(3):
            d = K.sphere((-0.12, 0.09 - k * 0.09, 0.08), 0.012, sw, name='sweat'); d.parent = head; d['no_ink'] = 1; d.scale = (1, 1, 1.6)
            for tt in [i * 0.9 + k * 0.3 for i in range(int(dur / 0.9) + 1)]:
                d.location.z = 0.09; d.keyframe_insert('location', index=2, frame=1 + int(tt * K.FPS))
                d.location.z = -0.06; d.keyframe_insert('location', index=2, frame=1 + int((tt + 0.85) * K.FPS))
    glove = flat('glove', (0.16, 0.12, 0.09), 0.7)
    for sx in (-1, 1):                                    # two-part arms (upper arm, elbow, forearm) to a mitten hand
        sh = K.empty((0, sx * 0.2, 0.56), name='shoulder'); sh.parent = body
        ball = K.sphere((0, 0, 0), 0.06, suit, name='el'); ball.parent = sh
        hand_at = Vector((-0.4, sx * 0.02, -0.16)) if arms == 'levers' else Vector((-0.42, sx * 0.03, -0.02))
        elbow = Vector((-0.1, sx * 0.07, -0.26))
        for p0, p1, r in ((Vector((0, 0, 0)), elbow, 0.058), (elbow, hand_at, 0.05)):
            d = p1 - p0; c = K.cyl(tuple((p0 + p1) / 2), r, d.length, suit, v=20, name='arm')
            c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized()); c.parent = sh
        eb = K.sphere(tuple(elbow), 0.052, suit, name='el'); eb.parent = sh
        cuff = K.sphere(tuple(hand_at + (elbow - hand_at).normalized() * 0.03), 0.054, suit, name='el'); cuff.parent = sh; cuff.scale = (1, 1, 0.7)
        hnd = K.sphere(tuple(hand_at + Vector((-0.04, 0, 0))), 0.055, glove, name='hand'); hnd.parent = sh; hnd.scale = (1.25, 0.75, 1.0)
        th = K.sphere(tuple(hand_at + Vector((-0.04, -sx * 0.045, 0.03))), 0.022, glove, name='hand'); th.parent = sh; th.scale = (1.3, 0.8, 0.8)
    n = int(dur * K.FPS) + 1                              # body shakes with the ride, head lags behind
    for f in range(0, n + 1, 2):
        tt = f / K.FPS
        body.location = (0.02 * shake * math.sin(tt * 21 + seed), 0.015 * shake * math.sin(tt * 17 + 2 * seed), 0.025 * shake * abs(math.sin(tt * 9.5 + seed)))
        body.rotation_euler = (0.06 * shake * math.sin(tt * 7.3 + seed), 0.05 * shake * math.sin(tt * 9.1), 0)
        head.rotation_euler = (0.08 * shake * math.sin(tt * 6.1 + 1 + seed), 0.07 * shake * math.sin(tt * 8.3 + 2), 0.05 * math.sin(tt * 1.3 + seed))
        for o, dp in ((body, 'location'), (body, 'rotation_euler'), (head, 'rotation_euler')): o.keyframe_insert(dp, frame=1 + f)
    return piv, head


def xray_hull(drive):
    """cut-away hull: the near side becomes see-through glass so the crew inside shows (explainer look)"""
    g = bpy.data.materials.new('xray'); g.use_nodes = True; nt = g.node_tree; out = nt.nodes['Material Output']; nt.nodes.remove(nt.nodes['Principled BSDF'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.35, 0.85, 1.0, 1)
    em.inputs['Strength'].default_value = 0.9; lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.3
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lw.outputs['Facing'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    for o in drive.children_recursive:
        if o.type == 'MESH' and o.name.startswith(('hull', 'turret', 'glacis', 'hatch', 'fender')):
            o.data.materials.clear(); o.data.materials.append(g); o['no_ink'] = 1
    inside = flat('inside', (0.55, 0.57, 0.5), 0.7)                # pale interior floor + seats so the crew reads
    for loc, size in (((-0.6, 0, 0.5), (4.6, 1.7, 0.06)), ((-1.95, -0.45, 0.62), (0.4, 0.4, 0.1)), ((-0.75, -0.42, 1.1), (0.35, 0.35, 0.08))):
        b = K.box(loc, size, inside, name='floor'); b.parent = drive


def battle_light(drive):
    """inside the solid hull: red battle lamp on the gunner's face + a dim cool fill"""
    for nm, loc, e, col in (('battle', (-1.2, 0.0, 1.75), 25, (1.0, 0.25, 0.12)), ('fill', (-0.4, 0.5, 1.6), 8, (0.6, 0.75, 1.0))):
        L = bpy.data.lights.new(nm, 'POINT'); L.energy = e; L.color = col; L.shadow_soft_size = 0.15
        o = bpy.data.objects.new(nm, L); bpy.context.scene.collection.objects.link(o); o.parent = drive; o.location = loc


def crew_all(drive, dur, talk_cmd=(), talk_gun=(), sweat=False, shake=1.0):
    d, _ = person(drive, (-1.95, -0.45, 0.62), dur=dur, shake=shake * 1.3, arms='levers', seed=2)
    g, gh = person(drive, (-0.75, -0.42, 1.12), dur=dur, shake=shake, arms='sight', talk=talk_gun, sweat=sweat, seed=5)
    c, ch = person(drive, (-0.1, 0.38, 1.62), dur=dur, shake=shake * 0.8, arms='sight', talk=talk_cmd, seed=8)
    sight = K.box((-1.12, -0.42, 1.93), (0.2, 0.12, 0.12), flat('sightbox', PAL['steel'], 0.5), bevel=0.02, name='sightbox'); sight.parent = drive
    ep = K.cyl((-1.0, -0.42, 1.93), 0.035, 0.06, K.mat('eyepiece', (1, 0.3, 0.1), 0, 0.3, emit=(1.0, 0.25, 0.08), es=6.0), rot=(0, math.radians(90), 0), name='eyepiece')
    ep.parent = drive; ep['no_ink'] = 1
    return d, g, c, gh


def enemy(x=S.TARGET.x, y=S.TARGET.y, turn=None, dur=3.0, f0=1):
    """enemy tank on the ridge (same hull, dark grey); turn=(t0,t1,a0,a1): turret swings toward us"""
    before = set(bpy.data.objects); S.A.tank(t_glow=999.0); parts = [o for o in bpy.data.objects if o not in before]
    root = K.empty((x, y, S.h(x, y)), rot=(0, 0, math.pi), name='enemy'); tur = K.empty((-0.35, 0, 1.68), name='enemy_turret'); tur.parent = root
    dk = flat('enemy', PAL['enemy'], 0.7)
    for o in parts:
        if o.name.startswith('gedge'): o.hide_render = True; continue
        if o.type == 'MESH':
            for sl in o.material_slots:
                if sl.material and sl.material.name.split('.')[0] in ('olive', 'glacis'): sl.material = dk
        if o.parent is None:
            if o.name.startswith(('turret', 'mantlet', 'barrel', 'hatch')): o.parent = tur; o.location = Vector(o.location) - Vector((-0.35, 0, 1.68))
            else: o.parent = root
    if turn:
        t0, t1, a0, a1 = turn
        for t, a in ((0, a0), (t0, a0), (t1, a1)):
            tur.rotation_euler = (0, 0, math.radians(a)); tur.keyframe_insert('rotation_euler', frame=f0 + int(t * K.FPS))
    return root, tur


def cam(lens=30):
    c = K.camera(lens, None); c.data.clip_start = 0.03; c.data.clip_end = 3000
    bpy.context.scene.render.motion_blur_shutter = 0.15
    return c


def num(txt, t_in, t_out=None, y=0.17, col=YEL): K.overlay(txt, t_in, t_out, col=col, y=y)


def base(dur, x0, **kw):
    world(); ground(); en = enemy()
    drive, gun, muzzle = S.tank_rig(dur, x0=x0, **kw)
    return drive, gun, muzzle


def TT(x0): return lambda t: Vector((S.tank_x(t, x0), 0, S.pose(t, x0)[0]))


# ------------------------------------------------------------------ beats
# 0 "This gunner must hit a tank two kilometres away, while his own tank bounces over rocks at fifty kilometres an hour."
def s0(dur):
    x0 = 0.0; drive, gun, _ = base(dur, x0); battle_light(drive); xray_hull(drive); crew_all(drive, dur, sweat=True)
    T = TT(x0)
    A_ = lambda u, t: (S.hullpt(t, x0, (-0.55 - 0.3 * u, -3.6 + 0.5 * u, 2.05)), S.hullpt(t, x0, (-0.9, -0.42, 1.75)))           # gunner's face at the sight
    B_ = lambda u, t: ((-14.0, -4.8, S.h(-14, -4.8) + 0.5), (T(t).x - 1.0, 0, T(t).z + 1.3))                           # roars past a low camera
    C_ = lambda u, t: ((T(t).x - 2.0 + 2 * u, -9.5 + 1.5 * u, T(t).z + 1.8), (T(t).x - 1.5, 0, T(t).z + 1.3))           # tracking car
    stylize()
    multi_cam([(0, dur * 0.33, A_, 20, 0.02), (dur * 0.33, dur * 0.62, B_, 16, 0.04), (dur * 0.62, dur, C_, 24, 0.05)], dur)
    num('2 KM · 50 KM/H', dur * 0.62)


# 1 "Every bump slams his body around. His sight swings from the sky to the dirt."
def s1(dur):
    x0 = -60.0; drive, gun, _ = base(dur, x0); xray_hull(drive); crew_all(drive, dur, shake=1.6)
    T = TT(x0); split = dur * 0.5
    A_ = lambda u, t: ((T(t).x - 1.0, -6.0 + 0.8 * u, T(t).z + 1.6), (T(t).x - 1.0, 0, T(t).z + 1.2))                   # x-ray side: all three crew thrown around
    stylize()
    c = multi_cam([(0, split, A_, 26, 0.04), (split, dur, A_, 26, 0.04)], dur)
    n = int(round(dur * K.FPS))                                                                                     # second half: sight view, swinging (no stabiliser)
    for f in range(int(split * K.FPS), n + 1):
        t = f / K.FPS; z, p = S.pose(t, x0); x = S.tank_x(t, x0)
        eye = Vector((x - 1.0, 0.45, z + 2.15)); el = 3.2 * (p - S.pose(0, x0)[1]) + 0.25 * math.sin(t * 9)
        K.look_at(c, eye, eye + Vector((-math.cos(el), 0.0, math.sin(el))) * 100); c.data.lens = 90
        for dp in ('location', 'rotation_euler'): c.keyframe_insert(dp, frame=1 + f)
        c.data.keyframe_insert('lens', frame=1 + f)
    reticle(c, split)
    num('NO STABILISER', split, None, y=0.8, col=(255, 80, 60))


def reticle(c, t_on, t_off=None):
    xm = K.mat('reticle', (1.0, 0.35, 0.1), 0.0, 0.3, emit=(1.0, 0.3, 0.08), es=8.0)
    parts = []
    for size, loc in (((0.0006, 0.012, 0.0006), (0, 0, -0.9)), ((0.012, 0.0006, 0.0006), (0, 0, -0.9)), ((0.0045, 0.0004, 0.0004), (0, -0.002, -0.9))):
        r = K.box((0, 0, 0), size, xm, name='reticle'); r.parent = c; r.location = loc; parts.append(r)
    ring = bpy.data.objects.new('reticle_ring', None)
    for r in parts:
        for t, v in ((0, True), (t_on, False)) + (((t_off, True),) if t_off else ()):
            r.hide_render = v; r.keyframe_insert('hide_render', frame=1 + int(round(t * K.FPS)))


# 2 "And that enemy tank is aiming at him too. Whoever hits first, lives."
def s2(dur):
    world(); ground(); en, tur = enemy(turn=(0.2, dur * 0.8, 70, 0), dur=dur); stylize()
    E = Vector((S.TARGET.x, S.TARGET.y, S.h(S.TARGET.x, S.TARGET.y)))
    A_ = lambda u, t: (E + Vector((-14 + 3 * u, -7 + 2 * u, 1.2)), E + Vector((0, 0, 1.6)))                                  # low on the ridge, turret swinging round
    B_ = lambda u, t: (E + Vector((9.0 - 2.5 * u, 0.6, 1.75)), E + Vector((0, 0, 1.7)))                                     # its barrel turns to camera: push in
    multi_cam([(0, dur * 0.55, A_, 26, 0.01), (dur * 0.55, dur, B_, 32, 0.006)], dur, jolts=[(dur * 0.55, 0.03)])
    num('WHO HITS FIRST?', dur * 0.5)


# 3 "So how can he possibly hit anything?"
def s3(dur):
    x0 = -120.0; drive, gun, _ = base(dur, x0); battle_light(drive); xray_hull(drive); crew_all(drive, dur, sweat=True, shake=1.4); stylize()
    A_ = lambda u, t: (S.hullpt(t, x0, (-0.55 - 0.3 * u, -3.6 + 0.5 * u, 2.05)), S.hullpt(t, x0, (-0.9, -0.42, 1.75)))
    multi_cam([(0, dur, A_, 22, 0.03)], dur, jolts=[(0.4, 0.03), (1.1, 0.03)])


# 4 "The answer is hidden in the turret. A gyroscope, spinning thousands of times a minute."
def s4(dur):
    x0 = -160.0; drive, gun, _ = base(dur, x0, ghost=True); stylize()
    T = TT(x0)
    def A_(u, t):
        a = math.radians(-70 + 90 * u); r = 4.2 - 1.0 * u; c = T(t)
        return (c.x - 0.25 + r * math.sin(a), -r * math.cos(a), c.z + 2.9 - 0.7 * u), (c.x - 0.25, 0, c.z + 1.78)
    multi_cam([(0, dur, A_, 26, 0.02)], dur)
    num('GYROSCOPE', 0.4)


# 5 "A spinning gyroscope always points the same way. So it feels every bump instantly."
def s5(dur):
    x0 = -200.0; drive, gun, _ = base(dur, x0, ghost=True)
    gy = bpy.data.objects.get('gyro')
    if gy:                                                   # gyro axis held level in the world while the hull pitches around it
        ax = K.cyl((0, 0, 0), 0.012, 1.4, K.mat('axis', (1, 0.85, 0.1), 0, 0.3, emit=(1, 0.8, 0.1), es=6), rot=(0, math.radians(90), 0), name='gyro_axis')
        ax['no_ink'] = 1
        n = int(round(dur * K.FPS))
        for f in range(n + 1):
            t = f / K.FPS; bpy.context.scene.frame_set(1 + f); ax.location = gy.matrix_world.translation
            ax.keyframe_insert('location', frame=1 + f)
    stylize(); T = TT(x0)
    A_ = lambda u, t: ((T(t).x - 0.3, -4.6, T(t).z + 1.9), (T(t).x - 0.3, 0, T(t).z + 1.75))
    multi_cam([(0, dur, A_, 30, 0.015)], dur)
    num('ALWAYS LEVEL', 0.5)


# 6 "It tells powerful motors to push the gun the other way. Nose up, gun down. Nose down, gun up."
def s6(dur):
    x0 = -240.0; drive, gun, _ = base(dur, x0, ghost=True)
    hm = flat('arw_hull', (1.0, 0.15, 0.1), 0.3, emit=(1.0, 0.12, 0.08), es=4.0); gm = flat('arw_gun', (1.0, 0.8, 0.05), 0.3, emit=(1.0, 0.75, 0.05), es=4.0)
    ah = K.cone((0, 0, 0), 0.5, 0.0, 0.9, hm, v=4, name='arw_hull'); ah.parent = drive; ah.location = (-2.9, -1.4, 1.7)
    ag = K.cone((0, 0, 0), 0.4, 0.0, 0.75, gm, v=4, name='arw_gun'); ag.parent = gun; ag.location = (-2.0, 0, 0.5)
    for f in range(int(round(dur * K.FPS)) + 1):
        t = f / K.FPS; up = (S.pose(t + 0.02, x0)[1] - S.pose(t - 0.02, x0)[1]) > 0
        ah.rotation_euler = (0, 0, 0) if up else (math.pi, 0, 0); ag.rotation_euler = (math.pi, 0, 0) if up else (0, 0, 0)
        for o in (ah, ag): o.keyframe_insert('rotation_euler', frame=1 + f)
    for o in (ah, ag):
        for fc in K.fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    stylize(); T = TT(x0); d3 = dur / 3
    A_ = lambda u, t: ((T(t).x - 1.2, -10.0, T(t).z + 1.9), (T(t).x - 1.6, 0, T(t).z + 1.5))
    B_ = lambda u, t: ((T(t).x - 14.0 + 2 * u, -3.0, T(t).z + 1.4), (T(t).x, 0, T(t).z + 1.5))
    C_ = lambda u, t: ((T(t).x + 6.0, 6.0, T(t).z + 3.2), (T(t).x - 2.0, 0, T(t).z + 1.5))
    multi_cam([(0, d3, A_, 30, 0.03), (d3, 2 * d3, B_, 28, 0.04), (2 * d3, dur, C_, 26, 0.04)], dur)
    num('OPPOSITE WAY', 0.2, d3 * 1.2)
    num('NOSE UP · GUN DOWN', d3 * 1.2)


# 7 "So while the tank bucks like a wild horse, the gun barely moves."
def s7(dur):
    x0 = -280.0; drive, gun, muzzle = base(dur, x0); crew_all(drive, dur)
    lm = K.mat('laser', (1.0, 0.1, 0.05), 0.0, 0.3, emit=(1.0, 0.08, 0.03), es=25.0)
    las = K.cyl((0, 0, 0), 0.025, 1.0, lm, rot=(0, math.radians(90), 0), name='laser')
    for f in range(int(round(dur * K.FPS)) + 1):
        bpy.context.scene.frame_set(1 + f); m = muzzle(); d = S.TARGET - m
        las.location = m + d / 2; las.scale = (1, 1, d.length); las.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        for dp in ('location', 'scale', 'rotation_euler'): las.keyframe_insert(dp, frame=1 + f)
    stylize(); T = TT(x0)
    A_ = lambda u, t: ((T(t).x - 5.0 - 1.5 * u, -9.5, T(t).z + 2.2), (T(t).x - 4.0, 0, T(t).z + 1.6))
    B_ = lambda u, t: ((T(t).x + 1.5, -7.5, T(t).z + 1.5), (T(t).x - 1.5, 0, T(t).z + 1.5))
    multi_cam([(0, dur * 0.55, A_, 24, 0.0), (dur * 0.55, dur, B_, 34, 0.03)], dur)
    num('LOCKED ON', 0.3)


# 8 "In his sight, the enemy sits perfectly still."
def s8(dur):
    x0 = -310.0; drive, gun, _ = base(dur, x0); stylize()
    c = cam(320); c.data.clip_start = 0.5
    for f in range(int(round(dur * K.FPS)) + 1):
        t = f / K.FPS; E = Vector((S.TARGET.x, S.TARGET.y, S.h(S.TARGET.x, S.TARGET.y)))
        eye = E + Vector((70.0, -0.3, 3.2 + 0.03 * math.sin(t * 7)))          # sight view: stabilised, so the enemy holds dead still
        K.look_at(c, eye, E + Vector((0.3, -0.3, 1.3)))
        for dp in ('location', 'rotation_euler'): c.keyframe_insert(dp, frame=1 + f)
    reticle(c, 0.0)
    num('STABILISER ON', 0.1, None, y=0.8, col=(90, 255, 120))


# 9 "He fires on the move."   (radio: "Gunner! Fire!" ... "On the way!")
def s9(dur):
    x0 = -340.0; tf = 0.45
    drive, gun, muzzle = base(dur, x0, fire_at=tf); battle_light(drive); xray_hull(drive)
    crew_all(drive, dur, talk_cmd=[(-0.9, -0.1)], talk_gun=[(0.0, 0.45)])
    p = S.flash(muzzle, tf); S.shell_and_hit(p, tf, tf + 1.2)
    for o in bpy.data.objects:
        if o.name.startswith('smoke'):
            for fc in K.fcurves(o):
                for kp in fc.keyframe_points: kp.co[1] *= 0.45; kp.handle_left[1] *= 0.45; kp.handle_right[1] *= 0.45
            for sl in o.material_slots:
                n = sl.material.node_tree.nodes.get('Principled Volume') if sl.material else None
                if n: n.inputs['Density'].default_value = 0.25           # shell flight stretched: slow motion
    stylize(); T = TT(x0)
    A_ = lambda u, t: (S.hullpt(t, x0, (-0.55 - 0.3 * u, -3.6 + 0.5 * u, 2.05)), S.hullpt(t, x0, (-0.9, -0.42, 1.75)))                    # gunner: "On the way!"
    B_ = lambda u, t: ((T(t).x - 10.0, -6.0, T(t).z + 1.6), (T(t).x - 3.0, 0, T(t).z + 1.7))                          # blast from the front quarter
    multi_cam([(0, tf, A_, 22, 0.02), (tf, dur, B_, 22, 0.05)], dur, jolts=[(tf, 0.35)])
    num('FIRE!', tf)


def burn(t0, dur):
    """low-poly fire + rising black smoke on the hit tank (flat shapes, fast)"""
    E = Vector((S.TARGET.x, S.TARGET.y, S.h(S.TARGET.x, S.TARGET.y) + 1.9)); rnd = random.Random(4)
    fm = flat('fire', (1, 0.45, 0.1), 0.5, emit=(1.0, 0.3, 0.02), es=2.5); sm = flat('smk', (0.05, 0.05, 0.05), 1.0)
    F = lambda t: 1 + int(round(t * K.FPS))
    for j in range(7):
        c = K.cone(E + Vector((rnd.uniform(-1.5, 1.5), rnd.uniform(-0.8, 0.8), 0)), 0.5, 0.0, 1.6, fm, v=5, name='fire'); c['no_ink'] = 1
        c.scale = (0.001,) * 3; c.keyframe_insert('scale', frame=F(t0))
        for k, t in enumerate([t0 + 0.1 + 0.12 * i for i in range(int((dur - t0) / 0.12))]):
            v = 0.7 + 0.5 * rnd.random(); c.scale = (v, v, v * (1.2 + 0.6 * rnd.random())); c.keyframe_insert('scale', frame=F(t))
    t = t0 + 0.2
    while t < dur:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.8, location=E); p = bpy.context.object; p.name = 'smk'; p.data.materials.append(sm)
        x, y = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
        for age, sc in ((0, 0.001), (0.05, 0.6), (2.5, 2.8)):
            p.scale = (sc,) * 3; p.location = E + Vector((x + age * 1.6, y, 0.5 + age * 3.2)); p.keyframe_insert('scale', frame=F(t + age)); p.keyframe_insert('location', frame=F(t + age))
        if t > 0: p.scale = (0.001,) * 3; p.keyframe_insert('scale', frame=max(1, F(t) - 1))
        t += 0.18


# 10 "Direct hit. The first tanks with this trick fought in World War Two. Now almost every tank has it."
def s10(dur):
    x0 = -380.0; th = 0.35
    world(); ground(); en, tur = enemy(); drive, gun, muzzle = S.tank_rig(dur, x0=x0)
    S.shell_and_hit(Vector((S.TARGET.x + 80, S.TARGET.y, S.TARGET.z + 0.5)), th - 0.3 if th > 0.3 else 0.0, th + 0.1)
    burn(th, dur)
    bm = bpy.data.materials.get('blast')
    if bm:
        for n in bm.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED': n.inputs['Emission Strength'].default_value = 2.0; n.inputs['Emission Color'].default_value = (1.0, 0.35, 0.05, 1)
        for n in bm.node_tree.nodes:
            for k in ('Emission Color', 'Base Color', 'Color'):
                if k in n.inputs and n.type != 'OUTPUT_MATERIAL':
                    try: n.inputs[k].default_value = (1.0, 0.35, 0.05, 1)
                    except Exception: pass
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith('blastL'):
            for fc in K.fcurves(o.data):
                for kp in fc.keyframe_points: kp.co[1] *= 0.08; kp.handle_left[1] *= 0.08; kp.handle_right[1] *= 0.08
    stylize(); T = TT(x0)
    E = Vector((S.TARGET.x, S.TARGET.y, S.h(S.TARGET.x, S.TARGET.y)))
    A_ = lambda u, t: (E + Vector((22 - 3 * u, -12 + 2 * u, 3.0)), E + Vector((0, 0, 1.5)))
    B_ = lambda u, t: ((T(t).x + 14 + 12 * u, 9 + 9 * u, T(t).z + 3 + 18 * u), (T(t).x - 6, 0, T(t).z + 1))
    multi_cam([(0, 1.9, A_, 40, 0.03), (1.9, dur, B_, 26, 0.02)], dur, jolts=[(th + 0.1, 0.2)])
    num('DIRECT HIT', th + 0.1, 1.9)
    num('SINCE WORLD WAR 2', 1.7, dur * 0.7)
    num('EVERY MODERN TANK', dur * 0.7)


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]
