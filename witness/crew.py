"""Crew for WITNESS scenes: realistic MPFB people (story4 cast.blend on the runners) or the CC man_game model as a local
stand-in, posed seated by aiming bones (works on any rig mocap.find_bones understands), with small idle motion.

    arm = crew.seated('man_heavy', hips=(-0.6, -6.15, 2.47), face=math.pi/2, frames=140, arms='yoke')
"""
import bpy, math, os, random
from mathutils import Vector, Matrix, Quaternion
from story4 import mocap, cast

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHARS = os.path.join(ROOT, 'story3', 'assets', 'sketchfab')
UP = Vector((0, 0, 1))
NAVY = (0.03, 0.04, 0.08)


def _load(name, tint=None):
    real = name in cast.NAMES and cast.available()
    if real:
        arm, new = cast.load(name)
        if name.startswith('crew_'): airline_uniform(new)   # grey pinstripe suit + paisley tie -> navy airline uniform
        else: uniform(new)
        arm['cast'] = name
        from witness import face
        try:
            if name.startswith('crew_'): face.insignia(arm, new, face.RINGS.get(name, 0))
            face.jaw_key(arm, new)
        except Exception as e:                                # never lose a render over a badge or a mouth
            import traceback; traceback.print_exc(); print('dbg face FAILED', name, e, flush=True)
    else:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(CHARS, 'man_game.glb'))
        new = [o for o in bpy.data.objects if o not in before]
        for o in list(new):
            if o.type == 'MESH' and o.name.lower().startswith('icosphere'): bpy.data.objects.remove(o, do_unlink=True); new.remove(o)
        arm = [o for o in new if o.type == 'ARMATURE'][0]
        from story4.scenes import door as DR
        DR.retint(new, tint or {'lambert3SG': (1.3, 1.3, 1.35), 'lambert4': (0.12, 0.14, 0.25), 'Classic_Taper': (0.5, 0.45, 0.4)})
    if os.environ.get('WITNESS_DEFORM_BLUR', '0') != '1':     # deformation motion blur on rigged people is very costly in Cycles
        for o in new:                                          # (camera/object blur stays); ~invisible on slow acting moves
            for tgt in (getattr(o, 'cycles', None), o):
                if tgt is not None and hasattr(tgt, 'use_deform_motion'):
                    try: tgt.use_deform_motion = False
                    except Exception: pass
    return arm, new, real


def uniform(objs):
    """MPFB clothes -> dark navy uniform (keeps the cloth texture detail)"""
    mats = {sl.material for o in objs if o.type == 'MESH' for sl in o.material_slots if sl.material}
    for m in mats:
        n = m.name.lower()
        if not any(k in n for k in ('suit', 'shirt', 'jacket', 'pants', 'trouser', 'casual', 'elegant', 'tshirt', 'jeans')): continue
        if not m.use_nodes: continue
        p = m.node_tree.nodes.get('Principled BSDF')
        if not p: continue
        lk = p.inputs['Base Color'].links
        if lk:
            nt = m.node_tree; src = lk[0].from_socket
            mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
            mix.inputs['B'].default_value = (0.09, 0.11, 0.2, 1); nt.links.remove(lk[0]); nt.links.new(src, mix.inputs['A']); nt.links.new(mix.outputs['Result'], p.inputs['Base Color'])
        else:
            p.inputs['Base Color'].default_value = (*NAVY, 1)


