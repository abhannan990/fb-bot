"""3D cricket ground for the proof clip (Blender 5, run with: blender -b -P scene.py -- OUTDIR [still|clip])."""
import bpy, math, sys, os, random
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["/tmp/out", "still"]
OUT, MODE = args[0], (args[1] if len(args) > 1 else "still")
GLB = os.environ.get("UAL_GLB") or ("assets/3d/ual_standard.glb" if os.path.exists("assets/3d/ual_standard.glb") else "/tmp/a/Animation Library[Standard]/Godot/AnimationLibrary_Godot_Standard.glb")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, color, rough=0.6, emit=None, strength=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = strength
    return m

def link(m, a, b): m.node_tree.links.new(a, b)

# ---------- grass with mowing stripes ----------
def grass():
    m = bpy.data.materials.new("grass"); m.use_nodes = True; nt = m.node_tree; n = nt.nodes
    b = n["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.85
    tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); link(m, tc.outputs["Object"], sep.inputs[0])
    mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.25; link(m, sep.outputs["Y"], mul.inputs[0])
    sn = n.new("ShaderNodeMath"); sn.operation = "SINE"; link(m, mul.outputs[0], sn.inputs[0])
    ramp = n.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (0.05, 0.20, 0.04, 1); ramp.color_ramp.elements[1].position = 0.5
    ramp.color_ramp.elements[1].color = (0.08, 0.30, 0.06, 1)
    rng = n.new("ShaderNodeMapRange"); rng.inputs[1].default_value = -1; rng.inputs[2].default_value = 1
    link(m, sn.outputs[0], rng.inputs[0]); link(m, rng.outputs[0], ramp.inputs[0])
    noise = n.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 40
    mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 0.25
    link(m, ramp.outputs[0], mix.inputs[6]); link(m, noise.outputs["Color"], mix.inputs[7]); link(m, mix.outputs[2], b.inputs["Base Color"])
    return m

bpy.ops.mesh.primitive_circle_add(vertices=128, radius=75, fill_type="NGON"); g = bpy.context.object; g.data.materials.append(grass())

# pitch
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.01)); p = bpy.context.object; p.scale = (3.05, 22, 1)
pm = mat("pitch", (0.55, 0.45, 0.28), 0.9); p.data.materials.append(pm)
white = mat("white", (0.9, 0.9, 0.9), 0.5)
for y in (-10.06 + 1.22, 10.06 - 1.22):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y, 0.02)); c = bpy.context.object; c.scale = (3.66, 0.05, 1); c.data.materials.append(white)
for y in (-10.06, 10.06):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y, 0.02)); c = bpy.context.object; c.scale = (2.64, 0.05, 1); c.data.materials.append(white)

# stumps + bails
wood = mat("stump", (0.85, 0.78, 0.6), 0.4); bail = mat("bail", (0.9, 0.55, 0.15), 0.4)
STUMPS = {}
for end, y in (("far", 10.06), ("near", -10.06)):
    STUMPS[end] = []
    for x in (-0.11, 0, 0.11):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=0.71, location=(x, y, 0.355)); s = bpy.context.object
        s.data.materials.append(wood); STUMPS[end].append(s)
    for x in (-0.055, 0.055):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=0.11, location=(x, y, 0.72), rotation=(0, math.pi / 2, 0))
        bpy.context.object.data.materials.append(bail); STUMPS[end].append(bpy.context.object)

