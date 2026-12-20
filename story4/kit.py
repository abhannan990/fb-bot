"""Blender helpers for story4 reels: materials, lights, studio, cameras with easing/shake, glowing 3D numbers."""
import bpy, math, os, random
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'assets', 'fonts', 'Anton-Regular.ttf')
FPS = 24


BEAT = {}        # the timeline beat being built (edited reels: 'wl' = word -> seconds into the beat)
TRACK = []       # functions -> world points whose screen position is saved next to each frame


def wl(word, default=0.0):
    """seconds into the current beat where this word starts"""
    return (BEAT.get('wl') or {}).get(word.lower(), default)


LABELS = []      # 2D screen labels drawn on rendered frames: dict(text, t_in, t_out, y, col)


def reset():
    LABELS.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    return sc


def setup_render(sc, w, h, spp, gpu=True, blur=True):
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = spp; cy.use_denoising = True
    cy.max_bounces = 6; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.transmission_bounces = 4
    try: cy.use_light_tree = False      # ~40% faster in glow-heavy scenes, no visible difference in tests
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = 0.5
    sc.view_settings.view_transform = 'AgX'
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 95
    for k_, v_ in (('denoising_prefilter', 'ACCURATE'), ('denoising_quality', 'HIGH'), ('denoiser', 'OPENIMAGEDENOISE')):
        try: setattr(cy, k_, v_)
        except Exception: pass
    if gpu:
        pr = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA'):
            try:
                pr.compute_device_type = kind; pr.get_devices()
                if any(d.type == kind for d in pr.devices): break
            except Exception: pass
        for d in pr.devices: d.use = d.type != 'CPU'
        cy.device = 'GPU'


def eevee(sc, samples=32):
    """switch a built scene to Eevee (Blender 4.2+ 'Next': ray-traced reflections, soft shadows, volumes)"""
    sc.render.engine = 'BLENDER_EEVEE'; ev = sc.eevee
    for k_, v_ in (('taa_render_samples', samples), ('use_raytracing', True), ('use_shadows', True), ('shadow_ray_count', 2),
                   ('shadow_step_count', 8), ('volumetric_tile_size', '4'), ('volumetric_samples', 96), ('use_volumetric_shadows', True),
                   ('fast_gi_method', 'GLOBAL_ILLUMINATION'), ('use_fast_gi', True)):
        try: setattr(ev, k_, v_)
        except Exception: pass
    try: ev.ray_tracing_options.resolution_scale = '1'; ev.ray_tracing_options.use_denoise = True
    except Exception: pass


