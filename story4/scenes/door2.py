"""Tier 2 v2 (Facebook funny story, fast Eevee): "What if you held the door for someone way too far away?"
Escalating 10-beat story across day street, night rain and a crowd; realistic MPFB cast (CC0, story4/cast.py) with real
CMU motion capture; per-scene mood light; eye-level close-ups. Falls back to the Sketchfab glb man when cast.blend is missing."""
import bpy, math, random
from mathutils import Vector
from story4 import kit as K
from story4.scenes import door as D

YOU, RUNNER = 'man_south_asian', 'man_runner'
CROWD = ['woman_young', 'man_african', 'man_heavy', 'woman_african', 'woman_asian', 'old_man']
SOUTH = -math.pi / 2          # heading down the sidewalk toward the door (-Y)
NORTH = math.pi / 2
n_of = D.n_of


def day():
    D.eevee(16); D.street(); D._cache.clear()
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.2; sun.color = (1.0, 0.93, 0.82); sun.angle = math.radians(1.5)
    o = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (math.radians(50), 0, math.radians(-125))       # low warm sun across the street, long shadows
    bpy.context.scene.view_settings.exposure = 0.0
    return D.door(80)


def night(rain=(-4, 1.5, -4, 6)):
    D.eevee(16); D.street(night=True); D._cache.clear()
    sc = bpy.context.scene; sc.view_settings.exposure = 0.9
    moon = bpy.data.lights.new('moon', 'SUN'); moon.energy = 0.15; moon.color = (0.55, 0.65, 1.0)
    o = bpy.data.objects.new('moon', moon); sc.collection.objects.link(o); o.rotation_euler = (math.radians(35), 0, math.radians(60))
    for y in range(-24, 60, 12):                                     # warm pools of light under each street lamp
        l = bpy.data.lights.new('lamp', 'SPOT'); l.energy = 900; l.color = (1.0, 0.72, 0.4); l.spot_size = math.radians(95); l.spot_blend = 0.6
        lo = bpy.data.objects.new('lamp', l); sc.collection.objects.link(lo); lo.location = (-0.3, y + 6, 4.4)
    K.box((-2.69, 2.6, 1.4), (0.02, 2.7, 1.9), K.mat('shoplight', (1, 0.8, 0.55), 0, 0.5, emit=(1, 0.75, 0.45), es=4.0), name='shoplight')
    K.point('doorglow', (-2.3, 0.1, 2.5), 180, (1.0, 0.75, 0.45), 0.3)          # warm light spilling from the cafe door
    l = bpy.data.lights.new('doorlamp', 'SPOT'); l.energy = 500; l.color = (1.0, 0.78, 0.5); l.spot_size = math.radians(80); l.spot_blend = 0.7
    lo = bpy.data.objects.new('doorlamp', l); sc.collection.objects.link(lo); lo.location = (-1.6, -0.3, 3.6)
    wet = K.mat('puddle', (0.01, 0.012, 0.015), 0.0, 0.03)
    rnd = random.Random(5)
    for i in range(0):                                               # (puddles read as black holes in Eevee; wet street = low roughness instead)
        x = rnd.uniform(-2.6, 0.2); y = rnd.uniform(-6, 40)
        bpy.ops.mesh.primitive_circle_add(vertices=24, radius=1, fill_type='NGON', location=(x, y, 0.004))
        p = bpy.context.object; p.scale = (rnd.uniform(0.3, 0.9), rnd.uniform(0.4, 1.4), 1); p.data.materials.append(wet)
    if rain: rainfall(rain)
    return D.door(80)


