"""Retarget CMU BVH motion capture onto any humanoid rig (CC/Reallusion, Mixamo, MPFB default/cmu_mb, Rigify DEF).

Rest poses differ (CMU = T-pose, most characters = A-pose), so limbs are aimed by bone DIRECTION (from joint to the next
joint), not by copying rotations. Hips and head copy the world-space rotation change from rest. The source is turned so
both skeletons face the same way at rest, and hip movement is scaled by leg length. Result: plain keyframes on the target.

    from story4 import mocap
    arm = mocap.retarget(target_armature, '/path/02_01.bvh', start=1, n=96, every=5)
"""
import bpy, math, os, re
from mathutils import Vector, Matrix, Quaternion

CMU_URL = 'https://raw.githubusercontent.com/meshula/cmu-mocap/master/data/{s:03d}/{name}'

# clavicles are left in the character's own pose: CMU shoulder shapes tear CC shirts
# (target role, CMU bone, CMU end-bone or None, mode)  mode: 'delta' = copy world rotation change, 'aim' = aim at end joint
ROLES = [
    ('hips', 'Hips', None, 'delta'),
    ('spine0', 'LowerBack', 'Spine', 'aim'), ('spine1', 'Spine', 'Spine1', 'aim'), ('spine2', 'Spine1', 'Neck1', 'aim'),
    ('neck', 'Neck1', 'Head', 'aim'), ('head', 'Head', None, 'delta'),
    ('l_arm', 'LeftArm', 'LeftForeArm', 'aim'), ('l_fore', 'LeftForeArm', 'LeftHand', 'aim'),
    ('r_arm', 'RightArm', 'RightForeArm', 'aim'), ('r_fore', 'RightForeArm', 'RightHand', 'aim'),
    ('l_thigh', 'LeftUpLeg', 'LeftLeg', 'aim'), ('l_calf', 'LeftLeg', 'LeftFoot', 'aim'), ('l_foot', 'LeftFoot', 'LeftToeBase', 'aim'),
    ('r_thigh', 'RightUpLeg', 'RightLeg', 'aim'), ('r_calf', 'RightLeg', 'RightFoot', 'aim'), ('r_foot', 'RightFoot', 'RightToeBase', 'aim'),
]
# end joint of each target role (the role whose head the bone should point at)
END = {'spine0': 'spine1', 'spine1': 'spine2', 'spine2': 'neck', 'neck': 'head', 'l_clav': 'l_arm', 'l_arm': 'l_fore', 'l_fore': 'l_hand',
       'r_clav': 'r_arm', 'r_arm': 'r_fore', 'r_fore': 'r_hand', 'l_thigh': 'l_calf', 'l_calf': 'l_foot', 'l_foot': 'l_toe',
       'r_thigh': 'r_calf', 'r_calf': 'r_foot', 'r_foot': 'r_toe'}

