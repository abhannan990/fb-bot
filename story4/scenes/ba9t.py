"""WITNESS pilot (1 min): British Airways 9, 24 June 1982. A Boeing 747-200 flies into volcanic ash at night over the
Indian Ocean; St Elmo's fire on the windscreen, glowing engines, all four engines flame out, 23 minutes of gliding.
Units: metres. Plane: story3/assets/sketchfab/b747_200b_hd.glb (Marco Aero, CC-BY), nose +Y, tail -71 m, livery
repainted (witness/assets) so no airline branding. Timeline: witness/ba9t/shots.json (16:9)."""
import bpy, math, os, random, time
from mathutils import Vector, Matrix
from story4 import kit as K
from witness import crew

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GLB = os.path.join(ROOT, 'story3', 'assets', 'sketchfab', 'b747_200b_hd.glb')
ART = os.path.join(ROOT, 'witness', 'assets')
# engine intake centres (front of nacelle), radius 1.3 m; numbered left to right as the crew sees them (left = -X)
ENG = {1: (-20.98, -31.84, -2.57), 2: (-11.92, -22.75, -3.18), 3: (11.92, -22.75, -3.18), 4: (20.98, -31.84, -2.57)}
NAC = 7.4            # nacelle length to the core exhaust
ELMO = (0.3, 0.38, 1.0)
HOTC = (1.0, 0.42, 0.12)
SPEED = 120.0        # cloud sea slides back at this speed (m/s) to show forward flight
CLOUD_Z = -700.0


# ---------------------------------------------------------------- world: night sky, moon, cloud sea
def night(moon_dir=(-0.55, 0.75, 0.32), moon=0.55, sky=1.0):
    sc = bpy.context.scene; w = bpy.data.worlds.new('night'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sep.inputs[0])
    # sky gradient: deep navy at the horizon to near black overhead
    ramp = nt.nodes.new('ShaderNodeValToRGB'); el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.010, 0.014, 0.030, 1)
    el[1].position, el[1].color = 0.45, (0.0015, 0.002, 0.005, 1)
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.05; mr.inputs['From Max'].default_value = 0.6
    L(sep.outputs['Z'], mr.inputs['Value']); L(mr.outputs['Result'], ramp.inputs['Fac'])
    # stars: tiny bright voronoi cells, only above the horizon
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'F1'; vo.inputs['Scale'].default_value = 420
    L(tc.outputs['Generated'], vo.inputs['Vector'])
    st = nt.nodes.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = 0.035; st.inputs['From Max'].default_value = 0.0
    st.inputs['To Max'].default_value = 1.0; L(vo.outputs['Distance'], st.inputs['Value'])
    rn = nt.nodes.new('ShaderNodeMath'); rn.operation = 'GREATER_THAN'; rn.inputs[1].default_value = 0.93
    sepc = nt.nodes.new('ShaderNodeSeparateColor'); L(vo.outputs['Color'], sepc.inputs[0]); L(sepc.outputs[0], rn.inputs[0])
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'; L(st.outputs['Result'], m1.inputs[0]); L(rn.outputs[0], m1.inputs[1])
    up = nt.nodes.new('ShaderNodeMath'); up.operation = 'GREATER_THAN'; up.inputs[1].default_value = 0.02; L(sep.outputs['Z'], up.inputs[0])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; L(m1.outputs[0], m2.inputs[0]); L(up.outputs[0], m2.inputs[1])
    m3 = nt.nodes.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; m3.inputs[1].default_value = 0.9; L(m2.outputs[0], m3.inputs[0])
    add = nt.nodes.new('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'ADD'
    L(m3.outputs[0], add.inputs['Factor']); L(ramp.outputs['Color'], add.inputs['A']); add.inputs['B'].default_value = (0.85, 0.9, 1.0, 1)
    L(add.outputs['Result'], bg.inputs['Color']); bg.inputs['Strength'].default_value = sky
    # moon: soft sun lamp + a visible disc far away in the same direction
    d = Vector(moon_dir).normalized()
    sl = bpy.data.lights.new('moon', 'SUN'); sl.energy = moon; sl.color = (0.72, 0.8, 1.0); sl.angle = math.radians(0.6)
    so = bpy.data.objects.new('moon', sl); sc.collection.objects.link(so)
    so.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    disc = K.sphere(tuple(d * 18000), 260, K.mat('moondisc', (0.0, 0.0, 0.0), emit=(0.95, 0.96, 1.0), es=6.0), name='moondisc')
    disc.visible_shadow = False
    return so


def cloud_sea(z=CLOUD_Z, dur=10.0, size=60000, speed=SPEED):
    """moonlit cloud tops: big displaced plane, soft translucent white-blue; slides back under the plane"""
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z)); o = bpy.context.object; o.name = 'clouds'
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = sub.render_levels = 9
    tx = bpy.data.textures.new('cl', 'CLOUDS'); tx.noise_scale = 1600; tx.noise_depth = 5
    dm = o.modifiers.new('disp', 'DISPLACE'); dm.texture = tx; dm.strength = 900; dm.mid_level = 0.5; dm.texture_coords = 'GLOBAL'
    tx2 = bpy.data.textures.new('cl2', 'CLOUDS'); tx2.noise_scale = 260; tx2.noise_depth = 3
    dm2 = o.modifiers.new('disp2', 'DISPLACE'); dm2.texture = tx2; dm2.strength = 140; dm2.texture_coords = 'GLOBAL'
    m = K.mat('cloud', (0.42, 0.46, 0.56), 0.0, 1.0, sss=0.0)
    p = m.node_tree.nodes['Principled BSDF']
    try: p.inputs['Sheen Weight'].default_value = 0.6; p.inputs['Sheen Tint'].default_value = (0.8, 0.85, 1, 1)
    except Exception: pass
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    K.key(o, 'location', [(0, (0, 0, z)), (dur, (0, -speed * dur, z))], interp='LINEAR')
    # thin haze slab just above the tops: softens the horizon, reads as ash and moisture
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, z + 380)); hz = bpy.context.object; hz.name = 'haze'
    hz.scale = (size * 0.5, size * 0.5, 700)
    hm = bpy.data.materials.new('haze'); hm.use_nodes = True; nt = hm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    vs = nt.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Density'].default_value = 0.00022
    vs.inputs['Color'].default_value = (0.6, 0.66, 0.8, 1)
    nt.links.new(vs.outputs[0], nt.nodes['Material Output'].inputs['Volume']); hz.data.materials.append(hm)
    return o


# ---------------------------------------------------------------- the jet
def plane(gear=False, windows=5.0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GLB)
    new = [o for o in bpy.data.objects if o not in before]
    root = K.empty((0, 0, 0), name='jet')
    for o in new:
        if o.parent is None: o.parent = root
    for nm in ('Object_33', 'Object_35'):
        o = bpy.data.objects.get(nm)
        if o and not gear: o.hide_render = True; o.hide_viewport = True
    swap = {'Image_18': 'b747_base.png', 'Image_19': 'b747_emit.png', 'Image_20': 'b747_normal.png'}
    imgs = {k: bpy.data.images.load(os.path.join(ART, v), check_existing=True) for k, v in swap.items()}
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        for nd in m.node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image and nd.image.name in imgs:
                nd.image = imgs[nd.image.name]
    imgs['Image_20'].colorspace_settings.name = 'Non-Color'
    fm = bpy.data.materials.get('Fuselage_Material')
    if fm:
        p = fm.node_tree.nodes['Principled BSDF']; p.inputs['Emission Strength'].default_value = windows
        p.inputs['Coat Weight'].default_value = 0.35
    for m in bpy.data.materials:            # glTF import: alpha hashed; Cycles path traces alpha anyway
        if m.name.startswith(('Fuselage', 'Wing', 'Exterior_HStab')):
            p = m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = 0.32
    nav_lights(root)
    return root