def mat(name, col, metal=0.0, rough=0.45, emit=None, es=0.0, coat=0.0, alpha=1.0, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough; p.inputs['Coat Weight'].default_value = coat
    if emit: p.inputs['Emission Color'].default_value = (*emit, 1); p.inputs['Emission Strength'].default_value = es
    if alpha < 1: p.inputs['Alpha'].default_value = alpha
    if sss: p.inputs['Subsurface Weight'].default_value = sss
    return m


def wood(name='cedar', base=(0.55, 0.26, 0.12), dark=(0.30, 0.12, 0.05), scale=14.0):
    """Procedural straight-grain wood: wave texture along X mixed by noise."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, scale, scale)
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'
    wv.inputs['Scale'].default_value = 3.0; wv.inputs['Distortion'].default_value = 6.0; wv.inputs['Detail'].default_value = 4.0
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*dark, 1); ramp.color_ramp.elements[1].color = (*base, 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], wv.inputs['Vector'])
    nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.55
    return m


def obj_add(o, m=None, smooth=False, bevel=0.0, seg=3):
    if m: o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new('bv', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o


def box(loc, size, m=None, bevel=0.0, name='box'):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj_add(o, m, bevel=bevel)


def cyl(loc, r, depth, m=None, rot=(0, 0, 0), v=48, bevel=0.0, name='cyl', smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=depth, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    return obj_add(o, m, smooth=smooth, bevel=bevel)


def cone(loc, r1, r2, depth, m=None, rot=(0, 0, 0), v=48, name='cone'):
    bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    return obj_add(o, m, smooth=True)


def sphere(loc, r, m=None, name='sph'):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24); o = bpy.context.object; o.name = name
    return obj_add(o, m, smooth=True)


def text3d(s, loc, size, m, extrude=0.02, name='txt'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = s; cu.font = bpy.data.fonts.load(FONT); cu.size = size; cu.extrude = extrude
    cu.bevel_depth = extrude * 0.25; cu.bevel_resolution = 2; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.location = loc; o.data.materials.append(m)
    return o


def number(s, loc, size, cam, col=(1.0, 0.82, 0.35), t_in=0.2, f0=1):
    """Glowing in-world number that faces the camera and pops in at t_in seconds."""
    m = mat('num_' + s, col, 0.0, 0.3, emit=col, es=2.5)   # brighter blows the letters into blobs
    o = text3d(s, loc, size, m, extrude=size * 0.12, name='num')
    c = o.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    k0 = f0 + int(t_in * FPS)
    o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=k0)
    o.scale = (1.18,) * 3; o.keyframe_insert('scale', frame=k0 + 5)
    o.scale = (1.0,) * 3; o.keyframe_insert('scale', frame=k0 + 9)
    return o


def area(name, loc, energy, size, col=(1, 1, 1), tgt=(0, 0, 0)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = col
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def point(name, loc, energy, col=(1, 1, 1), r=0.05):
    l = bpy.data.lights.new(name, 'POINT'); l.energy = energy; l.color = col; l.shadow_soft_size = r
    o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o); o.location = loc
    return o


def studio(world=(0.012, 0.011, 0.012), strength=1.0, floor=None, backdrop=(0.035, 0.032, 0.03)):
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*world, 1); w.node_tree.nodes['Background'].inputs[1].default_value = strength
    if floor is not None:
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, floor)); fl = bpy.context.object
        fl.data.materials.append(mat('floor', backdrop, 0.0, 0.35))
        return fl


def camera(lens=35, fstop=None):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_width = 36
    cam = bpy.data.objects.new('cam', cd); bpy.context.scene.collection.objects.link(cam); bpy.context.scene.camera = cam
    if fstop: cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    return cam


def look_at(cam, loc, tgt, roll=0.0):
    cam.location = Vector(loc)
    q = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y'); e = q.to_euler(); e.rotate_axis('Z', roll) if roll else None
    cam.rotation_euler = e


def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def move_cam(cam, keys, dur, focus=None, shake=0.0, f0=1):
    """keys: list of (t, loc, target[, lens]) ; keyframes every frame with smoothstep between keys; optional handheld shake."""
    n = max(1, int(round(dur * FPS)))
    rnd = random.Random(7)
    ph = [rnd.random() * 10 for _ in range(6)]
    for f in range(n + 1):
        t = f / FPS
        a = keys[0]; b = keys[-1]
        for i in range(len(keys) - 1):
            if keys[i][0] <= t <= keys[i + 1][0]: a, b = keys[i], keys[i + 1]; break
        u = ease((t - a[0]) / max(1e-6, b[0] - a[0])) if b is not a else 0.0
        loc = Vector(a[1]).lerp(Vector(b[1]), u); tgt = Vector(a[2]).lerp(Vector(b[2]), u)
        if shake:
            loc += Vector((math.sin(t * 7.1 + ph[0]), math.sin(t * 6.3 + ph[1]), math.sin(t * 5.7 + ph[2]))) * shake
            tgt += Vector((math.sin(t * 4.3 + ph[3]), math.sin(t * 3.9 + ph[4]), math.sin(t * 5.1 + ph[5]))) * shake * 0.5
        look_at(cam, loc, tgt)
        cam.keyframe_insert('location', frame=f0 + f); cam.keyframe_insert('rotation_euler', frame=f0 + f)
        if len(a) > 3 and len(b) > 3:
            cam.data.lens = a[3] + (b[3] - a[3]) * u; cam.data.keyframe_insert('lens', frame=f0 + f)
        if focus is not None and cam.data.dof.use_dof:
            fp = focus(t) if callable(focus) else Vector(focus)
            cam.data.dof.focus_distance = (Vector(fp) - loc).length; cam.data.keyframe_insert('dof.focus_distance', frame=f0 + f)


def fcurves(idb):
    """all F-curves of an ID's action (Blender 5 layered actions have no action.fcurves)"""
    ad = getattr(idb, 'animation_data', None)
    if not ad or not ad.action: return []
    a = ad.action
    if hasattr(a, 'fcurves'): return list(a.fcurves)
    return [fc for L in a.layers for st in L.strips for cb in st.channelbags for fc in cb.fcurves]


def key(o, path, frames_vals, f0=1, interp='BEZIER'):
    """frames_vals: [(t_seconds, value)]"""
    for t, v in frames_vals:
        setattr(o, path, v); o.keyframe_insert(path, frame=f0 + int(round(t * FPS)))
    ad = o.animation_data
    if ad and ad.action:
        for fc in fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation = interp


def shake_impact(cam, t_hit, amp=0.02, f0=1, dur=0.35):
    """add a decaying jolt on top of existing camera keys"""
    n = int(dur * FPS); k0 = f0 + int(t_hit * FPS)
    sc = bpy.context.scene
    for i in range(n):
        sc.frame_set(k0 + i); d = amp * (1 - i / n) * (1 if i % 2 else -1)
        cam.location.z += d; cam.keyframe_insert('location', frame=k0 + i)


def path_cam(cam, fn, dur, focus=None, shake=0.0, f0=1, eased=True):
    """fn(u in 0..1) -> (loc, target[, lens]); keyframed every frame. Smooth orbits / curved moves without stops at keys."""
    n = max(1, int(round(dur * FPS))); rnd = random.Random(11); ph = [rnd.random() * 10 for _ in range(6)]
    for f in range(n + 1):
        t = f / FPS; u = ease(f / n) if eased else f / n
        r = fn(u); loc, tgt = Vector(r[0]), Vector(r[1])
        if shake:
            loc += Vector((math.sin(t * 7.1 + ph[0]), math.sin(t * 6.3 + ph[1]), math.sin(t * 5.7 + ph[2]))) * shake
            tgt += Vector((math.sin(t * 4.3 + ph[3]), math.sin(t * 3.9 + ph[4]), math.sin(t * 5.1 + ph[5]))) * shake * 0.5
        look_at(cam, loc, tgt)
        cam.keyframe_insert('location', frame=f0 + f); cam.keyframe_insert('rotation_euler', frame=f0 + f)
        if len(r) > 2: cam.data.lens = r[2]; cam.data.keyframe_insert('lens', frame=f0 + f)
        if focus is not None and cam.data.dof.use_dof:
            fp = focus(t) if callable(focus) else Vector(focus)
            cam.data.dof.focus_distance = max(0.01, (Vector(fp) - loc).length); cam.data.keyframe_insert('dof.focus_distance', frame=f0 + f)


def empty(loc=(0, 0, 0), rot=(0, 0, 0), name='pivot'):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o


def glow(name, col, es=8.0):
    return mat(name, col, 0.0, 0.4, emit=col, es=es)


def line(p0, p1, r, m, name='line'):
    """Cylinder from p0 to p1 under a pivot at p0 (pivot.scale.z 0->1 draws it in)."""
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; L = d.length
    piv = empty(p0, d.to_track_quat('Z', 'Y').to_euler(), name + '_piv')
    c = cyl((0, 0, L / 2), r, L, m, v=16, name=name); c.parent = piv
    return piv


def draw_in(piv, t0, t1, f0=1):
    piv.scale = (1, 1, 0.0001); piv.keyframe_insert('scale', frame=f0 + int(t0 * FPS))
    piv.scale = (1, 1, 1); piv.keyframe_insert('scale', frame=f0 + max(int(t0 * FPS) + 1, int(t1 * FPS)))


def poly_curve(pts, bevel, m, name='curve'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = bevel; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m)
    return o


def grow_curve(o, t0, t1, f0=1):
    cu = o.data; cu.bevel_factor_end = 0.0; cu.keyframe_insert('bevel_factor_end', frame=f0 + int(t0 * FPS))
    cu.bevel_factor_end = 1.0; cu.keyframe_insert('bevel_factor_end', frame=f0 + max(int(t0 * FPS) + 1, int(t1 * FPS)))


def pulse_emit(m, keys, f0=1):
    """keys: [(t, strength)] on a material made with emit"""
    s = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for t, v in keys: s.default_value = v; s.keyframe_insert('default_value', frame=f0 + int(round(t * FPS)))


def sparks(pos, direction, t_hit, n=40, speed=2.5, spread=0.7, life=0.45, seed=3, col=(1.0, 0.55, 0.15), size=0.006, f0=1):
    """Hot streaks flying out from pos around direction, starting at t_hit, shrinking out over life seconds."""
    rnd = random.Random(seed); m = glow('spark', col, 25.0); base = Vector(direction).normalized()
    for i in range(n):
        d = (base + Vector((rnd.gauss(0, spread), rnd.gauss(0, spread), rnd.gauss(0, spread)))).normalized()
        v = d * speed * (0.4 + rnd.random()); lf = life * (0.5 + rnd.random())
        s = sphere(pos, size, m, name='spark'); s.scale = (0.001,) * 3
        k0 = f0 + int(t_hit * FPS); s.keyframe_insert('scale', frame=k0 - 1); s.location = pos; s.keyframe_insert('location', frame=k0)
        s.scale = (1, 1, 1); s.keyframe_insert('scale', frame=k0)
        steps = 4
        for j in range(1, steps + 1):
            tt = lf * j / steps; s.location = Vector(pos) + v * tt + Vector((0, 0, -4.9 * tt * tt))
            s.scale = (1 - j / steps * 0.95,) * 3
            s.keyframe_insert('location', frame=k0 + int(tt * FPS)); s.keyframe_insert('scale', frame=k0 + int(tt * FPS))


# ---------- real-asset helpers (Poly Haven CC0: story4/assets/polyhaven) ----------
PH = os.path.join(HERE, 'assets', 'polyhaven')


def hdri(name, strength=1.0, rot=0.0, res='2k', blur_bg=None):
    """world lit by a real HDRI; blur_bg (0..1) keeps lighting but shows a softened, darker background"""
    sc = bpy.context.scene; w = bpy.data.worlds.new('hdri'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(os.path.join(PH, 'hdri', f'{name}_{res}.hdr'), check_existing=True)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = rot
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength
    if blur_bg is not None:   # camera rays see a dimmed copy, everything else sees the full HDRI
        lp = nt.nodes.new('ShaderNodeLightPath'); bg2 = nt.nodes.new('ShaderNodeBackground'); mix = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(env.outputs['Color'], bg2.inputs['Color']); bg2.inputs['Strength'].default_value = strength * blur_bg
        out = nt.nodes['World Output']
        nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac']); nt.links.new(bg.outputs['Background'], mix.inputs[1])
        nt.links.new(bg2.outputs['Background'], mix.inputs[2]); nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
    return w


def pbr(name, scale=1.0, tint=None, rough_mul=1.0, metal=None, coat=0.0, rot=0.0):
    """PBR material from a Poly Haven texture set (Diffuse, nor_gl, Rough/arm). Object-space box mapping: no UVs needed."""
    d = os.path.join(PH, 'tex', name); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    mp.inputs['Rotation'].default_value[2] = rot
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])

    def img(fn, non_color=False):
        path = next((os.path.join(d, f) for f in os.listdir(d) if f.split('.')[0] == fn), None) if os.path.isdir(d) else None
        if not path: return None
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path, check_existing=True); t.projection = 'BOX'; t.projection_blend = 0.25
        if non_color: t.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    dif = img('Diffuse')
    if dif:
        if tint:
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
            mx.inputs['B'].default_value = (*tint, 1); nt.links.new(dif.outputs['Color'], mx.inputs['A']); nt.links.new(mx.outputs['Result'], p.inputs['Base Color'])
        else: nt.links.new(dif.outputs['Color'], p.inputs['Base Color'])
    rg = img('Rough', True)
    arm = img('arm', True) if not rg else None
    src = rg.outputs['Color'] if rg else None
    if arm:
        sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(arm.outputs['Color'], sp.inputs['Color']); src = sp.outputs['Green']
        if metal is None: nt.links.new(sp.outputs['Blue'], p.inputs['Metallic'])
    if src is not None:
        mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = rough_mul
        nt.links.new(src, mt.inputs[0]); nt.links.new(mt.outputs['Value'], p.inputs['Roughness'])
    nm = img('nor_gl', True)
    if nm:
        n = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(nm.outputs['Color'], n.inputs['Color']); nt.links.new(n.outputs['Normal'], p.inputs['Normal'])
    if metal is not None: p.inputs['Metallic'].default_value = metal
    p.inputs['Coat Weight'].default_value = coat
    return m


