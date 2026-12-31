"""The living room "three weeks ago" (Blender Cycles still, wide so the editor can push in). python3 longday/sofa.py OUT.png [samples]
Models: Poly Haven CC0 (sofa_02, WoodenTable_01, wooden_bookshelf_worn, ceramic_vase_03, modern_arm_chair_01, desk_lamp_arm_01)."""
import bpy, sys, math, os
OUT, SPP = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 64
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'story4/assets/polyhaven/model')
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def mat(n, c, r=.6, e=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r
    if e: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e
    return m
def box(l, s, m, bev=.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=l); o = bpy.context.object; o.scale = s; o.data.materials.append(m); bpy.ops.object.transform_apply(scale=True)
    if bev: k = o.modifiers.new('b', 'BEVEL'); k.width = bev; k.segments = 3
    return o
def model(n, l, rz=0, s=1):
    d = f'{P}/{n}'; f = [x for x in os.listdir(d) if x.endswith(('.gltf', '.glb'))][0]; a = set(S.objects); bpy.ops.import_scene.gltf(filepath=f'{d}/{f}'); N = [o for o in S.objects if o not in a]
    e = bpy.data.objects.new(n, None); S.collection.objects.link(e)
    for o in N:
        if o.parent is None: o.parent = e
    e.location = l; e.rotation_euler = (0, 0, math.radians(rz)); e.scale = (s,) * 3; return e
wall = mat('wall', (.30, .42, .40), .9); wood = mat('floor', (.26, .13, .06), .35); white = mat('white', (.8, .78, .72), .5)
box((0, 0, -.05), (9, 8, .1), wood, 0); box((0, 1.0, 1.5), (9, .1, 3.2), wall, 0); box((0, .93, .07), (9, .04, .14), white)
for i in range(-20, 21): box((i * .22, -1.5, .001), (.006, 5, .004), mat('gap', (.05, .03, .02)), 0)
box((0, -.75, .012), (3.2, 2.0, .02), mat('rug', (.62, .30, .16), 1), .01)
model('Sofa_01', (0, .35, 0), 0); model('WoodenTable_01', (0, -1.0, 0), 0, .55); model('modern_arm_chair_01', (-2.1, .1, 0), 40, 1)
box((-.38, .15, .52), (.42, .13, .40), mat('cush', (.95, .55, .10), .95), .06).rotation_euler = (-.25, .12, .05)
# phone left on the seat, screen on
ph = box((.36, -.02, .475), (.085, .17, .010), mat('ph', (.02, .02, .02), .2), .004); ph.rotation_euler = (0, 0, .35); s2 = box((.36, -.02, .482), (.076, .155, .003), mat('scr', (.35, .65, 1), .3, 6), 0); s2.rotation_euler = (0, 0, .35)
# picture frames
for x, w, h, c in ((-.75, .55, .7, (.75, .35, .2)), (0, .8, .55, (.2, .35, .5)), (.8, .5, .65, (.8, .6, .25))): box((x, .93, 1.75), (w, .04, h), mat('fr', (.06, .04, .03), .4), .01); box((x, .905, 1.75), (w - .08, .02, h - .08), white, 0); box((x, .893, 1.75), (w - .26, .01, h - .26), mat('art', c), 0)
# floor lamp
box((1.75, .55, .8), (.03, .03, 1.6), mat('pole', (.05, .05, .05), .3)); bpy.ops.mesh.primitive_cone_add(radius1=.26, radius2=.17, depth=.34, location=(1.75, .55, 1.72), vertices=48, end_fill_type='NOTHING'); bpy.context.object.data.materials.append(mat('shade', (1, .72, .40), .8, 2.6)); bpy.ops.object.shade_smooth()
def light(k, l, e, c, sz, aim=None):
    L = bpy.data.lights.new('l', k); L.energy = e; L.color = c; o = bpy.data.objects.new('l', L); S.collection.objects.link(o); o.location = l
    if k == 'AREA': L.size = sz
    else: L.shadow_soft_size = sz
    if aim: import mathutils as m; o.rotation_euler = (m.Vector(aim) - m.Vector(l)).to_track_quat('-Z', 'Y').to_euler()
light('POINT', (1.75, .55, 1.62), 75, (1, .68, .36), .12); light('AREA', (-4, -3, 2.6), 170, (.62, .78, 1), 1.8, (0, 0, .6)); light('AREA', (2.5, -3.5, 2.8), 90, (1, .85, .65), 2, (0, .3, .5))
c = bpy.data.cameras.new('c'); c.lens = 34; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); co.location = (.25, -3.7, 1.25); co.rotation_euler = (math.radians(86), 0, math.radians(2)); S.camera = co
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.12, .14, .18, 1); S.world = w
S.render.engine = 'CYCLES'; S.cycles.samples = SPP; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = (2560, 1440) if SPP > 20 else (960, 540); S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.view_settings.exposure = .5
S.render.filepath = OUT; bpy.ops.render.render(write_still=True)
