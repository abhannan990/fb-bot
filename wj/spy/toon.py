"""2D drawn people inside the 3D world. Body = recorded movement on our MakeHuman bodies with flat cloth, head = our own sculpted shape with a DRAWN face.
comp.py turns the passes into cel shading + ink lines; the room stays realistic."""
import sys, os, math, numpy as np; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from world import *; import world as w
from skimage import measure
TMP = os.environ.get('TOON', '/tmp/toon'); os.makedirs(TMP, exist_ok=True)
# ---------------------------------------------------------------- shapes (metres, origin = Head bone, face looks to -Y)
def ell(P, c, r): q = (P - np.array(c)) / np.array(r); k = np.linalg.norm(q, axis=-1); return (k - 1) * min(r)
def cap(P, a, b, r0, r1):
    a, b = np.array(a), np.array(b); d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (r0 + (r1 - r0) * t)
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def grid(lo, hi, st=.0035):
    ax = [np.arange(lo[i], hi[i], st) for i in range(3)]; return np.stack(np.meshgrid(*ax, indexing='ij'), -1), lo, st
def tomesh(D, lo, st, name):
    v, f, n, _ = measure.marching_cubes(D, 0, spacing=(st,) * 3); v = v + np.array(lo); me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], f[:, ::-1].tolist()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); w.S.collection.objects.link(o)
    s = o.modifiers.new('s', 'CORRECTIVE_SMOOTH') if 0 else o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = 4; dg = bpy.context.evaluated_depsgraph_get(); q = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = q; return o
def skull(P, k):
    """k: jaw width, chin length, cheek"""
    d = ell(P, (0, .012, .088), (.080, .100, .086)); j = ell(P, (0, -.030, .012), (.060 * k['jaw'], .064, .078)); d = su(d, j, .045)
    d = su(d, ell(P, (0, -.072, -.050 - k['chin']), (.024 * k['jaw'], .020, .018)), .035); d = su(d, cap(P, (0, .020, -.13), (0, .016, .0), .046 * k['neck'], .043 * k['neck']), .025); return d
def head_mesh(k):
    P, lo, st = grid((-.11, -.15, -.13), (.11, .13, .19)); d = skull(P, k); d = su(d, cap(P, (0, -.090, .052), (0, -.1145 - .004 * k['nose'], .020), .006, .0100 * k['nose']), .014)
    for s in (-1, 1): d = su(d, ell(P, (s * .083, .018, .036), (.011, .021, .030)), .010)
    return tomesh(d, lo, st, 'head')
def lock(P, pts, r0, r1=.002):
    d = 9
    for i in range(len(pts) - 1): a, b = i / (len(pts) - 1), (i + 1) / (len(pts) - 1); d = np.minimum(d, cap(P, pts[i], pts[i + 1], r0 + (r1 - r0) * a ** 1.5, r0 + (r1 - r0) * b ** 1.5))
    return d
