"""Export one MPFB (MakeHuman) cast member as a rigged, animated GLB for the three.js reels.
Runs on Actions (mh-export.yml): cast.blend from the artifact named in story4/mh/job.txt line 2.
job.txt line 1: name,bvh[,bvh...]  -> previews/mh/<name>.glb (one animation clip per bvh) + report.json"""
import bpy, os, sys, json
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
for o in bpy.data.objects: o.select_set((o in objs or o == arm) and o not in drop)
rep['mods'] = {o.name: [m.type + ':' + m.name for m in o.modifiers] for o in objs if o.type == 'MESH'}
bpy.context.view_layer.objects.active = arm
os.makedirs('previews/mh', exist_ok=True)
out = f'previews/mh/{name}.glb'
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_animations=bool(bvhs), export_animation_mode='NLA_TRACKS',
                          export_skins=True, export_morph=True, export_apply=True, export_image_format='JPEG', export_jpeg_quality=85, export_yup=True)
rep['glb_mb'] = round(os.path.getsize(out) / 1e6, 2)
json.dump(rep, open(f'previews/mh/{name}-report.json', 'w'), indent=1)
print(json.dumps(rep)[:2000])