def nav_lights(root, f0=1):
    """red left tip, green right tip, white tail; red beacons blink once a second"""
    def lamp(loc, col, es, name, blink=None):
        m = K.mat('nav_' + name, col, emit=col, es=es)
        s = K.sphere(loc, 0.12, m, name=name); s.parent = root; s.visible_shadow = False
        pl = K.point(name + '_pl', loc, 60 if blink else 25, col, r=0.1); pl.parent = root
        if blink:
            pn = m.node_tree.nodes['Principled BSDF']
            for k in range(0, 24 * 70, 24):
                for df, v in ((0, 0.0), (blink, 0.0), (blink + 1, es * 3), (blink + 3, es * 3), (blink + 4, 0.0)):
                    pn.inputs['Emission Strength'].default_value = v; pn.inputs['Emission Strength'].keyframe_insert('default_value', frame=f0 + k + df)
                    pl.data.energy = v * 3; pl.data.keyframe_insert('energy', frame=f0 + k + df)
    lamp((-29.95, -44.6, 0.35), (1.0, 0.03, 0.02), 30, 'nav_l')
    lamp((29.95, -44.6, 0.35), (0.05, 1.0, 0.15), 30, 'nav_r')
    lamp((0, -70.9, 4.5), (1, 1, 1), 18, 'nav_tail')
    lamp((0, -32.0, 3.65), (1.0, 0.05, 0.03), 25, 'beacon_top', blink=4)
    lamp((0, -28.0, -5.35), (1.0, 0.05, 0.03), 25, 'beacon_bot', blink=12)


def bob(root, dur, amp=0.25, pitch=0.0, f0=1):
    """gentle flight motion: slow float and roll"""
    for f in range(0, int(dur * K.FPS) + 1, 6):
        t = f / K.FPS
        root.location = (0, 0, amp * math.sin(t * 0.9) + 0.6 * amp * math.sin(t * 0.37 + 1.0))
        root.rotation_euler = (math.radians(pitch) + 0.004 * math.sin(t * 0.7), 0.006 * math.sin(t * 0.5 + 0.4), 0.0)
        root.keyframe_insert('location', frame=f0 + f); root.keyframe_insert('rotation_euler', frame=f0 + f)


# ---------------------------------------------------------------- St Elmo's fire and glowing engines
def elmo_mat(name, es=14.0, scale=6.0, width=0.025, keys=((0, 1.0),), crawl=3.0, dur=8.0, f0=1, transparent=True):
    """electric blue filaments (ridged 4D noise) that crawl over time; strength keyed by keys [(t, 0..1)]"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links.new
    nt.nodes.remove(nt.nodes['Principled BSDF']); out = nt.nodes['Material Output']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    # crackling web: voronoi cell edges on domain-warped coordinates (looks like electric discharge)
    wn = nt.nodes.new('ShaderNodeTexNoise'); wn.noise_dimensions = '4D'; wn.inputs['Scale'].default_value = scale * 0.6
    wn.inputs['Detail'].default_value = 4; L(tc.outputs['Object'], wn.inputs['Vector'])
    wsub = nt.nodes.new('ShaderNodeVectorMath'); wsub.operation = 'SUBTRACT'; wsub.inputs[1].default_value = (0.5, 0.5, 0.5)
    L(wn.outputs['Color'], wsub.inputs[0])
    wsc = nt.nodes.new('ShaderNodeVectorMath'); wsc.operation = 'SCALE'; wsc.inputs['Scale'].default_value = 0.9 / scale
    L(wsub.outputs[0], wsc.inputs[0])
    wad = nt.nodes.new('ShaderNodeVectorMath'); wad.operation = 'ADD'; L(tc.outputs['Object'], wad.inputs[0]); L(wsc.outputs[0], wad.inputs[1])
    nz = nt.nodes.new('ShaderNodeTexVoronoi'); nz.voronoi_dimensions = '4D'; nz.feature = 'DISTANCE_TO_EDGE'
    nz.inputs['Scale'].default_value = scale; L(wad.outputs[0], nz.inputs['Vector'])
    ab2 = nt.nodes.new('ShaderNodeMath'); ab2.operation = 'ADD'; ab2.inputs[1].default_value = 0.0; L(nz.outputs['Distance'], ab2.inputs[0])
    rg = nt.nodes.new('ShaderNodeMapRange'); rg.inputs['From Min'].default_value = 0.0; rg.inputs['From Max'].default_value = width
    rg.inputs['To Min'].default_value = 1.0; rg.inputs['To Max'].default_value = 0.0; L(ab2.outputs[0], rg.inputs['Value'])
    # patchy coverage: a slower noise decides where the fire is
    nz2 = nt.nodes.new('ShaderNodeTexNoise'); nz2.noise_dimensions = '4D'; nz2.inputs['Scale'].default_value = scale * 0.35
    L(tc.outputs['Object'], nz2.inputs['Vector'])
    cv = nt.nodes.new('ShaderNodeMapRange'); cv.inputs['From Min'].default_value = 0.54; cv.inputs['From Max'].default_value = 0.7
    L(nz2.outputs['Fac'], cv.inputs['Value'])
    hl = nt.nodes.new('ShaderNodeMapRange'); hl.inputs['From Min'].default_value = 0.0; hl.inputs['From Max'].default_value = width * 5
    hl.inputs['To Min'].default_value = 0.35; hl.inputs['To Max'].default_value = 0.0; L(ab2.outputs[0], hl.inputs['Value'])
    hm = nt.nodes.new('ShaderNodeMath'); hm.operation = 'MAXIMUM'; L(rg.outputs['Result'], hm.inputs[0]); L(hl.outputs['Result'], hm.inputs[1])
    mk = nt.nodes.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; L(hm.outputs[0], mk.inputs[0]); L(cv.outputs['Result'], mk.inputs[1])
    amt = nt.nodes.new('ShaderNodeValue'); amt.name = 'amount'
    mk2 = nt.nodes.new('ShaderNodeMath'); mk2.operation = 'MULTIPLY'; L(mk.outputs[0], mk2.inputs[0]); L(amt.outputs[0], mk2.inputs[1])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*ELMO, 1); em.inputs['Strength'].default_value = es
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader'); L(mk2.outputs[0], mx.inputs['Fac']); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs['Surface'])
    for nn, off in ((nz, 0.0), (nz2, 7.0), (wn, 3.0)):
        for t, w in ((0, 0.0), (dur, crawl)):
            nn.inputs['W'].default_value = w + off; nn.inputs['W'].keyframe_insert('default_value', frame=f0 + int(t * K.FPS))
    for t, v in keys:
        amt.outputs[0].default_value = v; amt.outputs[0].keyframe_insert('default_value', frame=f0 + int(round(t * K.FPS)))
    lin(nt)
    return m


def lin(idblock):
    for fc in K.fcurves(idblock):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


def glow_mat(name, col, es, keys=None, f0=1, radial=True):
    """emissive disc, bright centre fading to the rim; keys [(t, strength)]"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links.new
    nt.nodes.remove(nt.nodes['Principled BSDF']); out = nt.nodes['Material Output']
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = es
    if radial:
        tc = nt.nodes.new('ShaderNodeTexCoord'); gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
        L(tc.outputs['Object'], gr.inputs['Vector'])
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        L(gr.outputs['Fac'], mx.inputs['Fac']); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs['Surface'])
    else:
        L(em.outputs[0], out.inputs['Surface'])
    if keys:
        for t, v in keys:
            em.inputs['Strength'].default_value = v; em.inputs['Strength'].keyframe_insert('default_value', frame=f0 + int(round(t * K.FPS)))
        lin(nt)
    return m