def model(name, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    """import a Poly Haven glTF model under one empty (returns the empty)"""
    path = os.path.join(PH, 'model', name, f'{name}.gltf')
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    root = empty(loc, rot, name + '_root'); root.scale = (scale,) * 3
    for o in new:
        if o.parent is None: o.parent = root
    return root


def label(s, loc, size, cam, t_in=0.2, f0=1, col=(1.0, 0.97, 0.9), outline=(0.02, 0.02, 0.02)):
    """crisp readable in-world label: light letters, dark outline, gentle pop-in, faces the camera"""
    piv = empty(loc, name='label')
    c = piv.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    front = text3d(s, (0, 0, 0.0), size, mat('lab_' + s, col, 0.0, 0.35, emit=col, es=1.2), extrude=size * 0.06, name='lab')
    back = text3d(s, (0, 0, -size * 0.08), size, mat('labo_' + s, outline, 0.0, 0.6), extrude=size * 0.05, name='labo')
    back.data.offset = size * 0.045
    for o in (front, back): o.parent = piv
    k0 = f0 + int(t_in * FPS)
    piv.scale = (0.001,) * 3; piv.keyframe_insert('scale', frame=k0)
    piv.scale = (1.08,) * 3; piv.keyframe_insert('scale', frame=k0 + 5)
    piv.scale = (1.0,) * 3; piv.keyframe_insert('scale', frame=k0 + 9)
    return piv


def brushed(name='brushed', col=(0.62, 0.62, 0.64), rough=0.28, scale=(1.0, 60.0, 1.0)):
    """clean brushed stainless: streaky roughness from stretched noise, no plate pattern"""
    m = mat(name, col, 1.0, rough); nt = m.node_tree; p = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale[0] * 40, scale[1] * 40, scale[2] * 40)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.0; nz.inputs['Detail'].default_value = 6
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough * 0.6; mr.inputs['To Max'].default_value = rough * 1.5
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], p.inputs['Roughness'])
    try: p.inputs['Anisotropic'].default_value = 0.6
    except Exception: pass
    return m


