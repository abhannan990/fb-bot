"""How It's Made (Factory channel): How Do They Get the Stripes Into Toothpaste?  (edited reel, studio-set format)
Look: one reusable studio set (blue gradient backdrop + grey wood deck, soft light), a hand doing the tiny process in
close-up, X-ray cut-away of the tube (white carrier paste, coloured stripe paste at the neck, the thin pipe with holes),
then the factory: tubes stand cap-down and are filled through the open end, then hot jaws crimp it flat.
Facts: Wikipedia 'Toothpaste' (striped toothpaste, Marraffino 1955: carrier at the crimp end, stripe material between it
and the top, thin pipe from the nozzle with side holes) and 'Toothpaste tube' (far end folded/sealed after filling).
Story + edit plan: story3/reels/first3.json 'stripes'."""
import bpy, bmesh, math, os, random
from mathutils import Vector
from story4 import kit as K
from story4.scenes import gunner as G
from story4.scenes.gunner2 import keycam, smooth
from story4.scenes.sub import multi_cam

F = lambda t: 1 + int(round(t * K.FPS))
TZ = 0.5                                      # tube axis height above the deck
flat = G.flat
RED, BLUE, WHITE = (0.85, 0.06, 0.05), (0.05, 0.3, 0.9), (0.93, 0.93, 0.92)


# ------------------------------------------------------------------ studio set
def studio():
    sc = bpy.context.scene; w = bpy.data.worlds.new('studio'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.25, 0.55, 0.95, 1)
    ramp.color_ramp.elements[1].position = 0.45; ramp.color_ramp.elements[1].color = (0.03, 0.14, 0.42, 1)
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    deck = flat('deck', (0.3, 0.31, 0.33), 0.7); seam = flat('seam', (0.25, 0.26, 0.28), 0.8)
    K.box((0, 0, -0.1), (40, 30, 0.2), deck, name='deck')
    for k in range(-15, 16):
        b = K.box((0, k * 0.9, 0.001), (40, 0.025, 0.004), seam, name='seam'); b['no_ink'] = 1
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.6; sun.color = (1.0, 0.96, 0.9); sun.angle = math.radians(8)
    so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(40), 0, math.radians(200))
    K.area('key', (2, -4, 6), 900, 5, (1.0, 0.97, 0.92), (0, 0, 0.5))
    K.area('rim', (-3, 5, 4), 500, 4, (0.6, 0.75, 1.0), (0, 0, 0.5))


