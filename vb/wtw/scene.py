"""The War This Week ep1 - winter kill zone in Blender (Cycles). Same CLI as vb/town.py:
  python vb/wtw/scene.py -- --shot b_fields --out DIR --w 1280 --h 720 --spp 16 --framelist 1,2,3
Looks: day (overcast winter, colour) and ir (white-hot thermal: emission only, very fast).
Models: Sketchfab CC-BY (credits in story3/assets/sketchfab/credits.json); HDRI Poly Haven CC0; mocap Kimodo (NVIDIA Open Model License)."""
import bpy, bmesh, math, random, sys, os, argparse
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__)); VB = os.path.dirname(HERE); R = os.path.dirname(VB)
sys.path.insert(0, VB); sys.path.insert(0, HERE)
PH = f"{R}/story4/assets/polyhaven"; SF = f"{R}/story3/assets/sketchfab"; FD = f"{R}/reels3/tiger/fonts"
ap = argparse.ArgumentParser(); ap.add_argument("--shot", default="b_fields"); ap.add_argument("--out", default="/tmp/wtw/out")
ap.add_argument("--w", type=int, default=1280); ap.add_argument("--h", type=int, default=720); ap.add_argument("--spp", type=int, default=16)
ap.add_argument("--frames", default=""); ap.add_argument("--framelist", default=""); ap.add_argument("--blur", type=float, default=0.5)
ap.add_argument("--blend", default=""); A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; S.render.fps = 30
SH = A.shot
IR = SH in ("b_hold_ir", "b_zone_ir", "b_stepout_ir", "b_second_ir", "b_kneel_ir", "b_hunt_ir")
# ---------------- materials ----------------
def mat(name, col, rough=0.6, emit=None, metal=0.0, alpha=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; P = m.node_tree.nodes["Principled BSDF"]
    P.inputs["Base Color"].default_value = (*col, 1); P.inputs["Roughness"].default_value = rough; P.inputs["Metallic"].default_value = metal
    if emit: P.inputs["Emission Color"].default_value = (*emit[0], 1); P.inputs["Emission Strength"].default_value = emit[1]
    if alpha is not None: P.inputs["Alpha"].default_value = alpha
    return m
def irmat(name, v):   # thermal: pure emission, v = heat 0..1
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; N.clear()
    e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (v, v, v, 1); e.inputs["Strength"].default_value = 1.0
    o = N.new("ShaderNodeOutputMaterial"); m.node_tree.links.new(e.outputs[0], o.inputs[0]); return m
def snow_mat():
    m = bpy.data.materials.new("snow"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N["Principled BSDF"]
    if IR:
        N.clear(); e = N.new("ShaderNodeEmission"); o = N.new("ShaderNodeOutputMaterial"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.08
        cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.05, 0.05, 0.05, 1); cr.color_ramp.elements[1].color = (0.16, 0.16, 0.16, 1)
        L.new(n.outputs["Fac"], cr.inputs[0]); L.new(cr.outputs[0], e.inputs["Color"]); L.new(e.outputs[0], o.inputs[0]); return m
    tc = N.new("ShaderNodeTexCoord"); n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 0.06; n.inputs["Detail"].default_value = 8
    L.new(tc.outputs["Object"], n.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB"); e0, e1 = cr.color_ramp.elements; e0.position = 0.56; e0.color = (0.84, 0.87, 0.92, 1); e1.position = 0.66; e1.color = (0.30, 0.27, 0.22, 1)
    L.new(n.outputs["Fac"], cr.inputs[0]); L.new(cr.outputs[0], P.inputs["Base Color"])
    n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.0; L.new(tc.outputs["Object"], n2.inputs["Vector"])
    b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = 0.25; L.new(n2.outputs["Fac"], b.inputs["Height"]); L.new(b.outputs[0], P.inputs["Normal"])
    P.inputs["Roughness"].default_value = 0.62; return m
HAZE = (0.62, 0.66, 0.72)
def haze(m, far=380.0, k=0.85):
    if IR or not m.use_nodes: return m
    N = m.node_tree.nodes; L = m.node_tree.links; out = [n for n in N if n.type == "OUTPUT_MATERIAL"][0]; src = out.inputs["Surface"].links[0].from_socket
    cd = N.new("ShaderNodeCameraData"); mp = N.new("ShaderNodeMapRange"); mp.inputs["From Min"].default_value = 15; mp.inputs["From Max"].default_value = far; mp.inputs["To Max"].default_value = k
    L.new(cd.outputs["View Distance"], mp.inputs["Value"])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*HAZE, 1); em.inputs["Strength"].default_value = 1.0
    mx = N.new("ShaderNodeMixShader"); L.new(mp.outputs[0], mx.inputs[0]); L.new(src, mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"]); return m
def crater_mat():
    m = bpy.data.materials.new("crater"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N["Principled BSDF"]; out = N["Material Output"]
    tc = N.new("ShaderNodeTexCoord"); gr = N.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2, 2, 2); mp.inputs["Location"].default_value = (-1, -1, 0)
    L.new(tc.outputs["Generated"], mp.inputs["Vector"]); L.new(mp.outputs[0], gr.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 4; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    mth = N.new("ShaderNodeMath"); mth.operation = "MULTIPLY_ADD"; L.new(nz.outputs["Fac"], mth.inputs[0]); mth.inputs[1].default_value = 0.5; L.new(gr.outputs["Fac"], mth.inputs[2])
    cr = N.new("ShaderNodeValToRGB"); e0, e1 = cr.color_ramp.elements; e0.position = 0.25; e0.color = (0, 0, 0, 1); e1.position = 0.55; e1.color = (1, 1, 1, 1); L.new(mth.outputs[0], cr.inputs[0])
    c2 = N.new("ShaderNodeValToRGB"); a0, a1 = c2.color_ramp.elements; a0.position = 0.55; a0.color = (0.22, 0.19, 0.15, 1); a1.position = 0.95; a1.color = (0.06, 0.05, 0.045, 1); L.new(mth.outputs[0], c2.inputs[0])
    L.new(c2.outputs[0], P.inputs["Base Color"]); P.inputs["Roughness"].default_value = 0.95
    if IR:
        N.remove(P); P = N.new("ShaderNodeEmission"); P.inputs["Color"].default_value = (0.13, 0.13, 0.13, 1)
    tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(cr.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(P.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    return m
SNOW = haze(snow_mat())
DIRT = haze(irmat("dirt_ir", 0.09) if IR else mat("dirt", (0.16, 0.13, 0.10), 0.9))
DARK = irmat("hole_ir", 0.03) if IR else mat("hole", (0.015, 0.013, 0.012), 1.0)
LOG = irmat("log_ir", 0.12) if IR else mat("log", (0.20, 0.15, 0.10), 0.85)
BARK = haze(irmat("bark_ir", 0.34) if IR else mat("bark", (0.10, 0.09, 0.08), 0.9))
BODY_D = irmat("drone_ir", 0.35) if IR else mat("drone", (0.05, 0.055, 0.06), 0.45)
MOTOR = irmat("motor_ir", 0.95) if IR else mat("motor", (0.12, 0.12, 0.13), 0.3, metal=0.8)
PROP = irmat("prop_ir", 0.3) if IR else mat("prop", (0.02, 0.02, 0.02), 0.5)
# ---------------- ground ----------------
def ground(size=700, sub=220, amp=0.8):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=sub, y_subdivisions=sub, size=size); g = bpy.context.object; g.name = "ground"
    tx = bpy.data.textures.new("gn", "CLOUDS"); tx.noise_scale = 40; d = g.modifiers.new("d", "DISPLACE"); d.texture = tx; d.strength = amp; d.mid_level = 0.5
    vg = g.vertex_groups.new(name="rough")   # flat where the story happens (people walk there), rolling elsewhere
    for v in g.data.vertices:
        dx = max(-45 - v.co.x, 0, v.co.x - 25); dy = max(-48 - v.co.y, 0, v.co.y - 14); dd = math.hypot(dx, dy)
        vg.add([v.index], min(1.0, dd / 25.0), "REPLACE")
    d.vertex_group = "rough"
    g.data.materials.append(SNOW); bpy.ops.object.shade_smooth(); return g
def gz(x, y):
    dg = bpy.context.evaluated_depsgraph_get(); hit, loc, *_ = S.ray_cast(dg, (x, y, 50), (0, 0, -1))
    return loc.z if hit else 0.0
CRATER = None
def crater(x, y, r, seed):
    global CRATER
    CRATER = CRATER or haze(crater_mat())
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=12, y_subdivisions=12, size=r * 2.6, location=(x, y, gz(x, y) + 0.5)); o = bpy.context.object; o.rotation_euler.z = seed
    sw = o.modifiers.new("sw", "SHRINKWRAP"); sw.target = bpy.data.objects["ground"]; sw.wrap_method = "PROJECT"; sw.use_negative_direction = True; sw.offset = 0.03
    o.data.materials.append(CRATER); return o
def _old_crater(x, y, r, seed):
    rnd = random.Random(seed)
    z = gz(x, y) - 0.05
    bpy.ops.mesh.primitive_circle_add(vertices=24, radius=r, fill_type="NGON", location=(x, y, z + 0.04)); o = bpy.context.object
    for v in o.data.vertices: v.co.x *= rnd.uniform(0.8, 1.2); v.co.y *= rnd.uniform(0.8, 1.2)
    o.data.materials.append(DIRT)
    bpy.ops.mesh.primitive_torus_add(major_radius=r * 1.05, minor_radius=r * 0.18, location=(x, y, z)); t = bpy.context.object; t.scale.z = 0.35; t.data.materials.append(DIRT)
# bare winter trees from the CC-BY collection (leaves deleted)
TK = []
def tree_kit():
    if TK: return TK
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{SF}/trees_collection.glb"); new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    for o in list(new):
        if o.type == "MESH" and any("leaves" in m.name for m in o.data.materials): bpy.data.objects.remove(o); new.remove(o)
    ms = [o for o in new if o.type == "MESH"]
    for o in ms:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
        o.data = o.data.copy(); o.data.transform(o.matrix_world); o.matrix_world.identity()
        o.data.materials.clear(); o.data.materials.append(BARK)
    for o in new:
        if o.type != "MESH": bpy.data.objects.remove(o)
    groups = {}
    for o in ms:
        o.data.update(); cx = sum(v.co.x for v in o.data.vertices) / max(1, len(o.data.vertices)); groups.setdefault(round(cx / 3), []).append(o)
    for k, os_ in groups.items():
        col = bpy.data.collections.new(f"tree{k}")
        pts = [v.co for o in os_ for v in o.data.vertices]; mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        h = mx.z - mn.z
        for o in os_:
            for sc in o.users_collection: sc.objects.unlink(o)
            col.objects.link(o); o.data.transform(__import__("mathutils").Matrix.Translation((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)))
        TK.append((col, h))
    return TK
def tree(x, y, h, rot=None):
    col, h0 = random.choice(tree_kit()); o = bpy.data.objects.new("t", None); o.instance_type = "COLLECTION"; o.instance_collection = col
    bpy.context.collection.objects.link(o); o.location = (x, y, gz(x, y) - 0.3); s = h / h0; o.scale = (s * random.uniform(0.85, 1.15), s * random.uniform(0.85, 1.15), s)
    o.rotation_euler.z = rot if rot is not None else random.uniform(0, math.tau); return o
def treeline(a, b, step=3.2, h=(9, 15), jitter=2.0):
    L = (Vector(b) - Vector(a)).length; n = int(L / step)
    for i in range(n):
        p = Vector(a).lerp(Vector(b), i / max(n, 1)); tree(p.x + random.uniform(-jitter, jitter), p.y + random.uniform(-jitter, jitter), random.uniform(*h))
def open_hole():
    """real depth at the main hole: cut the ground, earth walls inside, no flat black lid"""
    hx, hy = HOLE; z0 = HZ
    bpy.ops.mesh.primitive_cube_add(size=1, location=(hx, hy, z0)); cut = bpy.context.object; cut.scale = (2.5, 1.9, 3.2); cut.rotation_euler.z = 0.3; cut.hide_render = True
    bo = bpy.data.objects["ground"].modifiers.new("cut", "BOOLEAN"); bo.object = cut; bo.operation = "DIFFERENCE"; bo.solver = "EXACT"
    E = DIRT
    bpy.ops.mesh.primitive_cube_add(size=1, location=(hx, hy, z0 - 1.6)); o = bpy.context.object; o.scale = (2.6, 2.0, 0.1); o.rotation_euler.z = 0.3; o.data.materials.append(DARK)
    for dx, dy, sx, sy in ((0, 1.0, 2.7, 0.1), (0, -1.0, 2.7, 0.1), (1.3, 0, 0.1, 2.1), (-1.3, 0, 0.1, 2.1)):
        v = Vector((dx, dy, 0)); v.rotate(Euler((0, 0, 0.3)))
        bpy.ops.mesh.primitive_cube_add(size=1, location=(hx + v.x, hy + v.y, z0 - 0.8)); o = bpy.context.object; o.scale = (sx, sy, 1.7); o.rotation_euler.z = 0.3; o.data.materials.append(E)
    for o in bpy.data.objects:
        if o.parent and o.parent.name == "dug" and o.type == "MESH" and o.data.materials and o.data.materials[0] == DARK: o.hide_render = True
def dugout(x, y, rot=0.0, w=2.4, d=1.8):
    """seen from above: dark opening, earth rim, log roof over half, snow on top"""
    root = bpy.data.objects.new("dug", None); bpy.context.collection.objects.link(root); root.location = (x, y, gz(x, y) - 0.02); root.rotation_euler.z = rot
    def add(o): o.parent = root; return o
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.06)); o = add(bpy.context.object); o.scale = (w, d, 1); o.data.materials.append(DARK)
    for sx, sy, sw, sd in ((0, d / 2 + 0.25, w + 1.0, 0.5), (0, -d / 2 - 0.25, w + 1.0, 0.5), (w / 2 + 0.25, 0, 0.5, d), (-w / 2 - 0.25, 0, 0.5, d)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx, sy, 0.05)); o = add(bpy.context.object); o.scale = (sw, sd, 0.22); o.data.materials.append(DIRT)
        o.modifiers.new("s", "SUBSURF").levels = 2; dm = o.modifiers.new("d", "DISPLACE"); dm.texture = bpy.data.textures.get("rimn") or bpy.data.textures.new("rimn", "CLOUDS"); dm.texture.noise_scale = 0.3; dm.strength = 0.18
    for k in range(6):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=d + 0.9, location=(-w / 2 + 0.2 + k * 0.24, 0, 0.36), rotation=(math.pi / 2, 0, 0)); add(bpy.context.object).data.materials.append(LOG)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-w / 2 + 0.8, 0, 0.5)); o = add(bpy.context.object); o.scale = (1.5, d + 0.8, 0.12); o.data.materials.append(SNOW)
    bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.05; bv.segments = 3
    return root