def cam_label(s, cam, fn, u, lens, width_frac=0.72, up_frac=0.30, t_in=0.2, depth=None, near=0.85, side_frac=0.0, col=(1.0, 0.97, 0.9), f0=1):
    """label placed in the camera's focus plane (always sharp), sized to a share of frame width, in the upper part of frame.
    fn(u) -> (loc, tgt); depth = distance along view (default: target distance)."""
    r = fn(u); loc, tgt = Vector(r[0]), Vector(r[1])
    fwd = (tgt - loc).normalized(); d = depth or (tgt - loc).length * near   # in front of the subject so nothing cuts through it
    right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd).normalized()
    sc = bpy.context.scene; asp = sc.render.resolution_x / sc.render.resolution_y
    H = d * 36.0 / lens if asp < 1 else d * 36.0 / lens / asp
    W = H * asp
    size = width_frac * W / (0.5 * max(4, len(s)))      # Anton caps ~0.5 em wide
    size = min(size, H * 0.16)
    return label(s, tuple(loc + fwd * d + up * (up_frac * H) + right * (side_frac * W)), size, cam, t_in=t_in, f0=f0, col=col)


def overlay(text, t_in, t_out=None, y=0.17, col=(255, 255, 255), size=None):
    """crisp screen label (drawn on the rendered frame, never blurred by lens or motion); y = centre as share of height"""
    LABELS.append(dict(text=text, t_in=t_in, t_out=t_out, y=y, col=col, size=size))