def engines(root, state='normal', dur=8.0, die=None, elmo_keys=((0, 1.0),), f0=1, live=None):
    """state: normal (faint warm exhaust), glow (ash burning inside: intake lit from within, blue fire on the lips),
    dead (cold). die = {engine: t} flames out each engine at time t (brief orange puff, then dark).
    live = {engine: t}: a dead engine RELIGHTS at t (cough of flame, then a steady warm exhaust)."""
    die = die or {}; live = live or {}
    for n, (x, y, z) in ENG.items():
        tl = live.get(n)
        if tl is not None:
            _relight(root, n, x, y, z, tl, dur, f0); continue
        td = die.get(n)
        if state == 'dead': inner, rim, ex = 0.0, 0.0, 0.0
        elif state == 'glow': inner, rim, ex = 5.0, 1.0, 2.5     # exhaust kept low: a bright disc read as a white ball from behind
        else: inner, rim, ex = 0.0, 0.0, 3.0
        def k3(v):
            if td is None: return [(0, v), (dur, v)]
            return [(0, v), (td - 0.04, v), (td + 0.35, v * 1.8), (td + 1.4, 0.0), (dur, 0.0)]
        # light inside the intake, behind the fan: the fan blades stand out against it
        if inner:
            bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.2, fill_type='NGON', location=(x, y - 2.2, z), rotation=(math.radians(90), 0, 0))
            d = bpy.context.object; d.name = f'intake{n}'; d.parent = root; d.visible_shadow = False
            d.data.materials.append(glow_mat(f'intake{n}', (1.0, 0.36, 0.08), inner, keys=k3(inner), radial=False))
            pl = K.point(f'eng{n}_in', (x, y - 0.8, z), 500, (1.0, 0.45, 0.15), r=0.8); pl.parent = root
            for t, v in k3(1.0): pl.data.energy = 500 * v; pl.data.keyframe_insert('energy', frame=f0 + int(round(t * K.FPS)))
        # blue fire crawling on the intake lip
        if rim:
            bpy.ops.mesh.primitive_torus_add(major_radius=1.32, minor_radius=0.07, major_segments=64, minor_segments=12,
                                             location=(x, y + 0.02, z), rotation=(math.radians(90), 0, 0))
            t_ = bpy.context.object; t_.name = f'elmo_rim{n}'; t_.parent = root; t_.visible_shadow = False
            ek = [(t, v) for t, v in elmo_keys] if td is None else [(0, 1.0), (td, 1.0), (td + 0.6, 0.0), (dur, 0.0)]
            t_.data.materials.append(elmo_mat(f'elmo_rim{n}', es=9, scale=14.0, width=0.02, keys=ek, crawl=6.0, dur=dur, f0=f0))
        # exhaust: hot disc in the core nozzle, only seen from behind
        if ex or td is not None:
            ye = y - NAC
            bpy.ops.mesh.primitive_circle_add(vertices=40, radius=0.55, fill_type='NGON', location=(x, ye, z + 0.25), rotation=(math.radians(-90), 0, 0))
            s = bpy.context.object; s.name = f'exh{n}'; s.parent = root; s.visible_shadow = False
            s.data.materials.append(glow_mat(f'exh{n}', HOTC, ex, keys=k3(ex), radial=False))
            pe = K.point(f'eng{n}_ex', (x, ye - 1.5, z), 0, HOTC, r=0.6); pe.parent = root
            for t, v in k3(ex * 10): pe.data.energy = v; pe.data.keyframe_insert('energy', frame=f0 + int(round(t * K.FPS)))
        if td is not None:     # flame-out: a short fireball out of the back that turns to dark smoke
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(x, y - NAC - 2.5, z + 0.2)); pf = bpy.context.object
            pf.name = f'puff{n}'; pf.parent = root; pf.visible_shadow = False
            pm = bpy.data.materials.new(f'puff{n}'); pm.use_nodes = True; nt = pm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
            vs = nt.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Color'].default_value = (0.16, 0.15, 0.14, 1)     # grey-brown smoke, not a black blob
            vs.inputs['Emission Color'].default_value = (1.0, 0.38, 0.08, 1)
            tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4.5
            nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.65; nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
            gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; nt.links.new(tc.outputs['Object'], gr.inputs['Vector'])
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.42; mr.inputs['From Max'].default_value = 0.78
            nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])     # ragged tongues of flame/smoke instead of a smooth egg
            mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; nt.links.new(mr.outputs['Result'], mm.inputs[0]); nt.links.new(gr.outputs['Fac'], mm.inputs[1])
            dn = nt.nodes.new('ShaderNodeMath'); dn.operation = 'MULTIPLY'; dn.inputs[1].default_value = 1.2; nt.links.new(mm.outputs[0], dn.inputs[0])
            for t, v in ((0, 1.2), (td + 0.3, 1.2), (td + 1.6, 0.0)):     # smoke thins out as it trails away
                dn.inputs[1].default_value = v; dn.inputs[1].keyframe_insert('default_value', frame=f0 + int(round(t * K.FPS)))
            nt.links.new(dn.outputs[0], vs.inputs['Density'])
            em = nt.nodes.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; nt.links.new(mm.outputs[0], em.inputs[0])
            em.name = 'emk'; nt.links.new(em.outputs[0], vs.inputs['Emission Strength'])
            nt.links.new(vs.outputs[0], nt.nodes['Material Output'].inputs['Volume']); pf.data.materials.append(pm)
            for t, v in ((0, 0.0), (td, 0.0), (td + 0.05, 14.0), (td + 0.3, 0.0)):     # only a brief flicker: a long-lit volume read as a glowing egg
                em.inputs[1].default_value = v; em.inputs[1].keyframe_insert('default_value', frame=f0 + int(round(t * K.FPS)))
            lin(nt)
            for t, sc_ in ((0, 0.001), (td - 0.05, 0.001), (td, 0.4), (td + 0.25, 1.0), (td + 1.6, 3.0), (td + 1.65, 0.001)):
                pf.scale = (sc_ * 0.8, sc_ * 3.5, sc_ * 0.8); pf.keyframe_insert('scale', frame=f0 + int(round(t * K.FPS)))
                pf.location = (x, y - NAC - 1.2 - 3.6 * sc_, z + 0.2); pf.keyframe_insert('location', frame=f0 + int(round(t * K.FPS)))
            fl = K.point(f'flash{n}', (x, y - NAC - 2.5, z), 0, (1.0, 0.45, 0.12), r=1.0); fl.parent = root
            for t, v in ((0, 0), (td, 0), (td + 0.06, 30000), (td + 0.5, 0)):
                fl.data.energy = v; fl.data.keyframe_insert('energy', frame=f0 + int(round(t * K.FPS)))
    for a in bpy.data.lights: lin(a)
    for o in bpy.data.objects: lin(o)