# ---------------- drone ----------------
def drone(loc, scale=1.0, name="drone"):
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root); root.location = loc; root.scale = (scale,) * 3
    def add(o, m): o.parent = root; o.data.materials.append(m); return o
    bpy.ops.mesh.primitive_cube_add(size=1); b = add(bpy.context.object, BODY_D); b.scale = (0.26, 0.14, 0.07); bv = b.modifiers.new("b", "BEVEL"); bv.width = 0.02; bv.segments = 3
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.02, 0, 0.055)); add(bpy.context.object, BODY_D).scale = (0.16, 0.1, 0.04)   # battery
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=(0.14, 0, -0.035)); add(bpy.context.object, PROP)   # camera ball
    props = []
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; ax, ay = 0.24 * math.cos(a), 0.24 * math.sin(a)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.25, location=(ax / 2, ay / 2, 0), rotation=(0, math.pi / 2, a)); add(bpy.context.object, BODY_D)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.04, location=(ax, ay, 0.02)); add(bpy.context.object, MOTOR)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(ax, ay, 0.045)); p = add(bpy.context.object, PROP); p.scale = (0.2, 0.018, 0.004)
        d_ = p.driver_add("rotation_euler", 2); d_.driver.expression = f"frame*{2.2 if k % 2 else -2.2}"; props.append(p)
        if not IR:
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.008, location=(ax, ay, -0.01)); add(bpy.context.object, mat(f"led{k}", (1, 0, 0), emit=((1, 0.1, 0.05) if k < 2 else (0.1, 1, 0.2), 30)))
    return root