# rope + ad boards
bpy.ops.mesh.primitive_torus_add(major_radius=66, minor_radius=0.12, location=(0, 0, 0.12)); bpy.context.object.data.materials.append(white)
def adboard():
    m = bpy.data.materials.new("ads"); m.use_nodes = True; n = m.node_tree.nodes; b = n["Principled BSDF"]
    tc = n.new("ShaderNodeTexCoord"); grad = n.new("ShaderNodeTexGradient"); grad.gradient_type = "RADIAL"
    link(m, tc.outputs["Object"], grad.inputs[0])
    mul = n.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 24; link(m, grad.outputs[1], mul.inputs[0])
    fr = n.new("ShaderNodeMath"); fr.operation = "FRACT"; link(m, mul.outputs[0], fr.inputs[0])
    ramp = n.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    e = ramp.color_ramp.elements; e[0].color = (0.0, 0.35, 0.12, 1); e[1].position = 0.33; e[1].color = (0.8, 0.05, 0.08, 1)
    e3 = e.new(0.66); e3.color = (0.05, 0.2, 0.8, 1)
    link(m, fr.outputs[0], ramp.inputs[0]); link(m, ramp.outputs[0], b.inputs["Base Color"])
    link(m, ramp.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 2.5
    return m
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=76, depth=1.0, location=(0, 0, 0.5), end_fill_type="NOTHING")
bpy.context.object.data.materials.append(adboard())

# stands with crowd (voronoi random colour per cell)
def crowd():
    m = bpy.data.materials.new("crowd"); m.use_nodes = True; n = m.node_tree.nodes; b = n["Principled BSDF"]
    v = n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 260
    tc = n.new("ShaderNodeTexCoord"); link(m, tc.outputs["Object"], v.inputs[0])
    hsv = n.new("ShaderNodeHueSaturation"); hsv.inputs["Value"].default_value = 0.8; hsv.inputs["Saturation"].default_value = 0.8
    link(m, v.outputs["Color"], hsv.inputs["Color"])
    g = n.new("ShaderNodeMix"); g.data_type = "RGBA"; g.inputs["Factor"].default_value = 0.35
    g.inputs[7].default_value = (0.0, 0.35, 0.12, 1)
    link(m, hsv.outputs[0], g.inputs[6]); link(m, g.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 1
    link(m, g.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.6
    return m
cm = crowd(); dark = mat("concrete", (0.12, 0.12, 0.14), 0.8)
for i in range(10):
    r = 80 + i * 3.2; z = 1.2 + i * 1.8
    bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=r, depth=1.8, location=(0, 0, z), end_fill_type="NOTHING")
    o = bpy.context.object; o.data.materials.append(cm)
    bpy.ops.mesh.primitive_circle_add(vertices=160, radius=r + 3.2, fill_type="NOTHING", location=(0, 0, z + 0.9))
# roof ring
bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=112, depth=3, location=(0, 0, 21.5), end_fill_type="NOTHING"); bpy.context.object.data.materials.append(dark)

# floodlights
lamp = mat("lamp", (1, 1, 1), 0.2, (1, 0.97, 0.9), 40)
for a in (45, 135, 225, 315):
    x, y = 110 * math.cos(math.radians(a)), 110 * math.sin(math.radians(a))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.8, depth=55, location=(x, y, 27.5)); bpy.context.object.data.materials.append(dark)
    bpy.ops.mesh.primitive_plane_add(size=9, location=(x * 0.97, y * 0.97, 56))
    pl = bpy.context.object; pl.rotation_euler = (math.radians(60), 0, math.radians(a + 90)); pl.data.materials.append(lamp)
    bpy.ops.object.light_add(type="SPOT", location=(x * 0.95, y * 0.95, 55))
    L = bpy.context.object; L.data.energy = float(os.environ.get("FLOOD", "4e5")); L.data.spot_size = math.radians(70); L.data.shadow_soft_size = 3
    L.rotation_euler = (Vector((0, 0, 0)) - L.location).to_track_quat("-Z", "Y").to_euler()

# night sky
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.015, 0.035, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1

# ---------- characters ----------
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=GLB)
imported = [o for o in bpy.data.objects if o not in before]
arm = next(o for o in imported if o.type == "ARMATURE")

mesh = next(o for o in imported if o.type == "MESH" and o.name.startswith("Mannequin"))
arm.hide_render = True; mesh.hide_render = True; arm.location = (0, 300, -50)
for o in imported:
    if o.type == "MESH" and o is not mesh:
        bpy.data.objects.remove(o)
