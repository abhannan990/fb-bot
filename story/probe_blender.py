"""Blender render-speed probe: a lit fuselage tube with windows, Cycles CPU, 540x960."""
import bpy, time, math
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 24
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 540, 960
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=2, depth=12, rotation=(0, math.radians(90), 0))
tube = bpy.context.object
mat = bpy.data.materials.new("metal"); mat.use_nodes = True
b = mat.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.8, 0.82, 0.86, 1); b.inputs["Metallic"].default_value = 0.8; b.inputs["Roughness"].default_value = 0.3
tube.data.materials.append(mat)
bpy.ops.object.light_add(type="SUN", location=(4, -4, 8)); bpy.context.object.data.energy = 4
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.3, 0.5, 0.8, 1)
bpy.ops.object.camera_add(location=(0, -9, 2), rotation=(math.radians(80), 0, 0)); sc.camera = bpy.context.object
t = time.time(); sc.render.filepath = "/tmp/probe.png"; bpy.ops.render.render(write_still=True)
print("CYCLES_FRAME_SECONDS", round(time.time() - t, 2))
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
try:
    t = time.time(); sc.render.filepath = "/tmp/probe_eevee.png"; bpy.ops.render.render(write_still=True)
    print("EEVEE_FRAME_SECONDS", round(time.time() - t, 2))
except Exception as e:
    print("EEVEE_FAILED", e)
