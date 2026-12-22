"""split scene2.blend into chr_dana / chr_lily with unique names, and rename the other characters the same way"""
import bpy,sys,os
P='/home/user/bl/'
def ren(old,new):
    for D in(bpy.data.objects,bpy.data.collections,bpy.data.materials,bpy.data.meshes,bpy.data.armatures,bpy.data.node_groups,bpy.data.particles,bpy.data.lattices,bpy.data.curves,bpy.data.textures):
        for x in list(D):
            for o in(old,old.capitalize()):
                if o in x.name:x.name=x.name.replace(o,new if o==old else new.capitalize())
def out(col,new,extra=()):
    c=bpy.data.collections[col]
    for e in extra:
        if e in bpy.data.collections:
            try:c.children.link(bpy.data.collections[e])
            except RuntimeError:pass
    c.name='CAST-'+new
    r=next(o for o in c.all_objects if o.name.startswith('RIG-') and o.type=='ARMATURE');r.name='RIG-'+new
    if r.animation_data:r.animation_data.action=None
    for o in c.all_objects:
        o['who']=new
        if o.name.startswith('GEO') and o.animation_data and o.animation_data.action:o.animation_data.action=None
    bpy.data.libraries.write(P+f'cast_{new}.blend',{c},fake_user=True,compress=False);print('OUT',new,len(c.all_objects),os.path.getsize(P+f'cast_{new}.blend')//10**6)
w=sys.argv[1:]
if 'dana' in w:
    bpy.ops.wm.open_mainfile(filepath=P+'scene2.blend',use_scripts=False,load_ui=False)
    bpy.data.objects['RIG-rain'].pose.bones['Properties_Character_Rain']['Scarf']=False
    ren('spring','lily');ren('rain','dana');out('CH-dana','dana');out('CH-lily','lily')
for n,(src,col) in dict(voss=('snow','CH-snow'),rosa=('rain','CH-rain'),crane=('snow','CH-snow'),mia=('mia','CH-mia')).items():
    if n not in w:continue
    bpy.ops.wm.open_mainfile(filepath=P+f'chr_{n}.blend',use_scripts=False,load_ui=False)
    if src!=n:ren(src,n)
    out(col.replace(src,n),n,[n+'-clothes'])