def hair_mesh(style, k):
    P, lo, st = grid((-.15, -.17, -.15), (.15, .21, .24), .0032); x, y, z = P[..., 0], P[..., 1], P[..., 2]; sk = skull(P, dict(k, neck=.5)); shell = sk - dict(teen=.017, mom=.012, dad=.010)[style]
    fr = np.clip((-y - .01) / .06, 0, 1)        # 1 at the face, 0 at the back
    line = dict(teen=.116, mom=.136, dad=.114)[style] * fr + (1 - fr) * (-.030 if style != 'dad' else -.012); side = np.clip((np.abs(x) - .055) / .02, 0, 1) * fr; line = line * (1 - side) + side * (.045 if style != 'mom' else .062)
    d = np.maximum(shell, (line - z) * .75)
    if style == 'teen':      # a heavy fringe swept to his left, loose ends on top and in the neck
        for a in ([(-.045, -.060, .165), (-.005, -.108, .150), (.040, -.112, .110), (.062, -.098, .078)], [(-.05, -.055, .165), (-.030, -.108, .145), (.006, -.118, .112), (.022, -.116, .092)], [(-.03, -.03, .178), (.030, -.088, .160), (.068, -.084, .118), (.083, -.060, .070)], [(-.055, -.05, .155), (-.060, -.092, .130), (-.046, -.108, .104), (-.034, -.110, .094)], [(-.06, -.02, .15), (-.083, -.050, .11), (-.086, -.052, .07), (-.082, -.046, .05)]): d = su(d, lock(P, a, .021), .010)
        for a in ([(0, .02, .17), (-.02, .05, .195), (-.03, .09, .200)], [(.03, .0, .17), (.045, .03, .190), (.055, .07, .190)], [(-.04, .0, .165), (-.065, .02, .182), (-.085, .05, .178)], [(.0, .08, .14), (.0, .115, .13), (-.01, .140, .10)], [(.04, .08, .10), (.055, .112, .075), (.055, .128, .040)], [(-.04, .08, .10), (-.055, .112, .07), (-.06, .126, .035)], [(0, .09, .05), (0, .112, .01), (.01, .115, -.035)], [(.035, .08, .03), (.042, .095, .0), (.045, .096, -.04)], [(-.035, .08, .03), (-.042, .095, .0), (-.05, .096, -.04)]): d = su(d, lock(P, a, .026), .012)
    if style == 'mom':       # shoulder-long hair, parted on her left, tucked behind nothing: two curtains and a full back
        bk = ell(P, (0, .045, .005), (.092, .078, .125)); bk = np.maximum(bk, -(y + .012)); d = su(d, bk, .02)
        for sx in (-1, 1):
            for q, a in enumerate(([(.016, -.050, .164), (sx * .052, -.088, .140), (sx * .088, -.066, .085), (sx * .094, -.050, .02), (sx * .082, -.056, -.070)], [(.016, -.030, .167), (sx * .066, -.055, .150), (sx * .098, -.030, .085), (sx * .104, -.016, .01), (sx * .098, -.022, -.085)], [(.016, .0, .168), (sx * .070, -.01, .150), (sx * .102, .010, .08), (sx * .108, .018, .0), (sx * .100, .012, -.095)])): d = su(d, lock(P, a, .024, .016), .016)
    if style == 'dad':
        for a in ([(-.03, -.075, .158), (.02, -.098, .160), (.055, -.080, .140)], [(-.05, -.06, .15), (-.02, -.098, .150), (.015, -.103, .146)], [(-.03, -.03, .175), (.03, -.05, .180), (.07, -.02, .15)]): d = su(d, lock(P, a, .020, .008), .012)
    d = d + .0010 * np.sin((x - .016) * 190 + y * 60) * np.clip((z + .02) / .05, 0, 1) if style == 'mom' else d
    return tomesh(d, lo, st, 'hair')
def beard_mesh(k):
    P, lo, st = grid((-.11, -.15, -.10), (.11, .06, .07)); x, y, z = P[..., 0], P[..., 1], P[..., 2]; d = skull(P, k) - .0085; top = np.where(np.abs(x) < .030, -.018 + .0, -.018 + (np.abs(x) - .030) * 1.9); d = np.maximum(d, (z - top) * .8); d = np.maximum(d, (y - .012)); d = np.maximum(d, -ell(np.stack([x, y, z - 9 * x ** 2], -1), (0, -.10, -.0175), (.025, .06, .0058))); d = np.minimum(d, np.minimum(cap(P, (.002, -.1035, -.003), (.030, -.088, -.018), .0075, .004), cap(P, (-.002, -.1035, -.003), (-.030, -.088, -.018), .0075, .004))); return tomesh(d, lo, st, 'beard')
