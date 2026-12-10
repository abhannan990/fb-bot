# Blender script: host (CC-BY "Free Cartoon Game Man" by Canino3d, adapted) in a soft studio, Cycles.
# blender -b -P scene.py -- ASSET_DIR OUT.png close|full W H SAMPLES GPU|CPU
import bpy, sys, os, math, time
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]
D, OUT, SHOT, W, H, SPP, DEV = a[0], a[1], a[2], int(a[3]), int(a[4]), int(a[5]), a[6]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = SPP; cy.use_denoising = True
if DEV == 'GPU':
    pr = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        try:
            pr.compute_device_type = kind; pr.get_devices()
            if any(d.type == kind for d in pr.devices): break
        except Exception as e: print('no', kind, e)
    for d in pr.devices: d.use = d.type != 'CPU'
    cy.device = 'GPU'; print('devices', [(d.name, d.type, d.use) for d in pr.devices])
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = 'Standard'
bpy.ops.import_scene.gltf(filepath=os.path.join(D, 'man_game.glb'))
for o in [o for o in sc.objects if o.name.startswith('Icosphere')]: bpy.data.objects.remove(o)
objs = [o for o in sc.objects if o.type == 'MESH']; arm = next(o for o in sc.objects if o.type == 'ARMATURE')
# scale to 1.78 m, feet on floor
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
zmin, zmax = min(p.z for p in pts), max(p.z for p in pts); s = 1.78 / (zmax - zmin)
top = [o for o in sc.objects if o.parent is None]
for o in top: o.scale *= s
bpy.context.view_layer.update()
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
for o in top: o.location.z -= min(p.z for p in pts)
bpy.context.view_layer.update()
# textures: tan skin + beard, brown eyes, black hair, light-blue shirt; skin gets a little subsurface
MAPS = {'Std_Skin_Head': 'skin_head.jpg', 'Std_Skin_Body': 'skin_body.jpg', 'Std_Skin_Arm': 'skin_arm.jpg', 'Std_Skin_Leg': 'skin_leg.jpg',
        'Std_Eye_L': 'eye_L.png', 'Std_Cornea_L': 'eye_L.png', 'Std_Eye_R': 'eye_R.png', 'Std_Cornea_R': 'eye_R.png'}
TINT = {'Classic_Taper': (0.045, 0.045, 0.045, 1), 'lambert3SG': (0.5, 0.66, 0.9, 1)}   # linear
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt = m.node_tree; bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bsdf: continue
    link = next((l for l in nt.links if l.to_socket == bsdf.inputs['Base Color']), None)
    tex = link.from_node if link and link.from_node.type == 'TEX_IMAGE' else None
    key = next((k for k in MAPS if m.name.startswith(k)), None)
    if key and tex: tex.image = bpy.data.images.load(os.path.join(D, MAPS[key]))
    tk = next((k for k in TINT if m.name.startswith(k)), None)
    if tk and link:
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1
        nt.links.new(link.from_socket, mix.inputs[6]); mix.inputs[7].default_value = TINT[tk]; nt.links.new(mix.outputs[2], bsdf.inputs['Base Color'])
    if m.name.startswith('Std_Skin'):
        bsdf.inputs['Subsurface Weight'].default_value = 0.12; bsdf.inputs['Subsurface Radius'].default_value = (1.0, 0.45, 0.25)
        bsdf.inputs['Subsurface Scale'].default_value = 0.012
# swept-up quiff: lift the top-front of the hair mesh (world space, before posing)
import bmesh
for o in objs:
    if not any(ms.material and ms.material.name.startswith('Classic_Taper') and 'Scalp' not in ms.material.name for ms in o.material_slots): continue
    mw = o.matrix_world; inv = mw.inverted(); ws = [mw @ v.co for v in o.data.vertices]
    mn = Vector((min(p.x for p in ws), min(p.y for p in ws), min(p.z for p in ws))); mx = Vector((max(p.x for p in ws), max(p.y for p in ws), max(p.z for p in ws)))
    c = (mn + mx) / 2; sz = mx - mn
    def sm(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
    for v, p in zip(o.data.vertices, ws):
        u = (p.x - c.x) / (sz.x / 2); h = (p.z - mn.z) / sz.z; f = -(p.y - c.y) / (sz.y / 2)     # front = -Y
        k = sm(0.55, 1.0, h) * sm(-0.7, 0.5, f) * (1 - 0.35 * u * u); L = 0.034
        v.co = inv @ (p + Vector((0, -L * k * 0.35, L * k)))
    o.data.update(); print('quiff on', o.name)
# arms down (rotate upper arms about the front axis in armature space)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='POSE')
def rot_bone(name, axis, ang):
    pb = next((p for p in arm.pose.bones if p.name.startswith(name) and 'scaleCompensation' not in p.name and 'Twist' not in p.name), None)
    if not pb: print('no bone', name); return
    h = pb.head.copy(); R = Matrix.Rotation(ang, 4, axis)
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix; bpy.context.view_layer.update()
def aim_bone(name, d_world):
    pb = next((p for p in arm.pose.bones if p.name.startswith(name) and 'scaleCompensation' not in p.name and 'Twist' not in p.name), None)
    if not pb: print('no bone', name); return
    inv = arm.matrix_world.inverted().to_3x3(); d = (inv @ Vector(d_world)).normalized()
    cur = (pb.tail - pb.head).normalized(); R = cur.rotation_difference(d).to_matrix().to_4x4(); h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix; bpy.context.view_layer.update()
# character faces -Y; its left is +X. arms relaxed at the sides, elbows slightly bent forward
aim_bone('CC_Base_L_Upperarm', (0.22, 0.03, -1)); aim_bone('CC_Base_R_Upperarm', (-0.22, 0.03, -1))
aim_bone('CC_Base_L_Forearm', (0.1, -0.25, -1)); aim_bone('CC_Base_R_Forearm', (-0.1, -0.25, -1))
bpy.ops.object.mode_set(mode='OBJECT')
head = arm.matrix_world @ next(p for p in arm.pose.bones if p.name.startswith('CC_Base_Head')).head
print('head at', head)
# studio: warm cyclorama floor, big soft key, fill, rim
bpy.ops.mesh.primitive_plane_add(size=40); fl = bpy.context.active_object
fm = bpy.data.materials.new('floor'); fm.use_nodes = True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.93, 0.89, 0.83, 1)
fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8; fl.data.materials.append(fm)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1.0, 0.93, 0.84, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
def area(name, loc, energy, size, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    d = Vector((0, 0, 1.5)) - Vector(loc); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return o
area('key', (1.8, -2.6, 3.0), 260, 2.5, (1.0, 0.95, 0.88)); area('fill', (-2.5, -2.0, 1.8), 70, 3.0, (0.9, 0.95, 1.0)); area('rim', (-0.8, 2.5, 2.8), 260, 1.5)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
if SHOT == 'close':
    cam.data.lens = 70; cam.location = head + Vector((0.25, -1.25, 0.05)); tgt = head + Vector((0, 0, -0.05))
elif SHOT == 'side':
    cam.data.lens = 40; cam.location = Vector((4.2, 0, 1.15)); tgt = Vector((0, 0, 0.95))
else:
    cam.data.lens = 40; cam.location = Vector((0.5, -4.2, 1.15)); tgt = Vector((0, 0, 0.95))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.dof.use_dof = SHOT == 'close'; cam.data.dof.focus_distance = (head - cam.location).length; cam.data.dof.aperture_fstop = 2.8
sc.render.filepath = OUT; t0 = time.time(); bpy.ops.render.render(write_still=True); print('RENDER_S', round(time.time() - t0, 1))