def ash(cam_fwd_origin, dir_, n=260, dur=6.0, spread=(30, 10), depth=220, speed=260, seed=5, f0=1, size=0.06, col=(1.0, 0.75, 0.45), es=6, stop=-20.0):
    """glowing ash streaks flying past (moving along -dir_ toward/past the camera)"""
    rnd = random.Random(seed); m = K.mat('ash', col, emit=col, es=es)
    d = Vector(dir_).normalized(); right = d.cross(Vector((0, 0, 1))).normalized(); up = right.cross(d)
    o0 = Vector(cam_fwd_origin)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=size); proto = bpy.context.object; proto.data.materials.append(m)
    proto.scale = (1, 1, 1); mesh = proto.data; bpy.data.objects.remove(proto)
    q = d.to_track_quat('Z', 'Y').to_euler()
    for i in range(n):
        o = bpy.data.objects.new(f'ash{i}', mesh); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False
        o.rotation_euler = q; o.scale = (1, 1, 40)
        p = o0 + right * rnd.uniform(-spread[0], spread[0]) + up * rnd.uniform(-spread[1], spread[1])
        s0 = rnd.uniform(0, depth); per = depth / speed; t0 = -s0 / speed
        # loop: each streak travels depth metres along -d, repeating
        k = 0
        while t0 + k * per < dur + per:
            ta = t0 + k * per; tb = ta + per
            for t, s in ((ta, depth), (tb, 0.0)):
                o.location = p + d * (s + stop); o.keyframe_insert('location', frame=f0 + int(round(t * K.FPS)))
            k += 1
        lin(o)


# ---------------------------------------------------------------- shots
def cam(lens=35):
    c = K.camera(lens); c.data.clip_start = 0.05; c.data.clip_end = 60000
    sc = bpy.context.scene; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.12
    sc.view_settings.exposure = 0.0
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    return c


def s0(dur):   # 0.0  "I am a jumbo jet..." - the jet slides into frame over a moonlit cloud sea
    night(); cloud_sea(dur=dur); r = plane(); bob(r, dur); engines(r, 'normal', dur)
    c = cam(32)
    K.path_cam(c, lambda u: ((-26 + 10 * u, 62 - 18 * u, 1.5 + 2 * u), (-4 + 4 * u, -26 + 4 * u, -1.0)), dur)


def s1(dur):   # 5.0  long tracking shot along the lit windows to the wing and engines
    night(moon_dir=(0.7, 0.5, 0.25)); cloud_sea(dur=dur); r = plane(); bob(r, dur); engines(r, 'normal', dur)
    c = cam(40)
    K.path_cam(c, lambda u: ((17 - 3 * u, -2 - 26 * u, 4.5 - 1.5 * u), (0, -14 - 20 * u, 0.5 - 1.5 * u)), dur)


def s2(dur):   # 12.6 "Thirty-seven thousand feet" - tiny jet high above the clouds
    night(moon_dir=(0.2, 1.0, 0.18)); cloud_sea(dur=dur); r = plane(); bob(r, dur); engines(r, 'normal', dur)
    c = cam(50)
    K.path_cam(c, lambda u: ((-330 + 40 * u, -260 + 30 * u, 90 - 10 * u), (0, -30 + 10 * u, -20)), dur)


def cockpit_cam(dur, look=(0.0, -4.4, 2.55), lens=20):
    for nm in ('Object_18', 'Object_22'):     # outer hull + outer window glass hide the view from inside
        o = bpy.data.objects.get(nm)
        if o: o.hide_render = True
    g = bpy.data.objects.get('Object_24')     # cockpit glass: windows are an opaque texture -> cut them out, keep gauge covers
    if g:
        import bmesh
        bm = bmesh.new(); bm.from_mesh(g.data); mw = g.matrix_world
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (mw @ f.calc_center_median()).z > 2.72], context='FACES')
        bm.to_mesh(g.data); bm.free()
    gm = K.mat('gaugeface', (0.02, 0.022, 0.025), 0.0, 0.3, emit=(0.9, 0.75, 0.5), es=0.25)
    for nm in ('Object_4', 'Object_31'):      # plain white gauge placeholders -> dark lit faces
        o = bpy.data.objects.get(nm)
        if o: o.data.materials.clear(); o.data.materials.append(gm)
    c = cam(lens)
    K.path_cam(c, lambda u: ((0.05 - 0.1 * u, -7.0 + 0.2 * u, 3.48), (look[0] - 0.15 * u, look[1], look[2])), dur, shake=0.002)
    return c


def windscreen_fire(dur, keys, f0=1):
    """St Elmo's fire: a thin sheet hugging the windscreen outside (front + side windows)"""
    m = elmo_mat('elmo_glass', es=10, scale=9.0, width=0.012, keys=keys, crawl=5.0, dur=dur, f0=f0)
    for i, (loc, rot, sz) in enumerate((((0, -4.25, 2.95), (math.radians(68), 0, 0), (3.4, 1.4)),
                                        ((-1.75, -5.6, 2.9), (math.radians(90), 0, math.radians(80)), (2.6, 1.2)),
                                        ((1.75, -5.6, 2.9), (math.radians(90), 0, math.radians(-80)), (2.6, 1.2)))):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); p = bpy.context.object
        p.scale = (sz[0], sz[1], 1); p.name = f'elmo_glass{i}'; p.visible_shadow = False; p.data.materials.append(m)
    bl = K.point('elmo_light', (0, -4.0, 3.0), 0, ELMO, r=1.2)
    for t, v in keys: bl.data.energy = 140 * v; bl.data.keyframe_insert('energy', frame=f0 + int(round(t * K.FPS)))


def cockpit_light():
    K.point('panel_glow', (0, -6.2, 2.6), 14, (1.0, 0.75, 0.45), r=0.6)
    K.point('overhead', (0, -7.4, 3.55), 3, (1.0, 0.8, 0.55), r=0.3)


CAPTAIN, FO, ENGINEER, ATTENDANT = 'crew_captain', 'crew_fo', 'crew_engineer', 'crew_attendant'
PAX = ['man_south_asian', 'woman_young', 'man_african', 'woman_asian', 'old_man', 'man_heavy']
SEAT_C, SEAT_F, SEAT_E = (-0.6, -6.12, 2.5), (0.6, -6.12, 2.5), (0.78, -7.05, 2.5)


def cockpit_crew(dur, captain_arms='yoke', keys=None):
    n = int(dur * K.FPS) + 2
    crew.seated(CAPTAIN, SEAT_C, math.pi / 2, n, arms=captain_arms, seed=1, arm_keys=keys)
    crew.seated(FO, SEAT_F, math.pi / 2, n, arms='throttle', seed=2)
    crew.seated(ENGINEER, SEAT_E, 0.15, n, arms='panel', seed=3)