# ---------------- people ----------------
def person(clip, loc, rotz, start=1, speed=1.0, name="p", frm=None, paper=False, body=True):
    import mannequin
    loc = (loc[0], loc[1], gz(loc[0], loc[1]) + (loc[2] - 0.75))
    root, arm = mannequin.make(clip, loc, rotz, start=start, speed=speed, name=name, ir=IR, frm=frm)
    if not body:
        for o in bpy.data.objects:
            if o.parent == arm: o.hide_render = True
    pp = None
    if paper:
        pp = paper_sheet(name + "_paper")
        c = pp.constraints.new("COPY_LOCATION"); c.target = arm; c.subtarget = "LeftHand"
        c = pp.constraints.new("COPY_LOCATION"); c.target = arm; c.subtarget = "RightHand"; c.influence = 0.5
        look = bpy.data.objects.new(name + "_look", None); bpy.context.collection.objects.link(look); look.location = LOOKAT[0]
        c = pp.constraints.new("TRACK_TO"); c.target = look; c.track_axis = "TRACK_Z"; c.up_axis = "UP_Y"
    return root, arm, [], pp
def help_image():
    p = "/tmp/wtw_help.png"
    if not os.path.exists(p):
        from PIL import Image, ImageDraw, ImageFont
        im = Image.new("RGB", (1200, 850), (236, 234, 226)); d = ImageDraw.Draw(im)
        d.text((600, 430), "HELP", font=ImageFont.truetype(f"{FD}/PermanentMarker-Regular.ttf", 330), fill=(20, 22, 30), anchor="mm")
        d.line([(600, 0), (600, 850)], fill=(215, 212, 204), width=4); im.save(p)
    return p
