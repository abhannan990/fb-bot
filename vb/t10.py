"""10-second moving test for Villers-Bocage: every value is keyframed per frame (24 fps, frames 1-240).
Cut 1 (f1-86)   low street-level shot: the Tiger comes out of the haze, burning Cromwell mid-frame, camera creeps forward.
Cut 2 (f87-163) tracking close shot beside the Tiger: camera rolls with it, the turret searches.
Cut 3 (f164-240) low behind the burning Cromwell: the Tiger rolls up beside it and swings its gun toward us."""
import bpy, math
from mathutils import Vector
FPS = 24; N = 240; CUTS = (1, 87, 164, 241)

def sm(x):  # smoothstep 0..1
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def tiger_x(t):  # metres along the street; eases in from a crawl, ~2.6 m/s
    return 46.0 - 2.6 * t + 0.9 * (1 - math.exp(-t))

def build(G):
    S = bpy.context.scene; S.render.fps = FPS; S.frame_start = 1; S.frame_end = N
    load_glb, smoke, flames, look, cam, cam_d = G["load_glb"], G["smoke"], G["flames"], G["look"], G["cam"], G["cam_d"]
    tg = load_glb("tiger1_miron", 6.3, (46, 1.0, 0), math.radians(-90)); bpy.context.view_layer.update()
    root = tg.children[0]
    tur = next(o for o in bpy.data.objects if o.name.startswith("Object471_turret"))
    piv = bpy.data.objects.new("turret_pivot", None); bpy.context.collection.objects.link(piv); piv.parent = root; piv.location = (0.015, 0.03, 2.0)
    bpy.context.view_layer.update(); mw = tur.matrix_world.copy(); tur.parent = piv; tur.matrix_world = mw
    wheels = split_wheels(root)
    load_glb("cromwell", 6.4, (20, -2.5, 0), math.radians(200))
    flames((19.4, -2.7, 1.7), 0.8, 3.2, 2); smoke((19.4, -2.7, 2.2), 1.5, 20, 1.2, 0.03, 2)
    load_glb("cromwell", 6.4, (6, -2.2, 0), math.radians(172)); smoke((6, -2.2, 1.6), 1.1, 16, 0.8, 0.05, 6)   # earlier victim, smouldering
    smoke((58, 1.0, 0), 3.5, 14, 0.25, 0.3, 9)   # far haze the Tiger emerges from
    dust = dust_trail()
    fire_lights = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "POINT"]
    noises = []
    for m in bpy.data.materials:
        if m.name.startswith(("smoke", "fire", "dust")):
            for n in m.node_tree.nodes:
                if n.type == "TEX_NOISE": n.noise_dimensions = "4D"; noises.append((m.name, n))
            mps = [n for n in m.node_tree.nodes if n.type == "MAPPING"]; noises += [(m.name, mp) for mp in mps]
    for f in range(1, N + 1):
        t = (f - 1) / FPS; S.frame_set(f)
        x = tiger_x(t); bob = 0.012 * math.sin(t * 9.0) + 0.006 * math.sin(t * 23.0)
        tg.location = (x, 1.0, bob); tg.rotation_euler = (0.0, 0.004 * math.sin(t * 6.5), math.radians(-90)); tg.keyframe_insert("location"); tg.keyframe_insert("rotation_euler")
        for w, r in wheels: w.rotation_euler.x = (46.0 - x) / r; w.keyframe_insert("rotation_euler")
        # turret: still in cut 1, searches left-right in cut 2, swings to the camera at the end of cut 3
        if f < CUTS[1]: yaw = 0.0
        elif f < CUTS[2]: yaw = math.radians(-16) * math.sin((t - 3.58) / 3.2 * math.pi)
        else: yaw = math.radians(26) * sm((t - 7.9) / 1.6)
        piv.rotation_euler = (0, 0, yaw); piv.keyframe_insert("rotation_euler")
        for name, n in noises:
            fire = name.startswith("fire")
            if n.type == "TEX_NOISE": n.inputs["W"].default_value = t * (1.4 if fire else 0.12); n.inputs["W"].keyframe_insert("default_value")
            else:
                loc = list(n.inputs["Location"].default_value); base = n.get("z0")
                if base is None: n["z0"] = loc[2]; base = loc[2]
                loc[2] = base - t * (2.6 if fire else 0.55 if name.startswith("smoke") else 0.0)
                if name.startswith("dust"): loc[0] = base - t * 0.3
                n.inputs["Location"].default_value = loc; n.inputs["Location"].keyframe_insert("default_value")
        for i, L in enumerate(fire_lights):
            L.data.energy = 2500 * (0.78 + 0.14 * math.sin(t * 17 + i) + 0.08 * math.sin(t * 41 + 2 * i)); L.data.keyframe_insert("energy")
        dust["tx"].outputs[0].default_value = x; dust["tx"].outputs[0].keyframe_insert("default_value")
        # camera
        if f < CUTS[1]:
            look((5.0 + 0.75 * t, 2.0, 0.5), (x, 0.1, 1.7), 80, 4.0, x - (5.0 + 0.75 * t))
        elif f < CUTS[2]:
            u = t - 3.58; c = (x - 8.2 + 0.25 * u, 3.3, 1.25 + 0.05 * u); tgt = (x + 0.2, 0.9, 2.3)
            look(c, tgt, 42, 3.2, (Vector(tgt) - Vector(c)).length)
        else:
            u = t - 6.79; c = (10.6 + 0.18 * u, -3.75, 1.1); tgt = (26.0 - 0.6 * u, 1.6, 1.9)
            look(c, tgt, 38, 5.6, (Vector((x, 1.0, 2.0)) - Vector(c)).length)
        cam.keyframe_insert("location"); cam.keyframe_insert("rotation_euler"); cam_d.keyframe_insert("lens"); cam_d.dof.keyframe_insert("focus_distance")
    # camera jumps at cuts: constant interpolation so motion blur never smears across a cut
    for idb in (cam, cam_d):
        if idb.animation_data and idb.animation_data.action:
            for fc in fcurves(idb.animation_data.action):
                for k in fc.keyframe_points: k.interpolation = "CONSTANT"
    for idb in [tg, piv] + [w for w, r in wheels]:
        for fc in fcurves(idb.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = "LINEAR"

def fcurves(act):
    try: return list(act.fcurves)
    except AttributeError:   # Blender 5 layered actions
        out = []
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out

def dust_trail():
    """low brown dust kicked up behind the Tiger: a long box volume masked to the stretch just behind the tank's rear (x > tx + 3)"""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = "dust"
    o.scale = (120, 6, 4.5); o.location = (40, 1.0, 2.25)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    m = bpy.data.materials.new("dust"); m.use_nodes = True; T = m.node_tree; Nn = T.nodes; L = T.links
    Nn.remove(Nn["Principled BSDF"]); vol = Nn.new("ShaderNodeVolumePrincipled"); L.new(vol.outputs[0], Nn["Material Output"].inputs["Volume"])
    tc = Nn.new("ShaderNodeTexCoord"); sep = Nn.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    mp = Nn.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (5.0, 1.0, 0); L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = Nn.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 5; L.new(mp.outputs[0], nz.inputs["Vector"])
    tx = Nn.new("ShaderNodeValue"); tx.name = "tx"
    rel = Nn.new("ShaderNodeMath"); rel.operation = "SUBTRACT"; L.new(sep.outputs[0], rel.inputs[0]); L.new(tx.outputs[0], rel.inputs[1])
    a = Nn.new("ShaderNodeMapRange"); L.new(rel.outputs[0], a.inputs[0]); a.inputs[1].default_value = 2.6; a.inputs[2].default_value = 6.0; a.clamp = True
    b = Nn.new("ShaderNodeMapRange"); L.new(rel.outputs[0], b.inputs[0]); b.inputs[1].default_value = 7.0; b.inputs[2].default_value = 30.0; b.inputs[3].default_value = 1.0; b.inputs[4].default_value = 0.15; b.clamp = True
    hz = Nn.new("ShaderNodeMapRange"); L.new(sep.outputs[2], hz.inputs[0]); hz.inputs[1].default_value = 0.0; hz.inputs[2].default_value = 2.6; hz.inputs[3].default_value = 1.0; hz.inputs[4].default_value = 0.0; hz.clamp = True
    wy = Nn.new("ShaderNodeMapRange"); L.new(sep.outputs[1], wy.inputs[0]); wy.inputs[1].default_value = -0.4; wy.inputs[2].default_value = 2.2; wy.inputs[3].default_value = 0.0; wy.inputs[4].default_value = 1.0
    wy2 = Nn.new("ShaderNodeMath"); wy2.operation = "SINE"; mul0 = Nn.new("ShaderNodeMath"); mul0.operation = "MULTIPLY"; L.new(wy.outputs[0], mul0.inputs[0]); mul0.inputs[1].default_value = 3.14159; L.new(mul0.outputs[0], wy2.inputs[0])
    wy3 = Nn.new("ShaderNodeMath"); wy3.operation = "MAXIMUM"; L.new(wy2.outputs[0], wy3.inputs[0]); wy3.inputs[1].default_value = 0.0
    nn = Nn.new("ShaderNodeMapRange"); L.new(nz.outputs["Fac"], nn.inputs[0]); nn.inputs[1].default_value = 0.4; nn.inputs[2].default_value = 0.7; nn.clamp = True
    prod = nn.outputs[0]
    for nd in (a, b, hz, wy3):
        mm = Nn.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(prod, mm.inputs[0]); L.new(nd.outputs[0], mm.inputs[1]); prod = mm.outputs[0]
    dn = Nn.new("ShaderNodeMath"); dn.operation = "MULTIPLY"; L.new(prod, dn.inputs[0]); dn.inputs[1].default_value = 0.35; L.new(dn.outputs[0], vol.inputs["Density"])
    vol.inputs["Color"].default_value = (0.55, 0.45, 0.33, 1); o.data.materials.append(m)
    return {"tx": tx, "obj": o}

def split_wheels(root):
    """cut the road wheels / sprockets / idlers out of the Tiger chassis meshes (by loose parts inside each wheel disc)
    so they can roll. Works in the model's native space (gun along -y, x = sideways)."""
    import bmesh
    inv = root.matrix_world.inverted(); out = []
    for name in ("Object470_chassis_0", "Object470_chassis_0.001"):
        o = bpy.data.objects.get(name)
        if not o: continue
        M = inv @ o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
        par = list(range(len(bm.verts)))
        def fnd(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for e in bm.edges:
            a, b = fnd(e.verts[0].index), fnd(e.verts[1].index)
            if a != b: par[a] = b
        parts = {}
        for v in bm.verts: parts.setdefault(fnd(v.index), []).append(v.index)
        P = [M @ v.co for v in bm.verts]
        discs = []
        for k, ids in parts.items():
            pts = [P[i] for i in ids]; mn = [min(p[j] for p in pts) for j in range(3)]; mx = [max(p[j] for p in pts) for j in range(3)]; ex = [mx[j] - mn[j] for j in range(3)]
            if len(ids) > 50 and ex[1] > 0.3 and abs(ex[1] - ex[2]) < 0.08 * ex[1] and ex[0] < 0.5 * ex[1] and abs(mn[0]) > 0.9:
                c = ((mn[1] + mx[1]) / 2, (mn[2] + mx[2]) / 2, 1 if mn[0] > 0 else -1, ex[1] / 2)
                hit = next((d for d in discs if d[2] == c[2] and abs(d[0] - c[0]) < 0.06 and abs(d[1] - c[1]) < 0.06), None)
                if hit: hit[3] = max(hit[3], c[3])
                else: discs.append(list(c))
        assign = {}
        for k, ids in parts.items():
            pts = [P[i] for i in ids]
            if min(abs(p[0]) for p in pts) < 0.9: continue
            sx = 1 if pts[0][0] > 0 else -1
            for di, d in enumerate(discs):
                if d[2] != sx: continue
                if all((p[1] - d[0]) ** 2 + (p[2] - d[1]) ** 2 < (d[3] + 0.03) ** 2 for p in pts): assign[k] = di; break
        print("wheels", name, len(discs), "discs,", len(assign), "parts")
        for di, d in enumerate(discs):
            vids = set(i for k, ids in parts.items() if assign.get(k) == di for i in ids)
            if not vids: continue
            nb = bmesh.new(); vm = {}
            for i in vids: vm[i] = nb.verts.new(bm.verts[i].co)
            faces = [f for f in bm.faces if f.verts[0].index in vids]
            uvl = bm.loops.layers.uv.active; nuv = nb.loops.layers.uv.new("UVMap") if uvl else None
            for f in faces:
                try:
                    nf = nb.faces.new([vm[v.index] for v in f.verts]); nf.smooth = f.smooth
                    if uvl:
                        for l0, l1 in zip(f.loops, nf.loops): l1[nuv].uv = l0[uvl].uv
                except Exception: pass
            me = bpy.data.meshes.new("wheel"); nb.to_mesh(me); nb.free(); me.materials.append(o.data.materials[0])
            w = bpy.data.objects.new("wheel", me); bpy.context.collection.objects.link(w)
            # object origin on the axle, in root (native) space
            from mathutils import Matrix
            ax = Vector((0.0, d[0], d[1])); w.parent = root
            w.matrix_parent_inverse = Matrix.Identity(4); w.location = ax
            me.transform(Matrix.Translation(-ax) @ M)
            out.append((w, d[3]))
            for f in faces: f.tag = True
        dead = [f for f in bm.faces if f.tag]
        bmesh.ops.delete(bm, geom=dead, context="FACES_ONLY"); bm.to_mesh(o.data); bm.free()
    return out