# ---------------------------------------------------------------- the drawn face: 1 unit = 1 mm, x right, y down, origin = Head bone height in the middle
def face_svg(who, e):
    """e: brow (-1 angry .. 1 worried), lid 0..1 closed, look (dx, dy), mouth 'line|open|small|sad|smile', wide"""
    C = CAST[who]; L = []; ink = C['line']; bx, lid, (dx, dy), mo = e.get('brow', 0), e.get('lid', 0), e.get('look', (0, 0)), e.get('mouth', 'line'); ex, ey = C['eye']; W, H = C['esz'][0], C['esz'][1] * (1 + .18 * e.get('wide', 0)); H2 = max(.5, H * (1 - lid))
    for s in (-1, 1):
        x0 = s * ex; a = -ey; L.append(f'<clipPath id="c{s}"><path d="M{x0-s*W*.52},{a+H*.18} Q{x0-s*W*.30},{a-H2*.62} {x0+s*W*.12},{a-H2*.60} Q{x0+s*W*.46},{a-H2*.50} {x0+s*W*.58},{a-H2*.02} Q{x0+s*W*.30},{a+H*.46} {x0-s*W*.1},{a+H*.44} Q{x0-s*W*.38},{a+H*.42} {x0-s*W*.52},{a+H*.18}Z"/></clipPath>')
        if lid < .85:
            ir = H * .47 * e.get('ir', 1); L.append(f'<g clip-path="url(#c{s})"><rect x="{x0-W}" y="{a-H}" width="{2*W}" height="{2*H}" fill="{C["white"]}"/><ellipse cx="{x0+dx}" cy="{a-H*.02+dy}" rx="{ir*.86}" ry="{ir}" fill="{C["iris"]}"/><ellipse cx="{x0+dx}" cy="{a-H*.02+dy}" rx="{ir*.42}" ry="{ir*.52}" fill="#0c0a10"/><path d="M{x0-W},{a-H} h{2*W} v{H*.58} q{-W},{H*.10} {-2*W},0z" fill="#1a1420" opacity=".42"/><circle cx="{x0+dx-ir*.30}" cy="{a-H*.20+dy}" r="{ir*.23}" fill="#fff"/></g>')
            L.append(f'<path d="M{x0-s*W*.56},{a+H*.16} Q{x0-s*W*.32},{a-H2*.70} {x0+s*W*.12},{a-H2*.68} Q{x0+s*W*.50},{a-H2*.58} {x0+s*W*.72},{a-H2*.10} Q{x0+s*W*.42},{a-H2*.42} {x0+s*W*.10},{a-H2*.48} Q{x0-s*W*.28},{a-H2*.48} {x0-s*W*.56},{a+H*.16}Z" fill="{ink}"/><path d="M{x0+s*W*.44},{a+H*.30} Q{x0+s*W*.2},{a+H*.50} {x0-s*W*.05},{a+H*.49}" stroke="{ink}" stroke-width="1.36" fill="none" stroke-linecap="round"/>')
            L.append(f'<path d="M{x0-s*W*.34},{a-H2*.95} Q{x0+s*W*.1},{a-H2*1.12} {x0+s*W*.54},{a-H2*.78}" stroke="{ink}" stroke-width="0.94" fill="none" opacity=".7"/>')
        else: L.append(f'<path d="M{x0-s*W*.54},{a+H*.10} Q{x0},{a+H*.42} {x0+s*W*.64},{a+H*.06}" stroke="{ink}" stroke-width="3.23" fill="none" stroke-linecap="round"/>')
        by = a - H * 1.02 - C['browup']; bt = C['brow']; i, o = by - 3.4 * max(bx, 0) + 2.6 * max(-bx, 0), by + 1.6 * max(bx, 0) - 1.2 * max(-bx, 0); L.append(f'<path d="M{x0-s*W*.56},{i+bt*.5} L{x0-s*W*.50},{i-bt*.5} Q{x0+s*W*.15},{(i+o)/2-3.4} {x0+s*W*.78},{o+1.2} Q{x0+s*W*.15},{(i+o)/2-3.4+bt} {x0-s*W*.56},{i+bt*.5}Z" fill="{C["hair2"]}"/>')
    if C.get('bags'): L += [f'<path d="M{s*(ex-W*.3)},{-ey+H*.80} Q{s*ex},{-ey+H*.98} {s*(ex+W*.4)},{-ey+H*.72}" stroke="{ink}" stroke-width="0.85" fill="none" opacity=".55"/>' for s in (-1, 1)]
    my = C['my']; W2 = C['mw']
    L.append(f'<path d="M-6,-12.2 Q-3.5,-9.6 0,-10.4" stroke="{ink}" stroke-width="1.36" fill="none" stroke-linecap="round" opacity=".8"/>')
    M = dict(line=f'<path d="M{-W2},{my} Q0,{my+.9} {W2},{my-.3}" stroke="{ink}" stroke-width="2.12" fill="none" stroke-linecap="round"/>', sad=f'<path d="M{-W2},{my+1.4} Q0,{my-1.5} {W2},{my+1.5}" stroke="{ink}" stroke-width="2.12" fill="none" stroke-linecap="round"/>', smile=f'<path d="M{-W2*1.1},{my-1.2} Q0,{my+2.6} {W2*1.1},{my-1.4}" stroke="{ink}" stroke-width="2.12" fill="none" stroke-linecap="round"/>',
             small=f'<path d="M{-W2*.55},{my-1} Q0,{my-2.4} {W2*.55},{my-1} Q{W2*.4},{my+3.0} 0,{my+3.2} Q{-W2*.4},{my+3.0} {-W2*.55},{my-1}Z" fill="#3a1418" stroke="{ink}" stroke-width="1.53"/>', open=f'<path d="M{-W2*.85},{my-1.6} Q0,{my-3} {W2*.85},{my-1.6} Q{W2*.6},{my+5.4} 0,{my+5.8} Q{-W2*.6},{my+5.4} {-W2*.85},{my-1.6}Z" fill="#3a1418" stroke="{ink}" stroke-width="1.70"/><path d="M{-W2*.62},{my-1.5} Q0,{my-2.4} {W2*.62},{my-1.5} L{W2*.55},{my} Q0,{my+.4} {-W2*.55},{my}Z" fill="#efe6dc"/>')
    M['shock'] = f'<path d="M{-W2*1.45},{my+1} Q{-W2*1.3},{my-5} 0,{my-5.4} Q{W2*1.3},{my-5} {W2*1.45},{my+1} Q{W2*1.35},{my+17} 0,{my+18} Q{-W2*1.35},{my+17} {-W2*1.45},{my+1}Z" fill="#3a0d14" stroke="{ink}" stroke-width="1.9"/><path d="M{-W2*1.2},{my-2.6} Q0,{my-5} {W2*1.2},{my-2.6} L{W2*1.08},{my-.2} Q0,{my+.6} {-W2*1.08},{my-.2}Z" fill="#fff"/><path d="M{-W2*1.0},{my+13} Q0,{my+6} {W2*1.0},{my+13} Q0,{my+18.4} {-W2*1.0},{my+13}Z" fill="#c8424a"/>'
    M['grin'] = f'<path d="M{-W2*1.25},{my-3} Q0,{my+1.6} {W2*1.25},{my-3} Q{W2*.8},{my+6.4} 0,{my+6.8} Q{-W2*.8},{my+6.4} {-W2*1.25},{my-3}Z" fill="#fff" stroke="{ink}" stroke-width="1.8"/>'
    L.append(M[mo]); L.append(f'<path d="M-3.4,{my+5.6 if mo != "open" else my+8.4} Q0,{my+6.8 if mo != "open" else my+9.6} 3.4,{my+5.6 if mo != "open" else my+8.4}" stroke="{ink}" stroke-width="1.02" fill="none" opacity=".5"/>')
    if C.get('lips') and mo in ('line', 'sad', 'smile'): L.append(f'<path d="M{-W2*.8},{my} Q0,{my+.6} {W2*.8},{my} Q0,{my+5} {-W2*.8},{my}Z" fill="{C["lips"]}" opacity=".75"/>')
    L.append(C.get('extra', '')); return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -150 200 250" width="1600" height="2000"><rect x="-100" y="-150" width="200" height="250" fill="{C["skin"]}"/>{"".join(L)}</svg>'