def s3(dur):   # 18.3 cockpit: "Then my windscreen began to sparkle" -> blue fire on the glass
    night(moon_dir=(0.3, 1.0, 0.25), moon=0.3); cloud_sea(dur=dur); r = plane(windows=2.0); engines(r, 'normal', dur)
    cockpit_light(); cockpit_cam(dur); cockpit_crew(dur)
    t_on = 1.6
    windscreen_fire(dur, [(0, 0), (t_on, 0), (t_on + 0.15, 0.35), (t_on + 0.4, 0.1), (t_on + 0.8, 0.6), (4.3, 0.8), (dur, 1.0)])
    ash((0, -6.0, 2.9), (0, 1, -0.02), n=220, dur=dur, spread=(14, 6), depth=160, speed=240, size=0.03, stop=2.3)




# ---------------------------------------------------------------- cabin
ROWS = [-47.1, -45.9, -44.75, -43.55, -42.35, -41.15, -37.9, -36.7, -35.5, -34.35, -33.15, -32.0, -28.5, -27.3, -26.1, -24.9,
        -18.05, -16.85, -15.65, -14.5]          # seat-back tops (z -0.11), seats face the nose (+Y)
SEATX = [-2.45, -1.95, -0.95, -0.45, 0.05, 0.55, 1.95, 2.45]   # 2-4-2, aisles at x = +-1.4
CEIL = 0.62


def cabin(haze=0.06, lights=1.0, warm=(1.0, 0.82, 0.6), people=0.85, seed=4, real_seats=None, max_real=6, sphere_from=-99.0):   # each is a full person: 6 = ~5 GB, 10 min build
    """inside the main deck: hull hidden, dim cabin light, smoke haze (smelled of sulphur), passengers seen from behind"""
    for nm in ('Object_18', 'Object_22', 'Object_20'):
        o = bpy.data.objects.get(nm)
        if o: o.hide_render = True
    for i, y in enumerate(range(-48, -10, 3)):
        for x in (-2.2, 0.0, 2.2):
            K.point(f'cab{i}_{x}', (x, y + 0.5, 0.52), 10 * lights, warm, r=0.3)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -30, -0.4)); hz = bpy.context.object; hz.name = 'smoke'
    hz.scale = (6.0, 44, 2.0); hz.visible_shadow = False
    hm = bpy.data.materials.new('smoke'); hm.use_nodes = True; nt = hm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    vs = nt.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Color'].default_value = (0.78, 0.74, 0.66, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = haze * 0.3; mr.inputs['To Max'].default_value = haze * 1.6
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], vs.inputs['Density'])
    nt.links.new(vs.outputs[0], nt.nodes['Material Output'].inputs['Volume']); hz.data.materials.append(hm)
    sm = bpy.data.materials.get('747CabinSeats_Material')     # seat-back screens did not exist in 1982: switch them off
    if sm:
        sm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.0
        for n in sm.node_tree.nodes:                            # and paint them out of the seat texture (plain seat backs)
            if n.type == 'TEX_IMAGE' and n.image and n.image.size[0] == 1024 and any(l.to_socket.name == 'Base Color' for l in n.outputs[0].links):
                n.image = bpy.data.images.load(os.path.join(ART, 'b747_seats_base.png'))
    near = [s_ for s_ in (real_seats or []) if s_[1] in ROWS][:max_real] if crew.cast.available() else []
    if near: real_passengers(near, seed)
    passengers(people, seed, skip=set(near), y_min=sphere_from if near else -99.0)   # near rows: real people or empty seats


def real_passengers(seats, seed):
    """realistic MPFB passengers (seen from behind) for the seats near the camera. Each cast member is loaded and seated
    once (posed exactly like the crew); the other seats get LINKED duplicates (rig + meshes + hair duplicated together,
    sharing mesh data), so the deformation stays right and memory stays low."""
    rnd = random.Random(seed)
    people, heads = [], []; t0 = time.time()
    for k, (x, y) in enumerate(seats):
        if k < len(PAX):
            arm, objs = crew.seated(PAX[k], (x, y + 0.1, -0.7), math.pi / 2, 6, arms='lap', seed=20 + k, idle=0.0)
            for o in list(objs):      # seen from behind through haze: no face parts, light subdivision
                if o.type == 'MESH' and any(t in o.name.lower() for t in ('teeth', 'tongue', 'eyelash', 'eyebrow', 'high-poly')):
                    objs.remove(o); bpy.data.objects.remove(o, do_unlink=True); continue
                for m in getattr(o, 'modifiers', []):
                    if m.type == 'SUBSURF': m.render_levels = 0; m.levels = 0
            people.append((arm, objs))
        else:
            arm0, objs0 = people[k % len(people)]
            before = set(bpy.data.objects)
            vl = bpy.context.view_layer
            for o in vl.objects: o.select_set(False)
            for o in objs0:
                if o.name in vl.objects: o.select_set(True)
            vl.objects.active = arm0
            bpy.ops.object.duplicate(linked=True)          # remaps parents, armature modifiers, hair surfaces
            for o in vl.objects: o.select_set(False)
            objs = [o for o in bpy.data.objects if o not in before]
            arm = next((o for o in objs if o.type == 'ARMATURE'), None)
            if arm is None: continue
        if k < len(PAX):
            bpy.context.view_layer.update(); hd = crew.head_pos(arm)
        else:
            hd = heads[k % len(people)]          # a fresh duplicate sits exactly where its original was put (no update)
        tgt = Vector((x + rnd.uniform(-0.03, 0.03), y + 0.24, -0.1 + rnd.uniform(-0.04, 0.03)))
        R = Matrix.Translation(tgt) @ Matrix.Rotation(rnd.uniform(-0.15, 0.15), 4, 'Z') @ Matrix.Translation(-hd)
        for o in [o for o in objs if o.parent is None or o.parent not in objs]:
            o.matrix_world = R @ o.matrix_world
        if k < len(PAX): heads.append(tgt.copy())
        print('dbg pax', k, round(time.time() - t0, 1), 's', flush=True)
    print('dbg real passengers', len(seats), 'loaded', len(people), flush=True)


def passengers(frac, seed, skip=(), y_min=-99.0):
    """backs of heads above the seat backs (no faces: we always film from behind)"""
    rnd = random.Random(seed)
    hairs = [K.mat(f'hair{i}', c, 0.0, 0.55, sss=0.0) for i, c in enumerate(((0.012, 0.009, 0.008), (0.05, 0.03, 0.018),
             (0.11, 0.07, 0.04), (0.35, 0.34, 0.32), (0.25, 0.15, 0.07)))]
    skins = [K.mat(f'skin{i}', c, 0.0, 0.5, sss=0.15) for i, c in enumerate(((0.62, 0.43, 0.32), (0.4, 0.25, 0.16), (0.75, 0.56, 0.45)))]
    cloth = [K.mat(f'cl{i}', c, 0.0, 0.8) for i, c in enumerate(((0.05, 0.06, 0.09), (0.2, 0.2, 0.22), (0.3, 0.12, 0.08), (0.5, 0.48, 0.44)))]
    for y in ROWS:
        for x in SEATX:
            if rnd.random() > frac or (x, y) in skip or y < y_min: continue
            hx = x + rnd.uniform(-0.04, 0.04); hy = y + 0.2; hz = -0.03 + rnd.uniform(-0.06, 0.05)
            skin = rnd.choice(skins)
            h = K.sphere((hx, hy, hz), 0.1, skin, name='head'); h.scale = (0.85, 1.0, 1.15)
            h.rotation_euler = (rnd.uniform(-0.15, 0.1), rnd.uniform(-0.2, 0.2), rnd.uniform(-0.3, 0.3))
            bald = rnd.random() < 0.08
            if not bald:
                hr = K.sphere((hx, hy - 0.012, hz + 0.022), 0.104, rnd.choice(hairs), name='hair'); hr.scale = (0.88, 1.0, 1.1)
                hr.rotation_euler = h.rotation_euler
                if rnd.random() < 0.3:      # longer hair down the back
                    lh = K.sphere((hx, hy - 0.03, hz - 0.1), 0.09, hr.active_material, name='hairlong'); lh.scale = (1.0, 0.6, 1.4)
            for sx in (-0.07, 0.07):        # ears
                e = K.sphere((hx + sx * 1.18, hy + 0.01, hz), 0.025, skin, name='ear'); e.scale = (0.4, 0.8, 1.2)
            sh = K.sphere((hx, hy + 0.02, hz - 0.3), 0.2, rnd.choice(cloth), name='shoulders'); sh.scale = (1.0, 0.55, 0.6)