def paper_sheet(name, size=(0.42, 0.30)):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=16, y_subdivisions=12, size=1); o = bpy.context.object; o.name = name; o.scale = (size[0], size[1], 1)
    if IR: o.data.materials.append(irmat("paper_ir", 0.55))
    else:
        m = bpy.data.materials.new("paper"); m.use_nodes = True; N = m.node_tree.nodes; P = N["Principled BSDF"]; tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(help_image())
        m.node_tree.links.new(tx.outputs["Color"], P.inputs["Base Color"]); P.inputs["Roughness"].default_value = 0.8
        m.node_tree.links.new(tx.outputs["Color"], P.inputs["Emission Color"]); P.inputs["Emission Strength"].default_value = 0.15
        o.data.materials.append(m)
    wv = o.modifiers.new("w", "WAVE"); wv.height = 0.012; wv.width = 0.18; wv.speed = 0.09; wv.use_normal = False
    o.modifiers.new("s", "SOLIDIFY").thickness = 0.002
    return o
# ---------------- camera ----------------
CAMOBJ = []; LOOKAT = [(6.0, -20.0, 30.0)]   # where held-up paper faces (the drone)
def cam(lens=35):
    c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(c); S.camera = c; c.data.lens = lens; c.data.clip_end = 3000; CAMOBJ.append(c)
    tg = bpy.data.objects.new("tgt", None); bpy.context.collection.objects.link(tg); tc = c.constraints.new("TRACK_TO"); tc.target = tg; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    return c, tg
def key(o, f, loc=None, rot=None, sc=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)
    if sc is not None: o.scale = sc; o.keyframe_insert("scale", frame=f)