# name patterns per role for common rigs (first match wins; twist/share/compensation helper bones are skipped)
PAT = {
    'hips': [r'CC_Base_Hip(_|$)', r'mixamorig:Hips$', r'^Hips$', r'^root$', r'^DEF-spine$', r'^pelvis$'],
    'spine0': [r'CC_Base_Waist', r'mixamorig:Spine$', r'^LowerBack$', r'^spine05$', r'^DEF-spine\.001$', r'^spine_01$'],
    'spine1': [r'CC_Base_Spine01', r'mixamorig:Spine1$', r'^Spine$', r'^spine03$', r'^DEF-spine\.002$', r'^spine_02$'],
    'spine2': [r'CC_Base_Spine02', r'mixamorig:Spine2$', r'^Spine1$', r'^spine01$', r'^DEF-spine\.003$', r'^spine_03$'],
    'neck': [r'CC_Base_NeckTwist01', r'mixamorig:Neck$', r'^Neck$', r'^neck01$', r'^DEF-spine\.004$', r'^neck_01$'],
    'head': [r'CC_Base_Head(_|$)', r'mixamorig:Head$', r'^Head$', r'^head$', r'^DEF-spine\.006$'],
}
for s, S, M, Mx in (('l', 'L', 'Left', 'L'), ('r', 'R', 'Right', 'R')):
    PAT.update({
        f'{s}_clav': [rf'CC_Base_{S}_Clavicle', rf'mixamorig:{M}Shoulder$', rf'^{M}Shoulder$', rf'^clavicle\.{Mx}$', rf'^DEF-shoulder\.{Mx}$', rf'^clavicle_{s}$'],
        f'{s}_arm': [rf'CC_Base_{S}_Upperarm(_\d+)?$', rf'mixamorig:{M}Arm$', rf'^{M}Arm$', rf'^upperarm01\.{Mx}$', rf'^DEF-upper_arm\.{Mx}$', rf'^upperarm_{s}$'],
        f'{s}_fore': [rf'CC_Base_{S}_Forearm(_\d+)?$', rf'mixamorig:{M}ForeArm$', rf'^{M}ForeArm$', rf'^lowerarm01\.{Mx}$', rf'^DEF-forearm\.{Mx}$', rf'^lowerarm_{s}$'],
        f'{s}_hand': [rf'CC_Base_{S}_Hand(_\d+)?$', rf'mixamorig:{M}Hand$', rf'^{M}Hand$', rf'^wrist\.{Mx}$', rf'^DEF-hand\.{Mx}$', rf'^hand_{s}$'],
        f'{s}_thigh': [rf'CC_Base_{S}_Thigh(_\d+)?$', rf'mixamorig:{M}UpLeg$', rf'^{M}UpLeg$', rf'^upperleg01\.{Mx}$', rf'^DEF-thigh\.{Mx}$', rf'^thigh_{s}$'],
        f'{s}_calf': [rf'CC_Base_{S}_Calf(_\d+)?$', rf'mixamorig:{M}Leg$', rf'^{M}Leg$', rf'^lowerleg01\.{Mx}$', rf'^DEF-shin\.{Mx}$', rf'^calf_{s}$'],
        f'{s}_foot': [rf'CC_Base_{S}_Foot(_\d+)?$', rf'mixamorig:{M}Foot$', rf'^{M}Foot$', rf'^foot\.{Mx}$', rf'^DEF-foot\.{Mx}$', rf'^foot_{s}$'],
        f'{s}_toe': [rf'CC_Base_{S}_ToeBase(_\d+)?$', rf'mixamorig:{M}ToeBase$', rf'^{M}ToeBase$', rf'^toe1-1\.{Mx}$', rf'^DEF-toe\.{Mx}$', rf'^ball_{s}$'],
    })
SKIP = re.compile(r'Twist|Share|scaleCompensation|_end$', re.I)


def find_bones(arm):
    allnames = [b.name for b in arm.data.bones]
    names = [n for n in allnames if not SKIP.search(n)]
    out = {}
    for role, pats in PAT.items():
        for p in pats:
            hit = [n for n in (allnames if 'Twist' in p else names) if re.search(p, n) and 'scaleCompensation' not in n]
            if hit: out[role] = hit[0]; break
    return out


def fetch_bvh(name, dest_dir):
    """name like '02_01.bvh' (CMU subject 2, trial 1); cached in dest_dir"""
    os.makedirs(dest_dir, exist_ok=True); dst = os.path.join(dest_dir, name)
    if not os.path.exists(dst):
        import urllib.request
        urllib.request.urlretrieve(CMU_URL.format(s=int(name.split('_')[0]), name=name), dst)
    return dst


def _wpos(arm, bname, posed=True):
    b = arm.pose.bones[bname] if posed else arm.data.bones[bname]
    return arm.matrix_world @ (b.head if posed else b.head_local)


def _wq(arm, bname, posed=True):
    m = arm.matrix_world @ (arm.pose.bones[bname].matrix if posed else arm.data.bones[bname].matrix_local)
    return m.to_quaternion()


def _facing(arm, l_thigh, r_thigh, up=Vector((0, 0, 1)), posed=False):
    side = _wpos(arm, l_thigh, posed) - _wpos(arm, r_thigh, posed); side.z = 0
    f = up.cross(side.normalized()) if side.length else Vector((0, -1, 0))   # left-to-right x up -> forward
    return math.atan2(f.y, f.x)


