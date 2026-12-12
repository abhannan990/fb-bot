"""DETAIL=1 look (12 Dec test, person's Godzilla reference): after a shot is built, swap the code-built props for detailed
free models and real photo lighting.

- sky: Poly Haven HDRI (real clouds) instead of the gradient world
- ground: Poly Haven photo texture on the dune mesh
- tanks: our own tank ('drive') -> Sketchfab M4 Sherman (CC-BY barking_dogo); enemy -> Panzer IV (CC-BY);
  static fleet tanks -> Sherman. Our hull/turret/track meshes are hidden, the model is parented to the same empty, so
  every animation (driving, bumps, freeze) and every effect (fire, racks, crew, water) still works.
- x-ray shots: the model gets the same see-through x-ray material, so the crew and racks inside still show.
Models are imported once per shot and linked-duplicated (cheap). Credits: story3/assets/sketchfab/credits.json."""
import os, math
import bpy
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
SKF = os.path.join(os.path.dirname(HERE), 'story3', 'assets', 'sketchfab')
OURS = ('hull', 'turret', 'glacis', 'gedge', 'track', 'fender', 'hatch', 'wheel', 'hub', 'barrel', 'mantlet',
        'muzzlebrake', 'evacuator', 'sprocket', 'idler', 'mg', 'cupola', 'skirt', 'tread', 'exhaust', 'enemy_')
# our tank: length 6 m along X, gun toward -X, width 3 m, deck ~1.4 m, turret roof ~2.0 m
L_OURS = 6.0
_cache = {}


def _load(slug, yaw):
    """import a .glb once; normalise it to 6 m long, centred, on the ground, facing -X. returns (root, meshes)"""
    if slug in _cache: return _cache[slug]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SKF, slug + '.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(slug + '_root', None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    root.rotation_euler = (0, 0, yaw); bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == 'MESH']
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    s = L_OURS / max(mx.x - mn.x, 1e-6); root.scale = (s,) * 3; bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    c = (mn + mx) / 2; root.location = (-c.x, -c.y, -mn.z)
    bpy.context.view_layer.update()
    # bake the normalising transform into a holder so instances can just be parented with identity
    holder = bpy.data.objects.new(slug + '_holder', None); bpy.context.scene.collection.objects.link(holder)
    mw = root.matrix_world.copy(); root.parent = holder; root.matrix_parent_inverse = Matrix.Identity(4); root.matrix_world = mw
    for o in new + [root, holder]: o.hide_render = True; o.hide_viewport = True
    for o in meshes: o['no_ink'] = 1; o['smoothed'] = 1
    _cache[slug] = (holder, meshes)
    return _cache[slug]


def _instance(slug, yaw, parent, xray_mat=None, name='detail'):
    """linked copy of the model hierarchy under `parent` (an empty that already carries the tank's motion)"""
    holder, meshes = _load(slug, yaw)
    inst = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(inst)
    inst.parent = parent; inst.location = (0, 0, 0)
    mp = {}
    for o in [holder] + list(holder.children_recursive):
        c = o.copy()                      # shares mesh data (linked duplicate)
        bpy.context.scene.collection.objects.link(c); mp[o] = c
        c.hide_render = False; c.hide_viewport = False
    for o, c in mp.items():
        if o is holder: c.parent = inst; c.matrix_parent_inverse = Matrix.Identity(4); c.location = (0, 0, 0); c.rotation_euler = (0, 0, 0); c.scale = (1, 1, 1)
        else: c.parent = mp[o.parent]
        if xray_mat and c.type == 'MESH':
            c.material_slots and None
            for i in range(len(c.material_slots)):
                c.material_slots[i].link = 'OBJECT'; c.material_slots[i].material = xray_mat
    return inst


def _hide_ours(root):
    for o in root.children_recursive:
        if o.type == 'MESH' and o.name.split('.')[0].startswith(OURS): o.hide_render = True


def _world():
    from story4 import kit as K
    w = bpy.context.scene.world
    if w is None or not w.name.startswith('sky'): return
    K.hdri(os.environ.get('DETAIL_HDRI', 'kloofendal_48d_partly_cloudy_puresky'), float(os.environ.get('DETAIL_SKY', '1.0')), rot=math.radians(40))


def _ground():
    from story4 import kit as K
    m = None
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith('ground'):
            m = m or K.pbr(os.environ.get('DETAIL_GROUND', 'dry_ground_01'), float(os.environ.get('DETAIL_GSCALE', '0.35')))
            for p in o.data.polygons: p.use_smooth = True
            o.data.materials.clear(); o.data.materials.append(m)


def _soft_fx():
    """dust/smoke as soft see-through puffs (hard faceted balls look fake next to photo-real models)"""
    mats = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        b = o.name.split('.')[0]
        kind = 'dust' if b.startswith('dust') else 'smoke' if b.startswith(('smk', 'smoke', 'wisp')) else None
        if not kind: continue
        if kind == 'dust': o.hide_render = True; continue        # hard puffs read as balls next to a real model
        if kind not in mats:
            m = bpy.data.materials.new('soft_' + kind); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
            p.inputs['Base Color'].default_value = (0.72, 0.62, 0.48, 1) if kind == 'dust' else (0.08, 0.08, 0.08, 1)
            p.inputs['Roughness'].default_value = 1.0; p.inputs['Alpha'].default_value = 0.28 if kind == 'dust' else 0.55
            mats[kind] = m
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mats[kind])
        for p in o.data.polygons: p.use_smooth = True
        if not any(md.type == 'SUBSURF' for md in o.modifiers):
            sm = o.modifiers.new('soft', 'SUBSURF'); sm.levels = 2; sm.render_levels = 2
        o['smoothed'] = 1


def apply():
    if os.environ.get('DETAIL', '0') != '1': return
    _world(); _ground(); _soft_fx()
    own, enemy = os.environ.get('DETAIL_OWN', 'm4_sherman'), os.environ.get('DETAIL_ENEMY', 'panzer4')
    yaw_own, yaw_en = math.radians(float(os.environ.get('DETAIL_YAW', '-90'))), math.radians(float(os.environ.get('DETAIL_YAW_EN', '90')))
    xr = bpy.data.materials.get('xray')
    for o in list(bpy.data.objects):
        b = o.name.split('.')[0]
        if o.type != 'EMPTY' or o.get('detailed'): continue
        if b == 'drive':
            x = xr if any(c.type == 'MESH' and c.name.startswith('hull') and c.data.materials and c.data.materials[0] == xr for c in o.children) else None
            if x is not None:                    # fainter x-ray for the dense detailed model: inside must stay readable
                xd = bpy.data.materials.get('xray_d')
                if xd is None:
                    xd = x.copy(); xd.name = 'xray_d'
                    for n in xd.node_tree.nodes:
                        if n.type == 'EMISSION': n.inputs['Strength'].default_value = 0.35
                        if n.type == 'LAYER_WEIGHT': n.inputs['Blend'].default_value = 0.12
                x = xd
            _hide_ours(o); _instance(own, yaw_own, o, x, 'own_detail'); o['detailed'] = 1
        elif b == 'enemy':
            _hide_ours(o)
            if os.path.exists(os.path.join(SKF, enemy + '.glb')):
                e = _instance(enemy, yaw_en, o, None, 'enemy_detail'); e.location.z = float(os.environ.get('DETAIL_EN_Z', '-0.9'))
            o['detailed'] = 1
        elif b in ('hulk', 'fleet', 'stank', 'tankroot'):
            _hide_ours(o); _instance(own, yaw_own, o, None, 'fleet_detail'); o['detailed'] = 1