def fcs(act):
    if hasattr(act, "fcurves"): return list(act.fcurves)
    out = []
    for ly in act.layers:
        for st in ly.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
def smooth_keys():
    for o in bpy.data.objects:
        ad = o.animation_data
        if ad and ad.action:
            for fc in fcs(ad.action):
                for k in fc.keyframe_points: k.interpolation = "BEZIER"; k.easing = "AUTO"
def dof(c, focus_obj=None, dist=None, fstop=2.8):
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop
    if focus_obj: c.data.dof.focus_object = focus_obj
    if dist: c.data.dof.focus_distance = dist
# ---------------- world ----------------
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; N = w.node_tree.nodes
if IR: N["Background"].inputs["Color"].default_value = (0.02, 0.02, 0.02, 1); N["Background"].inputs["Strength"].default_value = 1
else:
    env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(f"{PH}/hdri/kloofendal_48d_partly_cloudy_puresky_2k.hdr")
    hsv = N.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.12; hsv.inputs["Value"].default_value = 0.8
    w.node_tree.links.new(env.outputs["Color"], hsv.inputs["Color"]); w.node_tree.links.new(hsv.outputs["Color"], N["Background"].inputs["Color"]); N["Background"].inputs["Strength"].default_value = 1.1
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(68), 0, math.radians(200))); sun = bpy.context.object; sun.data.energy = 1.8; sun.data.color = (1.0, 0.92, 0.84); sun.data.angle = math.radians(8)
# ---------------- the sector ----------------
ground()
treeline((-200, 40), (200, 56), 2.2, (6, 17), 4.0); treeline((-200, 46), (200, 62), 2.6, (4, 12), 4.0)
treeline((-190, -64), (180, -50), 2.4, (6, 16), 4.0); treeline((32, -260), (44, -70), 2.6, (5, 15), 3.0); treeline((44, 66), (52, 260), 2.6, (5, 15), 3.0)
treeline((-260, 150), (260, 170), 2.0, (8, 18), 6.0); treeline((-260, -170), (260, -150), 2.0, (8, 18), 6.0)
for i in range(30): crater(random.uniform(-120, 120), random.uniform(-120, 120), random.uniform(0.8, 2.4), i)
HOLE = (6.0, 4.0); HZ = gz(*HOLE)
if SH not in ("b_four", "b_walk_top"): dugout(*HOLE, 0.3)
dugout(-38, 10, 1.2); dugout(58, -22, 2.0)
N_F = 120
def shot_len(n): global N_F; N_F = n; S.frame_start = 1; S.frame_end = n
c, tg = cam(35)
try:
    from edit import EDIT as _E
    NEED = {n: math.ceil((b - a) * 30) + 6 for a, b, src, n, x in _E if src == "b"}.get(SH, 120)
except Exception: NEED = 120
# ================= shots =================
if SH == "b_fields":   # daylight drone flyover: fields, tree lines, craters
    shot_len(150); c.data.lens = 28; key(c, 1, (-110, -30, 30)); key(c, 150, (-40, 10, 26)); key(tg, 1, (-40, 60, 4)); key(tg, 150, (30, 90, 4))
elif SH == "b_zone_ir":   # high thermal view of the whole zone, slow turn
    shot_len(120); c.data.lens = 28; key(c, 1, (10, -10, 160)); key(c, 120, (-6, 12, 150)); key(tg, 1, (0, 0, 0)); key(tg, 120, (8, 4, 0))
elif SH == "b_drone_low":   # from the ground: the drone hangs in the grey sky
    shot_len(120); d = drone((HOLE[0] + 3, HOLE[1] + 2, 14), 1.4); key(d, 1, (HOLE[0] + 4, HOLE[1] + 3, 15)); key(d, 120, (HOLE[0] + 2, HOLE[1] + 1, 13.5))
    c.data.lens = 50; key(c, 1, (HOLE[0], HOLE[1] - 2, 1.6)); key(c, 120, (HOLE[0] - 0.4, HOLE[1] - 2.2, 1.5)); tc = c.constraints[0]; tc.target = d; dof(c, d, fstop=4)
elif SH == "b_hold_ir":   # drone thermal top-down: a man holds the note up
    shot_len(120); c.data.lens = 50; key(c, 1, (HOLE[0] + 3, HOLE[1] - 12, 13)); key(c, 120, (HOLE[0] + 2, HOLE[1] - 9, 11)); key(tg, 1, (HOLE[0], HOLE[1] + 2, 1.3)); key(tg, 120, (HOLE[0], HOLE[1] + 2, 1.4))
    person("wtw_helpnote", (HOLE[0], HOLE[1] + 2.0, 0.75), math.radians(-90), name="p1", paper=True)
