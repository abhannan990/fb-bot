"""Lab sample 2: "How soft must it be to get through?" A jelly ball dropped on spiked rollers at different softness.
python lab/sims/soft.py SOFT OUTDIR [frames] [res_pct] [samples] [only_frames]
SOFT 0..100. Renders PNG frames (Cycles CPU) into OUTDIR."""
import sys, math, os
import bpy, bmesh
from mathutils import Vector

soft = float(sys.argv[1]); out = sys.argv[2]
NF = int(sys.argv[3]) if len(sys.argv) > 3 else 110
RES = int(sys.argv[4]) if len(sys.argv) > 4 else 50
SPP = int(sys.argv[5]) if len(sys.argv) > 5 else 24
ONLY = [int(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
k = soft / 100.0

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, NF
sc.render.fps = 30


def mat(name, color, rough=0.4, metal=0.0, sss=0.0, coat=0.0, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Subsurface Weight'].default_value = sss
    b.inputs['Subsurface Radius'].default_value = (0.9, 0.3, 0.2)
    b.inputs['Subsurface Scale'].default_value = 0.25
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Transmission Weight'].default_value = trans
    return m


# --- ball: cloth with pressure (stable "soft body") ---
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.9, location=(0.05, 0, 3.4))
ball = bpy.context.object; ball.name = 'ball'
bpy.ops.object.shade_smooth()
ball.data.materials.append(mat('jelly', (0.95, 0.06, 0.05), rough=0.12, sss=0.6, coat=1.0))
RIGID = k == 0
if RIGID:
    sc.rigidbody_world is None and bpy.ops.rigidbody.world_add()
    sc.rigidbody_world.point_cache.frame_end = NF
    bpy.ops.rigidbody.object_add(); ball.rigid_body.collision_shape = 'SPHERE'; ball.rigid_body.restitution = 0.55; ball.rigid_body.mass = 1
    ball.rigid_body.friction = 0.6
cl = ball.modifiers.new('cloth', 'CLOTH'); s = cl.settings
s.quality = 10; s.mass = 0.25
stiff = 400 * (1 - k) ** 3 + 0.8             # 0% soft = stiff skin, 100% = floppy
s.tension_stiffness = s.compression_stiffness = s.shear_stiffness = stiff
s.bending_stiffness = 20 * (1 - k) ** 2 + 0.02
s.use_pressure = True
s.uniform_pressure_force = 40 * (1 - k) ** 2 + 0.15
s.use_pressure_volume = True; s.target_volume = 0.0
s.air_damping = 0.6
cl.collision_settings.distance_min = 0.012
cl.collision_settings.use_self_collision = k > 0.5
cl.collision_settings.self_distance_min = 0.01
cl.point_cache.frame_start, cl.point_cache.frame_end = 1, NF
if RIGID: ball.modifiers.remove(cl)
sub = ball.modifiers.new('sub', 'SUBSURF'); sub.levels = sub.render_levels = 1

# --- spiked rollers, axis along Y (towards camera) ---
steel = mat('steel', (0.62, 0.64, 0.68), rough=0.28, metal=1.0)
wood = mat('wood', (0.55, 0.32, 0.16), rough=0.55)
GAP = 0.5; RR = 0.95
for side in (-1, 1):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=RR, radius2=RR, depth=1.6)
    ncone = 14
    for i in range(ncone):
        a = 2 * math.pi * i / ncone + (math.pi / ncone if side > 0 else 0)
        for zoff in (-0.5, 0.0, 0.5):
            r = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.12, radius2=0.0, depth=0.32)
            vs = r['verts']
            # cone points along +Z; rotate to radial direction in XY plane... roller axis is Z here, rotate object later
            for v in vs:
                x, y, z = v.co
                # put cone tip outward along (cos a, sin a) in XY, at height zoff
                d = z + RR + 0.12
                px = x * math.cos(a + math.pi / 2) * 0 + 0
                v.co = Vector((math.cos(a) * d - math.sin(a) * x, math.sin(a) * d + math.cos(a) * x, y + zoff))
    me = bpy.data.meshes.new(f'roller{side}'); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(f'roller{side}', me); sc.collection.objects.link(ob)
    ob.location = (side * (RR + GAP / 2), 0, 1.0)
    ob.rotation_euler = (math.pi / 2, 0, 0)
    ob.data.materials.append(steel)
    for p in ob.data.polygons: p.use_smooth = False
    ob.modifiers.new('col', 'COLLISION'); ob.collision.thickness_outer = 0.02; ob.collision.cloth_friction = 8
    if RIGID:
        bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        bpy.ops.rigidbody.object_add(); ob.rigid_body.type = 'PASSIVE'; ob.rigid_body.kinematic = True; ob.rigid_body.collision_shape = 'MESH'; ob.rigid_body.restitution = 0.6
    # rotate inward: left roller clockwise as seen from camera (-Y) pulls ball down through the gap
    spin = 2 * math.pi * 0.3          # rad per second
    ob.keyframe_insert('rotation_euler', index=1, frame=1)
    ob.rotation_euler[1] = (-side) * spin * NF / 30
    ob.keyframe_insert('rotation_euler', index=1, frame=NF)
    for fc in ob.animation_data.action.fcurves if hasattr(ob.animation_data.action, 'fcurves') else []:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    # axle cap
    bpy.ops.mesh.primitive_cylinder_add(radius=0.22, depth=1.75, location=(side * (RR + GAP / 2), 0, 1.0), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(wood)

# make linear interpolation (Blender 5 layered actions)
for ob in bpy.data.objects:
    ad = ob.animation_data
    if ad and ad.action:
        try:
            for lay in ad.action.layers:
                for strip in lay.strips:
                    for cb in strip.channelbags:
                        for fc in cb.fcurves:
                            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        except Exception as e:
            print('interp', e)

# invisible side walls keep a stiff ball bouncing above the rollers
for side in (-1, 1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(side * 2.6, 0, 3), scale=(0.1, 2, 6))
    wv = bpy.context.object; wv.hide_render = True; wv.modifiers.new('col', 'COLLISION')
    if RIGID: bpy.ops.rigidbody.object_add(); wv.rigid_body.type = 'PASSIVE'
# --- catch tray + backdrop ---
bpy.ops.mesh.primitive_cylinder_add(radius=1.5, depth=0.25, location=(0, 0, -2.3))
tray = bpy.context.object; tray.data.materials.append(wood)
tray.modifiers.new('col', 'COLLISION')
if RIGID: bpy.ops.rigidbody.object_add(); tray.rigid_body.type = 'PASSIVE'
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -2.43))
floor = bpy.context.object; floor.data.materials.append(mat('floor', (0.35, 0.5, 0.85), rough=0.8))
floor.modifiers.new('col', 'COLLISION')
if RIGID: bpy.ops.rigidbody.object_add(); floor.rigid_body.type = 'PASSIVE'
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 6, 5), rotation=(math.pi / 2, 0, 0))
bpy.context.object.data.materials.append(mat('wall', (0.16, 0.34, 0.85), rough=0.9))