A = {a.name[:-4] if a.name.endswith("_Rig") else a.name: a for a in bpy.data.actions}
FPS = 25; sc.render.fps = FPS

def kit(color, name):
    m = mat(name, color, 0.55)
    return m

def player(name, loc, face_deg, color, helmet=False, bat=False, pads=False):
    r = arm.copy(); r.data = arm.data; r.name = name + "_rig"; bpy.context.collection.objects.link(r)
    m = mesh.copy(); m.data = mesh.data.copy(); m.name = name; bpy.context.collection.objects.link(m)
    m.hide_render = False; r.hide_render = False
    m.parent = r
    for md in m.modifiers:
        if md.type == "ARMATURE": md.object = r
    m.data.materials.clear(); m.data.materials.append(kit(color, name + "_kit"))
    r.location = loc; r.rotation_euler = (0, 0, math.radians(face_deg))
    r.animation_data_clear(); r.animation_data_create()
    if helmet:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(0, 0, 0)); h = bpy.context.object
        h.data.materials.append(mat(name + "_helmet", (0.03, 0.1, 0.35), 0.3))
        h.parent = r; h.parent_type = "BONE"; h.parent_bone = "DEF-head"; h.location = (0, 0.12, 0.02)
    if bat:
        bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.object; b.scale = (0.05, 0.85, 0.11)
        b.data.materials.append(mat(name + "_bat", (0.85, 0.72, 0.5), 0.5))
        b.parent = r; b.parent_type = "BONE"; b.parent_bone = "DEF-hand.R"; b.location = (0, 0.45, 0)
    return r

def nla(rig, steps):
    """steps: [(action, start_frame, end_frame, speed)] played one after another."""
    tr = rig.animation_data.nla_tracks.new()
    for act, f0, f1, speed in steps:
        a = A[act]
        st = tr.strips.new(act, int(f0), a)
        if act.endswith("Loop"): pass
        alen = a.frame_range[1] - a.frame_range[0]
        st.scale = 1 / speed
        want = f1 - f0; one = alen * st.scale
        st.repeat = max(1.0, want / one) if act.endswith("Loop") else 1.0
        st.blend_in = st.blend_out = 0
        st.extrapolation = "HOLD_FORWARD"
        try:
            if a.slots: st.action_slot = a.slots[0]
        except Exception as e:
            print("slot", e)

TEAM_BAT, TEAM_BOWL = (0.05, 0.25, 0.8), (0.02, 0.45, 0.15)
END = 200; sc.frame_start, sc.frame_end = 1, END

# batter (right-hander) at the far end facing the bowler (-Y); off side is -X
bat = player("batter", (0.35, 9.0, 0), 180, TEAM_BAT, helmet=True, bat=True)
nla(bat, [("Sword_Idle", 1, 96, 1.0), ("Sword_Attack", 96, 125, 1.4), ("Idle_Loop", 125, END, 1.0)])
ns = player("nonstriker", (-1.4, -11.2, 0), 180, TEAM_BAT, helmet=True, bat=True)
nla(ns, [("Idle_Loop", 1, END, 1.0)])
keeper = player("keeper", (0.2, 12.5, 0), 180, TEAM_BOWL, helmet=True)
nla(keeper, [("Crouch_Idle_Loop", 1, END, 1.0)])
ump = player("umpire", (0.9, -12.6, 0), 0, (0.85, 0.85, 0.8))
nla(ump, [("Idle_Loop", 1, END, 0.8)])
# bowler: run-up, then delivery
bowler = player("bowler", (0.5, -30, 0), 0, TEAM_BOWL)
nla(bowler, [("Sprint_Loop", 1, 84, 1.0), ("Spell_Simple_Shoot", 84, 110, 1.6), ("Jog_Fwd_Loop", 110, END, 0.8)])
bowler.keyframe_insert("location", frame=1)
bowler.location = (0.4, -11.0, 0); bowler.keyframe_insert("location", frame=86)
bowler.location = (0.6, -6.0, 0); bowler.keyframe_insert("location", frame=130)
# fielders
FIELD = [(-24, 2, 90), (22, 18, 200), (-30, 34, 150), (28, -20, 20), (-8, 40, 170), (35, 5, 120), (-40, -30, 40), (10, -45, 0)]
fielders = []
for i, (x, y, f) in enumerate(FIELD):
    fr = player(f"fielder{i}", (x, y, 0), f, TEAM_BOWL)
    nla(fr, [("Idle_Loop", 1, END, 0.9 + 0.05 * i)])
    fielders.append(fr)