elif SH == "b_note":   # close: the HELP note shakes in the wind, soldier soft behind
    shot_len(110); LOOKAT[0] = (HOLE[0] + 0.3, HOLE[1] - 3.0, 2.0); _, tgt, _, pp = person("wtw_helpnote", (HOLE[0], HOLE[1] + 2.0, 0.75), math.radians(-90), name="p1", paper=True, body=False)
    c.data.lens = 45; key(c, 1, (HOLE[0] + 0.35, HOLE[1] + 1.55, 1.85)); key(c, 110, (HOLE[0] + 0.2, HOLE[1] + 1.8, 1.82))
    cc = tg.constraints.new("COPY_LOCATION"); cc.target = pp; dof(c, tg, fstop=2.0)
elif SH == "b_supply":   # a drone drops a small bag next to the hole
    shot_len(120); d = drone((HOLE[0] - 20, HOLE[1] + 10, 18), 1.2); key(d, 1, (HOLE[0] - 22, HOLE[1] + 12, 18)); key(d, 60, (HOLE[0] + 1, HOLE[1] + 3, 9)); key(d, 120, (HOLE[0] + 18, HOLE[1] - 6, 16))
    bpy.ops.mesh.primitive_cube_add(size=0.35); bag = bpy.context.object; bag.data.materials.append(mat("bag", (0.25, 0.28, 0.18), 0.9)); bv = bag.modifiers.new("b", "BEVEL"); bv.width = 0.08; bv.segments = 4
    key(bag, 1, (HOLE[0] - 22, HOLE[1] + 12, 17.7)); key(bag, 60, (HOLE[0] + 1, HOLE[1] + 3, 8.7)); key(bag, 82, (HOLE[0] + 1.6, HOLE[1] + 3.3, 0.9), (0, 0, 0)); key(bag, 120, (HOLE[0] + 1.6, HOLE[1] + 3.3, 0.9), (0.2, 0.1, 0.4))
    c.data.lens = 32; key(c, 1, (HOLE[0] - 6, HOLE[1] - 9, 3.0)); key(c, 120, (HOLE[0] - 4, HOLE[1] - 10, 2.6)); key(tg, 1, (HOLE[0] - 8, HOLE[1] + 6, 8)); key(tg, 60, (HOLE[0], HOLE[1] + 3, 4)); key(tg, 120, (HOLE[0] + 2, HOLE[1] + 3, 1))
elif SH == "b_scan":   # day EO camera sweeps a tree line looking for positions
    shot_len(120); c.data.lens = 70; key(c, 1, (-60, -120, 70)); key(c, 120, (20, -125, 70)); key(tg, 1, (-60, 48, 0)); key(tg, 120, (20, 50, 0))
elif SH == "b_hunt_ir":   # thermal digital zoom toward the hole: something strange
    shot_len(110); c.data.lens = 40; key(c, 1, (HOLE[0] + 10, HOLE[1] - 40, 70)); key(c, 110, (HOLE[0] + 3, HOLE[1] - 14, 30)); key(tg, 1, (HOLE[0], HOLE[1], 0.7)); key(tg, 110, (HOLE[0], HOLE[1], 0.7))
elif SH == "b_stepout_ir":   # a man climbs out, empty hands, then raises them
    shot_len(150); person("wtw_handsup", (HOLE[0] + 0.3, HOLE[1] - 1.7, 0.75), math.radians(-90), name="p1")
    c.data.lens = 70; key(c, 1, (HOLE[0] + 3, HOLE[1] - 13, 15)); key(c, 150, (HOLE[0] + 2, HOLE[1] - 10, 12)); key(tg, 1, (HOLE[0], HOLE[1] + 0.5, 0.5)); key(tg, 150, (HOLE[0], HOLE[1] - 0.5, 0.8))
elif SH == "b_paper_eo":   # day EO zoom: the paper, the word
    shot_len(100); _, tgt, _, pp = person("wtw_helpnote", (HOLE[0], HOLE[1] + 2.0, 0.75), math.radians(-90), name="p1", paper=True, body=False)
    c.data.lens = 1100; key(c, 1, (HOLE[0] + 4, HOLE[1] - 22, 20)); key(c, 100, (HOLE[0] + 3.6, HOLE[1] - 21, 19.5)); cc = tg.constraints.new("COPY_LOCATION"); cc.target = pp
elif SH == "b_second_ir":   # the second man crawls out, hands up; the first stands with the note
    shot_len(150); person("wtw_helpnote", (HOLE[0] - 1.6, HOLE[1] - 2.6, 0.75), math.radians(-90), name="p1", paper=True)
    person("wtw_handsup", (HOLE[0] + 0.6, HOLE[1] - 1.6, 0.75), math.radians(-95), name="p2", start=40)
    c.data.lens = 45; key(c, 1, (HOLE[0] - 10, HOLE[1] - 16, 24)); key(c, 150, (HOLE[0] - 7, HOLE[1] - 14, 22)); key(tg, 1, (HOLE[0] - 0.5, HOLE[1] - 1, 0.8)); key(tg, 150, (HOLE[0], HOLE[1] - 1, 0.8))
