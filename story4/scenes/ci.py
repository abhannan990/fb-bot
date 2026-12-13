"""Realism test reel: "How A Cochlear Implant Lets Deaf People Hear" (~25 s, vertical, narrator). Zack D-style STUDIO look:
plain blue gradient backdrop, soft key/rim light, one realistic man in close-ups (skin pores, wet eyes, shallow depth of
field), X-ray cut-aways and glowing graphics. This file starts with the realism probe shots (face, macro, wide)."""
import bpy, math, random
from mathutils import Vector, Matrix
from story4 import kit as K
from witness import crew

ACTOR = 'man_heavy'          # bald middle-aged man in the main cast
HIPS = (0.0, 0.0, 0.55)      # seated on an invisible stool, facing -Y (towards the camera side)
FACE = -math.pi / 2


# ------------------------------------------------------------------ studio
def studio(top=(0.041, 0.412, 0.451), bottom=(0.017, 0.181, 0.235)):      # palette #39acb3 / #237685
    """seamless blue backdrop (curved cove) + soft key, fill and rim: the face is the only thing to look at"""
    w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (*bottom, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.4
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); fl = bpy.context.object; fl.name = 'floor'
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 2.6, 0), rotation=(math.pi / 2, 0, 0)); bd = bpy.context.object; bd.name = 'backdrop'
    m = bpy.data.materials.new('studio'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = 3.5
    nt.links.new(tc.outputs['Position'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(ramp.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.9
    bd.data.materials.append(m); fl.data.materials.append(m)
    K.area('key', (-1.3, -1.6, 2.1), 120, 1.2, (1.0, 0.9, 0.8), tgt=(0, 0, 1.45))
    K.area('fill', (1.6, -1.4, 1.5), 25, 2.0, (0.85, 0.92, 1.0), tgt=(0, 0, 1.4))
    K.area('rim', (0.9, 1.1, 2.0), 180, 0.8, (0.8, 0.9, 1.0), tgt=(0, 0, 1.5))
    K.area('bg_glow', (0, 2.0, 0.6), 120, 3.0, (0.5, 0.8, 1.0), tgt=(0, 3.5, 1.5))
    sc = bpy.context.scene
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sc.view_settings.exposure = 0.25


# ------------------------------------------------------------------ skin realism
def _principled(tree, depth=0):
    """(tree, Principled BSDF) in this node tree or in a node group inside it (MPFB skins wrap the BSDF in groups)"""
    for x in tree.nodes:
        if x.type == 'BSDF_PRINCIPLED': return tree, x
    if depth < 3:
        for x in tree.nodes:
            if x.type == 'GROUP' and x.node_tree:
                r = _principled(x.node_tree, depth + 1)
                if r[1]: return r
    return tree, None


def skin_detail(objs, pores=0.12, scale=900.0):
    """pores + fine wrinkles as a micro bump on every skin material, uneven shine, more light through the skin"""
    done = set()
    for o in objs:
        if o.type != 'MESH': continue
        for m in o.data.materials:
            if not m or m.name in done or not m.use_nodes: continue
            n = (m.name + ' ' + o.name).lower()
            print('dbg mat', o.name, m.name, flush=True)
            if not any(k in n for k in ('.body', '.ears', '.lips', 'skin')) or any(k in n for k in ('eye', 'teeth', 'tongue', 'hair', 'brow', 'lash', 'suit', 'shirt', 'jean', 'pant', 'shoe', 'cloth', 'nail', 'high-poly')): continue
            nt, bs = _principled(m.node_tree)
            if not bs:
                print('dbg no principled', m.name, [x.type for x in m.node_tree.nodes], flush=True); continue
            done.add(m.name)
            tc = nt.nodes.new('ShaderNodeTexCoord')
            vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = scale
            noi = nt.nodes.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = scale * 0.25; noi.inputs['Detail'].default_value = 6
            nt.links.new(tc.outputs['Object'], vor.inputs['Vector']); nt.links.new(tc.outputs['Object'], noi.inputs['Vector'])
            mix = nt.nodes.new('ShaderNodeMath'); mix.operation = 'ADD'
            nt.links.new(vor.outputs['Distance'], mix.inputs[0]); nt.links.new(noi.outputs['Fac'], mix.inputs[1])
            bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = pores; bump.inputs['Distance'].default_value = 0.0004
            nt.links.new(mix.outputs[0], bump.inputs['Height'])
            old = bs.inputs['Normal'].links[0].from_socket if bs.inputs['Normal'].links else None
            if old is not None: nt.links.new(old, bump.inputs['Normal'])
            nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
            bc = bs.inputs['Base Color']; src = bc.links[0].from_socket if bc.links else None
            if src is not None:
                cn = nt.nodes.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 25; cn.inputs['Detail'].default_value = 4
                nt.links.new(tc.outputs['Object'], cn.inputs['Vector'])
                blot = nt.nodes.new('ShaderNodeMix'); blot.data_type = 'RGBA'; blot.blend_type = 'MULTIPLY'
                nt.links.new(cn.outputs['Fac'], blot.inputs['Factor']); blot.inputs['Factor'].default_value = 0.5
                nt.links.new(src, blot.inputs[6]); blot.inputs[7].default_value = (0.96, 0.86, 0.80, 1)
                tone = nt.nodes.new('ShaderNodeHueSaturation'); tone.inputs['Saturation'].default_value = 0.95; tone.inputs['Value'].default_value = 0.98
                nt.links.new(blot.outputs[2], tone.inputs['Color']); nt.links.new(tone.outputs['Color'], bc)
            # uneven shine: T-zone oilier, cheeks drier
            rn = nt.nodes.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value = 40
            rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.32; rr.inputs['To Max'].default_value = 0.55
            nt.links.new(tc.outputs['Object'], rn.inputs['Vector']); nt.links.new(rn.outputs['Fac'], rr.inputs['Value'])
            if not bs.inputs['Roughness'].links: nt.links.new(rr.outputs['Result'], bs.inputs['Roughness'])
            try:
                bs.inputs['Subsurface Weight'].default_value = max(bs.inputs['Subsurface Weight'].default_value, 0.25)
                bs.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
                bs.inputs['Subsurface Scale'].default_value = 0.004
                bs.inputs['Specular IOR Level'].default_value = 0.45
                bs.inputs['Coat Weight'].default_value = 0.08; bs.inputs['Coat Roughness'].default_value = 0.35
            except Exception as e: print('dbg sss', e, flush=True)
            print('dbg skin detail', o.name, m.name, flush=True)
        for m in o.data.materials:        # wet eyes / lips
            if m and m.use_nodes and any(k in m.name.lower() for k in ('eye', 'cornea')):
                bs = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
                if bs:
                    try: bs.inputs['Coat Weight'].default_value = 1.0; bs.inputs['Coat Roughness'].default_value = 0.02
                    except Exception: pass


# ------------------------------------------------------------------ wet anatomy materials (cut-away look)
def tissue(name, kind='muscle', scale=1.0, alpha=1.0):
    """organic, wet-looking tissue: cells/fibres in the colour, deep bump, glossy wet coat, light through it.
    kind: muscle (deep red, fibrous), fat (yellow lobules), bone (spongy off-white), skin (pores), cochlea (pink, see-through)"""
    P = dict(muscle=((0.20, 0.006, 0.01), (0.85, 0.05, 0.05), 140, 0.55, (1.0, 0.2, 0.1)),
             fat=((0.30, 0.12, 0.01), (0.85, 0.55, 0.08), 45, 0.45, (1.0, 0.7, 0.2)),
             bone=((0.30, 0.20, 0.12), (0.78, 0.68, 0.50), 90, 0.7, (1.0, 0.8, 0.6)),
             skin=((0.30, 0.13, 0.08), (0.55, 0.30, 0.22), 400, 0.25, (1.0, 0.35, 0.2)),
             cochlea=((0.30, 0.02, 0.03), (0.85, 0.22, 0.18), 70, 0.4, (1.0, 0.4, 0.3)))[kind]
    dark, light, sc_, bstr, rad = P
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = sc_ * scale
    if kind == 'fat': vor.feature = 'SMOOTH_F1'
    noi = nt.nodes.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = sc_ * scale * 0.3; noi.inputs['Detail'].default_value = 8; noi.inputs['Roughness'].default_value = 0.6
    mp = nt.nodes.new('ShaderNodeMapping')
    if kind == 'muscle': mp.inputs['Scale'].default_value = (1.0, 1.0, 4.0)      # fibres run sideways
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], vor.inputs['Vector']); nt.links.new(mp.outputs['Vector'], noi.inputs['Vector'])
    # height: cell blobs (voronoi) + fine grain (noise); colour: cell centres light, gaps dark
    inv = nt.nodes.new('ShaderNodeMapRange'); inv.inputs['From Min'].default_value = 0.0; inv.inputs['From Max'].default_value = 0.55
    inv.inputs['To Min'].default_value = 1.0; inv.inputs['To Max'].default_value = 0.0
    nt.links.new(vor.outputs['Distance'], inv.inputs['Value'])
    grain = nt.nodes.new('ShaderNodeMapRange'); grain.inputs['From Min'].default_value = 0.35; grain.inputs['From Max'].default_value = 0.65
    grain.inputs['To Min'].default_value = -0.25; grain.inputs['To Max'].default_value = 0.25
    nt.links.new(noi.outputs['Fac'], grain.inputs['Value'])
    h = nt.nodes.new('ShaderNodeMath'); h.operation = 'ADD'; h.use_clamp = True
    nt.links.new(inv.outputs['Result'], h.inputs[0]); nt.links.new(grain.outputs['Result'], h.inputs[1])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
    e[0].position = 0.15; e[0].color = (*dark, 1); e[1].position = 0.9; e[1].color = (*light, 1)
    nt.links.new(h.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], bs.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = min(1.0, bstr * 1.6); bump.inputs['Distance'].default_value = 0.004
    nt.links.new(h.outputs[0], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value = 0.6 if kind == 'bone' else 0.32
    bs.inputs['Coat Weight'].default_value = 0.25 if kind == 'bone' else 0.9
    bs.inputs['Coat Roughness'].default_value = 0.06
    bs.inputs['Subsurface Weight'].default_value = 0.12; bs.inputs['Subsurface Radius'].default_value = rad; bs.inputs['Subsurface Scale'].default_value = 0.003
    if alpha < 1:
        bs.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    return m


def lumpy(o, amt=0.004, scale=12.0, subdiv=5):
    """organic surface: subdivide + noise displacement (a cut-away that looks sliced, not a plastic box)"""
    s = o.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = subdiv; s.subdivision_type = 'SIMPLE'
    t = bpy.data.textures.new(o.name + '_n', 'CLOUDS'); t.noise_scale = 1.0 / scale; t.noise_depth = 3
    d = o.modifiers.new('disp', 'DISPLACE'); d.texture = t; d.strength = amt; d.mid_level = 0.5; d.texture_coords = 'GLOBAL'
    return o


def actor(frames):
    arm, new = crew.seated(ACTOR, hips=HIPS, face=FACE, frames=frames, arms='lap', idle=1.0, seed=4)
    for o in new:                     # bald, clean-shaven look; plain teal tee (our own colour)
        if any(k in o.name.lower() for k in ('beard', 'moustache', 'mustache')): o.hide_render = True
        if o.type == 'MESH' and any(k in o.name.lower() for k in ('casualsuit', 'tshirt', 't-shirt', 'shirt')):     # plain mustard tee, no printed logo
            tm = K.mat('tee', (0.730, 0.084, 0.069), 0.0, 0.75)
            o.data.materials.clear(); o.data.materials.append(tm)
    skin_detail(new)
    return arm, new


def dof_cam(lens, loc, tgt, fstop=2.0, focus=None):
    c = K.camera(lens); K.look_at(c, loc, tgt); c.data.clip_start = 0.01
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop
    bpy.ops.object.empty_add(location=focus or tgt); e = bpy.context.object; e.name = 'focus'; c.data.dof.focus_object = e
    bpy.context.scene.camera = c
    return c


# ------------------------------------------------------------------ probe shots (realism test)
def p_face(dur):        # 3/4 face close-up, eyes in focus
    studio(); arm, new = actor(int(dur * 24))
    h = crew.head_pos(arm)
    eye = (h.x - 0.03, h.y - 0.09, h.z + 0.07)
    dof_cam(85, (h.x - 0.35, h.y - 0.85, h.z + 0.1), (h.x - 0.02, h.y - 0.05, h.z + 0.04), 2.0, eye)
    print('dbg head', tuple(round(v, 3) for v in h), flush=True)


def p_macro(dur):       # macro: cheek, ear and the side of the head (where the implant magnet sits)
    studio(); arm, new = actor(int(dur * 24))
    h = crew.head_pos(arm)
    tgt = (h.x - 0.075, h.y + 0.0, h.z + 0.06)
    dof_cam(100, (h.x - 0.38, h.y - 0.22, h.z + 0.09), tgt, 2.8, tgt)


def p_wide(dur):        # medium shot in the studio
    studio(); arm, new = actor(int(dur * 24))
    h = crew.head_pos(arm)
    dof_cam(50, (h.x - 0.4, h.y - 2.2, h.z - 0.1), (h.x, h.y, h.z - 0.3), 4.0, (h.x, h.y - 0.05, h.z))



# ================================================================== the reel
# Beat times (s, from the voice timeline, relative to each beat): 0 "single"@1.49 | 1 "device"@0.97 | 2 "snaps"@0.40
# "magnet"@1.67 | 3 "microphone"@0.46 "sound"@1.62 | 4 "electric"@1.47 "pulses"@1.97 | 5 "beams"@0.54 "skin"@1.44 |
# 6 "wire"@0.77 "deep"@1.50 "ear"@2.42 | 7 "zaps"@0.50 "different"@1.40 | 8 "brain"@0.55 "hears"@0.94 |
# 9 woman 0.06-0.9, man "Yes..."@0.97 "I can!"@1.56
FPS = 24
F = lambda t: 1 + int(round(t * FPS))


def head_frame(arm):
    """eye centre, forward, up, left (his left), skull centre, ear rim centre on his RIGHT side (camera-left side)"""
    from story4 import mocap
    tb = mocap.find_bones(arm); bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    kids = [o for o in bpy.data.objects if o.type == 'MESH' and (o.parent == arm or any(md.type == 'ARMATURE' and md.object == arm for md in o.modifiers))]
    eyes = next((o for o in kids if 'high-poly' in o.name), None)
    body = max(kids, key=lambda o: len(o.data.vertices))

    def verts(o):
        ev = o.evaluated_get(dg); me = ev.to_mesh(); vs = [ev.matrix_world @ v.co for v in me.vertices]; ev.to_mesh_clear(); return vs
    pb = arm.pose.bones[tb['head']]; Mh = arm.matrix_world @ pb.matrix; hb = Mh.translation
    up = (Mh.to_3x3() @ Vector((0, 1, 0))).normalized()
    ev = verts(eyes) if eyes else [hb + up * 0.09 + Vector((math.cos(FACE), math.sin(FACE), 0)) * 0.09]     # local stand-in has no eye mesh
    ec = sum(ev, Vector()) / len(ev)
    f = ec - hb; f = (f - up * f.dot(up)).normalized(); left = up.cross(f).normalized(); R = -left
    c = ec - f * 0.085 + up * 0.015
    hv = [v for v in verts(body) if (v - c).length < 0.17 and (v - c).dot(up) > -0.07]
    lat = sorted(hv, key=lambda v: (v - c).dot(R))
    rim = lat[-max(8, len(lat) // 60):]
    ear = sum(rim, Vector()) / len(rim) if rim else c + R * 0.078 - up * 0.02
    print('dbg headframe ec', tuple(round(x, 3) for x in ec), 'ear', tuple(round(x, 3) for x in ear), 'lat', round((ear - c).dot(R), 3),
          'n', len(hv), 'body', body.name, flush=True)
    return dict(tb=tb, ec=ec, f=f, up=up, left=left, R=R, c=c, ear=ear, arm=arm, Mh=Mh)


def surf(origin, direction):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, nor, *_ = bpy.context.scene.ray_cast(dg, Vector(origin), Vector(direction).normalized())
    return (loc, nor) if hit else (None, None)


def pin(objs, H):
    """make objects follow the head (idle breathing / nods). They hang under one empty that sits at the world origin on
    frame 1 and rides the head bone, so their own keys stay in frame-1 world coordinates."""
    hs = H.get('hs')
    if hs is None:
        bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
        hs = K.empty((0, 0, 0), name='headspace'); hs.parent = H['arm']; hs.parent_type = 'BONE'; hs.parent_bone = H['tb']['head']
        hs.matrix_world = Matrix.Identity(4); H['hs'] = hs
    for o in objs:
        if o.parent is None: o.parent = hs


def orient(o, normal):
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(normal).to_track_quat('Z', 'Y')


def _bez(p0, p1, p2, p3, n=24):
    p0, p1, p2, p3 = map(Vector, (p0, p1, p2, p3))
    return [tuple((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3) for t in [i / n for i in range(n + 1)]]


def plastic(name='cip', col=(0.16, 0.16, 0.17)):
    return K.mat(name, col, 0.0, 0.38, coat=0.3)


def device(H):
    """behind-the-ear sound processor (curved, with a mic port on top), thin cable, round coil held on by a magnet.
    Built on his RIGHT side in its worn place. Returns dict of parts + key points."""
    ear, f, up, R, c = H['ear'], H['f'], H['up'], H['R'], H['c']
    o = ear - f * 0.038 + up * 0.050                      # coil spot on the skull (ray cast before the processor exists)
    P, N = surf(o + R * 0.3, -R)
    if P is None: P, N = o, R
    print('dbg coil hit', tuple(round(x, 3) for x in P), 'n', tuple(round(x, 2) for x in N), flush=True)
    E = ear - R * 0.010                                   # nestle just inside the rim, behind the ear
    pts, rad = [], []
    for i in range(19):
        th = math.radians(-18 + i * (170 / 18))
        pts.append(tuple(E + up * (0.022 * math.cos(th)) - f * (0.015 * math.sin(th) + 0.008)))
        rad.append(0.45 + 0.55 * min(1.0, i / 7))
    body = K.poly_curve(pts, 0.0052, plastic('proc', (0.13, 0.12, 0.12)), name='ci_proc')
    body.data.use_fill_caps = True
    for p, r in zip(body.data.splines[0].points, rad): p.radius = r
    mic = Vector(pts[2]) + R * 0.0045 + up * 0.002
    port = K.cyl(tuple(mic), 0.0018, 0.0012, K.mat('port', (0.01, 0.01, 0.01), 0.0, 0.6), name='ci_mic'); orient(port, R)
    led = K.sphere(tuple(Vector(pts[12]) + R * 0.0066), 0.0011, K.glow('ci_led', (0.2, 1.0, 0.5), 0.0), name='ci_led')
    coil = K.cyl(tuple(P + N * 0.0035), 0.0155, 0.0055, plastic('coil', (0.12, 0.12, 0.13)), name='ci_coil'); orient(coil, N)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0118, minor_radius=0.0007, location=tuple(P + N * 0.0064)); rg = bpy.context.object
    rg.name = 'ci_coilring'; rm = K.glow('ci_coilglow', (0.25, 0.75, 1.0), 0.0); rg.data.materials.append(rm); orient(rg, N)
    a = Vector(pts[7]) + R * 0.004; b = P + N * 0.003 - (P - a).normalized() * 0.014
    cab_pts = _bez(a, a + R * 0.012 + up * 0.006, b + R * 0.010, b, 20)
    cable = K.poly_curve(cab_pts, 0.0011, plastic('cable', (0.10, 0.10, 0.11)), name='ci_cable')
    parts = [body, port, led, coil, rg, cable]
    for x in parts:
        x.visible_shadow = True
    return dict(parts=parts, mic=mic, P=P, N=N, coil=coil, ring=rg, ring_mat=rm, led=led, cable_pts=cab_pts, proc_pts=pts)


def carrier(D, H, name='ci_carrier'):
    """one empty that carries the whole device: lets it float beside the head, then fly onto it"""
    e = K.empty(tuple(H['ear']), name=name); bpy.context.view_layer.update()      # fresh matrix_world, else children double their offset
    for x in D['parts']:
        mw = x.matrix_world.copy(); x.parent = e; x.matrix_world = mw
    return e


def key_carrier(e, H, keys):
    """keys: [(t, offset Vector in world, spin deg about up)] -> keyed on the empty, in frame-1 world space (pin it first)"""
    piv = H['ear']; pin([e], H)
    for t, off, spin in keys:
        Mw = Matrix.Translation(piv + off) @ Matrix.Rotation(math.radians(spin), 4, H['up'])
        e.matrix_basis = Mw; e.keyframe_insert('location', frame=F(t)); e.keyframe_insert('rotation_euler', frame=F(t))


ORBIT = 22.0      # degrees of orbit per camera angle: keeps every shot moving (Zack shots never sit still)


JOURNEY = 0.42    # seconds the camera FLIES from one angle to the next (Zack: one continuous move, no hard cut)
PUSH = 0.38       # extra push-in during every angle (fraction of the distance to the target): big scale change


def _pose(sg, t, k, ph):
    u0 = (t - sg[0]) / max(sg[1] - sg[0], 1e-6); u0 = min(max(u0, 0.0), 1.0)
    u = K.ease(u0) * 0.7 + 0.3 * u0
    loc = Vector(sg[2]).lerp(Vector(sg[3]), u); tgt = Vector(sg[4]).lerp(Vector(sg[5]), u)
    ang = math.radians(ORBIT) * (1 if k % 2 == 0 else -1) * (u - 0.5)
    loc = tgt + Matrix.Rotation(ang, 3, 'Z') @ (loc - tgt)
    loc = tgt + (loc - tgt) * (1.0 - PUSH * u)
    sh = sg[9]
    loc += Vector((math.sin(t * 2.1 + ph[0]), math.sin(t * 1.7 + ph[1]), math.sin(t * 2.5 + ph[2]))) * sh
    tgt += Vector((math.sin(t * 1.3 + ph[3]), math.sin(t * 1.9 + ph[4]), math.sin(t * 1.6 + ph[5]))) * sh * 0.6
    fp = Vector(sg[8]) if sg[8] is not None else tgt
    return loc, tgt, sg[6], sg[7], fp


def cams(segs, dur, focus_default=None):
    """segs: [(t0, t1, loc0, loc1, tgt0, tgt1, lens, fstop, focus_point or None, shake)] -> one camera that keeps moving:
    each angle pushes in and orbits, and the change to the next angle is a fast continuous FLIGHT (arcing out so it never
    passes through the head), not a cut."""
    c = K.camera(segs[0][6]); c.data.clip_start = 0.005; c.data.dof.use_dof = True
    n = int(round(dur * FPS)); rnd = random.Random(9); ph = [rnd.random() * 9 for _ in range(6)]
    for fr in range(n + 1):
        t = fr / FPS
        k = next((i for i, g in enumerate(segs) if g[0] <= t < g[1]), len(segs) - 1); sg = segs[k]
        loc, tgt, lens, fst, fp = _pose(sg, t, k, ph)
        if k + 1 < len(segs) and t > segs[k][1] - JOURNEY / 2:          # flying out to the next angle
            nk = k + 1; tc = segs[k][1]
        elif k > 0 and t < sg[0] + JOURNEY / 2:                          # arriving from the previous angle
            nk = k; k = k - 1; tc = sg[0]
        else:
            nk = None
        if nk is not None:
            s_ = min(max((t - (tc - JOURNEY / 2)) / JOURNEY, 0.0), 1.0); w = s_ * s_ * (3 - 2 * s_)
            A = _pose(segs[k], min(t, segs[k][1] - 1e-3), k, ph); B = _pose(segs[nk], max(t, segs[nk][0]), nk, ph)
            tgt = A[1].lerp(B[1], w)
            ra, rb = A[0] - A[1], B[0] - B[1]
            r = ra.lerp(rb, w); rl = (ra.length * (1 - w) + rb.length * w) * (1.0 + 0.6 * math.sin(math.pi * w))
            loc = tgt + (r.normalized() if r.length > 1e-6 else ra.normalized()) * rl
            lens = A[2] + (B[2] - A[2]) * w; fst = A[3] + (B[3] - A[3]) * w; fp = A[4].lerp(B[4], w)
        q = (tgt - loc).to_track_quat('-Z', 'Y'); c.location = loc
        c.rotation_euler = q.to_euler('XYZ', c.rotation_euler) if fr else q.to_euler('XYZ')     # no 360-degree flips
        c.data.lens = lens; c.data.dof.aperture_fstop = fst
        c.data.dof.focus_distance = max(0.01, (fp - loc).length)
        for dp in ('location', 'rotation_euler'): c.keyframe_insert(dp, frame=1 + fr)
        for dp in ('lens', 'dof.aperture_fstop', 'dof.focus_distance'): c.data.keyframe_insert(dp, frame=1 + fr)
    bpy.context.scene.camera = c
    return c


def jolt(c, t, amp=0.003, dur=0.25):
    k0 = F(t); n = int(dur * FPS)
    for i in range(n):
        bpy.context.scene.frame_set(k0 + i); d = amp * (1 - i / n) * (1 if i % 2 else -1)
        c.location.z += d; c.keyframe_insert('location', frame=k0 + i)


def flash_ring(center, normal, t, r0, r1, col=(0.3, 0.8, 1.0), life=0.45, es=30.0, thick=0.04, name='fring'):
    """a glowing ring that bursts out from center (snap / pulse / sound hit) and fades"""
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=thick, location=tuple(center)); o = bpy.context.object; o.name = name
    m = K.glow(name, col, 0.0); o.data.materials.append(m); orient(o, normal); o.visible_shadow = False
    s = o.scale
    for tt, r, e in ((t - 0.01, r0, 0.0), (t, r0, es), (t + life * 0.5, r0 + (r1 - r0) * 0.75, es * 0.5), (t + life, r1, 0.0)):
        o.scale = (r, r, r); o.keyframe_insert('scale', frame=F(tt))
        sk = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; sk.default_value = e; sk.keyframe_insert('default_value', frame=F(tt))
    return o


def pulse_train(path, t0, t1, n, col=(0.3, 0.9, 1.0), size=0.0016, es=60.0, travel=0.35, name='pulse'):
    """n glowing beads running along path (list of points) between t0 and t1, each taking `travel` s"""
    P = [Vector(p) for p in path]; L = [0.0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    def at(u):
        d = u * L[-1]
        for i in range(len(P) - 1):
            if L[i + 1] >= d: return P[i].lerp(P[i + 1], (d - L[i]) / max(L[i + 1] - L[i], 1e-9))
        return P[-1]
    m = K.glow(name, col, es); out = []
    for k in range(n):
        ts = t0 + (t1 - t0 - travel) * k / max(1, n - 1)
        b = K.sphere(tuple(P[0]), size, m, name=name); b.visible_shadow = False; b.scale = (0.001,) * 3
        b.keyframe_insert('scale', frame=F(ts) - 1); b.scale = (1, 1, 1); b.keyframe_insert('scale', frame=F(ts))
        for j in range(7):
            u = j / 6; b.location = at(u); b.keyframe_insert('location', frame=F(ts + travel * u))
        b.keyframe_insert('scale', frame=F(ts + travel)); b.scale = (0.001,) * 3; b.keyframe_insert('scale', frame=F(ts + travel) + 1)
        out.append((b, ts + travel))
    return out


def key_emit(m, keys):
    s = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for t, v in keys: s.default_value = v; s.keyframe_insert('default_value', frame=F(t))


def xray(objs, col=(0.35, 0.72, 1.0), edge=5.0, core=0.03, name='xray'):
    """see-through glowing skin: bright at the silhouette, almost clear where the skin faces the camera"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = core
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = edge
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lw.outputs['Facing'], pw.inputs[0]); nt.links.new(pw.outputs[0], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    for o in objs:
        if o.type not in ('MESH', 'CURVES', 'CURVE'): continue
        nm = o.name.lower()
        if any(k in nm for k in ('lash', 'brow', 'tongue')): o.hide_render = True; continue
        if o.type == 'MESH':
            o.data.materials.clear(); o.data.materials.append(m)
        o.visible_shadow = False
    sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 24
    return m


def cochlea(center, axis, r0, name='coch', turns=2.6, mat=None, electrodes=12, wire_turns=1.5):
    """snail-shell spiral tube + 3 balance loops; electrode array along the inside; nerve fibres from each contact
    into the centre and down the axis. Returns dict(contacts=[(obj, mat)], fibres=[(obj, mat)], path=[pts])"""
    C = Vector(center); ax = Vector(axis).normalized()
    q = ax.to_track_quat('Z', 'Y'); Rm = q.to_matrix()
    th_max = turns * 2 * math.pi; b = math.log(4.0) / th_max
    def sp(th, k=1.0):
        r = r0 * math.exp(-b * th) * k
        return C + Rm @ Vector((r * math.cos(th), r * math.sin(th), 0.55 * r0 * th / th_max))
    n = 90
    pts = [tuple(sp(th_max * i / n)) for i in range(n + 1)]
    m = mat or K.mat(name + '_m', (0.85, 0.58, 0.52), 0.0, 0.35, alpha=0.42, sss=0.2)
    tube = K.poly_curve(pts, r0 * 0.36, m, name=name); tube.data.use_fill_caps = True
    for i, p in enumerate(tube.data.splines[0].points): p.radius = math.exp(-b * th_max * i / n) * (1.0 if i < n else 0.5)
    tube.visible_shadow = False
    # balance loops (semicircular canals) at the base
    for k, (u, v) in enumerate(((1, 0), (0, 1), (0.7, 0.7))):
        a = Rm @ Vector((u, v, 0)).normalized(); bb = ax.cross(a).normalized() if k < 2 else ax
        cc = C + Rm @ Vector((-1.6 * r0, 0.2 * r0 * k, 0.4 * r0 * k))
        lp = [tuple(cc + a * (0.75 * r0 * math.cos(t)) + bb * (0.75 * r0 * math.sin(t)) + a * 0.75 * r0) for t in [2 * math.pi * i / 40 for i in range(41)]]
        o = K.poly_curve(lp, r0 * 0.10, m, name=name + '_loop'); o.visible_shadow = False
    # electrode array: inside the tube, from the base to wire_turns
    wn = int(n * wire_turns / turns)
    wpts = [tuple(sp(th_max * i / n, 0.93)) for i in range(wn + 1)]
    wm = K.mat(name + '_wire', (0.92, 0.92, 0.9), 0.3, 0.3)
    wire = K.poly_curve(wpts, r0 * 0.07, wm, name=name + '_wire'); wire.visible_shadow = False
    contacts, fibres = [], []
    for k in range(electrodes):
        i = int(wn * (k + 0.5) / electrodes); th = th_max * i / n
        cm = K.glow(f'{name}_c{k}', (1.0, 0.85, 0.35), 0.4)
        s = K.sphere(tuple(sp(th, 0.93)), r0 * 0.095, cm, name=f'{name}_c{k}'); s.visible_shadow = False
        contacts.append((s, cm))
        fm = K.glow(f'{name}_f{k}', (1.0, 0.45, 0.2), 0.0)
        p0 = sp(th, 0.75); mid = C + Rm @ Vector((0, 0, 0.55 * r0 * th / th_max))
        fp = [tuple(p0.lerp(mid, u)) for u in (0, 0.33, 0.66, 1.0)] + [tuple(C + Rm @ Vector((0.1 * r0, 0, -z * r0))) for z in (0.3, 0.8, 1.4, 2.2)]
        fo = K.poly_curve(fp, r0 * 0.022, fm, name=f'{name}_f{k}'); fo.visible_shadow = False
        fibres.append((fo, fm))
    return dict(contacts=contacts, fibres=fibres, wire_end=Vector(wpts[0]), tube=tube, Rm=Rm)


def fire_sequence(CO, t0, gap, t_end):
    """contacts fire one after another (bright gold flash), and each lights its nerve fibre for a moment"""
    for k, ((s, cm), (fo, fm)) in enumerate(zip(CO['contacts'], CO['fibres'])):
        tk = t0 + k * gap
        if tk > t_end: break
        key_emit(cm, [(tk - 0.05, 0.4), (tk, 40.0), (tk + 0.25, 3.0)])
        key_emit(fm, [(tk - 0.02, 0.0), (tk + 0.05, 25.0), (tk + 0.6, 6.0)])
        fo.data.bevel_factor_end = 0.0; fo.data.keyframe_insert('bevel_factor_end', frame=F(tk))
        fo.data.bevel_factor_end = 1.0; fo.data.keyframe_insert('bevel_factor_end', frame=F(tk + 0.3))


def scene_actor(dur, xr=False, top=None, bottom=None):
    if top: studio(top, bottom)
    else: studio()
    arm, new = actor(int(dur * FPS) + 2)
    H = head_frame(arm)
    if xr: xray(new)
    return arm, new, H


# ------------------------------------------------------------------ shots
def s_hook(dur):        # 0 "This man can't hear a single sound."  face push-in, cut on "single" to the silent ear
    arm, new, H = scene_actor(dur)
    ec, f, up, R, ear = H['ec'], H['f'], H['up'], H['R'], H['ear']
    a0 = ec + f * 0.80 + R * 0.30 + up * 0.05; a1 = ec + f * 0.58 + R * 0.22 + up * 0.04
    b0 = ear + R * 0.36 - f * 0.12 + up * 0.03; b1 = ear + R * 0.28 - f * 0.08 + up * 0.02
    cams([(0, 1.45, a0, a1, ec - up * 0.02, ec - up * 0.03, 85, 2.2, ec + R * 0.03, 0.0015),
          (1.45, dur + 1, b0, b1, ear + up * 0.01, ear, 100, 11.0, ear, 0.001)], dur)


def s_device(dur):      # 1 "But this little device"  the processor + coil float beside his head and turn slowly
    arm, new, H = scene_actor(dur)
    D = device(H); e = carrier(D, H)
    off = H['R'] * 0.20 + H['f'] * 0.10 + H['up'] * 0.02
    key_carrier(e, H, [(0, off, -40), (dur + 0.2, off + H['up'] * 0.01, 15)])
    K.point('ci_devlight', tuple(H['ear'] + off + H['R'] * 0.12 + H['f'] * 0.05), 3.0, (0.6, 0.85, 1.0), r=0.03)
    key_emit(D['ring_mat'], [(0, 2.0), (0.9, 2.0), (1.0, 25.0), (1.5, 6.0)])
    key_emit(bpy.data.materials['ci_led'], [(0, 0.0), (0.95, 0.0), (1.0, 30.0)])
    dc = H['ear'] + off
    cams([(0, 0.95, dc + H['R'] * 0.55 + H['f'] * 0.38, dc + H['R'] * 0.48 + H['f'] * 0.33, dc - H['R'] * 0.05, dc - H['R'] * 0.06, 60, 8.0, dc, 0.001),
          (0.95, dur + 1, dc + H['R'] * 0.24 + H['f'] * 0.10 + H['up'] * 0.04, dc + H['R'] * 0.20 + H['f'] * 0.08 + H['up'] * 0.03, dc, dc, 100, 22.0, dc, 0.0008)], dur)


def s_snap(dur):        # 2 "snaps onto his head with a magnet."  it flies on, the coil SNAPS (flash + jolt) on "snaps"
    arm, new, H = scene_actor(dur)
    D = device(H); e = carrier(D, H)
    off = H['R'] * 0.20 + H['f'] * 0.10 + H['up'] * 0.02
    key_carrier(e, H, [(0, off * 0.55, 10), (0.30, H['R'] * 0.012, 0), (0.42, Vector((0, 0, 0)), 0)])
    N = D['N']; P = D['P']
    flash_ring(P + N * 0.006, N, 0.42, 0.012, 0.05, life=0.5, es=40.0, thick=0.05, name='snapring')
    key_emit(D['ring_mat'], [(0, 1.0), (0.40, 1.0), (0.42, 40.0), (0.9, 6.0), (1.6, 6.0), (1.68, 30.0), (2.2, 8.0)])
    flash_ring(P + N * 0.006, N, 1.68, 0.014, 0.035, life=0.6, es=20.0, thick=0.04, name='magring')
    ear, R, f, up = H['ear'], H['R'], H['f'], H['up']
    tgt = P * 0.6 + ear * 0.4
    c = cams([(0, 1.6, tgt + R * 0.40 + f * 0.05 + up * 0.06, tgt + R * 0.34 + f * 0.04 + up * 0.05, tgt, tgt, 85, 11.0, tgt, 0.0008),
              (1.6, dur + 1, P + N * 0.16 + f * 0.05 + up * 0.03, P + N * 0.13 + f * 0.04 + up * 0.02, P, P, 100, 22.0, P, 0.0006)], dur)
    jolt(c, 0.42, 0.004)
    pin([o for o in bpy.data.objects if o.name.startswith(('snapring', 'magring'))], H)


def s_mic(dur):         # 3 "A microphone catches the sound,"  green sound rings sweep in from the front and hit the mic
    arm, new, H = scene_actor(dur)
    D = device(H); pin(D['parts'], H)
    mic, R, f, up, ear = D['mic'], H['R'], H['f'], H['up'], H['ear']
    src = mic + f * 0.45 + R * 0.10
    for k in range(6):
        t = 0.25 + k * 0.38
        flash_ring(src, (mic - src).normalized(), t, 0.02, 0.5, col=(0.35, 1.0, 0.55), life=0.75, es=18.0, thick=0.012, name=f'snd{k}')
    key_emit(bpy.data.materials['ci_led'], [(0, 0.0)] + [(0.25 + k * 0.38 + 0.45, 30.0) for k in range(6)])
    pin([o for o in bpy.data.objects if o.name.startswith('snd')], H)
    cams([(0, 1.1, ear + R * 0.42 + f * 0.30 + up * 0.04, ear + R * 0.36 + f * 0.26 + up * 0.04, ear + f * 0.06, ear + f * 0.05, 50, 8.0, mic, 0.001),
          (1.1, dur + 1, mic + R * 0.12 + f * 0.09 + up * 0.03, mic + R * 0.10 + f * 0.07 + up * 0.025, mic, mic, 100, 22.0, mic, 0.0006)], dur)


def s_pulses(dur):      # 4 "turns it into tiny electric pulses,"  blue beads race up the cable into the coil
    arm, new, H = scene_actor(dur)
    D = device(H); pin(D['parts'], H)
    path = D['cable_pts']
    beads = pulse_train(path, 0.35, dur, 9, travel=0.32)
    pin([b for b, _ in beads], H)
    key_emit(D['ring_mat'], [(0, 1.0)] + sum([[(te - 0.02, 3.0), (te, 30.0)] for _, te in beads], []))
    key_emit(bpy.data.materials['ci_led'], [(0, 20.0)])
    R, f, up = H['R'], H['f'], H['up']
    mid = Vector(path[len(path) // 2]); P = D['P']
    cams([(0, 1.45, Vector(path[0]) + R * 0.14 + f * 0.04 - up * 0.02, mid + R * 0.13 + f * 0.05, Vector(path[0]), mid, 100, 22.0, None, 0.0006),
          (1.45, dur + 1, P + R * 0.12 - f * 0.06 + up * 0.05, P + R * 0.10 - f * 0.05 + up * 0.04, P, P, 100, 22.0, P, 0.0005)], dur)


def s_skin(dur):        # 5 "and beams them through his skin."  cut-away of the scalp (wet skin, fat, muscle, bone): pulses cross the layers to the implant
    studio()
    Z = 1.15; W = 0.5
    layers = [('ci_epi', 0.022, 'skin'), ('ci_fat', 0.06, 'fat'), ('ci_mus', 0.065, 'muscle'), ('ci_bone', 0.06, 'bone')]
    z = Z; zs = {}
    for nm, th, kind in layers:
        o = K.box((0, W / 2, z - th / 2), (W, W, th), tissue(nm, kind, 2.0), bevel=0.004, name=nm)
        lumpy(o, amt=0.0035 if kind != 'skin' else 0.002, scale=14.0)
        zs[kind] = (z, z - th); z -= th
    top = Z
    coil = K.cyl((0, 0, top + 0.017), 0.11, 0.026, plastic('coil5', (0.10, 0.10, 0.11)), bevel=0.008, name='coil5')
    ring_m = K.glow('ci_coilring5', (0.4, 0.85, 1.0), 6.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.105, minor_radius=0.004, location=(0, 0, top + 0.031)); cr = bpy.context.object; cr.data.materials.append(ring_m)
    rz = zs['muscle'][0] - 0.012                               # implant sits under the fat, on the muscle
    rx = K.cyl((0, 0, rz), 0.10, 0.016, K.mat('ci_rx', (0.80, 0.80, 0.82), 0.6, 0.25), bevel=0.004, name='rx5')
    rxm = K.glow('ci_rxglow', (0.3, 0.8, 1.0), 0.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.078, minor_radius=0.005, location=(0, 0, rz + 0.009)); rr = bpy.context.object; rr.data.materials.append(rxm)
    hits = []
    for k in range(7):                                           # glowing energy waves: wobbly rings that fall through the layers
        t = 0.25 + k * 0.3
        bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.0022, major_segments=96, location=(0, 0, top)); o = bpy.context.object; o.name = f'beam{k}'
        wv = o.modifiers.new('wave', 'DISPLACE'); tx = bpy.data.textures.new(f'bw{k}', 'WOOD'); tx.wood_type = 'RINGNOISE'; tx.noise_scale = 0.05
        wv.texture = tx; wv.strength = 0.012; wv.direction = 'Z'
        m = K.glow(f'beam{k}', (0.1, 1.0, 0.45), 0.0); o.data.materials.append(m); o.visible_shadow = False
        for tt, zz, e in ((t - 0.01, top, 0.0), (t, top, 8.0), (t + 0.34, rz + 0.012, 6.0), (t + 0.38, rz + 0.012, 0.0)):
            o.location.z = zz; o.keyframe_insert('location', frame=F(tt)); key_emit(m, [(tt, e)])
        hits.append(t + 0.34)
    key_emit(rxm, [(0, 0.0)] + sum([[(h - 0.02, 2.0), (h, 30.0)] for h in hits], []))
    key_emit(ring_m, [(0, 4.0)] + sum([[(h - 0.36, 4.0), (h - 0.34, 30.0)] for h in hits], []))
    bpy.context.scene.view_settings.exposure = -0.8
    cams([(0, 1.25, (0.46, -0.70, Z + 0.22), (0.40, -0.62, Z + 0.18), (0.0, 0.02, Z - 0.07), (0.0, 0.02, Z - 0.08), 50, 8.0, (0.0, -0.02, Z - 0.06), 0.002),
          (1.25, dur + 1, (0.16, -0.48, Z - 0.03), (0.13, -0.42, Z - 0.04), (0.0, 0.0, Z - 0.075), (0.0, 0.0, Z - 0.08), 50, 11.0, (0.0, -0.01, Z - 0.07), 0.0012)], dur)


def _inner(H, D):
    """receiver under the skin, the wire's path to the cochlea, cochlea centre + axis (x-ray shots, slightly enlarged)"""
    P, N, R, f, up, ear = D['P'], D['N'], H['R'], H['f'], H['up'], H['ear']
    rx = P - N * 0.007
    co = ear - R * 0.045 + f * 0.012 - up * 0.008
    wire = _bez(rx - up * 0.012, rx - up * 0.045 - R * 0.004 + f * 0.01, co + up * 0.03 + R * 0.012 - f * 0.01, co + up * 0.006, 30)
    return rx, co, wire


def xray_head(dur, brain=False):
    arm, new, H = scene_actor(dur, xr=True, top=(0.10, 0.42, 0.66), bottom=(0.01, 0.07, 0.14))
    D = device(H); pin(D['parts'], H)
    rx, co, wire = _inner(H, D)
    rxo = K.cyl(tuple(rx), 0.013, 0.004, K.mat('ci_rx_in', (0.9, 0.9, 0.92), 0.3, 0.3), name='rx_in'); orient(rxo, D['N'])
    rxg = K.glow('ci_rxg', (0.3, 0.85, 1.0), 6.0)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.011, minor_radius=0.0008, location=tuple(rx)); rg = bpy.context.object; rg.data.materials.append(rxg); orient(rg, D['N'])
    wm = K.glow('ci_wireglow', (1.0, 0.75, 0.3), 8.0)
    w = K.poly_curve(wire, 0.0009, wm, name='ci_wire')
    CO = cochlea(co, H['R'] + H['f'] * 0.3, 0.0065, name='coch_in', electrodes=8)
    parts = [rxo, rg, w, CO['tube']] + [o for o in bpy.data.objects if o.name.startswith('coch_in')]
    pin(list(dict.fromkeys(parts)), H)
    return arm, H, D, rx, co, w, wm, CO


def s_wire(dur):        # 6 "A thin wire runs deep into his inner ear,"  X-ray head: the wire grows from the implant to the cochlea
    arm, H, D, rx, co, w, wm, CO = xray_head(dur)
    K.grow_curve(w, 0.5, 2.5)
    key_emit(bpy.data.materials['ci_rxg'], [(0, 4.0), (0.45, 4.0), (0.55, 30.0), (1.0, 8.0)])
    R, f, up, ear, c = H['R'], H['f'], H['up'], H['ear'], H['c']
    mid = rx * 0.5 + co * 0.5
    cams([(0, 1.5, c + R * 0.75 + f * 0.40 + up * 0.10, c + R * 0.62 + f * 0.33 + up * 0.08, c + R * 0.02, c + R * 0.03, 50, 8.0, mid, 0.0015),
          (1.5, dur + 1, mid + R * 0.34 + f * 0.14 + up * 0.03, co + R * 0.28 + f * 0.12 + up * 0.01, mid, co, 50, 11.0, co, 0.0008)], dur)


def s_cochlea(dur):     # 7 "and zaps the nerve at different spots."  big cochlea: contacts fire in turn, nerve fibres light up
    studio()
    C = Vector((0, 0, 1.25))
    CO = cochlea(C, (0.25, -1, 0.35), 0.13, name='coch', electrodes=12, mat=tissue('coch_t', 'cochlea', 1.6, alpha=0.82))
    bpy.context.scene.view_settings.exposure = -0.2
    fire_sequence(CO, 0.45, 0.17, dur)
    K.point('coch_glow', (0.2, -0.5, 1.5), 15.0, (1.0, 0.7, 0.5), r=0.1)
    cams([(0, 1.4, C + Vector((0.55, -1.05, 0.30)), C + Vector((0.40, -0.95, 0.25)), C, C + Vector((0, 0, 0.01)), 50, 5.6, C, 0.003),
          (1.4, dur + 1, C + Vector((-0.42, -0.92, 0.10)), C + Vector((-0.36, -0.80, 0.07)), C + Vector((0.05, 0, -0.03)), C + Vector((0.05, 0, -0.04)), 50, 4.0, C, 0.002)], dur)


def s_brain(dur):       # 8 "His brain hears it as sound."  signal races up the nerve, the hearing part of the brain lights up; pull back
    arm, H, D, rx, co, w, wm, CO = xray_head(dur)
    fire_sequence(CO, 0.0, 0.06, 0.6)
    R, f, up, c, left = H['R'], H['f'], H['up'], H['c'], H['left']
    br = c + up * 0.045 + R * 0.035
    nerve = _bez(co, co - up * 0.005 - R * 0.015, br - up * 0.03 + R * 0.01, br, 24)
    nm = K.glow('ci_nerve', (1.0, 0.55, 0.25), 20.0)
    nv = K.poly_curve(nerve, 0.0012, nm, name='ci_nerve'); K.grow_curve(nv, 0.25, 0.85)
    bm = K.glow('ci_brain', (1.0, 0.6, 0.3), 0.0)
    g = K.sphere(tuple(br), 0.025, bm, name='ci_brain'); g.scale = (1.0, 1.4, 0.8); g.visible_shadow = False
    key_emit(bm, [(0, 0.0), (0.85, 0.0), (0.95, 14.0), (1.5, 6.0), (2.4, 9.0)])
    for k in range(3):
        flash_ring(br, R, 0.95 + k * 0.35, 0.02, 0.12, col=(1.0, 0.7, 0.35), life=0.7, es=10.0, thick=0.02, name=f'bring{k}')
    pin([nv, g] + [o for o in bpy.data.objects if o.name.startswith('bring')], H)
    cams([(0, dur + 1, c + R * 0.30 + f * 0.25 + up * 0.04, c + R * 0.85 + f * 0.75 + up * 0.10, br * 0.6 + co * 0.4, c, 50, 4.0, br, 0.001)], dur)


def s_hear(dur):        # 9 woman: "Can you hear me?"  him: "Yes... I can!"  (lips on both)
    studio()
    arm, new = crew.seated(ACTOR, hips=HIPS, face=FACE, frames=int(dur * FPS) + 2, arms='lap', idle=1.0, seed=4,
                           acts=[(0, {'pitch': 4, 'lean': 0.0}), (0.75, {'pitch': 4}), (0.95, {'pitch': -6, 'lean': 0.06, 'body': 0.2}), (dur, {'pitch': -4, 'lean': 0.08})])
    for o in new:
        if any(k in o.name.lower() for k in ('beard', 'moustache', 'mustache')): o.hide_render = True
        if o.type == 'MESH' and any(k in o.name.lower() for k in ('casualsuit', 'tshirt', 't-shirt', 'shirt')):
            o.data.materials.clear(); o.data.materials.append(K.mat('tee', (0.730, 0.084, 0.069), 0.0, 0.75))
    skin_detail(new)
    H = head_frame(arm); D = device(H); pin(D['parts'], H)
    wpos = Vector((0.62, -0.95, 0.55)); wface = math.atan2(-wpos.y, -wpos.x)
    warm, wnew = crew.seated('woman_young', hips=tuple(wpos), face=wface, frames=int(dur * FPS) + 2, arms='lap', idle=1.0, seed=8)
    skin_detail(wnew)
    wh = crew.head_pos(warm) + Vector((0, 0, 0.08))
    ec = H['ec']
    cams([(0, 0.95, ec + Vector((0.22, 0.30, 0.06)), ec + Vector((0.20, 0.26, 0.05)), wh, wh, 85, 2.8, wh, 0.001),
          (0.95, dur + 1, wh + (ec - wh).normalized() * 0.25 + Vector((-0.05, 0, -0.02)), wh + (ec - wh).normalized() * 0.40 + Vector((-0.05, 0, -0.02)), ec - H['up'] * 0.02, ec - H['up'] * 0.02, 85, 2.4, ec, 0.0012)], dur)


SHOTS = [s_hook, s_device, s_snap, s_mic, s_pulses, s_skin, s_wire, s_cochlea, s_brain, s_hear, p_face, p_macro, p_wide]