CAST = dict(
    teen=dict(body='real_teen', h=1.74, k=dict(jaw=.93, chin=-.006, nose=.8, neck=.88), hs=1.27, skin='#d99a72', line='#2a1418', hair='#17161f', hair2='#1a161c', iris='#4f7f86', white='#f4ece2', eye=(33, 30), esz=(37, 29), brow=6, browup=2.5, my=12, mw=11, top='#2b3342', leg='#1d2230', shoe='#b9b2a4', hood='#b8432c', extra=''),
    mom=dict(body='real_mom', cut=.075, bare=('ForeArm', 'Arm'), h=1.68, k=dict(jaw=.88, chin=-.008, nose=.7, neck=.80), hs=1.25, skin='#e2aa85', line='#3a1a1a', hair='#6b2c18', hair2='#5a2616', iris='#6a5a2c', white='#f6eee4', eye=(33, 29), esz=(36, 27), brow=4.2, browup=4, my=12, mw=11, lips='#b4524a', bags=1, top='#2f6a66', leg='#3b3a46', shoe='#6a4a3a'),
    dad=dict(body='real_dad', h=1.84, k=dict(jaw=1.12, chin=.006, nose=1.2, neck=1.12), hs=1.20, skin='#cf8f68', line='#2a1512', hair='#4a3226', hair2='#2c1e18', iris='#4a3a2a', white='#efe6da', eye=(30, 32), esz=(28, 19), brow=6, browup=2.2, my=13, mw=11, bags=1, beard=1, glasses=1, top='#c08a2e', leg='#3a4048', shoe='#3a2a22'))
