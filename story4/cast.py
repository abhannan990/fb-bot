"""Realistic cast for story4 scenes: MPFB2 people (CC0) built by story4-cast.yml into cast.blend (artifact cast-blend),
each with the CMU-named mocap rig (cmu_mb). load(name) appends one person (rig + body + clothes, eyes, hair) to the scene."""
import bpy, glob, os, time

NAMES = ['man_south_asian', 'man_runner', 'man_african', 'man_heavy', 'woman_young', 'woman_african', 'woman_asian', 'old_man']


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
        dst.objects = list(src.objects)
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
    print('cast', name, len(keep), 'objects', round(time.time() - t0, 1), 's', flush=True)
    return arm, sorted(keep, key=lambda o: o.name)
