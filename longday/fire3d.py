"""3D still: a ring of stones with logs and embers at night, lit from inside (flames are painted on top by fire_comp.py). python3 longday/fire3d.py OUT.png [scale%] [samples]"""
import bpy, sys, math, random, mathutils as mu
OUT = sys.argv[1]; PC = int(sys.argv[2]) if len(sys.argv) > 2 else 100; SM = int(sys.argv[3]) if len(sys.argv) > 3 else 64
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; R = random.Random(7); V = mu.Vector
def mat(n, c0, c1, scale=6, r=.9, bump=.6, e=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = r
    tc = T.nodes.new('ShaderNodeTexCoord'); nt = T.nodes.new('ShaderNodeTexNoise'); nt.inputs['Scale'].default_value = scale; nt.inputs['Detail'].default_value = 12; nt.inputs['Roughness'].default_value = .68; T.links.new(tc.outputs['Object'], nt.inputs['Vector'])
    cr = T.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[1].position = .7; cr.color_ramp.elements[0].color = (*c0, 1); cr.color_ramp.elements[1].color = (*c1, 1); T.links.new(nt.outputs['Fac'], cr.inputs['Fac']); T.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    bp = T.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .05; T.links.new(nt.outputs['Fac'], bp.inputs['Height']); T.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if e: cr2 = T.nodes.new('ShaderNodeValToRGB'); cr2.color_ramp.elements[0].position = .45; cr2.color_ramp.elements[1].position = .62; cr2.color_ramp.elements[0].color = (0, 0, 0, 1); cr2.color_ramp.elements[1].color = (1, .22, .02, 1); T.links.new(nt.outputs['Fac'], cr2.inputs['Fac']); T.links.new(cr2.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = e
    return m
stone = [mat(f's{i}', c, d, 3.2) for i, (c, d) in enumerate((((.16, .15, .14), (.42, .40, .37)), ((.20, .17, .13), (.48, .42, .34)), ((.12, .12, .13), (.34, .34, .35))))]
dirt = mat('dirt', (.035, .024, .015), (.16, .115, .072), 9, 1, 1.); bark = mat('bark', (.012, .008, .006), (.10, .062, .036), 7, .95, 1.); ember = mat('ember', (.01, .008, .007), (.05, .02, .01), 5, .9, 1., 3.5)
def disp(o, s, sz, lv=4):
    o.modifiers.new('sub', 'SUBSURF').levels = lv; o.modifiers['sub'].render_levels = lv; t = bpy.data.textures.new(o.name, 'CLOUDS'); t.noise_scale = sz; t.noise_depth = 4; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = s; d.texture_coords = 'GLOBAL'
    for p in o.data.polygons: p.use_smooth = True
bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=16); g = bpy.context.object; g.data.materials.append(dirt); disp(g, .10, .35, 2)
n = 15
for i in range(n):
    a = 2 * math.pi * i / n + R.uniform(-.05, .05); r = 1.32 + R.uniform(-.05, .05); bpy.ops.mesh.primitive_cube_add(size=1, location=(math.cos(a) * r, math.sin(a) * r, .17)); o = bpy.context.object; o.scale = (R.uniform(.34, .46), R.uniform(.46, .58), R.uniform(.38, .52)); o.rotation_euler = (R.uniform(-.2, .2), R.uniform(-.2, .2), a + R.uniform(-.3, .3)); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(stone[i % 3]); disp(o, .30, .42)
def log(a, b, r, m):
    a, b = V(a), V(b); d = b - a; bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=d.length, location=(a + b) / 2); o = bpy.context.object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.subdivide(number_cuts=6); bpy.ops.object.mode_set(mode='OBJECT'); disp(o, .05, .12, 1)
for i in range(7):
    a = 2 * math.pi * i / 7 + .3; log((math.cos(a) * .82, math.sin(a) * .82, .06), (math.cos(a + .5) * .08, math.sin(a + .5) * .08, .78 + .06 * (i % 3)), .075, bark if i % 3 else ember)
for i in range(60):
    a, r = R.uniform(0, 6.3), .8 * math.sqrt(R.random()); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=R.uniform(.04, .09), location=(math.cos(a) * r, math.sin(a) * r, .07)); o = bpy.context.object; o.data.materials.append(ember); disp(o, .05, .08, 1)
def light(p, e, c, s):
    l = bpy.data.lights.new('l', 'POINT'); l.energy = e; l.color = c; l.shadow_soft_size = s; o = bpy.data.objects.new('l', l); o.location = p; S.collection.objects.link(o)
light((0, 0, .75), 260, (1, .42, .12), .28); light((.1, -.1, .25), 60, (1, .3, .06), .2); light((-5, 6, 5), 160, (.35, .5, 1), 1.5)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .015, .03, 1)
c = bpy.data.cameras.new('c'); c.lens = 40; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); co.location = (0, -5.0, 1.95); co.rotation_euler = (V((0, 0, .62)) - co.location).to_track_quat('-Z', 'Y').to_euler(); S.camera = co
S.render.engine = 'CYCLES'; S.cycles.samples = SM; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1920, 1080, PC; S.view_settings.view_transform = 'AgX'; S.view_settings.exposure = .4; S.render.filepath = OUT; bpy.ops.render.render(write_still=True)