def rainfall(area=(-4, 1.5, -4, 6), density=12.0):
    """rain streaks: particles from a plane above the street, instanced thin bright drops (visible against dark)"""
    x0, x1, y0, y1 = area
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, 7)); em = bpy.context.object
    em.scale = (x1 - x0, y1 - y0, 1); em.show_instancer_for_render = False; em.show_instancer_for_viewport = False
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.003, depth=0.32, location=(0, 0, -50)); drop = bpy.context.object   # vertical streak
    drop.data.materials.append(K.mat('drop', (0.8, 0.85, 0.95), 0, 0.1, emit=(0.75, 0.82, 1.0), es=0.35, alpha=0.35))
    ps = em.modifiers.new('rain', 'PARTICLE_SYSTEM').particle_system.settings
    ps.count = int(density * (x1 - x0) * (y1 - y0) * 440 / 14); ps.frame_start = -40; ps.frame_end = 400; ps.lifetime = 14; ps.emit_from = 'FACE'
    ps.normal_factor = -14.0; ps.factor_random = 0.6; ps.effector_weights.gravity = 0.0
    ps.render_type = 'OBJECT'; ps.instance_object = drop; ps.particle_size = 1.0; ps.use_rotations = False
    return em


def you_at_door(piv, dur, src=200):
    a = D.person(YOU, D.YOU, NORTH, '82_08.bvh', n_of(dur), src_from=src, root=False)
    D.hold(a, piv, n_of(dur)); return a


def cam(lens): return D.cam(lens)


def face(arm):
    return D.bone_pos(arm, 'head') + Vector((0, 0, 0.07))


# 1. What if you held the door for someone way too far away?
def b0(dur):
    piv = day(); you = you_at_door(piv, dur)
    D.person(RUNNER, (-1.2, 40, 0), SOUTH, '02_01.bvh', n_of(dur), src_from=30, loop=True)
    c = cam(30)
    K.path_cam(c, lambda u: (D.YOU + Vector((0.55 - 0.1 * u, -1.15 + 0.25 * u, 1.68)), Vector((-1.1, 14, 1.3))), dur)


# 2. He sees you. Now he's trapped.   (telephoto push-in on his face; he stops dead)
def b1(dur):
    day(); r = D.person(RUNNER, (-1.2, 30, 0), SOUTH, '82_08.bvh', n_of(dur), src_from=200, root=False)
    h = face(r); c = cam(85)
    K.path_cam(c, lambda u: (h + Vector((0.25, -2.4 + 1.0 * u, -0.02)), h + Vector((0, 0, -0.03 - 0.05 * (1 - u)))), dur)


# 3. He can't just walk. That would be rude.   (awkward jog, frontal telephoto)
def b2(dur):
    day(); r = D.person(RUNNER, (-1.2, 26, 0), SOUTH, '02_03.bvh', n_of(dur), src_from=40, loop=True)
    c = cam(70)
    K.path_cam(c, lambda u: (D.bone_pos_cached(r, u, dur) + Vector((0.5, -5.5, -0.1)), D.bone_pos_cached(r, u, dur) + Vector((0, 0, -0.35))), dur, eased=False)


# 4. So he runs.   (side tracking, slow motion)
def b3(dur):
    day(); r = D.person(RUNNER, (-1.0, 16, 0), SOUTH, '16_55.bvh', n_of(dur), src_from=10, every=2, loop=True)
    c = cam(35)
    K.path_cam(c, lambda u: (D.bone_pos_cached(r, u, dur) + Vector((3.0, 1.0, 0.0)), D.bone_pos_cached(r, u, dur) + Vector((0, -0.25, -0.2))), dur, eased=False)


# 5. Night falls. You're still holding it.   (rain, slow push to your face)
def b4(dur):
    piv = night(); you = you_at_door(piv, dur, src=500)
    h = face(you); c = cam(50)
    K.path_cam(c, lambda u: (h + Vector((1.4 - 0.5 * u, 1.9 - 0.7 * u, -0.15)), h + Vector((0, 0, -0.08))), dur)


