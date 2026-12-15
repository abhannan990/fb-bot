import bpy, bmesh, math, os, sys, mathutils
from mathutils import Vector
A = dict(a.split('=') for a in sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else {}
GLB = A.get('glb', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../previews/mh/kid_boy.glb'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name == 'Icosphere': bpy.data.objects.remove(o)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.shape_keys and any(m.name.endswith('.body') for m in o.data.materials)][0]
def by(s): return [o for o in bpy.data.objects if o.type == 'MESH' and s in o.name]
# ---------- materials ----------
def bsdf(m):
    m.use_nodes = True
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
for m in body.data.materials:
    p = bsdf(m)
    p.inputs['Subsurface Weight'].default_value = float(A.get('sss', 0.12))
    p.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.18)
    p.inputs['Subsurface Scale'].default_value = 0.003
    p.inputs['Roughness'].default_value = 0.48
    p.inputs['Specular IOR Level'].default_value = 0.45
    p.inputs['Coat Weight'].default_value = 0.05
    nt = m.node_tree   # micro pores
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900; nz.inputs['Detail'].default_value = 4
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08; bp.inputs['Distance'].default_value = 0.0004
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
for o in by('short0') + by('eyebrow') + by('eyelash'):
    for m in o.data.materials:
        p = bsdf(m); p.inputs['Roughness'].default_value = 0.45
        if 'short0' in o.name:
            p.inputs['Coat Weight'].default_value = 0.0; p.inputs['Specular IOR Level'].default_value = 0.12
            p.inputs['Sheen Weight'].default_value = 0.0
        m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
# hair/brows/lashes: use the texture alpha (soft strands, real hairline)
for o in by('short0') + by('eyebrow') + by('eyelash') + by('ponytail') + by('bob0') + by('braid'):
    for m in o.data.materials:
        nt = m.node_tree; p = bsdf(m); img = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None)
        if img and not p.inputs['Alpha'].is_linked: nt.links.new(img.outputs['Alpha'], p.inputs['Alpha'])
        if 'eyebrow' in o.name or 'eyelash' in o.name:
            if img: mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; nt.links.new(img.outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = (0.25, 0.16, 0.1, 1); nt.links.new(mx.outputs['Result'], p.inputs['Base Color'])
        elif img:
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
            nt.links.new(img.outputs['Color'], mx.inputs['A']); mx.inputs['B'].default_value = tuple(float(x) for x in A.get('hc', '0.22,0.15,0.11').split(',')) + (1,); nt.links.new(mx.outputs['Result'], p.inputs['Base Color'])
            p.inputs['Roughness'].default_value = 0.7
# own eyes (the exported eye mesh has no texture): sclera + textured iris cap with a glossy coat, on the Head bone
EYES = []
for o in by('high-poly'):
    o.hide_render = True; mw = o.matrix_world
    for side in (1, -1):
        vs = [mw @ v.co for v in o.data.vertices if (mw @ v.co).x * side > 0]
        if not vs: continue
        mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs))); mx = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        c = (mn + mx) / 2 + Vector((0, float(A.get('eback', 0.0015)), 0)); R = (mx.z - mn.z) / 2 * float(A.get('escale', 0.93))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=R, location=c); sl = bpy.context.object; sl.name = 'sclera'
        ms = bpy.data.materials.new('sclera'); ms.use_nodes = True; p = ms.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = (0.78, 0.72, 0.68, 1); p.inputs['Roughness'].default_value = 0.08; p.inputs['Subsurface Weight'].default_value = 0.2; p.inputs['Coat Weight'].default_value = 1
        sl.data.materials.append(ms); bpy.ops.object.shade_smooth()
        # iris cap: front part of a slightly bigger sphere, planar UV from the front
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=48, radius=R * 1.012, location=c); ir = bpy.context.object; ir.name = 'iris'
        bm = bmesh.from_edit_mesh(ir.data) if False else bmesh.new(); bm.from_mesh(ir.data)
        rad = R * float(A.get('irad', 0.52))
        for v in list(bm.verts):
            if v.co.y > -R * 0.55: bm.verts.remove(v)
        uv = bm.loops.layers.uv.verify()
        for f in bm.faces:
            for l in f.loops: l[uv].uv = (0.5 + l.vert.co.x / (2 * rad), 0.5 + l.vert.co.z / (2 * rad))
        bm.to_mesh(ir.data); bm.free()
        mi = bpy.data.materials.new('iris'); mi.use_nodes = True; nt = mi.node_tree; p = nt.nodes['Principled BSDF']
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'iris.png')); t.extension = 'CLIP'
        nt.links.new(t.outputs['Color'], p.inputs['Base Color']); nt.links.new(t.outputs['Alpha'], p.inputs['Alpha'])
        p.inputs['Roughness'].default_value = 0.35; p.inputs['Coat Weight'].default_value = 1; p.inputs['Coat Roughness'].default_value = 0.0
        ir.data.materials.append(mi); bpy.ops.object.shade_smooth()
        EYES += [sl, ir]