def masks(dur, t_drop=0.4, rows=None, f0=1, seed=9):
    """oxygen masks drop from the ceiling above every seat group, bounce and swing"""
    rnd = random.Random(seed)
    cup = K.mat('mask', (0.95, 0.75, 0.05), 0.0, 0.45)
    tube = K.mat('tube', (0.85, 0.88, 0.9), 0.0, 0.15, alpha=0.35)
    for y in (rows or ROWS):
        for x in SEATX:
            td = t_drop + rnd.uniform(0.0, 0.25); L_ = rnd.uniform(0.48, 0.6)
            piv = K.empty((x, y + 0.45, CEIL - 0.02), name='maskpiv')
            c = K.cone((0, 0, -L_), 0.042, 0.022, 0.055, cup, name='cup'); c.parent = piv
            t_ = K.cyl((0, 0, -L_ / 2), 0.0022, L_, tube, name='tube'); t_.parent = piv
            piv.scale = (1, 1, 0.02)
            ks = [(0, 0.02), (td, 0.02), (td + 0.18, 1.08), (td + 0.3, 0.94), (td + 0.42, 1.02), (td + 0.55, 1.0)]
            for t, v in ks: piv.scale = (1, 1, v); piv.keyframe_insert('scale', frame=f0 + int(round(t * K.FPS)))
            ph = rnd.uniform(0, 6); amp = rnd.uniform(0.08, 0.16)
            for f in range(0, int(dur * K.FPS) + 1, 3):
                t = f / K.FPS; a = 0.0 if t < td + 0.2 else amp * math.exp(-(t - td) * 0.5) * math.sin((t - td) * 4.2 + ph)
                piv.rotation_euler = (a, a * 0.5, 0); piv.keyframe_insert('rotation_euler', frame=f0 + f)


FLOOR = -1.52


def attendant(dur, y0=-46.6, x=-1.4):
    """a flight attendant walking away from camera down the smoky aisle (CMU walk mocap)"""
    from story4.scenes import door as DR
    DR.HIDDEN.clear()
    a = DR.person(ATTENDANT if crew.cast.available() else 'girl_red', (x, y0, 0), math.pi / 2, '02_01.bvh', int(dur * K.FPS) + 3, src_from=40, loop=True)
    for o in DR.ROOTS.get(a.name, []): o.location.z += FLOOR
    DR.show_all()
    bpy.context.scene.frame_set(30); bpy.context.view_layer.update()
    from story4 import mocap
    tb = mocap.find_bones(a)
    print('dbg attendant hips', tuple(round(v, 2) for v in a.matrix_world @ a.pose.bones[tb['hips']].head),
          'head', tuple(round(v, 2) for v in a.matrix_world @ a.pose.bones[tb['head']].head), 'scale', tuple(round(v, 3) for v in a.matrix_world.to_scale()), flush=True)
    return a


def _relight(root, n, x, y, z, tl, dur, f0=1):
    """engine n comes back at tl: flash + short flame tongue out of the back, exhaust and nozzle glow spool up over ~2 s"""
    ye = y - NAC; fr = lambda t: f0 + int(round(t * K.FPS))
    bpy.ops.mesh.primitive_circle_add(vertices=40, radius=0.55, fill_type='NGON', location=(x, ye, z + 0.25), rotation=(math.radians(-90), 0, 0))
    s = bpy.context.object; s.name = f'exh{n}'; s.parent = root; s.visible_shadow = False
    keys = [(0, 0.0), (tl, 0.0), (tl + 0.25, 7.0), (tl + 0.9, 1.2), (tl + 2.2, 3.0), (dur, 3.0)]
    s.data.materials.append(glow_mat(f'exh{n}', HOTC, 3.0, keys=keys, radial=False))
    pe = K.point(f'eng{n}_ex', (x, ye - 1.5, z), 0, HOTC, r=0.6); pe.parent = root
    for t, v in keys: pe.data.energy = v * 10; pe.data.keyframe_insert('energy', frame=fr(t))
    fl = K.point(f'flash{n}', (x, ye - 2.5, z), 0, (1.0, 0.5, 0.15), r=1.0); fl.parent = root
    for t, v in ((0, 0), (tl, 0), (tl + 0.08, 22000), (tl + 0.2, 4000), (tl + 0.32, 18000), (tl + 0.9, 0)):
        fl.data.energy = v; fl.data.keyframe_insert('energy', frame=fr(t))
    # flame tongue: stretched emissive cone that licks out twice and pulls back in
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.32, radius2=0.03, depth=1.0, location=(x, ye - 0.6, z + 0.25), rotation=(math.radians(90), 0, 0))
    cn = bpy.context.object; cn.name = f'tongue{n}'; cn.parent = root; cn.visible_shadow = False
    cn.data.materials.append(glow_mat(f'tongue{n}', (1.0, 0.32, 0.06), 3.5, radial=True))
    for t, L in ((0, 0.001), (tl, 0.001), (tl + 0.1, 2.6), (tl + 0.22, 0.8), (tl + 0.34, 2.0), (tl + 0.7, 0.001)):
        cn.scale = (1, 1, L); cn.location = (x, ye - 0.3 - L / 2, z + 0.25)
        cn.keyframe_insert('scale', frame=fr(t)); cn.keyframe_insert('location', frame=fr(t))


def s4(dur):   # 24.1 "Smoke that smelled of sulphur" - haze drifting over the passengers
    night(moon=0.2); r = plane(windows=0.0); cabin(haze=0.13, real_seats=[(-1.95, ROWS[1]), (-0.95, ROWS[1]), (-0.45, ROWS[2]), (0.55, ROWS[1]), (-2.45, ROWS[2]), (0.05, ROWS[3])], sphere_from=ROWS[4])   # attendant() left out: MPFB walk retarget walks backwards into the lens (TODO)
    c = cam(28)
    K.path_cam(c, lambda u: ((-1.4, -48.6 + 0.8 * u, 0.22), (-0.9, -30, -0.3)), dur, shake=0.004)


