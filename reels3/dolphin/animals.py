import bpy, math
from mathutils import Vector, Quaternion, Euler, Matrix
from sea import N, rgb
import os
A = os.environ.get('DOLA') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'a')+'/'
def fcurves(act):
    if hasattr(act, 'fcurves'): return list(act.fcurves)
    return [c for l in act.layers for s in l.strips for b in s.channelbags for c in b.fcurves]

class Beast:
    """an imported rigged animal; pose() plays its own artist swim cycle at any phase, plus extra bends"""
    fwd = Vector((0, -1, 0))
    def load(s, f, length, keep=None):
        old = set(bpy.data.objects); acts = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=A+f); new = [o for o in bpy.data.objects if o not in old]
        for o in list(new):
            if o.name.startswith('Icosphere'): new.remove(o); bpy.data.objects.remove(o)
        s.arm = next(o for o in new if o.type == 'ARMATURE' and (not keep or keep in o.data.bones[1].name)); s.mesh = [o for o in new if o.type == 'MESH' and any(m.type == 'ARMATURE' and m.object == s.arm for m in o.modifiers)]
        s.cur = {}
        act = s.arm.animation_data.action if s.arm.animation_data and s.arm.animation_data.action else next(iter(set(bpy.data.actions)-acts), None)
        for c in (fcurves(act) if act else []):
            if c.data_path.startswith('pose.bones["'):
                n = c.data_path.split('"')[1]
                if n in s.arm.pose.bones: s.cur.setdefault((n, c.data_path.split('.')[-1]), {})[c.array_index] = c
        s.fr = tuple(act.frame_range) if act else (0, 1)
        for o in new:
            if o.animation_data: o.animation_data_clear()
            if o.type == 'MESH' and o not in s.mesh: o.hide_render = True
            if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data_clear()
        s.root = bpy.data.objects.new('root', None); bpy.context.collection.objects.link(s.root)
        s.off = bpy.data.objects.new('off', None); bpy.context.collection.objects.link(s.off); s.off.parent = s.root
        s.pose(0); lo, hi = s.box(); L = max(hi-lo); c = (lo+hi)/2; k = length/L; s.k = k
        for o in new:
            if o.parent is None: o.parent = s.off
        s.off.matrix_world = Matrix.Scale(k, 4) @ Matrix.Translation(-c); return s
    def box(s):
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); P = []
        for o in s.mesh: e = o.evaluated_get(dg); P += [e.matrix_world @ v.co for v in list(e.data.vertices)[::5]]
        return Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])
    def pose(s, phase, amp=1, extra=None):
        """phase 0..1 in the swim cycle; amp scales it round the mean; extra = {bone name part: (x,y,z) degrees}"""
        f = s.fr[0] + (phase % 1)*(s.fr[1]-s.fr[0]); f0 = s.fr[0]
        for (n, ch), cs in s.cur.items():
            b = s.arm.pose.bones[n]
            if ch == 'rotation_quaternion':
                b.rotation_mode = 'QUATERNION'; q = Quaternion([cs[i].evaluate(f) for i in range(4)]).normalized(); m = s.mean(n, cs); d = m.inverted() @ (q if q.dot(m) >= 0 else -q); ax, an = d.to_axis_angle(); b.rotation_quaternion = m @ Quaternion(ax, an*amp)
            elif ch == 'location': b.location = [cs[i].evaluate(f) if i in cs else 0 for i in range(3)]
        for k, r in (extra or {}).items():
            for b in s.arm.pose.bones:
                if b.name.startswith(k): b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = b.rotation_quaternion @ Euler([math.radians(a) for a in r]).to_quaternion()
    def mean(s, n, cs):
        s.mn = getattr(s, 'mn', {})
        if n not in s.mn:
            a = Quaternion((0, 0, 0, 0)); ref = None
            for i in range(12):
                q = Quaternion([cs[j].evaluate(s.fr[0]+(s.fr[1]-s.fr[0])*i/12) for j in range(4)]); ref = ref or q; q = q if q.dot(ref) >= 0 else -q
                a = Quaternion([x+y for x, y in zip(a, q)])
            s.mn[n] = a.normalized()
        return s.mn[n]
    def place(s, loc, dirn, roll=0, scale=1):
        """dirn = where it swims to"""
        q = Vector(dirn).to_track_quat('-Y', 'Z'); s.root.rotation_mode = 'QUATERNION'; s.root.rotation_quaternion = q @ Euler((0, math.radians(roll), 0)).to_quaternion(); s.root.location = loc; s.root.scale = (scale,)*3; bpy.context.view_layer.update(); return s
    def bone(s, n, tail=False):
        b = next(b for b in s.arm.pose.bones if b.name.startswith(n)); return s.arm.matrix_world @ (b.tail if tail else b.head)