for o in by('teeth'):
    for m in o.data.materials:
        p = bsdf(m); p.inputs['Roughness'].default_value = 0.3; p.inputs['Subsurface Weight'].default_value = 0.3; p.inputs['Subsurface Scale'].default_value = 0.002
        p.inputs['Coat Weight'].default_value = 0.4
# ---------- teeth follow the jaw (lower row) ----------
def jaw_teeth(o):
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    seen = set(); isl = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; cur = []; seen.add(v.index)
        while st:
            x = st.pop(); cur.append(x.index)
            for e in x.link_edges:
                w = e.other_vert(x)
                if w.index not in seen: seen.add(w.index); st.append(w)
        isl.append(cur)
    cz = [sum(bm.verts[i].co.z for i in c) / len(c) for c in isl]   # glTF import: Z up in Blender
    split = (min(cz) + max(cz)) / 2 - float(A.get('tsp', 0.001))
    co = [v.co.copy() for v in bm.verts]; bm.free()
    if not me.shape_keys: o.shape_key_add(name='Basis')
    k = o.shape_key_add(name='jawOpen')
    dy = float(A.get('tdrop', 0.016)); up = float(A.get('tup', 0.006))
    for c, z in zip(isl, cz):
        for i in c:
            if z < split: k.data[i].co = co[i] + Vector((0, -0.002, -dy))
            else: k.data[i].co = co[i] + Vector((0, 0, -up))
    return k
TK = [jaw_teeth(o) for o in by('teeth')]
for o in by('tongue'):
    if not o.data.shape_keys: o.shape_key_add(name='Basis')
    k = o.shape_key_add(name='jawOpen'); dy = float(A.get('tdrop', 0.016)) * 0.9
    for i, v in enumerate(o.data.vertices): k.data[i].co = v.co + Vector((0, 0.004, -dy))
    TK.append(k)
# ---------- pose: arms down, relaxed ----------
pb = arm.pose.bones
for s, sg in (('Left', 1), ('Right', -1)):
    b = pb[s + 'Arm']; b.rotation_mode = 'XYZ'
sc.frame_start = 1; FPS = 30; sc.render.fps = FPS
DUR = float(A.get('dur', 5)); sc.frame_end = int(DUR * FPS)
KB = body.data.shape_keys.key_blocks
for kb in KB[1:]: kb.value = 0.0
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data_clear()
print('KEYS', [k.name for k in KB])
def key(name, t, v):
    if name in KB: KB[name].value = v; KB[name].keyframe_insert('value', frame=1 + t * FPS)
def face(t, **kw):
    allk = ['jawOpen', 'eyeWideLeft', 'eyeWideRight', 'browInnerUp', 'browOuterUpLeft', 'browOuterUpRight', 'eyeBlinkLeft', 'eyeBlinkRight', 'mouthFunnel', 'eyeSquintLeft', 'eyeSquintRight', 'mouthPressLeft', 'mouthSmileLeft']
    for k in allk: key(k, t, kw.get(k, 0))
    for tk in TK: tk.value = kw.get('jawOpen', 0); tk.keyframe_insert('value', frame=1 + t * FPS)
# story beat: chewing calm -> realises he swallowed -> shock
face(0.0)
face(0.5, jawOpen=0.12)
face(0.9)
face(1.3, jawOpen=0.1)
face(1.6, eyeSquintLeft=0.15, eyeSquintRight=0.15)   # gulp
face(1.75, eyeBlinkLeft=1, eyeBlinkRight=1)
face(1.95)
face(2.5, jawOpen=0.42, eyeWideLeft=0.45, eyeWideRight=0.45, browInnerUp=0.9, browOuterUpLeft=0.6, browOuterUpRight=0.6)
face(3.6, jawOpen=0.48, eyeWideLeft=0.4, eyeWideRight=0.4, browInnerUp=0.95, browOuterUpLeft=0.55, browOuterUpRight=0.55)
face(3.75, jawOpen=0.46, eyeBlinkLeft=1, eyeBlinkRight=1, browInnerUp=0.9)
face(3.9, jawOpen=0.46, eyeWideLeft=0.35, eyeWideRight=0.35, browInnerUp=0.9, browOuterUpLeft=0.5, browOuterUpRight=0.5)
face(5.0, jawOpen=0.4, eyeWideLeft=0.3, eyeWideRight=0.3, browInnerUp=0.85, browOuterUpLeft=0.45, browOuterUpRight=0.45)
# arms down (A-pose -> relaxed) + head performance
for s, sg in (('Left', 1), ('Right', -1)):
    b = pb[s + 'Arm']; b.rotation_euler = (0, 0, sg * math.radians(float(A.get('armz', 55)))); b.keyframe_insert('rotation_euler', frame=1)
hd = pb['Head']; hd.rotation_mode = 'XYZ'; nk = pb['Neck1']; nk.rotation_mode = 'XYZ'
def head(t, x, y, z=0):
    hd.rotation_euler = (math.radians(x), math.radians(y), math.radians(z)); hd.keyframe_insert('rotation_euler', frame=1 + t * FPS)