def airline_uniform(objs, navy=(0.03, 0.04, 0.085), tie=(0.012, 0.014, 0.03)):
    """MPFB suit textures -> 1982 airline uniform, by texture colour: white shirt kept, grey suit cloth -> navy (weave
    detail kept), anything colourful (paisley tie, brooch) -> plain dark navy"""
    mats = {sl.material for o in objs if o.type == 'MESH' and 'suit' in o.name.lower() for sl in o.material_slots if sl.material}
    for m in mats:
        if not m.use_nodes: continue
        nt = m.node_tree; p = nt.nodes.get('Principled BSDF')
        if not p: continue
        lk = p.inputs['Base Color'].links
        if not lk:
            p.inputs['Base Color'].default_value = (*navy, 1); continue
        src = lk[0].from_socket; nt.links.remove(lk[0])
        sep = nt.nodes.new('ShaderNodeSeparateColor'); sep.mode = 'HSV'; nt.links.new(src, sep.inputs[0])
        def ramp(sock, a, b):
            r = nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.clamp = True
            r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = b; nt.links.new(sock, r.inputs['Value']); return r.outputs['Result']
        def mul(a, b):
            n = nt.nodes.new('ShaderNodeMath'); n.operation = 'MULTIPLY'; nt.links.new(a, n.inputs[0])
            if isinstance(b, float): n.inputs[1].default_value = b
            else: nt.links.new(b, n.inputs[1])
            return n.outputs[0]
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
        nt.links.new(ramp(sep.outputs[1], 0.1, 0.2), inv.inputs[1])
        shirt = mul(ramp(sep.outputs[2], 0.68, 0.82), inv.outputs[0])
        tiem = ramp(sep.outputs[1], 0.22, 0.35)
        cloth = nt.nodes.new('ShaderNodeMix'); cloth.data_type = 'RGBA'; cloth.blend_type = 'MULTIPLY'; cloth.inputs['Factor'].default_value = 1.0
        bright = nt.nodes.new('ShaderNodeMapRange'); bright.inputs['From Min'].default_value = 0.0; bright.inputs['From Max'].default_value = 0.6
        bright.inputs['To Min'].default_value = 0.55; bright.inputs['To Max'].default_value = 1.25; nt.links.new(sep.outputs[2], bright.inputs['Value'])
        nt.links.new(bright.outputs['Result'], cloth.inputs['A']); cloth.inputs['B'].default_value = (*navy, 1)
        m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'; nt.links.new(shirt, m1.inputs['Factor'])
        nt.links.new(cloth.outputs['Result'], m1.inputs['A']); nt.links.new(src, m1.inputs['B'])
        m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; nt.links.new(tiem, m2.inputs['Factor'])
        nt.links.new(m1.outputs['Result'], m2.inputs['A']); m2.inputs['B'].default_value = (*tie, 1)
        nt.links.new(m2.outputs['Result'], p.inputs['Base Color'])


def _aim(arm, tb, role, end_role, d):
    pb = arm.pose.bones[tb[role]]; bpy.context.view_layer.update()
    W = lambda r: arm.matrix_world @ arm.pose.bones[tb[r]].head
    cur = W(end_role) - W(role)
    if cur.length < 1e-6: return
    q = cur.rotation_difference(Vector(d).normalized()) @ (arm.matrix_world @ pb.matrix).to_quaternion()
    mocap._set_world_rot(arm, pb, q); bpy.context.view_layer.update()


POSES = {
    # role: (end role, direction as (forward, side(+ = character's right), up))
    'base': [('spine0', 'spine1', (0.05, 0, 1)), ('spine1', 'spine2', (0.08, 0, 1)), ('spine2', 'neck', (0.1, 0, 1)), ('neck', 'head', (0.18, 0, 1)),
             ('l_thigh', 'l_calf', (1, -0.12, 0.08)), ('r_thigh', 'r_calf', (1, 0.12, 0.08)),
             ('l_calf', 'l_foot', (0.3, -0.03, -1)), ('r_calf', 'r_foot', (0.3, 0.03, -1)),
             ('l_foot', 'l_toe', (1, 0, -0.3)), ('r_foot', 'r_toe', (1, 0, -0.3))],
    'yoke': [('l_arm', 'l_fore', (0.55, -0.05, -0.8)), ('r_arm', 'r_fore', (0.55, 0.05, -0.8)),
             ('l_fore', 'l_hand', (1, 0.3, 0.25)), ('r_fore', 'r_hand', (1, -0.3, 0.25))],
    'throttle': [('l_arm', 'l_fore', (0.55, -0.05, -0.8)), ('r_arm', 'r_fore', (0.6, 0.12, -0.75)),
                 ('l_fore', 'l_hand', (1, 0.3, 0.25)), ('r_fore', 'r_hand', (1, 0.35, 0.05))],
    'pa': [('l_arm', 'l_fore', (0.55, -0.05, -0.8)), ('r_arm', 'r_fore', (0.35, 0.3, -0.75)),
           ('l_fore', 'l_hand', (1, 0.3, 0.25)), ('r_fore', 'r_hand', (0.25, -0.45, 1))],
    'lap': [('l_arm', 'l_fore', (0.3, -0.08, -1)), ('r_arm', 'r_fore', (0.3, 0.08, -1)),
            ('l_fore', 'l_hand', (1, 0.15, -0.15)), ('r_fore', 'r_hand', (1, -0.15, -0.15))],
    'cheer': [('l_arm', 'l_fore', (0.15, -0.35, 0.95)), ('r_arm', 'r_fore', (0.15, 0.35, 0.95)),
              ('l_fore', 'l_hand', (0.1, -0.1, 1)), ('r_fore', 'r_hand', (0.1, 0.1, 1))],
    'panel': [('l_arm', 'l_fore', (0.8, -0.1, -0.45)), ('r_arm', 'r_fore', (0.8, 0.1, -0.45)),
              ('l_fore', 'l_hand', (1, 0.2, 0.55)), ('r_fore', 'r_hand', (1, -0.2, 0.55))],
}