elif SH == "b_four":   # day EO: four men, hands up
    shot_len(120)
    for i, (dx, dy) in enumerate(((-2.2, -2.5), (-0.6, -3.0), (0.9, -2.6), (2.4, -3.1))):
        person("wtw_handsup", (HOLE[0] + dx, HOLE[1] + dy, 0.75), math.radians(-90 + random.uniform(-15, 15)), start=1 + i * 6, name=f"p{i}")
    c.data.lens = 85; key(c, 1, (HOLE[0] + 4, HOLE[1] - 26, 22)); key(c, 120, (HOLE[0] + 3, HOLE[1] - 23, 20)); key(tg, 1, (HOLE[0], HOLE[1] - 2.8, 1.0)); key(tg, 120, (HOLE[0], HOLE[1] - 2.8, 1.0))
elif SH in ("b_lead", "b_walk_top", "b_orbit"):   # the walk: drone ahead at head height, four men follow
    shot_len(150); x0 = HOLE[0] - 6; travel = 0.8 * NEED / 30   # drone keeps pace with tired men (~0.8 m/s) toward -x
    d = drone((x0, HOLE[1] - 4, 3.2), 1.3)
    key(d, 1, (x0, HOLE[1] - 4, 3.2)); key(d, 150, (x0 - travel, HOLE[1] - 4, 3.4))
    for i in range(4): person("wtw_trudge", (x0 + 3 + i * 1.9, HOLE[1] - 4 + random.uniform(-0.3, 0.3), 0.75), 0.0, start=1 + i * 7, name=f"p{i}")
    if SH == "b_lead":
        c.data.lens = 40; key(c, 1, (x0 - 4.5, HOLE[1] - 5.2, 2.2)); key(c, 150, (x0 - 4.5 - travel, HOLE[1] - 5.0, 2.3)); key(tg, 1, (x0 + 1.5, HOLE[1] - 4, 2.3)); key(tg, 150, (x0 + 1.5 - travel, HOLE[1] - 4, 2.3)); dof(c, d, fstop=4)
    elif SH == "b_walk_top":
        c.data.lens = 35; key(c, 1, (x0 + 3, HOLE[1] - 6, 20)); key(c, 150, (x0 + 3 - travel, HOLE[1] - 5.5, 19)); key(tg, 1, (x0 + 3, HOLE[1] - 4, 0)); key(tg, 150, (x0 + 3 - travel, HOLE[1] - 4, 0))
    else:
        c.data.lens = 35; key(c, 1, (x0 + 13, HOLE[1] - 7, 2.0)); key(c, 150, (x0 + 11 - travel, HOLE[1] - 1.5, 2.4)); key(tg, 1, (x0 + 1, HOLE[1] - 4, 1.6)); key(tg, 150, (x0 - travel, HOLE[1] - 4, 2.0))
        sun = [o for o in bpy.data.objects if o.type == "LIGHT"][0]; sun.rotation_euler = (math.radians(82), 0, math.radians(-90)); sun.data.energy = 5.0; sun.data.color = (1.0, 0.72, 0.45)
elif SH == "b_other":   # another drone comes in low over the tree line
    shot_len(110); d = drone((40, 50, 14), 1.6); key(d, 1, (60, 52, 16)); key(d, 110, (22, 20, 9))
    c.data.lens = 45; key(c, 1, (HOLE[0] - 4, HOLE[1] - 8, 1.7)); key(c, 110, (HOLE[0] - 4.2, HOLE[1] - 8.3, 1.6)); c.constraints[0].target = d; dof(c, d, fstop=5.6)
elif SH == "b_kneel_ir":   # at the Ukrainian line: one drops to his knees
    shot_len(150); person("wtw_kneel", (-30, -40, 0.75), math.radians(180), name="p1")
    c.data.lens = 60; key(c, 1, (-36, -52, 18)); key(c, 150, (-34, -50, 14)); key(tg, 1, (-31, -40, 0.8)); key(tg, 150, (-32, -40, 0.6))
elif SH == "b_paper_snow":   # the end: the note lies on the snow, wind lifts it, low sun
    shot_len(150); pp = paper_sheet("lay"); pp.location = (HOLE[0] - 3, HOLE[1] - 6, 0.82); pp.rotation_euler = (0, 0, 0.4)
    key(pp, 1, (HOLE[0] - 3, HOLE[1] - 6, 0.82), (0, 0, 0.4)); key(pp, 80, (HOLE[0] - 3, HOLE[1] - 6, 0.82), (0, 0, 0.4)); key(pp, 150, (HOLE[0] - 4.8, HOLE[1] - 5.4, 1.6), (0.5, -0.7, 0.9))
    sun = [o for o in bpy.data.objects if o.type == "LIGHT"][0]; sun.rotation_euler = (math.radians(82), 0, math.radians(60)); sun.data.energy = 4.0; sun.data.color = (1.0, 0.75, 0.5)
    c.data.lens = 50; key(c, 1, (HOLE[0] - 1.6, HOLE[1] - 7.4, 1.0)); key(c, 150, (HOLE[0] - 2.0, HOLE[1] - 7.6, 1.15)); c.constraints[0].target = pp; dof(c, pp, fstop=2.0)
