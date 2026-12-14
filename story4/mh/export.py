"""Export one MPFB (MakeHuman) cast member as a rigged, animated GLB for the three.js reels.
Runs on Actions (mh-export.yml): cast.blend from the artifact named in story4/mh/job.txt line 2.
job.txt line 1: name,bvh[,bvh...]  -> previews/mh/<name>.glb (one animation clip per bvh) + report.json"""
import bpy, os, sys, json, re
sys.path.insert(0, os.getcwd())
from story4 import cast, mocap
job = [x for x in open('story4/mh/job.txt').read().split('\n')[0].strip().split(',') if x]
name, bvhs = job[0], job[1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 30
arm, objs = cast.load(name)
cast.pin_unweighted(arm, objs)
rep = {'name': name, 'objects': [o.name for o in objs], 'bones': [b.name for b in arm.data.bones][:200]}
acts = []
for i, b in enumerate(bvhs):
    p = mocap.fetch_bvh(b, '/tmp/bvh')
    arm.animation_data_clear()
    n = mocap.retarget(arm, p, start=1, n=150, every=4)
    a = arm.animation_data.action; a.name = b.replace('.bvh', ''); a.use_fake_user = True
    tr = arm.animation_data.nla_tracks.new(); tr.name = a.name; tr.strips.new(a.name, 1, a)
    arm.animation_data.action = None
    acts.append([a.name, n])
rep['clips'] = acts
drop = [o for o in objs if o.type in ('CURVES', 'CURVE') or o.name == 'Curves']
# keep only the face shape keys (ARKit face units + visemes): bake every other key (body shape) into the base mesh,
# and cut the masked helper geometry out with bmesh (applying modifiers would drop shape keys)
import bmesh
FACE = re.compile(r'^(viseme_|brow|eye|jaw|mouth|cheek|nose|tongue)')
for o in objs:
    if o.type != 'MESH': continue
    me = o.data; info = {}
    if me.shape_keys:
        kb = me.shape_keys.key_blocks; basis = kb[0]
        face = [k for k in kb[1:] if FACE.match(k.name)]
        for k in face: k.value = 0.0
        mix = o.shape_key_add(name='__mix', from_mix=True)
        n = len(me.vertices); import numpy as np
        mc = np.empty(n * 3); mix.data.foreach_get('co', mc); bc = np.empty(n * 3); basis.data.foreach_get('co', bc)
        for k in face:
            kc = np.empty(n * 3); k.data.foreach_get('co', kc); k.data.foreach_set('co', mc + (kc - bc))
        basis.data.foreach_set('co', mc); me.vertices.foreach_set('co', mc)
        for k in [k for k in kb[1:] if k not in face]: o.shape_key_remove(k)
        info['face_keys'] = [k.name for k in me.shape_keys.key_blocks[1:]] if me.shape_keys else []
    for m in list(o.modifiers):
        if m.type == 'MASK' and m.vertex_group in o.vertex_groups:
            gi = o.vertex_groups[m.vertex_group].index
            inside = {v.index for v in me.vertices if any(g.group == gi and g.weight > m.threshold for g in v.groups)}
            bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
            kill = [v for v in bm.verts if (v.index in inside) == bool(m.invert_vertex_group)]
            bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me); bm.free(); info.setdefault('masked', []).append([m.name, len(kill)])
            o.modifiers.remove(m)
        elif m.type in ('SUBSURF', 'MASK'): o.modifiers.remove(m)
    rep.setdefault('prep', {})[o.name] = {k: (v if k != 'face_keys' else len(v)) for k, v in info.items()}
    if info.get('face_keys'): rep.setdefault('face_key_names', info['face_keys'])
for o in bpy.data.objects: o.select_set((o in objs or o == arm) and o not in drop)
rep['mods'] = {o.name: [m.type + ':' + m.name for m in o.modifiers] for o in objs if o.type == 'MESH'}
bpy.context.view_layer.objects.active = arm
os.makedirs('previews/mh', exist_ok=True)
out = f'previews/mh/{name}.glb'
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_animations=bool(bvhs), export_animation_mode='NLA_TRACKS',
                          export_skins=True, export_morph=True, export_morph_normal=False, export_apply=False, export_image_format='JPEG', export_jpeg_quality=85, export_yup=True)
rep['glb_mb'] = round(os.path.getsize(out) / 1e6, 2)
json.dump(rep, open(f'previews/mh/{name}-report.json', 'w'), indent=1)
print(json.dumps(rep)[:2000])