head(0, 2, 3); head(1.5, 4, -2); head(1.65, 7, -2)      # gulp: chin dips
head(2.1, -6, 1, 2)    # anticipation: pulls back
head(2.6, -9, -2, 3); head(3.5, -8, -3, 2); head(5, -7, 2, 1)
for f in sc.animation_data.action.fcurves if sc.animation_data and sc.animation_data.action else []: pass
for e in EYES:
    mw = e.matrix_world.copy(); e.parent = arm; e.parent_type = 'BONE'; e.parent_bone = 'Head'; e.matrix_world = mw
# ---------- camera ----------
bpy.context.view_layer.update()
hw = arm.matrix_world @ pb['Head'].head
eye = hw + Vector((0, -0.0, 0.07))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = float(A.get('lens', 85)); cam.data.sensor_width = 36
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = float(A.get('f', 8))
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt); tgt.location = eye
cam.data.dof.focus_object = tgt
con = cam.constraints.new('TRACK_TO'); con.target = tgt; con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
D = float(A.get('dist', 1.05))
def campos(t, dx, dz, d):
    cam.location = eye + Vector((dx, -d, dz)); cam.keyframe_insert('location', frame=1 + t * FPS)
campos(0, 0.06, 0.0, D); campos(2.2, 0.05, 0.0, D * 0.98); campos(2.45, 0.02, 0.01, D * 0.78); campos(5, 0.0, 0.01, D * 0.72)  # push-in on the shock
tgt.location = eye + Vector((0, 0, -0.03))
# ---------- light (brightest on the face, darker surroundings) ----------
def area(name, loc, size, energy, color, rot_to):
    L = bpy.data.lights.new(name, 'AREA'); L.size = size; L.energy = energy; L.color = color
    o = bpy.data.objects.new(name, L); sc.collection.objects.link(o); o.location = loc
    d = (rot_to - Vector(loc)); o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return o
area('key', eye + Vector((-1.1, -0.6, 0.7)), 0.8, float(A.get('key', 120)), (1.0, 0.93, 0.85), eye)
area('fill', eye + Vector((1.0, -0.9, -0.1)), 2.0, float(A.get('fill', 8)), (0.85, 0.92, 1.0), eye)
area('rim', eye + Vector((0.6, 0.8, 0.5)), 0.6, float(A.get('rim', 70)), (0.75, 0.88, 1.0), eye)
# backdrop: soft blue studio sweep (same family as the gum reel sky), darker at the edges
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.08, 0.22, 0.38, 1); bg.inputs['Strength'].default_value = float(A.get('world', 0.5))
pl = bpy.data.objects.new('back', bpy.data.meshes.new('back')); sc.collection.objects.link(pl)
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=3); bm.to_mesh(pl.data); bm.free()
pl.location = eye + Vector((0, 1.6, 0)); pl.rotation_euler = (math.radians(90), 0, 0)
mb = bpy.data.materials.new('back'); mb.use_nodes = True; nt = mb.node_tree; pb2 = nt.nodes['Principled BSDF']
grad = nt.nodes.new('ShaderNodeTexGradient'); grad.gradient_type = 'SPHERICAL'; mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
mp.inputs['Scale'].default_value = (0.5, 0.5, 0.5)
ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (0.03, 0.10, 0.20, 1); ramp.color_ramp.elements[1].color = (0.16, 0.45, 0.70, 1)
nt.links.new(tc.outputs['Object'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], grad.inputs['Vector']); nt.links.new(grad.outputs['Fac'], ramp.inputs['Fac'])
em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(ramp.outputs['Color'], em.inputs['Color']); em.inputs['Strength'].default_value = float(A.get('backe', 1.0))
nt.links.new(em.outputs['Emission'], nt.nodes['Material Output'].inputs['Surface']); pl.data.materials.append(mb)
# ---------- render ----------
r = sc.render; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = int(A.get('spp', 64)); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 24
r.resolution_x = int(A.get('w', 1080)); r.resolution_y = int(A.get('h', 1920)); r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = A.get('look', 'AgX - Medium High Contrast'); sc.view_settings.exposure = float(A.get('exp', -0.5))
r.use_motion_blur = A.get('mb', '0') == '1'; r.motion_blur_shutter = 0.3
r.image_settings.file_format = 'PNG'
out = A.get('out', '/tmp/cyc/out/f_')
if 'frames' in A:
    for f in [int(x) for x in A['frames'].split(',')]:
        sc.frame_set(f); r.filepath = f'{out}{f:04d}.png'; bpy.ops.render.render(write_still=True)
else:
    sc.frame_start = int(A.get('fs', 1)); sc.frame_end = int(A.get('fe', sc.frame_end)); r.filepath = out; bpy.ops.render.render(animation=True)
if 'blend' in A: bpy.ops.wm.save_as_mainfile(filepath=A['blend'])