# 6. Strangers start running behind him.   (night, telephoto up the street: runner + 3 others behind)
def b5(dur):
    night(rain=(-3.0, 1.0, 2.0, 24.0)); n = n_of(dur)
    D.person(RUNNER, (-1.2, 14, 0), SOUTH, '02_03.bvh', n, src_from=40, loop=True)
    for i, (nm, x, y, clip, s0) in enumerate([('woman_young', -0.4, 19, '35_17.bvh', 20), ('man_african', -2.0, 23, '16_55.bvh', 40), ('man_heavy', -0.9, 27, '02_03.bvh', 80)]):
        D.person(nm, (x, y, 0), SOUTH, clip, n, src_from=s0, loop=True)
    c = cam(85)
    K.path_cam(c, lambda u: (Vector((-0.6, 1.5, 1.5)), Vector((-1.1, 18 - 2.5 * u, 1.25))), dur)


# 7. Half the city is now sprinting to your door.   (dawn, high wide crane shot of the crowd)
def b6(dur):
    piv = day(); n = n_of(dur)
    sc = bpy.context.scene; sun = bpy.data.objects['sun']; sun.data.color = (1.0, 0.7, 0.45); sun.rotation_euler = (math.radians(75), 0, math.radians(-110))
    rnd = random.Random(9)
    names = [RUNNER] + CROWD + CROWD[:3]
    clips = ['16_55.bvh', '35_17.bvh', '02_03.bvh', '09_01.bvh']
    for i, nm in enumerate(names):
        x = rnd.uniform(-2.5, 3.5); y = 8 + i * 2.2 + rnd.uniform(-1, 1)
        D.person(nm, (x, y, 0), SOUTH + rnd.uniform(-0.08, 0.08), clips[i % 4], n, src_from=10 + 7 * i, loop=True)
    you_at_door(piv, dur)
    c = cam(24)
    K.path_cam(c, lambda u: (Vector((3.5, -4.0 + 1.0 * u, 7.5 - 2.0 * u)), Vector((-0.6, 10 - 2 * u, 0.6))), dur)


# 8. He arrives. Barely alive.   (he reaches the door and falls flat on his face)
def b7(dur):
    piv = day(); n = n_of(dur)
    you_at_door(piv, dur)
    r = D.person(RUNNER, (-1.0, 1.4, 0), SOUTH, '90_16.bvh', n, src_from=280, root=True)
    c = cam(28)
    K.path_cam(c, lambda u: (Vector((0.6 - 0.2 * u, -2.3, 1.35 - 0.3 * u)), Vector((-1.3, 0.2, 0.75 - 0.2 * u))), dur)


# 9. "Thanks." "No problem."   (eye-level two-shot; he bows from the doorway, you nod)
def b8(dur):
    piv = day(); n = n_of(dur)
    you = you_at_door(piv, dur, src=500)
    r = D.person(RUNNER, (-1.25, 0.25, 0), SOUTH, '111_02.bvh', n, src_from=120, root=False)
    c = cam(40); h = (face(you) + face(r)) / 2
    K.path_cam(c, lambda u: (h + Vector((2.2 - 0.3 * u, -0.6 + 0.1 * u, -0.05)), h + Vector((0, 0, -0.1))), dur)


# 10. Then he holds the next door open for you. From very far away.   (mirror of shot 1: now YOU are trapped)
def b9(dur):
    day(); n = n_of(dur)
    far = Vector((-2.6, 42, 0))
    piv = D.door(80); piv.location = (far.x, far.y - 0.6, 0)
    D.person(RUNNER, (-1.35, far.y - 0.85, 0), SOUTH, '111_37.bvh', n, src_from=1, root=False)      # waves you over
    you = D.person(YOU, (-1.2, 4.0, 0), NORTH, '82_08.bvh', n, src_from=500, root=False)
    c = cam(30)       # over your shoulder, zooming in on him waving from the far door
    K.path_cam(c, lambda u: (Vector((-0.75, 2.7, 1.72)), Vector((-1.5, far.y - 1, 1.2)), 30 + 70 * K.ease(u)), dur)


SHOTS = [D.finished(f) for f in (b0, b1, b2, b3, b4, b5, b6, b7, b8, b9)]