elif SH == "b_fpv":   # FPV-style dive: fast and low over the snow toward the tree line
    shot_len(90); c.data.lens = 18; key(c, 1, (-20, -40, 22)); key(c, 45, (-4, -8, 6)); key(c, 90, (8, 30, 3.0)); key(tg, 1, (-2, 0, 0)); key(tg, 45, (6, 30, 1)); key(tg, 90, (12, 60, 4))
    c.rotation_mode = "XYZ"; tc = c.constraints[0]; tc.up_axis = "UP_Y"
elif SH == "b_inside":   # from the bottom of the hole: earth walls, a log roof, grey sky... and a drone crossing it
    shot_len(100); hx, hy = HOLE; z0 = gz(hx, hy)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(hx, hy, z0)); cut = bpy.context.object; cut.scale = (2.6, 2.2, 3); cut.hide_render = True
    bo = bpy.data.objects["ground"].modifiers.new("cut", "BOOLEAN"); bo.object = cut; bo.operation = "DIFFERENCE"; bo.solver = "EXACT"
    for o in bpy.data.objects:
        if o.name.startswith("dug"): o.hide_render = True
        if o.parent and o.parent.name.startswith("dug"): o.hide_render = True
    E = mat("earthwall", (0.11, 0.085, 0.065), 0.95); Lg = LOG
    for (lx, ly, sx, sy) in ((0, 1.25, 3.0, 0.4), (0, -1.25, 3.0, 0.4), (1.45, 0, 0.4, 2.9), (-1.45, 0, 0.4, 2.9)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(hx + lx, hy + ly, z0 - 1.0)); o = bpy.context.object; o.scale = (sx, sy, 2.2); o.data.materials.append(E)
        o.modifiers.new("d", "DISPLACE").texture = bpy.data.textures.new("ew", "CLOUDS"); o.modifiers[0].strength = 0.12; o.modifiers.new("s", "SUBSURF").levels = 3; o.modifiers.move(1, 0)
    for k in range(5):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=2.8, location=(hx - 1.2 + k * 0.25, hy, z0 + 0.1), rotation=(math.pi / 2, 0, random.uniform(-0.05, 0.05))); bpy.context.object.data.materials.append(Lg)
    d = drone((hx + 12, hy - 8, 9), 2.2); key(d, 1, (hx + 9, hy + 7, 8)); key(d, 100, (hx - 7, hy - 6, 7.5))
    c.data.lens = 18; key(c, 1, (hx + 0.6, hy - 0.4, z0 - 1.6)); key(c, 100, (hx + 0.45, hy - 0.3, z0 - 1.3)); key(tg, 1, (hx + 1.0, hy + 0.4, z0 + 6)); key(tg, 100, (hx + 0.3, hy + 0.1, z0 + 6))
elif SH == "b_plate":   # top-down still for the 2D route/kill-zone maps (orthographic)
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "MAP_RANGE": n.inputs["From Max"].default_value = 1e6; n.inputs["From Min"].default_value = 1e5
    shot_len(1); c.data.type = "ORTHO"; c.data.ortho_scale = 260; c.constraints.clear(); c.location = (0, 0, 400); c.rotation_euler = (0, 0, 0)
smooth_keys()
# fit every camera / drone / prop move to the cut length in edit.py (mocap timing is untouched)
sys.path.insert(0, HERE)
try:
    from edit import EDIT
    need = {n: math.ceil((b - a) * 30) + 6 for a, b, src, n, x in EDIT if src == "b"}.get(SH)
except Exception: need = None
if need and N_F > 1:
    k_ = (need - 1) / (N_F - 1)
    for o in bpy.data.objects:
        ad = o.animation_data
        if ad and ad.action and not o.name.endswith("_src"):
            for fc in fcs(ad.action):
                for kp in fc.keyframe_points:
                    kp.co.x = 1 + (kp.co.x - 1) * k_; kp.handle_left.x = 1 + (kp.handle_left.x - 1) * k_; kp.handle_right.x = 1 + (kp.handle_right.x - 1) * k_
    S.frame_end = need
# ---------------- render ----------------
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = (4 if IR else A.spp); S.cycles.use_denoising = True
S.render.resolution_x, S.render.resolution_y = A.w, A.h; S.view_settings.view_transform = "AgX" if not IR else "Standard"
if not IR: S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = -0.35
S.cycles.max_bounces = 0 if IR else 4; os.makedirs(A.out, exist_ok=True)
if A.blend: bpy.ops.wm.save_as_mainfile(filepath=A.blend)
if A.frames or A.framelist:
    if A.framelist: FL = [int(v) for v in A.framelist.split(",") if v]
    else: a, b = (int(v) for v in A.frames.split("-")); FL = list(range(a, b + 1))
    S.render.use_motion_blur = A.blur > 0; S.render.motion_blur_shutter = max(A.blur, 0.01)
    for f in FL:
        S.frame_set(f); S.render.filepath = os.path.join(A.out, "f%04d.png" % f)
        if os.path.exists(S.render.filepath): continue
        bpy.ops.render.render(write_still=True)
