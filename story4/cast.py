"""Realistic cast for story4 scenes: MPFB2 people (CC0) built by story4-cast.yml into cast.blend (artifact cast-blend),
each with the CMU-named mocap rig (cmu_mb). load(name) appends one person (rig + body + clothes, eyes, hair) to the scene."""
import bpy, glob, os, time
from mathutils import Vector

NAMES = ['man_south_asian', 'man_runner', 'man_african', 'man_heavy', 'woman_young', 'woman_african', 'woman_asian', 'old_man',
         'crew_captain', 'crew_fo', 'crew_engineer', 'crew_attendant',
         'crew_captain_tw', 'crew_fo_tw', 'crew_engineer_tw', 'kid_boy', 'mom_gum']


def path():
    p = os.environ.get('CAST_BLEND')
    if p and os.path.exists(p): return p
    return next(iter(glob.glob('/tmp/cast/**/cast.blend', recursive=True) + glob.glob('/kaggle/input/**/cast.blend', recursive=True)), None)


def available():
    return path() is not None


def load(name):
    """append person `name`; returns (armature, [all objects]) or None when cast.blend is missing"""
    p = path()
    if not p: return None
    t0 = time.time()
    with bpy.data.libraries.load(p, link=False) as (src, dst):
        # only this person's objects (+ any not named after another cast member): the 12-person file is big
        dst.objects = [n for n in src.objects if n.split('.')[0] == name or n.split('.')[0] not in NAMES]
    objs = [o for o in dst.objects if o]
    body = next((o for o in objs if o.name.split('.')[0] == name and o.type == 'MESH'), None)
    if body is None: raise KeyError(f'cast: {name} not in {p}')
    root = body
    while root.parent: root = root.parent
    keep, todo = set(), [root]
    while todo:
        o = todo.pop(); keep.add(o); todo += [c for c in objs if c.parent == o]
    # hair/clothes objects that are bound by modifier/constraint but not parented
    for o in objs:
        if o in keep: continue
        refs = [getattr(m, 'object', None) for m in getattr(o, 'modifiers', [])] + [getattr(c, 'target', None) for c in getattr(o, 'constraints', [])]
        if any(r in keep for r in refs): keep.add(o)
    for o in objs:
        if o in keep: bpy.context.scene.collection.objects.link(o)
        else: bpy.data.objects.remove(o, do_unlink=True)
    arm = root if root.type == 'ARMATURE' else next((o for o in keep if o.type == 'ARMATURE'), None)
    pinned = pin_unweighted(arm, keep) if arm else []
    print('cast', name, len(keep), 'objects', round(time.time() - t0, 1), 's', 'pinned to head:', pinned, flush=True)
    return arm, sorted(keep, key=lambda o: o.name)


def pin_unweighted(arm, objs):
    """MPFB eyes/teeth/tongue carry vertex groups for MPFB's default rig (eye.L, jaw...), which the CMU-named rig lacks:
    the armature modifier then leaves them at rest while the head moves, so they float off the face.
    Such meshes (and always eyes, lashes, brows, teeth, tongue) are parented rigidly to the head bone instead."""
    bones = {b.name for b in arm.data.bones}
    head = next((b for b in ('Head', 'head', 'mixamorig:Head') if b in bones), None) \
        or next((b for b in bones if b.lower().endswith('head')), None)
    if not head: return []
    bpy.context.view_layer.update()
    hb = arm.data.bones[head]; hpos = arm.matrix_world @ ((hb.head_local + hb.tail_local) / 2)
    out = []
    for o in objs:
        if o.type != 'MESH' or o is arm: continue
        mods = [m for m in o.modifiers if m.type == 'ARMATURE']
        ctr = o.matrix_world @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)
        near_head = (ctr - hpos).length < 0.3
        face_part = near_head and (not mods or any(k in o.name.lower() for k in ('eye', 'high-poly', 'lash', 'brow', 'teeth', 'tongue')))
        if not mods and not face_part: continue        # eyes/teeth often have NO armature modifier: rigid child of the rig object
        tot = {}
        for v in o.data.vertices:
            for e in v.groups: tot[e.group] = tot.get(e.group, 0) + e.weight
        top = sorted(tot.items(), key=lambda kv: -kv[1])[:3]
        print('cast vg', o.name, o.parent and o.parent.name, o.parent_type, len(mods), [(o.vertex_groups[i].name, round(w)) for i, w in top], flush=True)
        ok_idx = set() if face_part else {g.index for g in o.vertex_groups if g.name in bones}
        vs = o.data.vertices
        bound = sum(1 for v in vs if any(e.group in ok_idx and e.weight > 0.01 for e in v.groups))
        if len(vs) and bound / len(vs) > 0.9: continue          # properly skinned to this rig
        mw = o.matrix_world.copy()
        for m in mods: o.modifiers.remove(m)
        o.parent, o.parent_type, o.parent_bone = arm, 'BONE', head
        bpy.context.view_layer.update()
        o.matrix_world = mw
        out.append(o.name)
    return out
