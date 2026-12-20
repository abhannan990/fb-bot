"""Tier 2 test (Facebook funny story, fast Eevee): "What if you held the door for someone way too far away?"
Real CMU motion capture on rigged characters (CC-BY, credited), street set from Poly Haven CC0, new camera every shot."""
import bpy, math, os, time
from mathutils import Vector
from story4 import kit as K, mocap, cast

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHARS = os.path.join(HERE, 'story3', 'assets', 'sketchfab')
BVH = os.environ.get('BVH_CACHE', '/tmp/bvh')
PH = os.path.join(HERE, 'story4', 'assets', 'polyhaven')
WHITE = (255, 255, 255)
DOOR = Vector((-2.6, 0.0, 0.0))      # shop doorway; sidewalk runs along +Y
YOU = Vector((-1.35, -0.85, 0.0))     # you stand at the open door's edge, looking up the street


def eevee(samples=16):
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.use_motion_blur = False
    e = sc.eevee
    for k, v in (('taa_render_samples', samples), ('use_raytracing', False), ('use_shadows', True), ('use_gtao', True)):
        try: setattr(e, k, v)
        except Exception: pass
    sc.view_settings.exposure = 0.2
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass


def have(kind, name):
    d = os.path.join(PH, kind)
    return os.path.isdir(d) and any(f.startswith(name) for f in os.listdir(d))


