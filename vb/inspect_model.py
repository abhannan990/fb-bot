import bpy, sys, math, os
from mathutils import Vector
slug, out = sys.argv[sys.argv.index("--")+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=f"/home/user/fb-bot/story3/assets/sketchfab/{slug}.glb")
obs=[o for o in bpy.data.objects]
print("TYPES", {o.type for o in obs}, "ARM", [o.name for o in obs if o.type=="ARMATURE"], "ANIMS", len(bpy.data.actions))
bpy.context.view_layer.update()
pts=[o.matrix_world @ Vector(c) for o in obs if o.type=="MESH" for c in o.bound_box]
mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))); mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
print("BBOX", mn, mx, "MESHES", len([o for o in obs if o.type=="MESH"]))
c=(mn+mx)/2; r=(mx-mn).length
cam=bpy.data.objects.new("c",bpy.data.cameras.new("c")); S.collection.objects.link(cam); S.camera=cam
cam.location=c+Vector((r*0.9,-r*1.1,r*0.35)); cam.rotation_euler=(c-cam.location).to_track_quat("-Z","Y").to_euler()
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs["Color"].default_value=(0.6,0.6,0.62,1)
bpy.ops.object.light_add(type="SUN",rotation=(0.8,0.2,0.6)); bpy.context.object.data.energy=3
S.render.engine="CYCLES"; S.cycles.samples=16; S.cycles.use_denoising=True; S.render.resolution_x=640; S.render.resolution_y=480; S.render.filepath=out
bpy.ops.render.render(write_still=True)
