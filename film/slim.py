"""shrink packed textures so five characters fit in memory: skin/head stays 2K, cloth 1K"""
import bpy,sys,os
for w in sys.argv[1:]:
    p=f'/home/user/bl/cast_{w}.blend';bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(p) as(a,b):b.collections=['CAST-'+w]
    c=b.collections[0];bpy.context.scene.collection.children.link(c);n=0
    for i in list(bpy.data.images):
        if i.source=='TILED':print('Q tiled',i.name);continue
        if not i.size[0]:continue
        k=i.name.lower();lim=2048 if any(q in k for q in('head','face','skin','eye','hand')) else 1024
        m=max(i.size)
        if m>lim:
            try:i.scale(max(1,i.size[0]*lim//m),max(1,i.size[1]*lim//m));i.pack();n+=1
            except Exception as e:print('Q bad',i.name,e)
        elif not i.packed_file:
            try:i.pack()
            except Exception as e:print('Q nopack',i.name,str(e)[:80])
    bpy.data.libraries.write(p+'.tmp',{c},fake_user=True,compress=False);os.replace(p+'.tmp',p);print('Q',w,'scaled',n,os.path.getsize(p)//10**6,'MB')
