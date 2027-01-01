"""World kit for "humans in the jungle, animals in the city": animals, New York street, jungle. Models: Objaverse (CC BY) + Poly Haven (CC0). ROOT holds glb/ and ph/."""
import bpy, os, math, random, mathutils as mu
ROOT = os.environ.get('WJ', '/home/user/bv'); V = mu.Vector; S = None
def start(fps=24):
    global S
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = fps; return S
def imp(path):
    a = set(bpy.data.objects); (bpy.ops.import_scene.gltf(filepath=path)); return [o for o in bpy.data.objects if o not in a]
def bbox(obs):
    dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in obs:
        if o.type == 'MESH' and not o.hide_render:
            e = o.evaluated_get(dg); me = e.to_mesh(); n = len(me.vertices); st = max(1, n // 3000); P += [e.matrix_world @ me.vertices[i].co for i in range(0, n, st)]; e.to_mesh_clear()
    return V([min(p[i] for p in P) for i in range(3)]), V([max(p[i] for p in P) for i in range(3)])
# name: real height in metres of the whole bounding box, yaw that turns the face to -Y, hide words
ANI = dict(eleB=(3.1, 180), girA=(5.2, 0), girD=(5.0, 0), rhiB=(1.75, 0), hipA=(1.55, 0), tigA=(1.05, 0), tigB=(1.05, 0), beaB=(1.25, 0), gorB=(1.55, 0), gorA=(1.75, 0), zebA=(1.5, 0), zebB=(1.55, 90), croA=(.55, 0), jagA=(.85, 0), kanA=(1.6, 0), foxA=(.5, 0), goaA=(.95, 0), pigA=(.3, 0), macA=(.6, 0), eagA=(.6, 0), wolA=(.95, 0), deeA=(1.5, 0), deeB=(1.5, 0), lioA=(1.15, 0),
           real_dad=(1.8, 0), real_teen=(1.72, 0), real_girl=(1.5, 0), real_mom=(1.66, 0))
def clip(obs, act=None, at=0, speed=1.0, rng=None):
    """play one action (looped) so that scene frame 0 shows action frame `at`; rng limits a long combined take"""
    for o in obs:
        ad = o.animation_data
        if not ad: continue
        tr = [t for t in ad.nla_tracks]; cand = [s.action for t in tr for s in t.strips if s.action]
        if ad.action: cand.append(ad.action)
        if not cand: continue
        a = next((c for c in cand if act and act.lower() in c.name.lower()), cand[0]); slot = next((s.action_slot for t in tr for s in t.strips if s.action == a), None) or ad.action_slot
        for t in tr: ad.nla_tracks.remove(t)
        ad.action = None; s = ad.nla_tracks.new().strips.new('p', 0, a)
        if slot: s.action_slot = slot
        f0, f1 = rng or a.frame_range; s.action_frame_start, s.action_frame_end = f0, f1; s.scale = 1 / speed; s.repeat = 400; s.frame_start_raw = -(at - f0) / speed if at >= f0 else 0; s.frame_start_raw -= (f1 - f0) / speed * 3; s.extrapolation = 'NOTHING'
def animal(n, loc, yaw=0, act=None, at=0, speed=1.0, rng=None, h=None, hide=()):
    """yaw 0 = faces the camera side (-Y); 90 = faces +X"""
    obs = imp(f'{ROOT}/glb/{n}.glb'); H, y0 = ANI[n]; H = h or H
    for o in obs:
        if o.type == 'MESH' and (any(w in o.name.lower() for w in hide) or 'icosphere' in o.name.lower()): o.hide_render = True
    clip(obs, act, at, speed, rng); S.frame_set(0); bpy.context.view_layer.update()
    E = bpy.data.objects.new(n, None); S.collection.objects.link(E)
    for o in obs:
        if o.parent is None: o.parent = E
    bpy.context.view_layer.update(); a, b = bbox(obs); k = H / (b.z - a.z); c = (a + b) / 2
    E.scale = (k, k, k); R = mu.Matrix.Rotation(math.radians(yaw + y0), 4, 'Z'); E.rotation_euler = R.to_euler(); E.location = V(loc) - R @ (V((c.x, c.y, a.z)) * k); E['obs'] = [o.name for o in obs]; return E
LIB = {}
def proto(key, path, scale=1.0, h=None, fix=None):
    """import once into a hidden collection, centred on its base; returns the collection for cheap copies"""
    if key in LIB: return LIB[key]
    obs = imp(path); E = bpy.data.objects.new(key, None)
    for o in obs:
        if o.parent is None: o.parent = E
    S.collection.objects.link(E); bpy.context.view_layer.update(); a, b = bbox(obs); k = h / (b.z - a.z) if h else scale
    E.scale = (k, k, k); E.location = -V(((a.x + b.x) / 2, (a.y + b.y) / 2, a.z)) * k; col = bpy.data.collections.new(key)
    for o in obs + [E]:
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
        if fix and o.type == 'MESH': fix(o)
    LIB[key] = col; col['dim'] = [(b.x - a.x) * k, (b.y - a.y) * k, (b.z - a.z) * k]; return col
def put(col, loc, yaw=0, s=1.0, tilt=(0, 0)):
    o = bpy.data.objects.new(col.name + 'i', None); o.instance_type = 'COLLECTION'; o.instance_collection = col; o.location = loc; o.rotation_euler = (tilt[0], tilt[1], math.radians(yaw)); o.scale = (s, s, s); S.collection.objects.link(o); return o
def ph(n): return f'{ROOT}/ph/{n}/{n}.gltf'
def tex(name, size=3.0, rough=None, tint=None, wet=0, bump=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; b = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; L.new(tc.outputs['Object'], mp.inputs[0])
    def im(s, c):
        i = N.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{ROOT}/ph/{name}/{s}.jpg', check_existing=True); i.projection = 'BOX'; i.projection_blend = .2; L.new(mp.outputs[0], i.inputs[0])
        if not c: i.image.colorspace_settings.name = 'Non-Color'
        return i.outputs[0]
    d = im('d', 1); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .23; nz.inputs['Detail'].default_value = 6; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; L.new(d, mx.inputs[6]); cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[1].position = .65; t = tint or (1, 1, 1); cr.color_ramp.elements[0].color = (*[c * .62 for c in t], 1); cr.color_ramp.elements[1].color = (*t, 1); L.new(nz.outputs['Fac'], cr.inputs[0]); L.new(cr.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color'])
    if wet:
        r2 = N.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position = .46; r2.color_ramp.elements[1].position = .6; r2.color_ramp.elements[0].color = (.04,) * 3 + (1,); r2.color_ramp.elements[1].color = (.72,) * 3 + (1,); L.new(nz.outputs['Fac'], r2.inputs[0]); L.new(r2.outputs[0], b.inputs['Roughness'])
    elif rough: b.inputs['Roughness'].default_value = rough
    else: L.new(im('r', 0), b.inputs['Roughness'])
    nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump; L.new(im('n', 0), nm.inputs['Color']); L.new(nm.outputs[0], b.inputs['Normal']); return m
def flat(c, r=.6, e=0, metal=0):
    m = bpy.data.materials.new('f'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metal
    if e: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e
    return m
def box(c, d, m, bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = d; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(m)
    if bev: q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 2
    return o
def sky(h, rot=0, st=1.0, sun=None, sune=4.0, sunc=(1, .86, .68), ang=.6):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; e = N.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{ROOT}/ph/{h}.hdr'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot)); tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], e.inputs[0]); L.new(e.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = st
    if sun:      # sun = direction the light comes FROM
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = sune; l.color = sunc; l.angle = math.radians(ang); o = bpy.data.objects.new('sun', l); S.collection.objects.link(o); o.rotation_euler = V(sun).to_track_quat('Z', 'Y').to_euler()
def cam(loc, at, lens=35, f=None, focus=None, roll=0):
    d = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', d); S.collection.objects.link(o); S.camera = o; d.lens = lens; d.clip_end = 2000; d.clip_start = .05; aim(o, loc, at, roll)
    if f: d.dof.use_dof = True; d.dof.aperture_fstop = f; d.dof.focus_distance = (V(focus or at) - V(loc)).length
    return o
def aim(o, loc, at, roll=0): o.location = loc; o.rotation_euler = ((V(at) - V(loc)).to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ mu.Matrix.Rotation(roll, 4, 'Z')).to_euler()
def render(out, scale=50, spp=16, mist=(20, 200), threads=0, mb=False):
    """multilayer EXR with Combined (denoised) + Mist; look.py turns it into the picture"""
    r = S.render; r.engine = 'CYCLES'; c = S.cycles; c.samples = spp; c.use_denoising = True; c.use_adaptive_sampling = True; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 3; c.transparent_max_bounces = 24; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    r.use_persistent_data = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, scale; r.use_motion_blur = mb
    if threads: r.threads_mode = 'FIXED'; r.threads = threads
    vl = bpy.context.view_layer; vl.use_pass_mist = True; S.world.mist_settings.start = mist[0]; S.world.mist_settings.depth = mist[1] - mist[0]; S.world.mist_settings.falloff = 'LINEAR'
    i = r.image_settings
    try: i.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '16'; r.filepath = out; bpy.ops.render.render(write_still=True)
# ------------------------------------------------ New York street along Y. Road x -7..7, sidewalks to +-12, fronts at +-12
B = ['bMid1', 'bLow4', 'bLow2', 'bLow1', 'bLow3', 'bLow6']
def street(y0=-20, y1=190, cross=(0,), wet=1, left=('bLow4', 'bMid1', 'bLow3', 'bLow2', 'bLow6', 'bMid1'), right=('bMid1', 'bLow2', 'bLow4', 'bMid1', 'bLow3', 'bLow2'), yaw=(90, -90), gap=14):
    R = random.Random(3); L = y1 - y0; cy = (y0 + y1) / 2
    box((0, cy, -.5), (14.2, L + 200, 1), tex('asphalt_02', 4, wet=wet, tint=(.62, .62, .66))); pv = tex('concrete_pavement', 3.2, tint=(.85, .83, .8)); cb = flat((.33, .32, .3), .8)
    for s in (-1, 1):
        box((s * 14.1, cy, -.42), (14, L + 200, 1.14), pv); box((s * 7.1, cy, -.41), (.22, L + 200, 1.15), cb, .03)
    wt = flat((.72, .72, .69), .55); yl = flat((.85, .5, .04), .55)
    for s in (-.16, .16): box((s, cy + 6, .004), (.12, L + 180, .008), yl)
    for s in (-3.5, 3.5):
        for k in range(int(L / 9)): box((s, y0 + k * 9 + 8, .004), (.12, 3, .008), wt)
    for c in cross:
        box((0, c, .0082), (13.9, 4.4, .001), tex('asphalt_02', 4, wet=wet, tint=(.6, .6, .64)))
        for k in range(11): box((-6.25 + k * 1.25, c, .012), (.62, 3.6, .008), wt)
        box((-3.4, c - 4.0, .01), (6.4, .5, .01), wt)
    for s, names, yw in ((-1, left, yaw[0]), (1, right, yaw[1])):
        y = y0 + 6
        for n in names:
            c = proto(n, f'{ROOT}/glb/{n}.glb', .01); w, d, h = c['dim']; sc = R.uniform(.98, 1.1); put(c, (s * (12.4 + d / 2 * sc), y + w / 2 * sc, -.25), yw, sc); y += w * sc + (gap if R.random() < .35 else .2)
def lamps(ys, side=(-1, 1)):
    c = proto('lamp', ph('street_lamp_01'), h=6.5)
    for y in ys:
        for s in side: put(c, (s * 7.9, y, .15), 90 if s > 0 else -90)
def tlight(x, y, z=5.3, yaw=0, on=0):
    """hanging New York light; on 0 red 1 amber 2 green"""
    c = proto('tl', f'{ROOT}/glb/dTL.glb', h=1.25); o = put(c, (x, y, z), yaw); k = flat((.02, .02, .02), .6); box((0, y, z + 1.42), (26, .03, .03), k); box((x, y, z + 1.33), (.05, .05, .2), k)
    return o
def taxi(x, y, yaw=0): return put(proto('taxi', f'{ROOT}/glb/dTaxi.glb', h=1.55), (x, y, 0), yaw)
# ------------------------------------------------ people: recorded movement (BVH, CMU names) on the real_* models
def man(n, loc, yaw=0, clip='q_Idle_Loop', at=0, frames=(0,), h=None, hide=(), face=None):
    """frames = scene frames to bake; at = first clip frame (30 fps clip time is used for every scene frame)"""
    obs = imp(f'{ROOT}/glb/{n}.glb'); H = h or ANI[n][0]; arm = next(o for o in obs if o.type == 'ARMATURE')
    for o in obs:
        if 'Icosphere' in o.name or any(x in o.name for x in hide): o.hide_render = True
        if o.type == 'MESH':
            for p in o.data.polygons: p.use_smooth = True
            if o.data.shape_keys:
                o.data.shape_keys.animation_data_clear()
                for q in o.data.shape_keys.key_blocks[1:]: q.value = (face or {}).get(q.name, 0)
    bpy.context.view_layer.update(); iris(obs); arm.animation_data_clear(); a0 = set(bpy.data.objects); bpy.ops.import_anim.bvh(filepath=f'{ROOT}/bvh/{clip}.bvh', rotate_mode='NATIVE', axis_forward='-Z', axis_up='Y', use_fps_scale=False, frame_start=1); src = next(o for o in bpy.data.objects if o not in a0); fr = src.animation_data.action.frame_range
    bpy.context.view_layer.update(); skip = ('Finger', 'Thumb', 'HipJoint', 'Toe'); AM = arm.matrix_world.to_3x3().normalized(); SM = src.matrix_world.to_3x3().normalized(); AL = {}
    for b in arm.data.bones:
        q = src.data.bones.get(b.name)
        if not q or any(x in b.name for x in skip): continue
        ra, rs = AM @ b.matrix_local.to_3x3(), SM @ q.matrix_local.to_3x3()
        al = (ra @ V((0, 1, 0))).rotation_difference(rs @ V((0, 1, 0))).to_matrix() if b.name != 'Hips' and q.length > 1e-4 else mu.Matrix.Identity(3); AL[b.name] = (ra, rs, al)
    hip = arm.pose.bones['Hips']; order = [b.name for b in arm.data.bones if b.name in AL]; legA = (arm.matrix_world @ arm.data.bones['LeftUpLeg'].head_local - arm.matrix_world @ arm.data.bones['LeftFoot'].head_local).length; legS = (src.matrix_world @ src.data.bones['LeftUpLeg'].head_local - src.matrix_world @ src.data.bones['LeftFoot'].head_local).length; k = legA / legS
    for b in arm.pose.bones: b.rotation_mode = 'QUATERNION'
    base = None
    for f in frames:
        t = fr[0] + (at + (f - frames[0]) * 30 / S.render.fps) % (fr[1] - fr[0]); S.frame_set(int(t), subframe=t % 1); bpy.context.view_layer.update()
        G = {x: (SM @ src.pose.bones[x].matrix.to_3x3()).normalized() for x in order}; hp = src.matrix_world @ src.pose.bones['Hips'].head; base = base or hp.copy(); W = {}
        for b in arm.data.bones:
            if b.name in AL: ra, rs, al = AL[b.name]; W[b.name] = G[b.name] @ rs.inverted() @ al @ ra
        for b in arm.data.bones:      # local rotation from world rotations, parents first
            pw = W.get(b.parent.name) if b.parent else None; rest = (b.parent.matrix_local.to_3x3().inverted() @ b.matrix_local.to_3x3()) if b.parent else b.matrix_local.to_3x3()
            if b.name not in W: W[b.name] = (pw if pw is not None else AM) @ rest; continue
            loc_ = rest.inverted() @ ((pw if pw is not None else AM).inverted() @ W[b.name]); pb = arm.pose.bones[b.name]; pb.rotation_quaternion = loc_.to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=f)
        d = V((hp.x - base.x, hp.y - base.y, hp.z - (src.matrix_world @ src.data.bones['Hips'].head_local).z)) * k; r = hip.bone.matrix_local.to_3x3(); hip.location = r.inverted() @ (arm.matrix_world.to_3x3().inverted() @ d); hip.keyframe_insert('location', frame=f)
    bpy.data.objects.remove(src); S.frame_set(frames[0]); E = bpy.data.objects.new(n, None); S.collection.objects.link(E)
    for o in obs:
        if o.parent is None: o.parent = E
    bpy.context.view_layer.update(); k = H / 1.8; a, b = bbox(obs); E.scale = (k,) * 3; E.rotation_euler = (0, 0, math.radians(yaw)); E.location = V(loc) - mu.Matrix.Rotation(math.radians(yaw), 3, 'Z') @ V(((a.x + b.x) / 2, (a.y + b.y) / 2, a.z)) * k; E['top'] = (b.z - a.z) * k; return E
def iris(obs, col=(.075, .035, .014)):
    """these people came without an eye picture: paint pupil, iris and white onto the eyeballs by angle from the front"""
    import numpy as np
    for o in obs:
        if o.type != 'MESH' or 'high-poly' not in o.name: continue
        P = np.array([v.co for v in o.data.vertices]); mid = (P[:, 0].min() + P[:, 0].max()) / 2; C = np.ones((len(P), 4)); up = o.matrix_world.to_3x3(); f = up.inverted() @ V((0, -1, 0)); f = np.array(f.normalized())
        for s in (0, 1):
            k = (P[:, 0] > mid) == bool(s); c = (P[k].min(0) + P[k].max(0)) / 2; d = P[k] - c; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; a = np.degrees(np.arccos(np.clip(d @ f, -1, 1)))[:, None]
            q = np.where(a < 11, (.004,) * 3, np.where(a < 27, np.array(col) * (.55 + .03 * (a - 11)), np.where(a < 30, np.array(col) * .3, (.62, .58, .55)))); C[k, :3] = q
        at = o.data.color_attributes.new('iris', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', C.ravel()); m = bpy.data.materials.new('eye high-poly'); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; n = N.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'iris'; N.links.new(n.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .12; o.data.materials.clear(); o.data.materials.append(m)
# ------------------------------------------------ jungle
def limb(pts, rad, m, res=10):
    """branch or trunk: smooth tube through points with a radius each, bark displaced"""
    c = bpy.data.curves.new('l', 'CURVE'); c.dimensions = '3D'; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 4; s.resolution_u = res
    for p, q, r in zip(s.points, pts, rad): p.co = (*q, 1); p.radius = r
    c.bevel_depth = 1; c.bevel_resolution = 12; o = bpy.data.objects.new('l', c); S.collection.objects.link(o); o.data.materials.append(m); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o = bpy.context.object
    su = o.modifiers.new('s', 'SUBSURF'); su.levels = su.render_levels = 1; t = bpy.data.textures.new('b', 'CLOUDS'); t.noise_scale = max(rad) * .9; t.noise_depth = 5; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = max(rad) * .45; d.texture_coords = 'GLOBAL'; d.mid_level = .5
    for p in o.data.polygons: p.use_smooth = True
    o.select_set(False); return o
def plants():
    g = lambda k, p, h: proto(k, p, h=h); r = f'{ROOT}/glb/'
    return dict(ban=g('ban', r + 'cBanana.glb', 3.4), fern=g('fern', r + 'cFern.glb', 1.0), jt=g('jt', r + 'cJtree.glb', 26), by=g('by', r + 'cBanyan.glb', 24), cal=g('cal', ph('calathea_orbifolia_01'), .7), ant=g('ant', ph('anthurium_botany_01'), .8), pac=g('pac', ph('pachira_aquatica_01'), 2.2), shr=g('shr', ph('shrub_02'), 1.1), palm=g('palm', r + 'cPalm.glb', 13))
def eyes(E, p1, p2, c=(.75, 1, .35), e=18, r=.016):
    for p in (p1, p2): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=p); bpy.context.object.data.materials.append(flat(c, .4, e))