# cover fielder chases the ball
chaser = player("cover", (-26, -2, 0), 120, TEAM_BOWL)
nla(chaser, [("Idle_Loop", 1, 106, 1.0), ("Sprint_Loop", 106, END, 1.0)])
chaser.keyframe_insert("location", frame=106)
chaser.location = (-55, -14, 0); chaser.keyframe_insert("location", frame=185)
chaser.rotation_euler = (0, 0, math.radians(110)); chaser.keyframe_insert("rotation_euler", frame=106)

# ---------- the ball ----------
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.072, location=(0.55, -10.4, 2.1)); ball = bpy.context.object
ball.data.materials.append(mat("ball", (0.9, 0.9, 0.85), 0.3, (1, 1, 1), 0.6))
def bk(f, x, y, z):
    ball.location = (x, y, z); ball.keyframe_insert("location", frame=f)
bk(1, 0.55, -10.4, 2.1); bk(92, 0.55, -10.4, 2.1)          # in the hand until release
bk(100, 0.45, 5.5, 0.05)                                  # pitches
bk(104, 0.4, 8.2, 0.55)                                   # meets the bat
# cover drive along the ground to the rope (off side = -X)
for k, (f, t) in enumerate([(112, 0.12), (125, 0.32), (140, 0.52), (158, 0.72), (176, 0.9), (190, 1.0)]):
    bk(f, 0.4 + (-62 - 0.4) * t, 8.2 + (-16 - 8.2) * t, 0.08)
bk(200, -63, -16.5, 0.08)
for fc in ball.animation_data.action.fcurves if hasattr(ball.animation_data.action, "fcurves") else []:
    for kp in fc.keyframe_points: kp.interpolation = "LINEAR"

# ---------- cameras ----------
def cam(name, loc, lens):
    c = bpy.data.cameras.new(name); c.lens = lens; o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o); o.location = loc; return o
tv = cam("tv_main", (0.6, -62, 13), 115)
tgt = bpy.data.objects.new("tv_target", None); bpy.context.collection.objects.link(tgt); tgt.location = (0, 1.5, 0.6)
con = tv.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
wide = cam("wide", (-6, 22, 5), 55)
con = wide.constraints.new("TRACK_TO"); con.target = ball; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
wide.keyframe_insert("location", frame=106); wide.location = (-34, 12, 4.5); wide.keyframe_insert("location", frame=200)
m1 = sc.timeline_markers.new("tv", frame=1); m1.camera = tv
m2 = sc.timeline_markers.new("wide", frame=108); m2.camera = wide
sc.camera = tv

# ---------- render ----------
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"; sc.cycles.samples = int(os.environ.get("SAMPLES", "16")); sc.cycles.use_denoising = True
try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
except Exception: pass
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.render.use_motion_blur = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy" if "AgX - Punchy" in [l for l in ["AgX - Punchy"]] else "None"
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90
if os.environ.get("QUICK"):
    sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = 640, 360; sc.render.use_motion_blur = False; sc.cycles.use_denoising = False
if MODE == "still":
    for f in (60, 104, 150):
        sc.frame_set(f); sc.render.filepath = f"{OUT}/still_{f}.jpg"; bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = f"{OUT}/f_"; bpy.ops.render.render(animation=True)
print("DONE")
