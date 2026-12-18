"""Animated soldiers for the Villers-Bocage shots: the static Sketchfab soldier (brit_soldier_a, natural stance, rifle in the
right hand) is bound to a mocap skeleton and driven by any library BVH (Kimodo / Quaternius / CMU, reels3/lib/mocap).
  src  = the BVH armature (animated, hidden)
  tgt  = a copy whose REST pose = the clip's most relaxed frame (arms down), the soldier mesh is weighted to it
  tgt bones copy the world rotation of src bones (+ hips location), so any clip on the same skeleton plays on the mesh.
Weights: own nearest-bone-segment weights (2 bones, smooth falloff) - Sketchfab meshes are not manifold, bone heat fails.
use: import soldier; s = soldier.make(G, bvh, loc, rotz, start=1, speed=1.0, frm=None, to=None)"""
import bpy, math, os, numpy as np
from mathutils import Vector, Matrix
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = f"{R}/reels3/lib/mocap"
DEF = ["Hips", "LowerBack", "Spine", "Spine1", "Neck", "Neck1", "Head", "LeftShoulder", "LeftArm", "LeftForeArm", "LeftHand", "RightShoulder", "RightArm",
       "RightForeArm", "RightHand", "LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase", "RightUpLeg", "RightLeg", "RightFoot", "RightToeBase"]
ALT = {"LeftToeBase": ["LeftToe"], "RightToeBase": ["RightToe"], "LowerBack": ["Spine"], "Neck1": ["Neck"]}
def bvh_path(name):
    for b in ("kimodo", "quaternius", "cmu", "mpfb"):
        p = f"{LIB}/{b}/{name}.bvh"
        if os.path.exists(p): return p
    raise FileNotFoundError(name)
def _bone(arm, n):
    if n in arm.pose.bones: return n
    for a in ALT.get(n, []):
        if a in arm.pose.bones: return a
    return None
def _mesh_parts(slug="brit_soldier_a"):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f"{R}/story3/assets/sketchfab/{slug}.glb"); bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in before]; ms = [o for o in new if o.type == "MESH"]
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    for o in ms:
        o.data = o.data.copy(); o.data.transform(o.matrix_world); o.matrix_world = Matrix()
    for o in new:
        if o.type != "MESH": bpy.data.objects.remove(o)
    return ms
def _seg_d(P, a, b):
    ab = b - a; t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1); return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)