GRIPS = {'cheer': 'lr', 'pa': 'r', 'yoke': 'lr', 'throttle': 'lr', 'panel': '', 'lap': '', 'base': ''}


def grip(arm, side, amt=1.0):
    """close the hand (MPFB cmu_mb rig: one finger chain + thumb). Curl axis found from the hand's own geometry (finger
    direction x thumb side = palm normal), so it works whatever way the palm faces after posing. Returns the bones it moved."""
    P, T = ('Right', 'RThumb') if side == 'r' else ('Left', 'LThumb')
    bones = arm.pose.bones; names = [P + 'FingerBase', P + 'HandFinger1']
    if not all(n in bones for n in names + [T]): return []
    M = arm.matrix_world; fb = bones[names[0]]; th = bones[T]
    d = (M @ fb.tail - M @ fb.head).normalized()
    t = M @ th.tail - M @ fb.head; t = t - d * t.dot(d)
    if t.length < 1e-5: return []
    n = (t.cross(d) if side == 'r' else d.cross(t)).normalized()          # palm normal
    axis = d.cross(n).normalized()
    for nm, ang in ((names[0], 55), (names[1], 70)):
        pb = bones[nm]
        q = Quaternion(axis, math.radians(ang * amt)) @ (M @ pb.matrix).to_quaternion()
        mocap._set_world_rot(arm, pb, q); bpy.context.view_layer.update()
    td = (M @ th.tail - M @ th.head).normalized(); ax = td.cross(n)
    if ax.length > 1e-5:
        q = Quaternion(ax.normalized(), math.radians(30 * amt)) @ (M @ th.matrix).to_quaternion()
        mocap._set_world_rot(arm, th, q); bpy.context.view_layer.update()
    return names + [T]


def _frame(face):
    F = Vector((math.cos(face), math.sin(face), 0)); R = F.cross(UP)
    return F, R


def pose(arm, tb, face, arms, jitter=None, act=None):
    """act (acting): lean = extra forward bend of the spine (0.3 = hunched toward the panel, -0.15 = pulled back),
    yaw = head turn in degrees (+ = to the person's left), pitch = head tilt (+ = looking down), body = how much of the
    turn the chest takes (0-1, the engineer swivelling in his seat)."""
    F, R = _frame(face); act = act or {}
    lean = act.get('lean', 0.0); yaw = math.radians(act.get('yaw', 0.0)); pitch = math.radians(act.get('pitch', 0.0))
    body = act.get('body', 0.0)
    Fb = Quaternion(UP, yaw * body) @ F if body else F; Rb = Fb.cross(UP)
    LEAN = {'spine1': 0.35, 'spine2': 0.6, 'neck': 0.8}
    for role, end, (f, s, u) in POSES['base'] + POSES[arms]:
        if role in tb and end in tb:
            j = jitter.get(role, Vector()) if jitter else Vector()
            upper = role in ('spine1', 'spine2', 'neck') or role.endswith(('_arm', '_fore'))
            Fx, Rx = (Fb, Rb) if upper and body else (F, R)
            _aim(arm, tb, role, end, Fx * (f + lean * LEAN.get(role, 0.0)) + Rx * s + UP * u + j)
    for role, share in (('neck', 0.4), ('head', 0.6)):          # head turn: neck takes 40 %, head the rest
        if role not in tb or not (yaw or pitch): continue
        pb = arm.pose.bones[tb[role]]; bpy.context.view_layer.update()
        y = yaw * (1 - body) * share; q = Quaternion(UP, y) @ Quaternion(Quaternion(UP, y) @ R, -pitch * share)
        mocap._set_world_rot(arm, pb, q @ (arm.matrix_world @ pb.matrix).to_quaternion()); bpy.context.view_layer.update()


