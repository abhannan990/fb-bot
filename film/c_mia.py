# little sister, 6: same family, honey-brown hair, mustard coat, smaller, bigger head
rig.animation_data.action=None
for o in O:
    if o.name.startswith('GEO') and o.animation_data and o.animation_data.action:o.animation_data.action=None
def flat(m,c):
    t=bpy.data.materials[m].node_tree
    for b in t.nodes:
        if b.type in('BSDF_HAIR','BSDF_DIFFUSE','BSDF_HAIR_PRINCIPLED'):
            s=b.inputs['Color'];L=[l for l in t.links if l.to_socket==s]
            for l in L:t.links.remove(l)
            s.default_value=(*c,1)
flat('MAT_spring_hair',(.23,.095,.032));flat('MAT_spring_hair_eyebrows',(.10,.04,.015))
for m in('MAT_spring.jacket','MAT_spring.jacket_hair_ends','MAT_spring.jacket_hair_fluff'):hue(m,.595,.85,1.25)
for m in('MAT_spring.scarf','MAT_spring.scarf_ends','MAT_spring.pullover'):hue(m,.02,1.1,1.6)
bpy.context.view_layer.update()
for D_ in(bpy.data.objects,bpy.data.collections,bpy.data.materials,bpy.data.meshes,bpy.data.armatures,bpy.data.node_groups,bpy.data.particles,bpy.data.lattices):
    for x in list(D_):
        if 'spring' in x.name.lower():x.name=x.name.replace('spring','mia').replace('Spring','Mia')