class Dolphin(Beast):
    def __init__(s, sea, length=2.6, calf=False, tone=1, scar=False):
        s.load('dolphin_b.glb', length)
        for o in s.mesh:
            for sl in o.material_slots:
                m = sl.material
                if 'fogged' in m: continue
                sl.material = m = m.copy(); m['fogged'] = 1
                if m.name.startswith('DolphinBody'): s.skin(m, calf, tone, scar)
                else: p = m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .08; p.inputs['Specular IOR Level'].default_value = .9
                sea.wrap(m)
    def skin(s, m, calf, tone, scar):
        """real bottlenose colours over the artist's texture: dark grey cape, mid grey sides, pale belly"""
        h = N(m.node_tree); p = h.n['Principled BSDF']; base = p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].links else rgb('6c757c')
        g = h.new('ShaderNodeTexCoord').outputs['Generated']; x, y, z = h.sep(g); s.gen = g
        n = h.noise(g, 5, 4); zz = h.m('ADD', z if s.up == 2 else y, h.m('MULTIPLY', h.m('SUBTRACT', n, .5), .10))
        zz = h.m('ADD', zz, h.rng(y, .87, .93, 0, .5, True)); lo, hi = s.belly
        c = h.mix(h.rng(zz, lo, lo+(hi-lo)*.42, 0, 1, True), rgb('c6c3c2'), rgb('5f6d79' if not calf else '76848f')); c = h.mix(h.rng(zz, lo+(hi-lo)*.42, hi, 0, 1, True), c, rgb('242e39' if not calf else '34414d'))
        c = h.mix(.35, c, base, 'OVERLAY'); c = h.mix(1, c, (tone, tone, tone, 1), 'MULTIPLY')
        n2 = h.noise(g, 60, 3); c = h.mix(h.rng(n2, .55, .8, 0, .16), c, rgb('a8b0b4'))
        c = s.marks(h, c, g, .5 if calf else 1)
        if scar: c = s.scar(h, c)
        if s.rake: c = s.rakes(h, c, g)
        h.put(p.inputs['Base Color'], c); 
        for l in list(p.inputs['Roughness'].links)+list(p.inputs['Metallic'].links): h.l.remove(l)
        p.inputs['Metallic'].default_value = 0; h.put(p.inputs['Roughness'], h.rng(n, .3, .7, .30, .46)); p.inputs['Specular IOR Level'].default_value = .42
        bu = h.new('ShaderNodeBump'); bu.inputs['Distance'].default_value = .3; bu.inputs['Strength'].default_value = .008; h.put(bu.inputs['Height'], n2); h.put(p.inputs['Normal'], bu.outputs[0])
        p.inputs['Subsurface Weight'].default_value = 0
    up, belly, rake = 2, (.12, .72), 0
    def marks(s, h, c, g, a):
        """thin pale scratches every wild dolphin carries, broken up by a mask"""
        for sc, rot in (((8, 1.6, 46), .35), ((8, 2.2, 34), -.5)):
            mp = h.new('ShaderNodeMapping'); h.put(mp.inputs[0], g); mp.inputs['Rotation'].default_value = (rot, 0, 0); mp.inputs['Scale'].default_value = sc
            l = h.rng(h.m('ABSOLUTE', h.m('SUBTRACT', h.noise(mp.outputs[0], 1, 2), .5)), 0, .012, 1, 0, True)
            c = h.mix(h.m('MULTIPLY', h.m('MULTIPLY', l, h.m('MULTIPLY', h.rng(h.noise(g, 4.3+sc[0]*.1, 2), .54, .68, 0, 1, True), h.rng(h.sep(g)[1], .22, .34, 0, 1, True))), .20*a), c, rgb('c3c8c8'))
        return c
    def rakes(s, h, c, g):
        """tooth rakes: bundles of 5-6 parallel healed cuts from other dolphins, crossing the body at different angles; and old dark blotches"""
        for k, (rx, f, th, off) in enumerate(((.5, 420, .60, 0), (-.9, 520, .62, 3.1), (1.5, 460, .62, 7.7), (.1, 480, .63, 12.3))):
            mp = h.new('ShaderNodeMapping'); h.put(mp.inputs[0], g); mp.inputs['Rotation'].default_value = (rx, 0, 0); mp.inputs['Location'].default_value = (off, off, off)
            u = h.sep(mp.outputs[0])[2]; ln = h.rng(h.m('SINE', h.m('ADD', h.m('MULTIPLY', u, f), h.m('MULTIPLY', h.noise(g, 5, 3), 26))), .80, .97, 0, 1, True)
            sm = h.new('ShaderNodeMapping'); h.put(sm.inputs[0], mp.outputs[0]); sm.inputs['Scale'].default_value = (3, 5, 11); ma = h.rng(h.noise(sm.outputs[0], 1, 2), th, th+.05, 0, 1, True)
            c = h.mix(h.m('MULTIPLY', h.m('MULTIPLY', ln, ma), h.m('MULTIPLY', h.rng(h.sep(g)[1], .10, .26, .12, 1, True), .55*s.rake)), c, rgb('a3adad'))
        c = h.mix(h.rng(h.noise(g, 26, 5), .50, .70, 0, .45*s.rake, True), c, rgb('8b9596')); return h.mix(h.rng(h.noise(g, 9, 5), .48, .70, 0, .75*s.rake, True), c, rgb('12181b'))
    def scar(s, h, c):
        """an old shark bite: a crescent of healed tooth marks on the flank behind the fin"""
        x, y, z = h.sep(s.gen); dy = h.m('SUBTRACT', y, .585); dz = h.m('MULTIPLY', h.m('SUBTRACT', z, .43), .34)
        r = h.m('SQRT', h.m('ADD', h.m('MULTIPLY', dy, dy), h.m('MULTIPLY', dz, dz))); an = h.m('ARCTAN2', dz, dy)
        r = h.m('ADD', r, h.m('MULTIPLY', h.m('SUBTRACT', h.noise(s.gen, 40, 2), .5), .012))
        tooth = h.rng(h.m('SINE', h.m('MULTIPLY', an, 26)), -.1, .5, 0, 1, True)
        ring = h.m('MULTIPLY', h.rng(h.m('ABSOLUTE', h.m('SUBTRACT', r, .062)), .002, .0085, 1, 0, True), tooth)
        rim = h.rng(h.m('ABSOLUTE', h.m('SUBTRACT', r, .062)), 0, .016, .35, 0, True)
        half = h.m('MULTIPLY', h.rng(z, .40, .46, 0, 1, True), h.m('GREATER_THAN', x, .5))
        c = h.mix(h.m('MULTIPLY', rim, half), c, rgb('8d989e'))
        return h.mix(h.m('MULTIPLY', h.m('MULTIPLY', ring, half), .5), c, rgb('d3cfce'))