def _set_world_rot(arm, pb, q):
    mw = arm.matrix_world @ pb.matrix; loc, _, sc = mw.decompose()
    pb.matrix = arm.matrix_world.inverted() @ Matrix.LocRotScale(loc, q, sc)


def _cycle(src, a0, f1):
    """gait period of a looping clip (walk/run): P source frames where the pose (feet/hands relative to hips) repeats best,
    and the horizontal hips travel D over one period"""
    sc = bpy.context.scene; feat = {}
    for f in range(a0, f1 + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        h = _wpos(src, 'Hips'); feat[f] = (h, [_wpos(src, b) - h for b in ('LeftFoot', 'RightFoot', 'LeftHand', 'RightHand')])
    best = None
    for P in range(50, max(51, (f1 - a0) - 10)):
        fs = range(a0, f1 - P + 1, 3)
        if len(fs) < 3: break
        c = sum(sum((x - y).length for x, y in zip(feat[f][1], feat[f + P][1])) for f in fs) / len(fs)
        if best is None or c < best[0]: best = (c, P)
    P = best[1]; a = f1 - P
    D = feat[f1][0] - feat[a][0]; D.z = 0
    return P, D


def retarget(tgt, bvh_path, start=1, n=None, every=5, src_from=1, keep_src=False, root_motion=True, turn=0.0, loop=False):
    """Bake BVH motion onto armature object tgt from scene frame `start`. every = BVH frames per output frame
    (CMU is 120 fps -> 5 gives 24 fps). turn = extra yaw (radians) for the whole motion. Returns frames written."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    before = set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=bvh_path, global_scale=0.056444, rotate_mode='NATIVE', use_fps_scale=False, update_scene_fps=False, update_scene_duration=False)
    src = [o for o in bpy.data.objects if o not in before and o.type == 'ARMATURE'][0]
    bpy.context.view_layer.update()
    act = src.animation_data.action; f0, f1 = (int(x) for x in act.frame_range)
    total = (f1 - src_from) // every + 1
    P, D = 0, Vector((0, 0, 0))
    if loop and n and n > total:
        P, D = _cycle(src, src_from, f1)
        print('mocap loop: period', P, 'src frames, step', [round(v, 2) for v in D])
    else:
        n = min(n or total, total)
    tb = find_bones(tgt); missing = [r for r, _, _, _ in ROLES if r not in tb]
    if missing: print('mocap: target bones not found for', missing)
    # target reference = its pose as loaded (glTF characters show an A-pose that differs from the bind/rest pose)
    ref_basis = {pb.name: pb.matrix_basis.copy() for pb in tgt.pose.bones}
    bpy.context.view_layer.update()
    T0 = {r: (_wpos(tgt, b), _wq(tgt, b)) for r, b in tb.items()}
    def tfacing():
        side = T0['l_thigh'][0] - T0['r_thigh'][0]; side.z = 0
        f = Vector((0, 0, 1)).cross(side.normalized()); return math.atan2(f.y, f.x)
    # turn the source so the actor faces the target's way AT THE FIRST USED FRAME (CMU actors start facing anywhere).
    # The actor's heading change is read from the hips bone's own rotation (thigh lines are unreliable in idle stances).
    sc.frame_set(src_from); bpy.context.view_layer.update()
    qd = _wq(src, 'Hips') @ _wq(src, 'Hips', False).inverted()
    hx = qd @ Vector((1, 0, 0)); a = math.atan2(hx.y, hx.x)
    yaw = tfacing() + turn - (_facing(src, 'LeftUpLeg', 'RightUpLeg') + a)
    src.rotation_euler.z += yaw; bpy.context.view_layer.update()
    if P: D = Quaternion((0, 0, 1), yaw) @ D
    Ra = Quaternion((0, 0, 1), a - turn)   # rest turned to the actor's starting heading: hips/head deltas start near zero
    sc.frame_set(f0); bpy.context.view_layer.update()
    # leg length ratio for root motion
    sl = (_wpos(src, 'LeftUpLeg', False) - _wpos(src, 'LeftFoot', False)).length
    tl = (T0['l_thigh'][0] - T0['l_foot'][0]).length
    ratio = tl / sl
    sc.frame_set(src_from); bpy.context.view_layer.update()
    s_h0 = _wpos(src, 'Hips'); t_h0 = T0['hips'][0]          # motion is relative to the first used frame (CMU takes start anywhere)
    feet = [tb[r] for r in ('l_foot', 'r_foot', 'l_toe', 'r_toe') if r in tb]
    rest_floor = min(T0[r][0].z for r in ('l_foot', 'r_foot', 'l_toe', 'r_toe') if r in T0)
    low = []
    rest_q = {r: (Ra @ _wq(src, sb, False), T0[r][1]) for r, sb, _, m in ROLES if m == 'delta' and r in tb}
    for pb in tgt.pose.bones: pb.rotation_mode = 'QUATERNION'
    order = [r for r, _, _, _ in ROLES if r in tb]
    for k in range(n):
        sf, m = src_from + k * every, 0
        while P and sf > f1: sf -= P; m += 1
        sc.frame_set(sf); bpy.context.view_layer.update()
        S = {sb: (_wpos(src, sb), _wq(src, sb)) for _, sb, _, _ in ROLES}
        if m: S['Hips'] = (S['Hips'][0] + D * m, S['Hips'][1])
        for _, _, e, _ in ROLES:
            if e and e not in S: S[e] = (_wpos(src, e), None)
        for pb in tgt.pose.bones: pb.matrix_basis = ref_basis[pb.name]
        bpy.context.view_layer.update()
        for r in order:
            _, sb, se, mode = next(x for x in ROLES if x[0] == r)
            pb = tgt.pose.bones[tb[r]]
            if mode == 'delta':
                qs0, qt0 = rest_q[r]
                _set_world_rot(tgt, pb, (S[sb][1] @ qs0.inverted()) @ qt0)
                if r == 'hips':
                    d = (S['Hips'][0] - s_h0) * ratio
                    if not root_motion: d.x = d.y = 0
                    mw = tgt.matrix_world @ pb.matrix; loc, q, scl = mw.decompose()
                    pb.matrix = tgt.matrix_world.inverted() @ Matrix.LocRotScale(t_h0 + d, q, scl)
            else:
                er = END.get(r)
                if not er or er not in tb: continue
                bpy.context.view_layer.update()
                vt = _wpos(tgt, tb[er]) - _wpos(tgt, tb[r]); vs = S[se][0] - S[sb][0]
                if vt.length < 1e-6 or vs.length < 1e-6: continue
                q = vt.rotation_difference(vs)
                mw = tgt.matrix_world @ pb.matrix
                _set_world_rot(tgt, pb, q @ mw.to_quaternion())
            bpy.context.view_layer.update()
        fr = start + k
        low.append(min((_wpos(tgt, b)).z for b in feet))
        for r in order:
            pb = tgt.pose.bones[tb[r]]
            pb.keyframe_insert('rotation_quaternion', frame=fr)
            if r == 'hips': pb.keyframe_insert('location', frame=fr)
    # feet on the floor: lift/lower the whole motion so its lowest foot point matches the loaded pose
    off = rest_floor - min(low) if low else 0.0
    if abs(off) > 1e-4:
        hp = tgt.pose.bones[tb['hips']]
        for k in range(n):
            sc.frame_set(start + k); bpy.context.view_layer.update()
            mw = tgt.matrix_world @ hp.matrix; loc, q, scl = mw.decompose()
            hp.matrix = tgt.matrix_world.inverted() @ Matrix.LocRotScale(loc + Vector((0, 0, off)), q, scl)
            hp.keyframe_insert('location', frame=start + k)
    for pb in tgt.pose.bones:      # unmapped bones (fingers, twist helpers) keep the loaded pose
        if pb.name not in tb.values(): pb.matrix_basis = ref_basis[pb.name]
    if not keep_src:
        bpy.data.objects.remove(src, do_unlink=True)
    return n