# --- lights + camera ---
bpy.ops.object.light_add(type='AREA', location=(-3.5, -5, 6)); L = bpy.context.object
L.data.energy = 1400; L.data.size = 4; L.rotation_euler = (math.radians(50), 0, math.radians(-35))
bpy.ops.object.light_add(type='AREA', location=(4, 2, 4)); L2 = bpy.context.object
L2.data.energy = 600; L2.data.size = 3; L2.rotation_euler = (math.radians(-60), math.radians(40), 0)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.5, 0.6, 0.8, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.25
bpy.ops.object.camera_add(location=(0, -10.5, 0.7), rotation=(math.radians(90), 0, 0))
cam = bpy.context.object; sc.camera = cam; cam.data.lens = 40
cam.keyframe_insert('location', frame=1); cam.location = (0, -9.2, 0.5); cam.keyframe_insert('location', frame=NF)

r = sc.render
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, RES
r.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'

os.makedirs(out, exist_ok=True)
# bake cloth by stepping frames
for f in range(1, NF + 1):
    sc.frame_set(f)
# log ball centre per frame for timing
import json
dg = bpy.context.evaluated_depsgraph_get()
track = []
for f in range(1, NF + 1):
    sc.frame_set(f); e = ball.evaluated_get(bpy.context.evaluated_depsgraph_get())
    zs = [(e.matrix_world @ v.co).z for v in e.data.vertices]; track.append((f, round(sum(zs) / len(zs), 3), round(min(zs), 3)))
json.dump(track, open(os.path.join(out, 'track.json'), 'w'))
print('track', track[::10])
for f in (ONLY or range(1, NF + 1)):
    sc.frame_set(f); r.filepath = os.path.join(out, f'f_{f:04d}.png')
    bpy.ops.render.render(write_still=True)
print('rendered')