def draw_overlays(path, t):
    """draw LABELS active at time t (seconds into the shot) onto the frame file: big Anton, thick black outline, shadow, pop-in"""
    act = [L for L in LABELS if t >= L['t_in'] and (L['t_out'] is None or t < L['t_out'])]
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    im = Image.open(path).convert('RGB'); W, H = im.size
    im = im.filter(ImageFilter.UnsharpMask(radius=max(1.0, W / 900), percent=70, threshold=2))   # crisp detail after denoise
    for L in act:
        size = L['size'] or int(H * 0.085)
        f = ImageFont.truetype(FONT, size)
        while f.getlength(L['text']) > W * 0.86 and size > 20:
            size = int(size * 0.94); f = ImageFont.truetype(FONT, size)
        k = min(1.0, (t - L['t_in']) / 0.22); pop = 1 + 0.25 * (1 - k) * (1 - k) - 0.0
        sw = max(3, int(size * 0.075)); tw = int(f.getlength(L['text'])) + 4 * sw; th = int(size * 1.45) + 4 * sw
        lay = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        sh = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        ds.text((2 * sw + sw * 0.6, sw + sw * 0.9), L['text'], font=f, fill=(0, 0, 0, 170), stroke_width=sw, stroke_fill=(0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(sw * 0.8))
        d.text((2 * sw, sw), L['text'], font=f, fill=(*L['col'], 255), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
        lay = Image.alpha_composite(sh, lay)
        if pop != 1: lay = lay.resize((max(1, int(tw * pop)), max(1, int(th * pop))), Image.LANCZOS)
        a = min(1.0, (t - L['t_in']) / 0.08)
        if a < 1: lay.putalpha(lay.getchannel('A').point(lambda v: int(v * a)))
        im.paste(lay, (int(W / 2 - lay.width / 2), int(H * L['y'] - lay.height / 2)), lay)
    im.save(path, quality=95)
