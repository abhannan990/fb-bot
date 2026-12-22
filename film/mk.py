import sys; sys.path.insert(0,'/home/user/bl')
import bpy,alley
alley.build()
def app(f,c):
    with bpy.data.libraries.load(f,link=False) as (a,b): b.collections=[c]
    bpy.context.scene.collection.children.link(b.collections[0])
app('/home/user/bl/ch/rain.dl','CH-rain'); app('/home/user/bl/ch/spring/spring/spring/spring.blend','CH-spring')
for o in bpy.data.objects:
    if o.name.startswith(('WGT','cs_')): o.hide_render=True
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath='/home/user/bl/scene.blend',compress=False)
r=bpy.data.objects['RIG-Spring']; print('Z',r.matrix_world.translation, bpy.data.objects['RIG-rain'].matrix_world.translation)
for b in r.pose.bones:
    if 'propert' in b.name: print('Z',b.name,[(k,b[k]) for k in b.keys() if isinstance(b[k],(int,float))][:40])
print('Z obj',[(k,r[k]) for k in r.keys() if isinstance(r[k],(int,float))][:120])
for n in ['hand_ik_ctrl_L','foot_ik_ctrl_L','head_fk','head_ik_ctrl','master_torso','torso_ik_ctrl','look','mouth_ctrl','mouth_corner_L','eyelid_up_ctrl_L','brow_ctrl_L','fing_mid_2_L','fing_ind_2_L','fing_lit_2_L','elbow_pole_L']:
    b=r.data.bones[n]; print('Z',n,[round(x,3) for x in b.head_local],[round(x,3) for x in b.tail_local],b.parent and b.parent.name)
def par(o): 
    return o.name
for o in bpy.data.objects:
    if o.type=='MESH' and any(c.name.startswith('spring') for c in o.users_collection) and not o.hide_render and not o.name.startswith(('WGT','cs_')): print('Z',o.name,len(o.data.vertices),[(m.type,m.show_render) for m in o.modifiers],[m.name for m in o.data.materials if m],[ (p.settings.count,p.settings.rendered_child_count) for p in o.particle_systems])
