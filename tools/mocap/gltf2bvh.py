# glTF/FBX mocap -> CMU-named BVH (Y-up) for reels3 mocap.js. usage: python gltf2bvh.py in.gltf|in.fbx out_dir prefix
import bpy, sys, os, re, math
src, out, pre = sys.argv[-3:]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 30
if src.lower().endswith('.fbx'): bpy.ops.import_scene.fbx(filepath=src, automatic_bone_orientation=False)
else: bpy.ops.import_scene.gltf(filepath=src)
arm = [o for o in sc.objects if o.type == 'ARMATURE'][0]
# bake object transform (Z-up -> Y-up for BVH: rotate -90 about X) into the bones
for o in sc.objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
arm.animation_data_clear() if False else None
arm.rotation_mode = 'XYZ'
arm.rotation_euler = (arm.rotation_euler[0] - math.pi / 2, arm.rotation_euler[1], arm.rotation_euler[2])
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
acts = [a for a in bpy.data.actions]
print('ACTIONS', len(acts))
for a in acts:
    if not arm.animation_data: arm.animation_data_create()
    arm.animation_data.action = a
    try:
        if a.slots: arm.animation_data.action_slot = a.slots[0]
    except Exception: pass
    f0, f1 = [int(round(x)) for x in a.frame_range]
    name = re.sub(r'[^A-Za-z0-9_]+', '_', a.name.split('|')[-1])
    p = os.path.join(out, f'{pre}{name}.bvh')
    bpy.ops.export_anim.bvh(filepath=p, frame_start=f0, frame_end=max(f1, f0 + 1), rotate_mode='NATIVE', root_transform_only=False, global_scale=1.0)
    print('OK', p, f0, f1)