def street(night=False):
    if have('hdri', 'urban_street_01'): K.hdri('urban_street_01', 0.9 if not night else 0.08, 1.2)
    else: K.hdri('factory_yard', 0.9 if not night else 0.08, 1.2)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-1.25, 10, 0)); g = bpy.context.object; g.scale = (3.5, 80, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    g.data.materials.append(K.pbr('concrete_pavement' if have('tex', 'concrete_pavement') else 'worn_concrete_floor', scale=0.6, rough_mul=0.3 if night else 1.0))
    bpy.ops.mesh.primitive_plane_add(size=1, location=(4.5, 10, -0.12)); r = bpy.context.object; r.scale = (8, 80, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    r.data.materials.append(K.pbr('asphalt_02' if have('tex', 'asphalt_02') else 'hangar_concrete_floor', scale=0.4, rough_mul=0.25 if night else 1.0))
    K.box((0.5, 10, -0.06), (0.25, 80, 0.14), K.mat('kerb', (0.55, 0.55, 0.53), 0, 0.7), name='kerb')
    wall = K.pbr('brick_wall_02', scale=0.8) if have('tex', 'brick_wall_02') else K.mat('wall', (0.55, 0.35, 0.28), 0, 0.8)
    for y0, y1 in ((-30, -0.7), (0.7, 60)):
        K.box((-3.0, (y0 + y1) / 2, 6), (0.4, y1 - y0, 12), wall, name='facade')
    K.box((-3.0, 0, 6.6), (0.4, 1.4, 10.8), wall, name='over_door')
    glass = K.mat('win', (0.02, 0.025, 0.03), 0.0, 0.05)
    fr = K.mat('win_frame', (0.9, 0.9, 0.88), 0.0, 0.5)
    for y in range(-28, 60, 3):
        for z in (4.2, 7.2, 10.2):
            if abs(y) < 2: continue
            K.box((-2.78, y + 1.5, z), (0.06, 1.3, 1.7), fr, name='wframe'); K.box((-2.74, y + 1.5, z), (0.06, 1.1, 1.5), glass, name='win')
    K.box((-2.76, 2.6, 1.4), (0.06, 3.0, 2.2), fr, name='shopframe'); K.box((-2.72, 2.6, 1.4), (0.06, 2.8, 2.0), glass, name='shopwin')
    K.box((-2.6, 1.2, 2.9), (0.3, 5.4, 0.55), K.mat('sign', (0.08, 0.25, 0.18), 0.0, 0.4), bevel=0.02, name='sign')
    t = K.text3d('CORNER CAFE', (-2.43, 1.2, 2.9), 0.32, K.mat('signtxt', (1, 0.92, 0.7), 0, 0.4, emit=(1, 0.9, 0.65), es=2.0), extrude=0.01, name='signtxt')
    t.rotation_euler = (math.radians(90), 0, math.radians(90))
    blade = K.mat('blade', (0.08, 0.25, 0.18), 0.0, 0.4)
    K.box((-2.5, -0.9, 2.75), (0.5, 0.04, 0.04), K.mat('bracket', (0.05, 0.05, 0.05), 0.8, 0.4), name='bracket')
    K.box((-2.2, -0.9, 2.45), (0.8, 0.07, 0.5), blade, bevel=0.02, name='blade')
    for yy, rz in ((-0.94, 0.0), (-0.86, math.pi)):
        bt = K.text3d('CAFE', (-2.2, yy, 2.45), 0.3, K.mat('bladetxt', (1, 0.92, 0.7), 0, 0.4, emit=(1, 0.9, 0.65), es=3.0), extrude=0.005, name='bladetxt')
        bt.rotation_euler = (math.radians(90), 0, rz)
    for y in range(-24, 60, 12):
        lamp = 'street_lamp_01'
        if have('model', lamp):
            try: K.model(lamp, (0.2, y + 6, 0), (0, 0, math.pi / 2), 1.0)
            except Exception as ex: print('lamp', ex)
    return g


def door(open_deg=80, t_open=None, dur=2.0):
    """glass shop door hinged at DOOR; returns pivot"""
    piv = K.empty(tuple(DOOR + Vector((0, -0.6, 0))), name='door_hinge')
    frame = K.mat('door_frame', (0.05, 0.05, 0.055), 0.8, 0.35)
    glass = K.mat('glass', (0.7, 0.85, 0.9), 0.0, 0.02, alpha=0.25)
    glass.blend_method = 'BLEND' if hasattr(glass, 'blend_method') else None
    for loc, size, m in [((0, 0.6, 1.1), (0.06, 1.2, 2.2), glass), ((0, 0.04, 1.1), (0.08, 0.08, 2.2), frame), ((0, 1.16, 1.1), (0.08, 0.08, 2.2), frame),
                         ((0, 0.6, 0.06), (0.08, 1.2, 0.12), frame), ((0, 0.6, 2.16), (0.08, 1.2, 0.08), frame), ((0.06, 1.05, 1.05), (0.05, 0.04, 0.35), frame)]:
        o = K.box(loc, size, m, bevel=0.005, name='door_part'); o.parent = piv; o.location = loc
    piv.rotation_euler = (0, 0, -math.radians(open_deg))     # opens out onto the sidewalk
    return piv


ROOTS = {}
HIDDEN = []


def show_all():
    for o in HIDDEN:
        try: o.hide_viewport = False
        except ReferenceError: pass
    HIDDEN.clear()


def finished(shot):
    """wrap a shot builder so hidden character meshes come back once the motion is baked"""
    def run(dur):
        HIDDEN.clear(); r = shot(dur); show_all(); return r
    run.__name__ = shot.__name__; run.__doc__ = shot.__doc__
    return run


def land(arm, target, frame):
    """shift a character so its hips are over target (x, y) at `frame` (e.g. where a run comes to a stop)"""
    sc = bpy.context.scene; sc.frame_set(frame); bpy.context.view_layer.update()
    h = bone_pos(arm, 'hips'); d = Vector((target[0] - h.x, target[1] - h.y, 0))
    for o in ROOTS[arm.name]: o.location += d
    bpy.context.view_layer.update()


def hold(arm, piv, frames, side='l'):
    """two-bone IK on top of the mocap: the hand grips the door handle on every frame"""
    tb = mocap.find_bones(arm); sc = bpy.context.scene
    ua, fa, ha = tb[side + '_arm'], tb[side + '_fore'], tb[side + '_hand']
    W = lambda b: arm.matrix_world @ arm.pose.bones[b].head
    for f in range(1, frames + 1):
        sc.frame_set(f); bpy.context.view_layer.update()
        S, E0, H0 = W(ua), W(fa), W(ha)
        a, b = (E0 - S).length, (H0 - E0).length
        T = piv.matrix_world @ Vector((0.06, 1.05, 1.0))
        v = T - S; d = min(v.length, (a + b) * 0.995); v = v.normalized(); T = S + v * d
        x = (a * a - b * b + d * d) / (2 * d); r = math.sqrt(max(a * a - x * x, 0.0))
        pole = Vector((-0.6 if side == 'l' else 0.6, -0.4, -1.0)); pole = (pole - v * pole.dot(v)).normalized()
        E = S + v * x + pole * r
        for bn, tip, want in ((ua, fa, E - S), (fa, ha, T - E)):
            bpy.context.view_layer.update(); pb = arm.pose.bones[bn]
            cur = W(tip) - (arm.matrix_world @ pb.head)
            mw = arm.matrix_world @ pb.matrix
            mocap._set_world_rot(arm, pb, cur.rotation_difference(want) @ mw.to_quaternion())
        bpy.context.view_layer.update()
        for bn in (ua, fa): arm.pose.bones[bn].keyframe_insert('rotation_quaternion', frame=f)


HEIGHT = {'man_game': 1.80, 'boy_hoodie': 1.74, 'girl_red': 1.66, 'boy_asian': 1.70}


def person(name, loc, face, bvh, frames, src_from=1, root=True, every=5, tint=None, turn=0.0, loop=False):
    """face = world heading in radians the character looks along (0 = +X, pi/2 = +Y)"""
    real = name in cast.NAMES and cast.available()
    if real:                                                    # realistic MPFB person (metres already)
        arm, new = cast.load(name)
    else:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(CHARS, ('man_game' if name in cast.NAMES else name) + '.glb'))
        new = [o for o in bpy.data.objects if o not in before]
        for o in list(new):
            if o.type == 'MESH' and o.name.lower().startswith('icosphere'): bpy.data.objects.remove(o, do_unlink=True); new.remove(o)
        arm = [o for o in new if o.type == 'ARMATURE'][0]
        if tint: retint(new, tint)
    roots = [o for o in new if o.parent is None]
    bpy.context.view_layer.update()
    tb = mocap.find_bones(arm)
    P = lambda r: arm.matrix_world @ arm.pose.bones[tb[r]].head
    h = P('head').z - min(P('l_toe').z, P('r_toe').z)
    k = 1.0 if real else (HEIGHT.get(name, 1.75) * 0.88) / max(h, 1e-4)          # head joint sits ~88% of full height
    side = P('l_thigh') - P('r_thigh'); side.z = 0
    fwd = side.normalized().cross(Vector((0, 0, 1)))          # left x up = forward
    turn = face - math.atan2(fwd.y, fwd.x)
    for o in roots:
        o.scale = o.scale * k
        o.rotation_mode = 'XYZ'; o.rotation_euler.z += turn      # glTF roots come in as quaternions
    bpy.context.view_layer.update()
    foot = min(P('l_toe').z, P('r_toe').z); c = (P('l_toe') + P('r_toe')) / 2
    for o in roots: o.location += Vector((loc[0] - c.x, loc[1] - c.y, -foot + 0.02))
    bpy.context.view_layer.update()
    # skin, clothes and strand hair are re-evaluated on every pose update: keep them out of the depsgraph while baking
    # (the realistic cast took ~1 h per shot otherwise); show_all() brings them back before rendering
    for o in new:
        if o is not arm and o.type in ('MESH', 'CURVES', 'CURVE') and not o.hide_viewport: o.hide_viewport = True; HIDDEN.append(o)
    t0 = time.time()
    mocap.retarget(arm, mocap.fetch_bvh(bvh, BVH), start=1, n=frames, src_from=src_from, every=every, root_motion=root, turn=turn, loop=loop)
    print('mocap', name, bvh, frames, 'frames', round(time.time() - t0, 1), 's', flush=True)
    ROOTS[arm.name] = roots
    return arm


def retint(objs, tint):
    """multiply the texture colour of matching materials (name prefix -> rgb): new shirt, hair, skin per character"""
    mats = {sl.material for o in objs if o.type == 'MESH' for sl in o.material_slots if sl.material}
    for m in mats:
        col = next((c for pre, c in tint.items() if m.name.startswith(pre)), None)
        if not col or not m.use_nodes: continue
        nt = m.node_tree; p = nt.nodes.get('Principled BSDF')
        if not p or not p.inputs['Base Color'].links: continue
        lk = p.inputs['Base Color'].links[0]; src = lk.from_socket
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
        mix.inputs['B'].default_value = (*col, 1)
        nt.links.remove(lk); nt.links.new(src, mix.inputs['A']); nt.links.new(mix.outputs['Result'], p.inputs['Base Color'])


RUNNER = dict(name='man_game', tint={'lambert3SG': (0.85, 0.12, 0.08), 'Classic_Taper': (1.6, 1.1, 0.7), 'Std_Skin': (0.72, 0.56, 0.48), 'lambert4': (0.35, 0.4, 0.55)})


def bone_pos(arm, role):
    return arm.matrix_world @ arm.pose.bones[mocap.find_bones(arm)[role]].head


def setup():
    eevee(); street(); _cache.clear()
    return door(80)


def cam(lens=35):
    c = K.camera(lens, None); c.data.clip_start = 0.05; return c


def n_of(dur): return int(round(dur * K.FPS)) + 2


# "you": standing at the door (CMU 82_08 stand still); runner: walk 02_01, jog 02_03, run 09_01
def s0(dur):
    """over the shoulder: you hold the door; far down the street someone is walking"""
    piv = setup()
    you = person('man_game', YOU, math.pi / 2,  '82_08.bvh', n_of(dur), src_from=200, root=False); hold(you, piv, n_of(dur))
    far = person(RUNNER['name'], (-1.2, 34, 0), -math.pi / 2, '02_01.bvh', n_of(dur), src_from=30, tint=RUNNER['tint'], loop=True)
    c = cam(28)
    K.path_cam(c, lambda u: (YOU + Vector((0.45 - 0.05 * u, -1.3 + 0.15 * u, 1.66)), Vector((-1.0, 12, 1.25))), dur)


def s1(dur):
    """telephoto on the stranger: he notices you holding it... and starts to jog"""
    setup()
    far = person(RUNNER['name'], (-1.2, 26, 0), -math.pi / 2, '02_03.bvh', n_of(dur), src_from=40, tint=RUNNER['tint'], loop=True)
    c = cam(110)
    K.path_cam(c, lambda u: (Vector((-0.6, 4.0, 1.5)), bone_pos_cached(far, u, dur) + Vector((0, 0, 0.1))), dur)


_cache = {}


def bone_pos_cached(arm, u, dur):
    """head height point of the character at shot progress u (evaluated once per frame number)"""
    f = 1 + int(round(u * dur * K.FPS))
    key = (arm.name, f)
    if key not in _cache:
        sc = bpy.context.scene; cur = sc.frame_current; sc.frame_set(f)
        _cache[key] = bone_pos(arm, 'neck').copy(); sc.frame_set(cur)
    return _cache[key]


def s2(dur):
    """low front angle on you: still holding... smiling politely"""
    piv = setup()
    you = person('man_game', YOU, math.pi / 2,  '82_08.bvh', n_of(dur), src_from=500, root=False); hold(you, piv, n_of(dur))
    c = cam(28)
    h = YOU + Vector((0, 0, 1.45))
    K.path_cam(c, lambda u: (h + Vector((0.75 - 0.15 * u, 1.7 - 0.3 * u, -0.7)), h + Vector((0, 0, 0.0))), dur)


def s3(dur):
    """side tracking shot in slow motion (2.5x): he sprints down the sidewalk"""
    setup()
    run = person(RUNNER['name'], (-1.0, 14, 0), -math.pi / 2, '16_55.bvh', n_of(dur), src_from=10, every=2, tint=RUNNER['tint'], loop=True)
    c = cam(35)
    K.path_cam(c, lambda u: (bone_pos_cached(run, u, dur) + Vector((3.2, 1.2, 0.1)), bone_pos_cached(run, u, dur) + Vector((0, -0.6, -0.2))), dur, eased=False)


def s4(dur):
    """two-shot at the door: he arrives out of breath, you both pretend this was normal"""
    piv = setup()
    you = person('man_game', YOU, math.pi / 2,  '82_08.bvh', n_of(dur), src_from=200, root=False); hold(you, piv, n_of(dur))
    run = person(RUNNER['name'], (-1.0, 8.0, 0), -math.pi / 2, '16_08.bvh', n_of(dur), src_from=20, tint=RUNNER['tint'])
    land(run, (-1.05, 0.35), min(n_of(dur), 44))       # the run ends in a sudden stop right at the door
    c = cam(32)
    K.path_cam(c, lambda u: (Vector((0.7 - 0.1 * u, -3.2 + 0.2 * u, 1.6)), Vector((-1.3, 0.9, 1.3))), dur)


SHOTS = [finished(f) for f in (s0, s1, s2, s3, s4)]