def s8(dur):   # 41.0 captain's announcement: masks drop over the passengers
    night(moon=0.2); r = plane(windows=0.0); cabin(haze=0.09, lights=0.8, real_seats=[(1.95, ROWS[8]), (0.55, ROWS[8]), (2.45, ROWS[9]), (0.05, ROWS[9]), (-0.45, ROWS[8]), (1.95, ROWS[10])], sphere_from=ROWS[11]); masks(dur, t_drop=0.5, rows=ROWS[6:12])
    c = cam(30)
    K.path_cam(c, lambda u: ((1.4, -37.7 + 0.9 * u, 0.3), (0.8, -20, -0.3)), dur, shake=0.004)




# ---------------------------------------------------------------- engines outside
def s5(dur):   # 26.2 "And my engines, glowing." - right wing engines lit from within, blue fire on the intakes
    night(moon_dir=(0.6, -0.6, 0.3), moon=0.35); cloud_sea(dur=dur); r = plane(windows=3.0); bob(r, dur, amp=0.1)
    engines(r, 'glow', dur)
    c = cam(30)
    K.path_cam(c, lambda u: ((25.5 - 1.5 * u, -9.5 + 1.0 * u, -4.2 + 0.3 * u), (14.0, -30.0, -2.8)), dur, shake=0.01)


DIE = {4: 1.2, 2: 2.9, 1: 3.8, 3: 4.6}       # engine flame-outs inside shot s6 (voice: four, two, one, three)


def s6(dur):   # 29.6 "Engine number four died first. Then number two. Then one. And three."
    night(moon_dir=(-0.4, -0.8, 0.35), moon=0.35); cloud_sea(dur=dur); r = plane(windows=3.0); bob(r, dur, amp=0.1)
    engines(r, 'glow', dur, die=DIE)
    c = cam(28)
    K.path_cam(c, lambda u: ((0.0, -96 + 6 * u, 13 - 1.5 * u), (0.0, -30, -3.2)), dur)


# ---------------------------------------------------------------- flight engineer's gauges
def gauge_face(path, label, num, maxv=100, step=10):
    from PIL import Image, ImageDraw, ImageFont
    S = 512; im = Image.new('RGB', (S, S), (6, 6, 7)); d = ImageDraw.Draw(im); c = S / 2
    d.ellipse((8, 8, S - 8, S - 8), fill=(14, 14, 15), outline=(60, 60, 62), width=6)
    f = ImageFont.truetype(K.FONT, 44); fs = ImageFont.truetype(K.FONT, 36)
    n = maxv // step
    for i in range(n * 5 + 1):
        a = math.radians(-135 + 270 * i / (n * 5)); big = i % 5 == 0
        r0, r1 = (c - 34, c - 78) if big else (c - 34, c - 58)
        d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + r1 * math.sin(a), c - r1 * math.cos(a)), fill=(235, 235, 228), width=7 if big else 3)
        if big:
            t = str(i // 5 * step // (10 if maxv > 100 else 1)); rr = c - 120
            d.text((c + rr * math.sin(a), c - rr * math.cos(a)), t, font=fs, fill=(235, 235, 228), anchor='mm')
    a = math.radians(-135 + 270 * 0.9)            # red line
    d.arc((40, 40, S - 40, S - 40), -90 + 243 - 2, -90 + 270 - 135 + 270 - 1, fill=(200, 30, 20), width=10)
    d.text((c, c + 70), label, font=f, fill=(235, 235, 228), anchor='mm')
    d.text((c, c + 130), str(num), font=ImageFont.truetype(K.FONT, 64), fill=(255, 200, 60), anchor='mm')
    im.save(path)


def lamp_face(path, text):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new('RGB', (512, 192), (70, 26, 2)); d = ImageDraw.Draw(im)
    d.text((256, 96), text, font=ImageFont.truetype(K.FONT, 92), fill=(255, 196, 90), anchor='mm'); im.save(path)


def tex_plane(loc, size, path, emit=None, name='face', rough=0.35):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(math.radians(90), 0, 0)); p = bpy.context.object
    p.scale = (size[0], size[1], 1); p.name = name
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; pb = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(t.outputs['Color'], pb.inputs['Base Color']); pb.inputs['Roughness'].default_value = rough
    if emit is not None:
        nt.links.new(t.outputs['Color'], pb.inputs['Emission Color']); pb.inputs['Emission Strength'].default_value = emit
    p.data.materials.append(m)
    return p, pb


def s7(dur):   # 35.9 flight engineer: "I don't believe it. All four engines have failed!"
    import tempfile
    tmp = tempfile.gettempdir()
    K.studio(world=(0.004, 0.004, 0.005))
    panel = K.box((0, 0.03, 0.0), (1.4, 0.04, 0.8), K.mat('panel', (0.035, 0.037, 0.04), 0.2, 0.55), bevel=0.004)
    metal = K.brushed('bezel', col=(0.18, 0.18, 0.19), rough=0.35)
    glass = K.mat('cover', (0.02, 0.02, 0.02), 0.0, 0.03, alpha=0.08)
    needle_m = K.mat('needle', (0.95, 0.95, 0.9), emit=(1.0, 0.95, 0.85), es=0.6)
    fall = {4: 0.15, 2: 0.75, 1: 1.25, 3: 1.75}
    for row, (lab, z, v0, v1) in enumerate((('N1 %', 0.1, 0.95, 0.22), ('EGT', -0.16, 0.86, 0.08))):
        for k, n in enumerate((1, 2, 3, 4)):
            x = -0.36 + k * 0.24
            fp = os.path.join(tmp, f'ba9_g{row}{n}.png'); gauge_face(fp, lab, n, maxv=100 if row == 0 else 1000, step=10 if row == 0 else 100)
            tex_plane((x, -0.017, z), (0.2, 0.2), fp, emit=0.5, name=f'g{row}{n}')
            K.cyl((x, 0.0, z), 0.106, 0.03, metal, rot=(math.radians(90), 0, 0), name='bezel')
            piv = K.empty((x, -0.024, z), name='needlepiv')
            nd = K.box((0, 0, 0.035), (0.007, 0.003, 0.085), needle_m, name='needle'); nd.parent = piv
            hub = K.cyl((0, -0.002, 0), 0.012, 0.006, K.mat('hub', (0.02, 0.02, 0.02)), rot=(math.radians(90), 0, 0)); hub.parent = piv
            tf = fall[n] + row * 0.12; jit = random.Random(n * 7 + row)
            for f in range(0, int(dur * K.FPS) + 1, 2):
                t = f / K.FPS
                v = v0 + 0.006 * math.sin(t * 9 + n) if t < tf else v1 + (v0 - v1) * math.exp(-(t - tf) * 2.2) + 0.004 * math.sin(t * 5 + n)
                piv.rotation_euler = (0, math.radians(-135 + 270 * v), 0); piv.keyframe_insert('rotation_euler', frame=1 + f)
            if row == 0:
                lp = os.path.join(tmp, f'ba9_l{n}.png'); lamp_face(lp, f'ENG {n} FAIL')
                lamp, pb = tex_plane((x, -0.012, 0.25), (0.16, 0.06), lp, emit=0.0, name=f'lamp{n}', rough=0.6)
                for t, v in ((0, 0.0), (fall[n] + 0.3, 0.0), (fall[n] + 0.36, 2.5)):
                    pb.inputs['Emission Strength'].default_value = v; pb.inputs['Emission Strength'].keyframe_insert('default_value', frame=1 + int(t * K.FPS))
    K.area('flood', (-0.9, -1.2, 0.9), 0.6, 0.4, (1.0, 0.8, 0.55), tgt=(0, 0, 0))
    c = cam(40)
    K.path_cam(c, lambda u: ((0.12 - 0.18 * u, -1.55 + 0.4 * u, 0.1 - 0.04 * u), (0.0, 0.0, 0.04)), dur, shake=0.0015)


