"""Mocap 'figure' for drone-camera shots: rigid rounded segments parented to the BVH bones (no skinning, so raised arms,
crouches and crawls never melt). Reads as a bundled-up soldier at drone distance and as a clean white-hot shape in thermal.
make(bvh, loc, rotz, start, speed, name, ir) -> (root, arm)"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); LIB = f"{R}/reels3/lib/mocap"
SEG = [  # bone, radius (m), extra length factor, kind
    ("Hips", 0.17, 1.0, "torso"), ("LowerBack", 0.165, 1.0, "torso"), ("Spine", 0.17, 1.0, "torso"), ("Spine1", 0.175, 1.0, "torso"),
    ("Neck", 0.06, 1.0, "skin"), ("Head", 0.105, 1.0, "head"),
    ("LeftArm", 0.065, 1.0, "cloth"), ("LeftForeArm", 0.055, 1.0, "cloth"), ("LeftHand", 0.045, 1.0, "skin"),
    ("RightArm", 0.065, 1.0, "cloth"), ("RightForeArm", 0.055, 1.0, "cloth"), ("RightHand", 0.045, 1.0, "skin"),
    ("LeftUpLeg", 0.085, 1.0, "cloth"), ("LeftLeg", 0.068, 1.0, "cloth"), ("LeftFoot", 0.055, 1.0, "boot"),
    ("RightUpLeg", 0.085, 1.0, "cloth"), ("RightLeg", 0.068, 1.0, "cloth"), ("RightFoot", 0.055, 1.0, "boot"),
    ("LeftShoulder", 0.07, 1.0, "cloth"), ("RightShoulder", 0.07, 1.0, "cloth")]
def _mat(name, col, rough=0.85, ir=None):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes
    if ir is not None:
        N.clear(); e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (ir, ir, ir, 1); o = N.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0], o.inputs[0]); return m
    P = N["Principled BSDF"]; P.inputs["Base Color"].default_value = (*col, 1); P.inputs["Roughness"].default_value = rough; return m
def mats(ir):
    if ir: return {"torso": _mat("m_ir_t", 0, ir=0.78), "cloth": _mat("m_ir_c", 0, ir=0.72), "skin": _mat("m_ir_s", 0, ir=1.0), "head": _mat("m_ir_h", 0, ir=0.95), "boot": _mat("m_ir_b", 0, ir=0.45), "helmet": _mat("m_ir_hm", 0, ir=0.55)}
    return {"torso": _mat("m_coat", (0.05, 0.055, 0.04)), "cloth": _mat("m_trou", (0.045, 0.05, 0.037)), "skin": _mat("m_glove", (0.05, 0.05, 0.05)), "head": _mat("m_bala", (0.07, 0.075, 0.07)),
            "boot": _mat("m_boot", (0.03, 0.03, 0.03), 0.6), "helmet": _mat("m_helm", (0.2, 0.21, 0.16), 0.6)}
def capsule(r, L):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=14, radius1=r, radius2=r * 0.92, depth=max(L, 0.01))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, L / 2))
    for z in (0, L):
        g = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=r * (1 if z == 0 else 0.92)); bmesh.ops.translate(bm, verts=g["verts"], vec=(0, 0, z))
    me = bpy.data.meshes.new("cap"); bm.to_mesh(me); bm.free(); return me
def make(bvh, loc, rotz, start=1, speed=1.0, name="fig", ir=False, frm=None):
    S = bpy.context.scene; p = bvh if os.path.exists(bvh) else next(f"{LIB}/{b}/{bvh}.bvh" for b in ("kimodo", "quaternius", "cmu") if os.path.exists(f"{LIB}/{b}/{bvh}.bvh"))
    bpy.ops.import_anim.bvh(filepath=p, global_scale=0.01, rotate_mode="NATIVE", update_scene_fps=False, update_scene_duration=False)
    arm = bpy.context.object; arm.name = name + "_arm"; act = arm.animation_data.action; f0, f1 = [int(x) for x in act.frame_range]
    S.frame_set(f0); bpy.context.view_layer.update(); pb = arm.pose.bones
    B = arm.data.bones; hh = (B["Head"].head_local - B["LeftFoot"].head_local).length; k = 1.55 / max(hh, 1e-6); arm.scale = (k, k, k)
    side = pb["LeftUpLeg"].head - pb["RightUpLeg"].head; side.z = 0; side.normalize(); fwd = Vector((0, 0, 1)).cross(side)
    hip0 = pb["Hips"].head.copy() * k; footz = min(pb["LeftFoot"].head.z, pb["RightFoot"].head.z) * k
    M = mats(ir)
    # rigid segments built in the start pose, parented to their bones
    S.frame_set(f0); bpy.context.view_layer.update()
    for bn, r, ex, kind in SEG:
        if bn not in pb: continue
        b = pb[bn]; h = arm.matrix_world @ b.head; t = arm.matrix_world @ b.tail; L = (t - h).length * ex
        if kind == "head": L = 0.12
        o = bpy.data.objects.new(f"{name}_{bn}", capsule(r, L)); bpy.context.collection.objects.link(o); o.data.materials.append(M[kind])
        z = (t - h).normalized() if (t - h).length > 1e-4 else Vector((0, 0, 1)); q = Vector((0, 0, 1)).rotation_difference(z)
        o.matrix_world = Matrix.Translation(h) @ q.to_matrix().to_4x4()
        mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = "BONE"; o.parent_bone = bn; bpy.context.view_layer.update(); o.matrix_world = mw
        if kind == "torso": o.scale = (1.15, 0.85, 1.0)
        if kind == "head":   # helmet
            hm = bpy.data.objects.new(f"{name}_helmet", bpy.data.meshes.new("hm")); bpy.context.collection.objects.link(hm)
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.135); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.01], context="VERTS"); bm.to_mesh(hm.data); bm.free()
            hm.data.materials.append(M["helmet"]); hm.matrix_world = Matrix.Translation(h + z * 0.1) @ q.to_matrix().to_4x4()
            mw = hm.matrix_world.copy(); hm.parent = arm; hm.parent_type = "BONE"; hm.parent_bone = bn; bpy.context.view_layer.update(); hm.matrix_world = mw
    # timing through NLA
    arm.animation_data.action = None; tr = arm.animation_data.nla_tracks.new(); st = tr.strips.new("m", int(start), act)
    st.action_frame_start = frm or f0; st.action_frame_end = f1; st.scale = (S.render.fps / 30.0) / speed; st.frame_start = start; st.extrapolation = "HOLD"
    if hasattr(st, "action_slot") and act.slots: st.action_slot = act.slots[0]
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root)
    off = bpy.data.objects.new(name + "_off", None); bpy.context.collection.objects.link(off); off.parent = root; off.location = (-hip0.x, -hip0.y, -footz)
    arm.parent = off; root.location = loc; root.rotation_euler.z = rotz - math.atan2(fwd.y, fwd.x)
    return root, arm