CAST['grey'] = dict(CAST['dad'], style='dad', beard=0, glasses=0, top='#4b4f57', leg='#23252b', shoe='#15130f', skin='#b98a6c', hair='#3a3a40', hair2='#3a3a40', k=dict(jaw=1.05, chin=.008, nose=1.35, neck=1.0), bags=1, coat=1, hat=1, hood='#5a2a2c')
def hx(s): c = [int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c)
PARTN = [0]
def ink_mat(name, col, img=None, rough=1.0):
    thin = .5 if name == 'skin' else 1
    """plain paint. AOVs: 'toon' = 1 on drawn people, 'part' = a colour per part (ink line where it changes)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = 0; PARTN[0] += 1; q = PARTN[0]
    if img: i = N.new('ShaderNodeTexImage'); i.image = img; L.new(i.outputs[0], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (*hx(col), 1)
    a = N.new('ShaderNodeOutputAOV'); a.aov_name = 'toon'; a.inputs['Value'].default_value = 1; c = N.new('ShaderNodeOutputAOV'); c.aov_name = 'part'; c.inputs['Color'].default_value = ((q * .37) % 1, (q * .61 + .3) % 1, (q * .83 + .6) % 1, 1); d = N.new('ShaderNodeOutputAOV'); d.aov_name = 'thin'; d.inputs['Value'].default_value = thin; return m
def face_img(who, e):
    import cairosvg; key = who + '_' + '_'.join(f'{a}{b}' for a, b in sorted(e.items())).replace(' ', '').replace('(', '').replace(')', '').replace(',', 'x'); p = f'{TMP}/{key}.png'
    if not os.path.exists(p): cairosvg.svg2png(bytestring=face_svg(who, e).encode(), write_to=p)
    return bpy.data.images.load(p, check_existing=True)
def toon(who, loc, yaw=0, clip='q_Idle_Loop', at=0, frames=(0,), face=None, head=(0, 0, 0), hood=False, top=None, h=None, legs=None):
    """head = extra turn of the head in degrees (nod down +, turn to his left +, tilt)"""
    C = dict(CAST[who]); C['top'] = top or C['top']; E = man(C['body'], loc, yaw, clip, at, frames, h=h or C['h']); obs = [o for o in bpy.data.objects if o.name.startswith(C['body']) and not o.get('tn')]; arm = [o for o in obs if o.type == 'ARMATURE'][-1]; obs = [o for o in obs if o.parent == arm or o.find_armature() == arm or o == arm]
    Hb = arm.data.bones['Head']; h0 = Hb.head_local.copy(); inv = Hb.matrix_local.inverted(); nz = arm.data.bones['Neck1'].head_local
    AW = arm.matrix_world.copy(); up = (AW.to_3x3().inverted() @ V((0, 0, 1))); R0 = None
    for o in obs:
        if o.type != 'MESH': continue
        o['tn'] = 1; nm = o.name.split('.')
        if any(q in o.name for q in ('eyebrow', 'eyelash', 'high-poly', 'teeth', 'tongue', 'ponytail', 'short0')): o.hide_render = True; continue
        if 'shoes' in o.name: M = ink_mat('shoe', C['shoe'])
        elif 'suit' in o.name or 'worksuit' in o.name: M = None
        else: M = ink_mat('skin', C['skin'])
        if o.data.shape_keys: o.shape_key_clear()
        o.data.materials.clear(); me = o.data
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008 if M else .0025); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        if me.has_custom_normals: me.free_normals_split() if hasattr(me, 'free_normals_split') else me.attributes.remove(me.attributes['custom_normal'])
        n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); T = np.array((arm.matrix_world.inverted() @ o.matrix_world)); q = co @ T[:3, :3].T + T[:3, 3]; u = np.array(up.normalized()); hh = q @ u
        if M is None:       # one suit model: split into top and trousers at the belt
            hp = np.array(arm.data.bones['Hips'].head_local) @ u; o.data.materials.append(ink_mat('top', C['top'])); o.data.materials.append(ink_mat('leg', C['leg'])); scale = (np.array(h0) @ u - hp); cut = hp + scale * C.get('cut', .02); lp = np.array([p.center for p in me.polygons]) @ T[:3, :3].T + T[:3, 3]; ix = ((lp @ u) < cut).astype(int); side = np.abs(lp[:, 0]) > .30 * scale / .61; ix[side] = 0; me.polygons.foreach_set('material_index', ix); s = o.modifiers.new('sm', 'SMOOTH'); s.factor = .5; s.iterations = C.get('sm', 10)
        else:
            o.data.materials.append(M)
            if 'shoes' not in o.name:      # our own head replaces the scanned one
                gn = {q.index: q.name for q in o.vertex_groups}; dom = [gn.get(max(v.groups, key=lambda a: a.weight).group, '') if v.groups else '' for v in me.vertices]; kp = C.get('bare', ()) + ('Hand', 'Finger', 'Thumb', 'Neck'); ku = (np.array(nz) @ u); col = (np.array(arm.data.bones['Neck'].head_local) @ u); cov = np.array([not any(x in b for x in kp) for b in dom]) & ~((hh > col - .05 * ku) & (np.abs(q[:, 0]) < .045 * ku)); g = o.vertex_groups.new(name='nohead'); g.add([int(i) for i in np.where((hh > ku - .002) | cov)[0]], 1, 'REPLACE'); k = o.modifiers.new('mk', 'MASK'); k.vertex_group = 'nohead'; k.invert_vertex_group = True
    for s_ in ('Left', 'Right'):      # relaxed, slightly closed hands
        for b_, an in (('FingerBase', 30), ('HandFinger1', 38)): arm.pose.bones[s_ + b_].rotation_mode = 'QUATERNION'; arm.pose.bones[s_ + b_].rotation_quaternion = mu.Quaternion((1, 0, 0), math.radians(an))
    parts = []; hd = head_mesh(C['k']); uv = hd.data.uv_layers.new(name='f'); vc = np.empty(len(hd.data.vertices) * 3); hd.data.vertices.foreach_get('co', vc); vc = vc.reshape(-1, 3); li = np.empty(len(hd.data.loops), int); hd.data.loops.foreach_get('vertex_index', li); U = np.stack([(vc[li, 0] * 1000 + 100) / 200, (vc[li, 2] * 1000 + 100) / 250], 1); back = vc[li, 1] > -.01; U[back] = (.03, .97); uv.data.foreach_set('uv', U.ravel()); hd.data.materials.append(ink_mat('face', C['skin'], face_img(who, face or {}))); parts.append(hd); E['facemat'] = hd.data.materials[0].name
    hr = hair_mesh(C.get('style', who), C['k']); hr.data.materials.append(ink_mat('hair', C['hair'])); parts.append(hr)
    if C.get('beard'): b = beard_mesh(C['k']); b.data.materials.append(ink_mat('beard', C['hair'])); parts.append(b)
    if C.get('glasses'):
        gm = ink_mat('glass', '#15110f')
        for s in (-1, 1): bpy.ops.mesh.primitive_torus_add(major_radius=.0215, minor_radius=.0008, location=(s * .030, -.1165, .032), rotation=(math.pi / 2, 0, s * .22)); o = bpy.context.object; o.scale = (1.08, .84, 1); o.data.materials.append(gm); parts.append(o)
        for a, b_ in (((-.0085, -.1215, .034), (.0085, -.1215, .034)), ((.052, -.111, .036), (.084, .005, .046)), ((-.052, -.111, .036), (-.084, .005, .046))): d = V(b_) - V(a); bpy.ops.mesh.primitive_cylinder_add(radius=.0008, depth=d.length, location=(V(a) + V(b_)) / 2); o = bpy.context.object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(gm); parts.append(o)
    if C.get('hat'): hh_ = hat_mesh(); hh_.data.materials.append(ink_mat('hat', '#3b3e45')); parts.append(hh_)
    # head group follows the Head bone
    G = bpy.data.objects.new('headgrp', None); w.S.collection.objects.link(G)
    for o in parts: o.parent = G; o['tn'] = 1
    AR = AW.to_3x3(); aR = mu.Matrix([list(AR.col[i].normalized()) for i in range(3)]).transposed(); s_arm = AR.col[0].length; rest = aR.inverted().to_4x4(); H0 = mu.Matrix.Translation(h0) @ rest @ mu.Matrix.Scale(C['hs'] / s_arm, 4) @ mu.Matrix.Translation((0, 0, .012)); turn = mu.Euler([math.radians(v) for v in (head[0], head[2], head[1])]).to_matrix().to_4x4(); G.parent = arm; G.parent_type = 'BONE'; G.parent_bone = 'Head'; G.matrix_parent_inverse = mu.Matrix.Identity(4); G.matrix_basis = mu.Matrix.Translation((0, -Hb.length, 0)) @ inv @ H0 @ turn; E['head'] = G.name
    if hood: hm = hood_mesh(C); hm.parent = arm; hm.parent_type = 'BONE'; hm.parent_bone = 'Neck'; Nb = arm.data.bones['Neck']; hm.matrix_basis = mu.Matrix.Translation((0, -Nb.length, 0)) @ Nb.matrix_local.inverted() @ mu.Matrix.Translation(Nb.head_local) @ rest @ mu.Matrix.Scale(1 / s_arm, 4); hm['tn'] = 1
    if C.get('coat'): cm = coat_mesh(C); onbone(cm, arm, 'Hips', rest, s_arm)
    bpy.context.view_layer.update(); E['arm'] = arm.name; return E
def onbone(o, arm, b, rest, s):
    B = arm.data.bones[b]; o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = b; o.matrix_basis = mu.Matrix.Translation((0, -B.length, 0)) @ B.matrix_local.inverted() @ mu.Matrix.Translation(B.head_local) @ rest @ mu.Matrix.Scale(1 / s, 4); o['tn'] = 1
def hat_mesh():
    P, lo, st = grid((-.20, -.22, .05), (.20, .22, .27), .004); x, y, z = P[..., 0], P[..., 1], P[..., 2]; r = np.sqrt((x / .150) ** 2 + ((y - .005) / .185) ** 2); zb = .122 + .9 * x ** 2 - .35 * np.clip(-y - .05, 0, 1) * .6; br = np.maximum((r - 1) * .15, np.abs(z - zb) - .006); q = np.sqrt((x / .098) ** 2 + ((y - .012) / .120) ** 2); top = .228 - .020 * np.exp(-(x / .022) ** 2); cr = np.maximum((q - 1 + (z - .12) * 1.1) * .10, np.maximum(z - top, .06 - z)); return tomesh(su(br, cr, .012), lo, st, 'hat')
def coat_mesh(C):
    P, lo, st = grid((-.34, -.30, -.66), (.34, .30, .16), .0075); x, y, z = P[..., 0], P[..., 1], P[..., 2]; t = np.clip(-z / .6, -.25, 1); R1 = .190 + .080 * t; d = np.sqrt((x / 1.12) ** 2 + ((y + .018) / .76) ** 2) - R1 - .006 * np.sin(np.arctan2(y, x) * 9) * np.clip(t, 0, 1); d = np.maximum(d, np.maximum(z - .15, -.62 - z)); d = np.maximum(d, -(np.maximum(np.abs(x - .01) - .012 - .05 * np.clip(t, 0, 1), y))) ; o = tomesh(d, lo, st, 'coat'); o.data.materials.append(ink_mat('coat', C['top'])); rr = np.sqrt((x / 1.12) ** 2 + ((y + .018) / .76) ** 2); bz = np.abs(z - .135 - .05 * y) - .028; B = tomesh(np.maximum(np.abs(rr - .186) - .018, bz), lo, st, 'belt'); B.data.materials.append(ink_mat('belt', '#2a2422')); K = tomesh(ell(P, (.03, -.172, .128), (.034, .022, .034)), lo, st, 'buckle'); K.data.materials.append(ink_mat('buckle', '#a8893f')); B.parent = o; K.parent = o; return o
def reach(E, side, target, pole=(0, 0, -1)):
    """put the hand of this side (Left / Right) at a world point; call after the frame is set"""
    arm = bpy.data.objects[E['arm']]; U, F, H = [arm.pose.bones[side + n] for n in ('Arm', 'ForeArm', 'Hand')]; bpy.context.view_layer.update(); M = arm.matrix_world; T = M.inverted() @ V(target); S0 = U.head.copy(); a, b = (F.head - U.head).length, (H.head - F.head).length; d = T - S0; L = min(d.length, (a + b) * .995); dn = d.normalized(); p = (M.to_3x3().inverted() @ V(pole)); p = (p - dn * p.dot(dn)).normalized(); ca = (a * a + L * L - b * b) / (2 * a * L); el = S0 + dn * (a * ca) + p * (a * math.sqrt(max(0, 1 - ca * ca))); wr = S0 + dn * L
    for pb, c, t in ((U, S0, el), (F, el, wr)):
        R = pb.matrix.to_3x3(); cur = (R @ V((0, 1, 0))).normalized(); R = cur.rotation_difference((t - c).normalized()).to_matrix() @ R; m = R.to_4x4(); m.translation = pb.head; pb.matrix = m; pb.keyframe_insert('rotation_quaternion', frame=w.S.frame_current); bpy.context.view_layer.update()
def hood_mesh(C):
    """hood lying on the shoulders + collar, origin = Neck bone"""
    P, lo, st = grid((-.20, -.17, -.12), (.20, .24, .16), .005); x, y, z = P[..., 0], P[..., 1], P[..., 2]; zc = .035 + .25 * y; r = np.sqrt((x / 1.18) ** 2 + (y - .030) ** 2); d = np.sqrt((r - .088) ** 2 + ((z - zc) / 1.1) ** 2) - (.026 + .10 * np.clip(y, 0, .12)); d = su(d, ell(P, (0, .125, -.005), (.095, .060, .085)), .04); d = su(d, cap(P, (0, .03, .0), (0, -.045, -.105), .078, .070), .03) if C.get('coat') else d; o = tomesh(d, lo, st, 'hood'); o.data.materials.append(ink_mat('hood', C.get('hood', C['top']))); return o
def passes():
    vl = bpy.context.view_layer; vl.use_pass_normal = vl.use_pass_diffuse_color = vl.use_pass_z = True
    for n, t in (('toon', 'VALUE'), ('thin', 'VALUE'), ('part', 'COLOR')): a = vl.aovs.add(); a.name = n; a.type = t