def make(G, bvh, loc, rotz, start=1, speed=1.0, frm=None, to=None, ref=None, ref_clip=None, rifle="hand", slug="brit_soldier_a", height=1.78, inplace=False, name="sol"):
    S = bpy.context.scene
    bpy.ops.import_anim.bvh(filepath=bvh_path(bvh) if not os.path.exists(bvh) else bvh, global_scale=0.01, rotate_mode="NATIVE", update_scene_fps=False, update_scene_duration=False)
    src = bpy.context.object; src.name = name + "_src"; act = src.animation_data.action; f0, f1 = [int(x) for x in act.frame_range]
    bpy.context.view_layer.update()
    rsrc = src
    refclip = ref_clip or ("q_Idle_Loop" if bvh.startswith("q_") else ("scared" if bvh != "scared" and os.path.exists(f"{LIB}/kimodo/{bvh}.bvh") else None))
    if refclip:   # rest pose from a standing clip on the same skeleton
        bpy.ops.import_anim.bvh(filepath=bvh_path(refclip), global_scale=0.01, rotate_mode="NATIVE", update_scene_fps=False, update_scene_duration=False)
        src = bpy.context.object; f0r, f1r = [int(x) for x in src.animation_data.action.frame_range]
    else: f0r, f1r = f0, f1
    # most relaxed frame: hands lowest relative to the head (arms hanging)
    if ref is None:
        best = None
        for f in range(f0r, f1r + 1, 2):
            S.frame_set(f); hz = src.pose.bones["Head"].head.z
            v = sum(hz - src.pose.bones[n].head.z for n in ("LeftHand", "RightHand") if n in src.pose.bones)
            w = abs(src.pose.bones["LeftHand"].head.x - src.pose.bones["RightHand"].head.x)
            sc = v - 0.5 * abs(w - 0.45)
            if best is None or sc > best[0]: best = (sc, f)
        ref = best[1]
    S.frame_set(ref); bpy.context.view_layer.update()
    k = 1.0
    if True:   # normalise any skeleton to ~1.62 m head height (Quaternius exports are in metres, Kimodo/CMU in cm)
        lf = _bone(src, "LeftFoot"); hh = src.pose.bones["Head"].head.z - src.pose.bones[lf].head.z; k = 1.60 / max(hh, 1e-6)
    PM = {b.name: (Matrix.Translation(b.matrix.translation * k) @ b.matrix.to_3x3().to_4x4(), b.length * k) for b in src.pose.bones}
    pb = {b: PM[b][0].translation for b in PM}
    lu, ru = _bone(src, "LeftUpLeg"), _bone(src, "RightUpLeg"); side = (pb[lu] - pb[ru]); side.z = 0; side.normalize(); fwd_s = Vector((0, 0, 1)).cross(side)
    lfz = min(pb[_bone(src, "LeftFoot")].z, pb[_bone(src, "RightFoot")].z); hdz = pb["Head"].z; hipxy = (pb["Hips"].x, pb["Hips"].y)
    if src is not rsrc: bpy.data.objects.remove(src); src = rsrc
    src.scale = (k, k, k)
    # target armature: rest = the reference pose
    ad = bpy.data.armatures.new(name + "_rig"); tgt = bpy.data.objects.new(name + "_rig", ad); bpy.context.collection.objects.link(tgt)
    bpy.context.view_layer.objects.active = tgt; bpy.ops.object.mode_set(mode="EDIT")
    for b in src.data.bones:
        eb = ad.edit_bones.new(b.name); m, L = PM[b.name]; eb.head = m.translation; eb.tail = m.translation + m.to_3x3() @ Vector((0, max(L, 0.01), 0)); eb.align_roll(m.to_3x3() @ Vector((0, 0, 1)))
    for b in src.data.bones:
        if b.parent: ad.edit_bones[b.name].parent = ad.edit_bones[b.parent.name]
    bpy.ops.object.mode_set(mode="OBJECT")
    # fit the soldier mesh into the reference pose
    parts = _mesh_parts(slug)
    V = np.concatenate([np.array([v.co for v in o.data.vertices]) for o in parts]); zmin, zmax = V[:, 2].min(), V[:, 2].max()

    ang = math.atan2(fwd_s.y, fwd_s.x) - math.atan2(-1.0, 0.0)   # mesh faces -y
    toes = lfz - 0.07; top = hdz + 0.16
    sc = (top - toes) / (zmax - zmin); hipm = V[(V[:, 2] > 0.85) & (V[:, 2] < 1.0)].mean(0)
    M = Matrix.Translation((hipxy[0], hipxy[1], toes)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Scale(sc, 4) @ Matrix.Translation((-hipm[0], -hipm[1], -zmin))
    for o in parts: o.data.transform(M)
    # weights: nearest bone segments (in the reference pose)
    segs = []
    for n in DEF:
        bn = _bone(src, n)
        if not bn or bn in [s[0] for s in segs]: continue
        m, L = PM[bn]; a = np.array(m.translation); b = np.array(m.translation + m.to_3x3() @ Vector((0, L, 0)))
        if n in ("Head",): b = a + (b - a) * 3 if L < 0.1 else b
        segs.append((bn, a, b))
    import bmesh
    keep = []
    for o in parts:   # skin under the uniform pokes through once it bends: drop body/leg skin, keep only the hands of the arm skin
        nm = o.data.materials[0].name if o.data.materials else ""
        if "Skin_Body" in nm or "Skin_Leg" in nm: bpy.data.objects.remove(o); continue
        if "Skin_Arm" in nm:
            hands = [np.array(PM[_bone(src, n)][0].translation) for n in ("LeftHand", "RightHand")]
            bm = bmesh.new(); bm.from_mesh(o.data)
            dead = [v for v in bm.verts if min(np.linalg.norm(np.array(v.co) - h) for h in hands) > 0.11]
            bmesh.ops.delete(bm, geom=dead, context="VERTS"); bm.to_mesh(o.data); bm.free()
        if len(o.data.vertices) == 0: bpy.data.objects.remove(o); continue
        keep.append(o)
    parts = keep
    for o in parts:
        P = np.array([v.co for v in o.data.vertices]); D = np.stack([_seg_d(P, a, b) for _, a, b in segs], 1)
        nm = o.data.materials[0].name if o.data.materials else ""
        rigid = None
        if any(k in nm for k in ("Eye", "Cornea", "Teeth", "Tongue", "Eyelash", "default_default")): rigid = "Head"
        if nm.startswith("default1_2"): rigid = _bone(src, "RightHand") if rifle == "hand" else _bone(src, "Spine1")     # the rifle
        for bn, _, _ in segs: o.vertex_groups.new(name=bn)
        if rigid:
            o.vertex_groups[rigid].add(range(len(P)), 1.0, "REPLACE")
        else:
            idx = np.argsort(D, 1)[:, :2]; d0 = D[np.arange(len(P)), idx[:, 0]]; d1 = D[np.arange(len(P)), idx[:, 1]]
            w1 = np.clip(1 - (d1 - d0) / 0.06, 0, 1) * 0.5; w0 = 1 - w1
            for i in range(len(P)):
                o.vertex_groups[segs[idx[i, 0]][0]].add([i], float(w0[i]), "REPLACE")
                if w1[i] > 0.01: o.vertex_groups[segs[idx[i, 1]][0]].add([i], float(w1[i]), "REPLACE")
        o.parent = tgt; mod = o.modifiers.new("arm", "ARMATURE"); mod.object = tgt
    # drive tgt from src
    for b in tgt.pose.bones:
        c = b.constraints.new("COPY_ROTATION"); c.target = src; c.subtarget = b.name; c.target_space = c.owner_space = "WORLD"
        if b.parent is None or b.name == "Hips":
            c = b.constraints.new("COPY_LOCATION"); c.target = src; c.subtarget = b.name; c.target_space = c.owner_space = "WORLD"
    # timing via NLA: clip frames frm..to play from scene frame `start` at `speed`
    frm = frm or f0; to = to or f1; src.animation_data.action = None
    tr = src.animation_data.nla_tracks.new(); st = tr.strips.new("m", int(start), act); st.action_frame_start = frm; st.action_frame_end = to
    st.scale = (S.render.fps / 30.0) / speed; st.frame_start = start; st.extrapolation = "HOLD"
    # place: both armatures move together
    # rotz = the direction he faces (0 = +x); the clip's start position sits on loc
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    off = bpy.data.objects.new(name + "_off", None); bpy.context.collection.objects.link(off); off.parent = root; off.location = (-hipxy[0], -hipxy[1], 0)
    src.parent = off; tgt.parent = off; root.location = loc; root.rotation_euler.z = rotz - math.atan2(fwd_s.y, fwd_s.x)
    src.hide_render = True; src.hide_viewport = True
    if inplace:
        for b in tgt.pose.bones:
            for c in b.constraints:
                if c.type == "COPY_LOCATION": c.use_x = c.use_y = False
    return root, tgt, parts