# ------------------------------------------------------------------ materials
def glassish(name, col, es, blend=0.5, tint=(1, 1, 1)):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; out = nt.nodes['Material Output']; nt.nodes.remove(nt.nodes['Principled BSDF'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tint, 1)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = es
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = blend
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lw.outputs['Facing'], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


def skin_mat(name, col, xkeys=None):
    """solid flat material that can fade to x-ray glass: xkeys [(t, 0 solid .. 1 glass)]"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; out = nt.nodes['Material Output']; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = 0.45
    try: p.inputs['Specular IOR Level'].default_value = 0.25
    except Exception: pass
    if xkeys is None: return m
    g = glassish('xglass', (0.45, 0.85, 1.0), 0.8, 0.3); gn = nt.nodes.new('ShaderNodeGroup') if False else None
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.45, 0.85, 1.0, 1); em.inputs['Strength'].default_value = 0.8
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.3
    gx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lw.outputs['Facing'], gx.inputs[0]); nt.links.new(tr.outputs[0], gx.inputs[1]); nt.links.new(em.outputs[0], gx.inputs[2])
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(p.outputs[0], mx.inputs[1]); nt.links.new(gx.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    for t, v in xkeys: mx.inputs[0].default_value = v; mx.inputs[0].keyframe_insert('default_value', frame=max(1, F(t)))
    return m


# ------------------------------------------------------------------ the tube (lying, nozzle toward -X)
def loft(name, x0, x1, ry, rz, m, n=30, seg=40, parent=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []
    for i in range(n + 1):
        u = i / n; x = x0 + (x1 - x0) * u
        rings.append([bm.verts.new((x, ry(u) * math.cos(2 * math.pi * j / seg), rz(u) * math.sin(2 * math.pi * j / seg))) for j in range(seg)])
    for i in range(n):
        for j in range(seg): bm.faces.new((rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % seg], rings[i][(j + 1) % seg]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    if parent: o.parent = parent
    return o


RY = lambda u: 0.42 + 0.2 * u
RZ = lambda u: max(0.035, 0.42 * (1 - u ** 1.7))
ROT_X = (0, math.radians(90), 0)          # cylinders along X
ROT_MX = (0, math.radians(-90), 0)        # cones narrowing toward -X


def tube(xkeys=None, cap=True, inside=False, label=True):
    """the tube on a root empty at (0, 0, TZ). xkeys: shell fades to x-ray glass. inside: paste, stripe paste, pipe + holes.
    returns dict(root, pipe, holes, red, white, shell)"""
    root = K.empty((0, 0, TZ), name='tuberoot'); body = skin_mat('tubeskin', WHITE, xkeys); band = skin_mat('tubeband', BLUE, xkeys)
    shell = [loft('tube', -1.6, 1.6, RY, RZ, body, parent=root)]
    if label: shell.append(loft('tubeband', -0.9, 0.5, lambda u: RY((u * 1.4 + 0.7) / 3.2) + 0.006, lambda u: RZ((u * 1.4 + 0.7) / 3.2) + 0.006, band, parent=root))
    sh = K.cone((-1.7, 0, 0), 0.42, 0.16, 0.2, body, rot=ROT_MX, v=48, name='tube'); sh.parent = root; shell.append(sh)
    nk = K.cyl((-1.875, 0, 0), 0.16, 0.15, body, rot=ROT_X, v=48, name='tube'); nk.parent = root; shell.append(nk)
    cr = K.box((1.66, 0, 0), (0.14, 1.26, 0.07), body, name='tube'); cr.parent = root; shell.append(cr)
    for k in range(5):
        r = K.box((1.6 + 0.03 * k, 0, 0.037), (0.012, 1.24, 0.01), flat('ridge', (0.8, 0.8, 0.8)), name='tube'); r.parent = root; shell.append(r)
    if cap:
        cp = K.cyl((-2.17, 0, 0), 0.25, 0.44, flat('cap', (0.95, 0.95, 0.97), 0.35), rot=ROT_X, v=48, name='cap'); cp.parent = root
    out = dict(root=root, shell=shell)
    if inside:
        out['white'] = loft('whitepaste', -1.42, 1.5, lambda u: RY((u * 2.92 + 0.18) / 3.2) * 0.9, lambda u: RZ((u * 2.92 + 0.18) / 3.2) * 0.88,
                            bpy.data.materials.get('paste') or K.mat('paste', (0.95, 0.96, 0.98), 0.0, 0.5, emit=(0.9, 0.95, 1.0), es=0.25), parent=root)
        redm = glassish('stripepaste', RED, 2.0, 0.35, (1.0, 0.35, 0.3))
        a = K.cone((-1.62, 0, 0), 0.38, 0.13, 0.36, redm, rot=ROT_MX, v=22, name='stripepaste'); a.parent = root
        b = K.cyl((-1.48, 0, 0), 0.38, 0.12, redm, rot=ROT_X, v=22, name='stripepaste'); b.parent = root
        out['red'] = [a, b]
        pm = K.mat('pipe', (0.85, 0.85, 0.82), 0.0, 0.35, emit=(1.0, 0.8, 0.1), es=0.0)
        p = K.cyl((-1.6, 0, 0), 0.075, 0.75, pm, rot=ROT_X, v=16, name='pipe'); p.parent = root; out['pipe'] = (p, pm)
        hm = K.mat('holes', (0.03, 0.03, 0.03), 0.0, 0.4, emit=(1.0, 0.2, 0.1), es=0.0); holes = []
        for x in (-1.5, -1.62, -1.74):
            for a_ in range(0, 360, 60):
                h = K.sphere((x, 0.075 * math.cos(math.radians(a_ + (30 if x == -1.62 else 0))), 0.075 * math.sin(math.radians(a_ + (30 if x == -1.62 else 0)))), 0.022, hm, name='hole')
                h.parent = root; holes.append(h)
        out['holes'] = (holes, hm)
    for o in root.children_recursive:
        if o.type == 'MESH': o['no_ink'] = 1
    return out


def hand(loc, rot_z=0.0, name='hand'):
    """stylized hand over the tube: palm on top, four fingers curling down the NEAR side (toward the camera at -Y),
    thumb on the far side, sleeve going up and away (+Y, +Z)"""
    skin = bpy.data.materials.get('skinf') or flat('skinf', (0.86, 0.6, 0.45), 0.6); sl = bpy.data.materials.get('sleeve') or flat('sleeve', (0.15, 0.3, 0.6), 0.8)
    h = K.empty(loc, rot=(0, 0, rot_z), name=name)
    pm = K.sphere((0, 0.05, 0.08), 0.33, skin, name='palm'); pm.parent = h; pm.scale = (1.0, 0.88, 0.34)
    fingers = []
    for k in range(4):
        piv = K.empty((-0.24 + 0.16 * k, -0.22, 0.08), name='knuckle'); piv.parent = h
        f = K.cyl((0, -0.17, 0), 0.066, 0.34, skin, rot=(math.radians(90), 0, 0), v=24, name='finger'); f.parent = piv
        for yy in (0.0, -0.34):
            tip = K.sphere((0, yy, 0), 0.066, skin, name='finger'); tip.parent = piv
        piv.rotation_euler = (math.radians(55), 0, 0); fingers.append(piv)
    tp = K.empty((0.28, 0.28, 0.06), name='thumb'); tp.parent = h
    th = K.cyl((0, 0.15, 0), 0.075, 0.3, skin, rot=(math.radians(90), 0, 0), v=24, name='finger'); th.parent = tp
    tt_ = K.sphere((0, 0.3, 0), 0.075, skin, name='finger'); tt_.parent = tp; tp.rotation_euler = (math.radians(-50), 0, math.radians(-20))
    wr = K.empty((0.05, 0.3, 0.12), rot=(math.radians(-55), 0, 0), name='wrist'); wr.parent = h
    sv = K.cyl((0, 0.7, 0), 0.24, 1.4, sl, rot=(math.radians(90), 0, 0), v=32, name='sleeve'); sv.parent = wr
    cf = K.cyl((0, 0.03, 0), 0.25, 0.08, sl, rot=(math.radians(90), 0, 0), v=32, name='sleeve'); cf.parent = wr
    wj = K.sphere((0, 0.0, 0), 0.2, skin, name='palm'); wj.parent = wr; wj.scale = (1.0, 0.6, 0.8)
    for o in h.children_recursive:
        if o.type == 'MESH': o['no_ink'] = 1
    return h, fingers, tp


def squeeze(T, H, fingers, thumb, presses, dur, depth=0.14):
    """presses [(t0, t1)]: the hand presses down, the tube flattens a little, then lets go"""
    hz = H.location.z
    keys = [(0.0, 0.0)]
    for a, b in presses: keys += [(a, 0.0), (a + 0.25, 1.0), (b, 1.0), (b + 0.3, 0.0)]
    for t, v in keys:
        H.location.z = hz - depth * v; H.keyframe_insert('location', index=2, frame=F(t))
        T.scale = (1, 1 + 0.06 * v, 1 - 0.16 * v); T.keyframe_insert('scale', frame=F(t))
        for f in fingers: f.rotation_euler = (math.radians(55 + 20 * v), 0, 0); f.keyframe_insert('rotation_euler', frame=F(t))
        thumb.rotation_euler = (math.radians(-50 - 20 * v), 0, math.radians(-20)); thumb.keyframe_insert('rotation_euler', frame=F(t))


# ------------------------------------------------------------------ the brush + striped ribbon
def brush(x0=-3.2, y=0.0, z=0.0):
    """toothbrush lying along X: handle to -X, head (bristles up) at x0"""
    hm = flat('handle', (0.1, 0.6, 0.85), 0.3); bm_ = flat('bristle', (0.96, 0.96, 0.98), 0.6); bt = flat('bristle2', (0.2, 0.75, 0.95), 0.6)
    K.box((x0 - 2.6, y, z + 0.12), (4.2, 0.36, 0.16), hm, bevel=0.06, name='handle')
    K.box((x0, y, z + 0.12), (1.35, 0.42, 0.16), hm, bevel=0.06, name='head')
    for i in range(11):                                  # tufts with rounded tips (12 Dec: no more fence posts)
        for j in range(4):
            m_ = bm_ if (i + j) % 3 else bt; x, yy = x0 - 0.6 + 0.12 * i, y - 0.15 + 0.1 * j
            K.cyl((x, yy, z + 0.29), 0.042, 0.2, m_, v=24, name='bristle'); K.sphere((x, yy, z + 0.39), 0.042, m_, name='bristle')
    return Vector((x0, y, z + 0.47))


def ribbon(start, end, t0, t1, n=20, r=0.13, seed=3):
    """ONE smooth paste ribbon (curve tube) flowing from start to end between t0 and t1, gently coiling on the
    bristles, with five coloured stripes running along it (12 Dec: no more separate blocks)"""
    wm = bpy.data.materials.get('pastew') or flat('pastew', (0.97, 0.97, 0.98), 0.35); rm = bpy.data.materials.get('paster') or flat('paster', RED, 0.35)
    bm2 = bpy.data.materials.get('pasteb') or flat('pasteb', (0.1, 0.45, 0.95), 0.35)
    A, B = Vector(start), Vector(end); d = (B - A); side = d.cross(Vector((0, 0, 1))).normalized()
    if side.length < 0.1: side = Vector((0, 1, 0))
    up = side.cross(d).normalized(); N = 48
    pts = [A + d * (k / N) + side * (0.03 * math.sin(k * 0.13)) + up * (0.02 * math.sin(k * 0.33)) for k in range(N + 1)]
    objs = []
    def tube(off_side, off_up, rad, m, nm):
        cu = bpy.data.curves.new(nm, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = rad; cu.bevel_resolution = 4
        cu.use_fill_caps = True; sp = cu.splines.new('NURBS'); sp.points.add(len(pts) - 1); sp.order_u = 4; sp.use_endpoint_u = True
        for q, p_ in zip(sp.points, pts): q.co = (*(p_ + side * off_side + up * off_up), 1)
        o = bpy.data.objects.new(nm, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m); o['no_ink'] = 1
        K.grow_curve(o, t0, t1); objs.append(o)
    tube(0, 0, r, wm, 'paste')
    for j, ang in enumerate((100, 145, 190)):              # faces the camera side (-side)
        a_ = math.radians(ang); tube(math.cos(a_) * r * 0.86, math.sin(a_) * r * 0.86, r * 0.2, rm if j != 1 else bm2, 'pastestripe')
    return objs


def cam_keys(fn, dur, lens):
    c = G.cam(lens); c.data.clip_start = 0.01; bpy.context.scene.render.motion_blur_shutter = 0.08
    return keycam(c, fn, dur)


def lerp(a, b, u): return Vector(a).lerp(Vector(b), K.ease(u))


def L3(a, b): return lambda u: lerp(a, b, u)


def mcam(dur, segs, jolts=()):
    multi_cam([(s[0], s[1], (lambda fa, ta: lambda u, t: (fa(u), ta(u)))(s[2], s[3]), s[4], s[5]) for s in segs], dur, jolts=jolts)


# ------------------------------------------------------------------ shots
# 0 "How do they get the stripes into toothpaste?"  - macro: the striped ribbon lays down on the brush (striking frame 1)
def s0(dur):
    studio(); top = brush(x0=-0.2, y=0, z=0); T = tube(cap=False, label=True)
    a, b = top + Vector((0.7, 0, 0.09)), top + Vector((-0.75, 0, 0.09)); t1 = dur * 0.95
    T['root'].rotation_euler = (0, math.radians(-25), 0)
    for t in (0, t1):
        tip = a.lerp(b, t / t1); T['root'].location = tip + Vector((1.81 + 0.25, 0.25, 0.85 + 0.55)); T['root'].keyframe_insert('location', frame=F(t))
    for fc in K.fcurves(T['root']):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    ribbon(a, b, 0.0, t1, n=22)
    G.stylize()
    mcam(dur, [(0, dur, L3((0.6, -2.5, 1.05), (0.2, -2.1, 0.95)), L3((0.0, 0, 0.6), (-0.3, 0, 0.62)), 30, 0.004)])


# 1 "Squeeze the tube, and every bit comes out striped."  - the hand squeezes, the ribbon comes out of the nozzle
def s1(dur):
    studio(); T = tube(cap=False); top = brush(x0=-3.0, y=0, z=0)
    H, fi, th = hand((-0.45, 0.0, TZ + 0.45)); H.scale = (1.25,) * 3
    ts = K.wl('squeeze', 0.2); squeeze(T['root'], H, fi, th, [(ts, dur)], dur)
    ribbon(Vector((-2.0, 0, TZ)), top + Vector((-0.4, 0, 0.05)), ts + 0.3, dur - 0.1, n=16, r=0.12)
    G.stylize()
    mcam(dur, [(0, dur, L3((-0.6, -4.0, 1.9), (-0.9, -3.4, 1.6)), L3((-1.0, 0, 0.5), (-1.4, 0, 0.5)), 30, 0.006)])


# 2 "So are the colours mixed up inside?"  - orbit; the tube turns see-through ON "inside"
def s2(dur):
    studio(); ti = K.wl('inside', dur * 0.6); T = tube(xkeys=[(0, 0.0), (ti - 0.1, 0.0), (ti + 0.25, 1.0)], inside=True)
    G.stylize()
    mcam(dur, [(0, dur, L3((0.8, -4.4, 2.0), (-0.6, -3.8, 1.6)), L3((0, 0, TZ), (-0.3, 0, TZ)), 30, 0.004)])


def xtube(dur, **kw):
    studio(); T = tube(xkeys=[(0, 1.0)], inside=True, **kw); return T


# 3 "No. It's almost all plain white paste."  - x-ray side view, the white paste glows
def s3(dur):
    T = xtube(dur); tw = K.wl('white', 0.8)
    K.pulse_emit(bpy.data.materials.get('paste'), [(0, 0.25), (tw - 0.05, 0.25), (tw + 0.15, 1.6), (tw + 0.7, 0.6)])
    G.stylize()
    mcam(dur, [(0, dur, L3((0.6, -4.2, 1.6), (0.3, -3.7, 1.4)), L3((0.0, 0, TZ), (0.0, 0, TZ)), 30, 0.003)])


# 4 "The coloured paste sits only up here, at the neck."  - push in on the red at the shoulder
def s4(dur):
    T = xtube(dur); tn = K.wl('neck', dur * 0.7)
    rm = bpy.data.materials.get('stripepaste'); em = next(n for n in rm.node_tree.nodes if n.type == 'EMISSION')
    for t, v in ((0, 2.0), (tn - 0.05, 2.0), (tn + 0.15, 5.0), (tn + 0.6, 2.6)): em.inputs['Strength'].default_value = v; em.inputs['Strength'].keyframe_insert('default_value', frame=F(t))
    G.stylize()
    mcam(dur, [(0, dur, L3((-0.4, -3.6, 1.4), (-1.5, -2.0, 0.95)), L3((-0.8, 0, TZ), (-1.65, 0, TZ)), 30, 0.003)])


def fade_red(t0, t1, a=2.0, b=0.5):
    rm = bpy.data.materials.get('stripepaste'); em = next(n for n in rm.node_tree.nodes if n.type == 'EMISSION')
    lw = next(n for n in rm.node_tree.nodes if n.type == 'LAYER_WEIGHT')
    for t, v, bl in ((0, a, 0.35), (t0, a, 0.35), (t1, b, 0.12)):
        em.inputs['Strength'].default_value = v; em.inputs['Strength'].keyframe_insert('default_value', frame=F(t))
        lw.inputs['Blend'].default_value = bl; lw.inputs['Blend'].keyframe_insert('default_value', frame=F(t))


# 5 "And the trick is this tiny pipe."  - the red turns see-through, the pipe lights up gold ON "pipe"
def s5(dur):
    T = xtube(dur); tp = K.wl('pipe', dur * 0.7); fade_red(max(0, tp - 0.5), tp)
    K.pulse_emit(T['pipe'][1], [(0, 0.0), (tp - 0.05, 0.0), (tp + 0.1, 6.0), (tp + 0.5, 2.5)]); G.stylize()
    mcam(dur, [(0, dur, L3((-1.0, -2.4, 1.15), (-1.55, -1.25, 0.8)), L3((-1.6, 0, TZ), (-1.65, 0, TZ)), 30, 0.003)])


# 6 "Look closely: it has little holes in its sides."  - macro on the pipe, the holes flash ON "holes"
def s6(dur):
    T = xtube(dur); th = K.wl('holes', dur * 0.6); fade_red(0, 0.01)
    K.pulse_emit(T['pipe'][1], [(0, 2.0)])
    K.pulse_emit(T['holes'][1], [(0, 0.0), (th - 0.05, 0.0), (th + 0.1, 25.0), (th + 0.35, 6.0), (th + 0.6, 25.0), (th + 0.9, 8.0)])
    G.stylize()
    mcam(dur, [(0, dur, L3((-1.35, -0.75, 0.8), (-1.6, -0.5, 0.65)), L3((-1.62, 0, TZ), (-1.62, 0, TZ)), 35, 0.002)])


def flow(T, t0, dur, path, col, every=0.12, size=0.05, speed=1.2, name='flow'):
    """glowing blobs moving along a polyline (tube space) from t0: shows which way the paste goes"""
    m = bpy.data.materials.get(name) or K.glow(name, col, 4.0); pts = [Vector(p) for p in path]
    segl = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]; L = sum(segl)
    def at(s):
        for i, l in enumerate(segl):
            if s <= l: return pts[i].lerp(pts[i + 1], s / max(l, 1e-6))
            s -= l
        return pts[-1]
    tb = t0
    while tb < dur:
        b = K.sphere(pts[0], size, m, name=name); b.parent = T['root']; b['no_ink'] = 1; b.scale = (0.001,) * 3; b.keyframe_insert('scale', frame=max(1, F(tb) - 1))
        life = L / speed; k = 0
        while k * 0.08 <= life:
            tt = tb + k * 0.08; b.location = at(min(L, k * 0.08 * speed)); b.scale = (1, 1, 1)
            b.keyframe_insert('location', frame=F(tt)); b.keyframe_insert('scale', frame=F(tt)); k += 1
        b.scale = (0.001,) * 3; b.keyframe_insert('scale', frame=F(tb + life) + 1); tb += every


# 7 "Squeeze, and the white paste rushes down the pipe."  - hand presses, white blobs race along the pipe to the nozzle
def s7(dur):
    T = xtube(dur); fade_red(0, 0.01); K.pulse_emit(T['pipe'][1], [(0, 1.5)])
    H, fi, th = hand((-0.4, 0.0, TZ + 0.45)); H.scale = (1.25,) * 3; ts = K.wl('squeeze', 0.1); squeeze(T['root'], H, fi, th, [(ts, dur)], dur)
    flow(T, ts + 0.2, dur, [(0.2, 0, 0), (-1.3, 0, 0), (-2.0, 0, 0)], (0.95, 0.97, 1.0), every=0.1, size=0.06, speed=2.2, name='flowwhite')
    G.stylize()
    mcam(dur, [(0, dur, L3((-0.6, -3.3, 1.5), (-1.0, -2.6, 1.2)), L3((-0.9, 0, TZ), (-1.4, 0, TZ)), 30, 0.004)])


# 8 "The squeeze also pushes the coloured paste in through the holes,"  - red drops squeeze in through the holes
def s8(dur):
    T = xtube(dur); fade_red(0, 0.01); K.pulse_emit(T['pipe'][1], [(0, 1.5)]); K.pulse_emit(T['holes'][1], [(0, 6.0)])
    flow(T, 0.0, dur, [(-1.0, 0, 0), (-2.0, 0, 0)], (0.95, 0.97, 1.0), every=0.12, size=0.055, speed=1.6, name='flowwhite')
    th = K.wl('holes', 0.5) - 0.3
    for k, (x, a) in enumerate([(-1.5, 30), (-1.62, 150), (-1.74, 270), (-1.5, 210), (-1.62, 330), (-1.74, 90)]):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        flow(T, th + 0.07 * k, dur, [(x + 0.04, 0.3 * ca, 0.3 * sa), (x, 0.08 * ca, 0.08 * sa), (x - 0.25, 0.04 * ca, 0.04 * sa)], RED, every=0.3, size=0.035, speed=0.9, name='flowred')
    G.stylize()
    mcam(dur, [(0, dur, L3((-1.2, -1.3, 0.95), (-1.5, -0.95, 0.8)), L3((-1.62, 0, TZ), (-1.65, 0, TZ)), 32, 0.002)])


# 9 "painting stripes onto the white as it comes out."  - out of the nozzle: a striped ribbon onto the brush
def s9(dur):
    studio(); T = tube(xkeys=[(0, 1.0), (dur * 0.35, 1.0), (dur * 0.6, 0.0)], inside=True, cap=False); top = brush(x0=-3.0)
    ribbon(Vector((-2.0, 0, TZ)), top + Vector((-0.4, 0, 0.05)), 0.0, dur - 0.1, n=16, r=0.12); G.stylize()
    mcam(dur, [(0, dur, L3((-1.7, -2.4, 1.1), (-2.7, -2.0, 1.0)), L3((-2.0, 0, TZ), (-2.9, 0, 0.5)), 28, 0.004)])


# ------------------------------------------------------------------ factory
def worker(loc, face=0.0, dur=3.0, seed=4):
    """factory worker: the low-poly crew figure in a white coat + white cap"""
    old = dict(G.PAL); G.PAL['suit'] = (0.9, 0.92, 0.95); G.PAL['helmet'] = (0.95, 0.95, 0.97)
    try: piv, head = G.person(None, loc, face=face, scale=1.6, dur=dur, shake=0.15, seed=seed)
    finally: G.PAL.clear(); G.PAL.update(old)
    return piv


def upright_tube(loc, fill_red=0.0, fill_white=0.0, crimp=0.0, xray=True):
    """tube standing cap-DOWN, open end up (how the filling line holds it). height 3.2. returns (root, red, white, top)"""
    r = K.empty(loc, name='uptube'); g = glassish('xglass2', (0.45, 0.85, 1.0), 0.9, 0.3) if xray else flat('tubeskin2', WHITE, 0.4)
    sh = K.cyl((0, 0, 1.6 + 0.45), 0.42, 3.2, g, v=24, name='upshell'); sh.parent = r
    cp = K.cyl((0, 0, 0.22), 0.25, 0.44, flat('cap', (0.95, 0.95, 0.97), 0.35), v=24, name='cap'); cp.parent = r
    nk = K.cone((0, 0, 0.45 + 0.1), 0.16, 0.42, 0.2, g, v=22, name='upshell'); nk.parent = r
    rp = K.empty((0, 0, 0.5), name='redpiv'); rp.parent = r
    red = K.cyl((0, 0, 0.25), 0.39, 0.5, glassish('stripepaste2', RED, 2.2, 0.35, (1, 0.35, 0.3)), v=22, name='redfill'); red.parent = rp
    wp = K.empty((0, 0, 1.0), name='whitepiv'); wp.parent = r
    wh = K.cyl((0, 0, 1.25), 0.39, 2.5, glassish('paste2', (0.95, 0.97, 1.0), 1.4, 0.25, (0.95, 0.95, 0.95)), v=22, name='whitefill'); wh.parent = wp
    rp.scale = (1, 1, fill_red) if fill_red > 0.01 else (0.001,) * 3; wp.scale = (1, 1, fill_white) if fill_white > 0.01 else (0.001,) * 3
    for o in r.children_recursive:
        if o.type == 'MESH': o['no_ink'] = 1
    return r, rp, wp, sh


def conveyor(y=0.0, x0=-14, x1=14):
    K.box((0, y, 0.35), (x1 - x0, 1.4, 0.12), flat('belt', (0.12, 0.13, 0.14), 0.6), name='belt')
    for x in range(int(x0), int(x1) + 1, 2):
        K.box((x, y, 0.15), (0.12, 1.3, 0.3), flat('legs', (0.5, 0.52, 0.55), 0.4), name='leg')
    K.box((0, y - 0.75, 0.5), (x1 - x0, 0.06, 0.25), flat('rail', (0.7, 0.72, 0.75), 0.3), name='rail')
    K.box((0, y + 0.75, 0.5), (x1 - x0, 0.06, 0.25), flat('rail', (0.7, 0.72, 0.75), 0.3), name='rail')


def line_tubes(dur, speed=1.0, gap=1.6, xs=(-9.6, 8), stage=None):
    """a row of upright tubes riding the belt (+X). stage(x) -> (red, white) fill for a tube at belt position x"""
    out = []; n = int((xs[1] - xs[0]) / gap) + 1
    for k in range(n):
        x = xs[0] + k * gap; r, rp, wp, sh = upright_tube((x, 0, 0.41))
        for t in (0, dur):
            r.location.x = x + speed * t; r.keyframe_insert('location', index=0, frame=F(t))
        for fc in K.fcurves(r):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        out.append((r, rp, wp, sh, x))
    return out


def filler(x, z_top=4.1, col=(0.7, 0.72, 0.75)):
    m = flat('steel', col, 0.3)
    K.box((x, 0, z_top + 1.4), (1.6, 1.6, 1.6), m, bevel=0.08, name='hopper')
    n = K.cyl((x, 0, z_top + 0.3), 0.12, 0.8, m, v=12, name='nozzle')
    return n


# 10 "But how do you fill a tube like that?"  - wide factory: the line, a worker watching
def s10(dur):
    studio(); conveyor(); line_tubes(dur, speed=0.9); filler(1.0); worker((-1.5, 2.3, 0), face=math.radians(90), dur=dur); G.stylize()
    mcam(dur, [(0, dur, L3((-6, -10, 5.5), (-3.5, -8.5, 4.6)), L3((0.5, 0, 1.6), (1.0, 0, 1.8)), 26, 0.006)])


# 11 "Backwards. The cap goes on first."  - close: tubes stand on their caps, open end up
def s11(dur):
    studio(); conveyor(); line_tubes(dur, speed=0.9); G.stylize()
    tc = K.wl('cap', dur * 0.6)
    mcam(dur, [(0, tc - 0.15, L3((-1.5, -4.6, 3.6), (-1.0, -4.2, 3.3)), L3((-1.0, 0, 3.6), (-0.6, 0, 3.4)), 30, 0.004),
               (tc - 0.15, dur, L3((-0.6, -3.4, 0.6), (-0.2, -3.2, 0.55)), L3((-0.4, 0, 0.5), (0.0, 0, 0.5)), 30, 0.004)])


# 12 "Coloured paste goes in first, then the white, through the open bottom."  - a tube under the nozzle fills: red, then white
def s12(dur):
    studio(); conveyor(); n = filler(0.0, z_top=4.0); r, rp, wp, sh = upright_tube((0, 0, 0.41))
    for x in (-1.8, 1.8): upright_tube((x, 0, 0.41), fill_red=1.0 if x > 0 else 0.0, fill_white=1.0 if x > 0 else 0.0)
    tr = K.wl('first', 0.6); tw = K.wl('white', dur * 0.55)
    for t, z in ((0, 4.3), (max(0.05, tr - 0.5), 4.3), (tr - 0.2, 3.3), (dur - 0.3, 3.3), (dur, 4.3)): n.location.z = z; n.keyframe_insert('location', index=2, frame=F(t))
    for p, a, b in ((rp, tr - 0.1, tr + 0.5), (wp, tw - 0.1, dur - 0.2)):
        for t, v in ((0, 0.001), (a, 0.001), (a + 0.04, 0.02), (b, 1.0)): p.scale = (1, 1, v) if v > 0.01 else (0.001,) * 3; p.keyframe_insert('scale', frame=max(1, F(t)))
    flow({'root': n}, tr - 0.15, tw - 0.1, [(0, 0, -0.4), (0, 0, -2.5)], RED, every=0.07, size=0.09, speed=4.0, name='flowred')
    flow({'root': n}, tw - 0.1, dur - 0.2, [(0, 0, -0.4), (0, 0, -2.5)], (0.95, 0.97, 1.0), every=0.07, size=0.09, speed=4.0, name='flowwhite')
    G.stylize()
    mcam(dur, [(0, dur, L3((0.8, -5.2, 2.6), (0.4, -4.4, 2.3)), L3((0, 0, 2.0), (0, 0, 2.1)), 30, 0.004)])


# 13 "Then hot jaws squeeze the end flat."  - jaws slam the open end, glow orange, it comes out flat
def s13(dur):
    studio(); conveyor(); r, rp, wp, sh = upright_tube((0, 0, 0.41), fill_red=1.0, fill_white=0.92, xray=False)
    tj = K.wl('jaws', 0.5) + 0.1; jm = flat('jaw', (0.12, 0.13, 0.15), 0.35); hot = K.mat('jawhot', (0.9, 0.3, 0.05), 0.0, 0.4, emit=(1.0, 0.3, 0.02), es=0.0)
    for sd in (-1, 1):
        j = K.box((0, sd * 1.4, 3.7), (1.4, 0.6, 0.5), jm, bevel=0.04, name='jaw'); f = K.box((0, sd * 0.31, 0), (1.3, 0.04, 0.42), hot, name='jawface'); f.parent = j; f.location = (0, -sd * 0.31, 0)
        for t, y in ((0, sd * 1.4), (tj, sd * 1.4), (tj + 0.18, sd * 0.36), (dur - 0.45, sd * 0.36), (dur - 0.2, sd * 1.4)): j.location.y = y; j.keyframe_insert('location', index=1, frame=F(t))
    K.pulse_emit(hot, [(0, 0.0), (tj, 0.0), (tj + 0.2, 8.0), (dur, 6.0)])
    top = K.empty((0, 0, 3.4), name='crimp'); top.parent = r
    fl = K.box((0, 0, 0.0), (0.86, 0.86, 0.6), flat('tubeskin3', WHITE, 0.4), name='upshell'); fl.parent = top
    for t, sy in ((0, 1.0), (tj + 0.1, 1.0), (tj + 0.22, 0.08)): fl.scale = (1.4 if sy < 0.5 else 1.0, sy, 1); fl.keyframe_insert('scale', frame=F(t))
    st = G.flat('steam', (0.92, 0.94, 0.96), 1.0); rnd = random.Random(2)
    for j in range(8):
        s = K.sphere((rnd.uniform(-0.4, 0.4), rnd.uniform(-0.3, 0.3), 4.0), 0.15, st, name='steam'); ts = tj + 0.2 + j * 0.1
        for t, sc, dz in ((ts - 0.04, 0.001, 0), (ts, 0.4, 0), (ts + 1.0, 1.0, 1.0)): s.scale = (sc,) * 3; s.location.z = 4.0 + dz; s.keyframe_insert('scale', frame=F(t)); s.keyframe_insert('location', index=2, frame=F(t))
    G.stylize()
    mcam(dur, [(0, dur, L3((2.0, -3.6, 4.4), (1.5, -3.0, 4.1)), L3((0, 0, 3.6), (0, 0, 3.6)), 30, 0.004)], jolts=[(tj + 0.18, 0.08)])


# 14 "That's why the end of your tube is flat."  - back in the studio: the hand turns the tube, its crimped end to camera
def s14(dur):
    studio(); T = tube(); R = T['root']
    for t, rz in ((0, 0.0), (dur * 0.6, math.radians(-35)), (dur, math.radians(-40))):
        R.rotation_euler = (0, 0, rz); R.keyframe_insert('rotation_euler', frame=F(t))
    G.stylize()
    mcam(dur, [(0, dur, L3((3.8, -3.2, 1.9), (2.7, -2.6, 1.1)), L3((1.2, -0.6, TZ), (1.27, -1.07, TZ)), 32, 0.004)])


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14]