# ---------------------------------------------------------------- the glide
def s9(dur):   # 46.6 "...doing our damnedest to get them going again." - silent, dark engines, gliding
    night(moon_dir=(-0.3, 0.9, 0.22), moon=0.45); cloud_sea(dur=dur, speed=90); r = plane(windows=2.5); bob(r, dur, amp=0.15, pitch=-2.5)
    engines(r, 'dead', dur)
    c = cam(35)
    K.path_cam(c, lambda u: ((34 - 20 * u, 30 - 70 * u, -6 + 9 * u), (0, -30 + 6 * u, -1.0)), dur)


def s10(dur):  # 52.8 "A small problem. We had twenty-three minutes before we hit the water."
    night(moon_dir=(0.0, -1.0, 0.16), moon=0.4); cloud_sea(dur=dur, speed=90); r = plane(windows=2.0); bob(r, dur, amp=0.15, pitch=-2.5)
    engines(r, 'dead', dur)
    c = cam(45)
    # far behind, the jet small against the moon path, sinking slowly toward the clouds
    K.key(r, 'location', [(0, (0, 0, 0)), (dur, (0, 0, -28))], interp='LINEAR')
    K.path_cam(c, lambda u: ((70 - 20 * u, 420 - 30 * u, 30 - 6 * u), (0, -30, -8 - 14 * u)), dur)



def handset(cap, hd):
    """1980s cockpit PA/telephone handset, the classic shape anyone reads as 'a phone': earpiece cup at his right ear,
    curved handle along the cheek, mouthpiece just off the lips (not covering them: the mouth must be seen speaking).
    Parented to the head bone so it never drifts off the face."""
    from story4 import mocap
    tb = mocap.find_bones(cap)
    m = K.mat('handset', (0.07, 0.07, 0.075), 0.0, 0.38)        # dark grey plastic with a sheen (reads against hair and dark cockpit)
    grille = K.mat('grille', (0.22, 0.22, 0.23), 0.8, 0.3)
    ear = hd + Vector((0.098, 0.012, 0.01))
    mouth = hd + Vector((0.052, 0.112, -0.062))                 # beside and just below the lips
    mid = (ear + mouth) / 2 + Vector((0.035, 0.0, -0.012))       # handle bows out from the cheek
    parts = []
    pts = [tuple(ear * (1 - t) ** 2 + mid * 2 * t * (1 - t) + mouth * t * t) for t in [i / 16 for i in range(17)]]
    parts.append(K.poly_curve(pts, 0.012, m, name='handle'))
    for c, dvec, nm in ((ear, Vector((1, -0.1, 0)), 'earcup'), (mouth, Vector((0.55, 0.8, 0.1)), 'mouthcup')):
        d = dvec.normalized()
        cup = K.cyl(tuple(c), 0.026, 0.024, m, name=nm)
        cup.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); parts.append(cup)
        g = K.cyl(tuple(c - d * 0.0125), 0.018, 0.002, grille, name=nm + '_grille')
        g.rotation_euler = cup.rotation_euler; parts.append(g)
    hand = cap.matrix_world @ cap.pose.bones[tb['r_hand']].tail
    cpts = [tuple(mouth + Vector((0.012 * math.cos(i * 0.5), 0.012 * math.sin(i * 0.5), -0.0045 * i * 0.5 - 0.02))) for i in range(130)]
    K.poly_curve(cpts, 0.0028, m, name='cord')
    for o in parts:
        if o is None: continue
        mw = o.matrix_world.copy(); o.parent = cap; o.parent_type = 'BONE'; o.parent_bone = tb['head']; o.matrix_world = mw


def s_pa(dur):  # 41.0 the captain on the PA: "Ladies and gentlemen, this is your captain speaking."
    night(moon_dir=(0.3, 1.0, 0.25), moon=0.3); cloud_sea(dur=dur); r = plane(windows=2.0); engines(r, 'dead', dur)
    K.point('panel_glow', (0, -6.2, 2.6), 4, (1.0, 0.75, 0.45), r=0.6)     # dimmer than the other cockpit shots: blue mood
    for nm in ('Object_18', 'Object_22'):
        o = bpy.data.objects.get(nm)
        if o: o.hide_render = True
    windscreen_fire(dur, [(0, 0.35), (dur, 0.3)])
    cap, _ = crew.seated(CAPTAIN, SEAT_C, math.pi / 2, int(dur * K.FPS) + 2, arms='pa', seed=1, idle=0.6)
    hd = crew.head_pos(cap)
    # handset in the right hand, at his mouth
    handset(cap, hd)
    # light from the St Elmo's fire on the windscreen (blue, from ahead and above), dim amber instrument glow from below
    K.area('face_blue', tuple(hd + Vector((0.35, 0.8, 0.3))), 30, 0.6, ELMO, tgt=tuple(hd + Vector((0, 0.08, -0.05))))
    K.area('face_rim', tuple(hd + Vector((-0.5, 0.5, 0.5))), 8, 0.5, ELMO, tgt=tuple(hd))
    K.area('face_panel', tuple(hd + Vector((0.25, 0.55, -0.4))), 4, 0.4, (1.0, 0.7, 0.42), tgt=tuple(hd + Vector((0, 0.1, -0.1))))
    from story4 import mocap
    tb = mocap.find_bones(cap); hand = cap.matrix_world @ cap.pose.bones[tb['r_hand']].tail
    print('dbg pa head', tuple(round(v, 3) for v in hd), 'hand-head', tuple(round(v, 3) for v in hand - hd), flush=True)
    K.area('face_fill', tuple(hd + Vector((-0.6, 0.7, 0.2))), 6, 0.6, (0.75, 0.8, 1.0), tgt=tuple(hd + Vector((0, 0.1, -0.04))))
    # front-left three-quarter: his lips are seen moving, the handset reads in profile across the right cheek
    c = cam(28); c.data.clip_start = 0.3                 # r20: a seat edge 0.2 m from the lens filled the right third
    K.path_cam(c, lambda u: ((-0.86 + 0.02 * u, -5.6 - 0.04 * u, hd.z + 0.07), tuple(hd + Vector((0.02, 0.07, -0.01)))), dur, shake=0.0012)   # stays inside the cockpit (y > -5.55 is windscreen)
    # second angle after ~4 s (front right: the handset on his cheek, the sparkling windscreen behind) - cut by a camera marker
    if dur > 5.0:
        sc = bpy.context.scene; c2 = cam(32)
        c2.data.clip_start = 0.2   # r18 angle 2 sat beside the FO's head: now just right of the captain's own face
        K.path_cam(c2, lambda u: ((hd.x + 0.16 - 0.02 * u, hd.y + 0.46 - 0.03 * u, hd.z + 0.1), tuple(hd + Vector((0.04, 0.05, -0.03)))), dur, shake=0.0012)
        sc.camera = c
        m1 = sc.timeline_markers.new('pa_a', frame=1); m1.camera = c
        m2 = sc.timeline_markers.new('pa_b', frame=1 + int(4.0 * K.FPS)); m2.camera = c2


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s_pa, s8, s9, s10]