class Tiger(Beast):
    """tiger shark: olive grey back that melts into a pale belly, broken dark bars down the sides"""
    def __init__(s, sea, length=3.8):
        s.load('sharks7.glb', length, 'TigerShark')
        for o in s.mesh:
            for sl in o.material_slots:
                sl.material = m = sl.material.copy(); h = N(m.node_tree); p = h.n['Principled BSDF']; g = h.new('ShaderNodeTexCoord').outputs['Generated']; x, z, y = h.sep(g)   # this mesh: second axis is up, third runs nose to tail
                z = h.m('SUBTRACT', 1, z); z = h.m('ADD', z, h.rng(h.m('ABSOLUTE', h.m('SUBTRACT', x, .5)), .22, .32, 0, .4, True))   # fins stay dark on top
                n = h.noise(g, 6, 3); zz = h.m('ADD', z, h.m('MULTIPLY', h.m('SUBTRACT', n, .5), .10)); base = p.inputs['Base Color'].links[0].from_socket
                c = h.mix(h.rng(zz, .30, .47, 0, 1, True), rgb('a9aaa0'), rgb('5c6662')); c = h.mix(h.rng(zz, .47, .66, 0, 1, True), c, rgb('343c3b'))
                wob = h.m('ADD', h.m('MULTIPLY', y, 105), h.m('MULTIPLY', h.noise(g, 7, 2), 9)); bar = h.rng(h.m('SINE', wob), .15, .75, 0, 1, True)
                mask = h.m('MULTIPLY', h.m('MULTIPLY', h.rng(zz, .36, .46, 0, 1, True), h.rng(y, .20, .32, 0, 1, True)), h.rng(h.noise(g, 9, 2), .34, .56, .25, 1, True))
                c = h.mix(h.m('MULTIPLY', h.m('MULTIPLY', bar, mask), .72), c, rgb('161b1b')); c = h.mix(h.rng(y, .05, .16, .75, .0, True), c, base)   # keep the artist's face
                h.put(p.inputs['Base Color'], c)
                for l in list(p.inputs['Roughness'].links): h.l.remove(l)
                p.inputs['Roughness'].default_value = .5; sea.wrap(m)
