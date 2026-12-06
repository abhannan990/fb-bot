"""3D cricket ground for the proof clip (Blender 5, run with: blender -b -P scene.py -- OUTDIR [still|clip])."""
import bpy, math, sys, os, random
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["/tmp/out", "still"]
OUT, MODE = args[0], (args[1] if len(args) > 1 else "still")
GLB = os.environ.get("UAL_GLB", "/tmp/a/Animation Library[Standard]/Godot/AnimationLibrary_Godot_Standard.glb")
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
    v = n.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 900
    tc = n.new("ShaderNodeTexCoord"); link(m, tc.outputs["Object"], v.inputs[0])
    hsv = n.new("ShaderNodeHueSaturation"); hsv.inputs["Value"].default_value = 0.8; hsv.inputs["Saturation"].default_value = 0.8
    link(m, v.outputs["Color"], hsv.inputs["Color"])
    g = n.new("ShaderNodeMix"); g.data_type = "RGBA"; g.inputs["Factor"].default_value = 0.35
    g.inputs[7].default_value = (0.0, 0.35, 0.12, 1)
    link(m, hsv.outputs[0], g.inputs[6]); link(m, g.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 1
    return m
cm = crowd(); dark = mat("concrete", (0.12, 0.12, 0.14), 0.8)
for i in range(10):
    r = 80 + i * 3.2; z = 1.2 + i * 1.8
    bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=r, depth=1.8, location=(0, 0, z), end_fill_type="NOTHING")
    o = bpy.context.object; o.data.materials.append(cm)
    bpy.ops.mesh.primitive_circle_add(vertices=160, radius=r + 3.2, fill_type="NOTHING", location=(0, 0, z + 0.9))
# roof ring
bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=118, depth=0.6, location=(0, 0, 22)); bpy.context.object.data.materials.append(dark)
bpy.ops.mesh.primitive_cylinder_add(vertices=160, radius=104, depth=0.7, location=(0, 0, 21.8)); 
bpy.context.object.data.materials.append(mat("roofhole", (0.02, 0.02, 0.03)))

# floodlights
lamp = mat("lamp", (1, 1, 1), 0.2, (1, 0.97, 0.9), 40)
for a in (45, 135, 225, 315):
    x, y = 110 * math.cos(math.radians(a)), 110 * math.sin(math.radians(a))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.8, depth=55, location=(x, y, 27.5)); bpy.context.object.data.materials.append(dark)
    bpy.ops.mesh.primitive_plane_add(size=9, location=(x * 0.97, y * 0.97, 56))
    pl = bpy.context.object; pl.rotation_euler = (math.radians(60), 0, math.radians(a + 90)); pl.data.materials.append(lamp)
    bpy.ops.object.light_add(type="SPOT", location=(x * 0.95, y * 0.95, 55))
    L = bpy.context.object; L.data.energy = 9e6; L.data.spot_size = math.radians(70); L.data.shadow_soft_size = 3
    L.rotation_euler = (Vector((0, 0, 0)) - L.location).to_track_quat("-Z", "Y").to_euler()

# night sky
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.01, 0.015, 0.035, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1

# ---------- characters ----------
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=GLB)
imported = [o for o in bpy.data.objects if o not in before]
arm = next(o for o in imported if o.type == "ARMATURE")
print("ACTIONS:", sorted(a.name for a in bpy.data.actions))
print("BONES:", [b.name for b in arm.data.bones][:80])
print("OBJECTS:", [(o.name, o.type) for o in imported])