def act_at(acts, t):
    """acts = [(time s, {lean, yaw, pitch, body, arms, shake}), ...] -> values at t, eased between keys (arms: last key)."""
    if not acts: return {}, None
    out = {}; arms = None
    for k in ('lean', 'yaw', 'pitch', 'body', 'shake'):
        pts = [(tk, d[k]) for tk, d in acts if k in d]
        if not pts: continue
        if t <= pts[0][0]: out[k] = pts[0][1]; continue
        v = pts[-1][1]
        for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
            if t0 <= t <= t1:
                u = (t - t0) / max(t1 - t0, 1e-6); u = u * u * (3 - 2 * u); v = v0 + (v1 - v0) * u; break
        out[k] = v
    for tk, d in acts:
        if 'arms' in d and t >= tk: arms = d['arms']
    return out, arms


def seated(name, hips, face, frames, arms='yoke', tint=None, idle=1.0, seed=1, arm_keys=None, acts=None, step=None):
    """face = heading the person looks along (radians, 0 = +X, pi/2 = +Y). arm_keys: [(frame, arms pose name)] to change
    what the hands do during the shot (poses blend over ~8 frames). acts: acting keys, see act_at (keyed every 2 frames
    so a startle can snap in ~0.1 s); 'shake' adds a fast tremble (fear, the jet shuddering)."""
    arm, new, real = _load(name, tint)
    roots = [o for o in new if o.parent is None]
    bpy.context.view_layer.update()
    tb = mocap.find_bones(arm)
    P = lambda r: arm.matrix_world @ arm.pose.bones[tb[r]].head
    if not real:
        h = P('head').z - min(P('l_toe').z, P('r_toe').z); k = 1.80 * 0.88 / max(h, 1e-4)
        for o in roots: o.scale = o.scale * k
    side = P('l_thigh') - P('r_thigh'); side.z = 0
    fwd = side.normalized().cross(UP); turn = face - math.atan2(fwd.y, fwd.x)
    for o in roots: o.matrix_world = Matrix.Rotation(turn, 4, 'Z') @ o.matrix_world      # glTF roots use quaternions
    bpy.context.view_layer.update()
    for pb in arm.pose.bones: pb.rotation_mode = 'QUATERNION'
    # skin, clothes and strand hair re-evaluate on every pose update: hide them while posing (minutes -> seconds)
    hidden = [o for o in new if o is not arm and o.type in ('MESH', 'CURVES', 'CURVE') and not o.hide_viewport]
    for o in hidden: o.hide_viewport = True
    rnd = random.Random(seed)
    keys = arm_keys or [(1, arms)]
    step = step or (2 if acts else 6)
    roles = [r for r, _, _ in POSES['base'] + POSES['yoke']]
    for f in range(1, frames + 1 + step, step):
        cur = keys[0][1]
        for kf, a in keys:
            if f >= kf: cur = a
        t = f / 24.0
        a, aa = act_at(acts, (f - 1) / 24.0)
        if aa: cur = aa
        sh = a.get('shake', 0.0)
        jit = {'neck': Vector((0.04 * math.sin(t * 0.7 + seed), 0.05 * math.sin(t * 0.43 + seed * 2), 0)) * idle
                       + Vector((math.sin(t * 23 + seed), math.sin(t * 19 + seed * 3), 0)) * 0.03 * sh,
               'spine2': Vector((0.015 * math.sin(t * 1.6 + seed), 0, 0)) * idle + Vector((math.sin(t * 17 + seed), 0, 0)) * 0.02 * sh,
               'r_fore': Vector((0, 0, math.sin(t * 29 + seed))) * 0.04 * sh, 'l_fore': Vector((0, 0, math.sin(t * 31 + seed))) * 0.04 * sh}
        for pb in arm.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
        bpy.context.view_layer.update()
        pose(arm, tb, face, cur, jit, a)
        for r in roles + ['head']:
            if r in tb: arm.pose.bones[tb[r]].keyframe_insert('rotation_quaternion', frame=f)
        for sd in 'lr':
            moved = grip(arm, sd, 1.0 if sd in GRIPS.get(cur, '') else 0.25)    # relaxed half-curl otherwise
            for nm in moved: arm.pose.bones[nm].keyframe_insert('rotation_quaternion', frame=f)
    for o in hidden: o.hide_viewport = False
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    d = Vector(hips) - P('hips')
    for o in roots: o.location += d
    bpy.context.view_layer.update()
    return arm, new


def head_pos(arm):
    tb = mocap.find_bones(arm); return arm.matrix_world @ arm.pose.bones[tb['head']].head
