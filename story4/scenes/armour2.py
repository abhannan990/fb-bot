"""Military Machines 3D (Tier 1, Cycles): Why is tank armour slanted?   v2 with the pencil-v2 quality rules:
real-scale ballistics test hall (Poly Haven CC0 HDRI + textures + props), brushed steel, no depth of field, barely-there motion blur,
cut-away plates (the shell path glows on the cut face) instead of dark x-ray shots, labels as big 2D text held on screen."""
import bpy, math
from mathutils import Vector
from story4 import kit as K
from story4.scenes import armour as A
from story4.scenes import pencil2 as P

T, L, W, H = A.T, A.L, A.W, A.H
YEL = (255, 214, 10)
HOT = A.HOT


def armour_steel(): return K.brushed('armour', col=(0.30, 0.31, 0.32), rough=0.3, scale=(1.0, 40.0, 1.0))


def hall():
    """ballistics test hall: warehouse HDRI, worn concrete, a heavy backstop wall, props kept at the edges"""
    K.hdri('empty_warehouse_01', 1.0, 0.9)
    sc = bpy.context.scene; sc.view_settings.exposure = 0.35
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0)); fl = bpy.context.object
    fl.data.materials.append(K.pbr('hangar_concrete_floor', scale=0.35))
    K.box((2.6, 0, 1.5), (0.3, 6.0, 3.0), K.pbr('painted_metal_shutter', scale=0.5), name='backstop')
    for name, loc, rot in [('worn_metal_rack', (2.0, 3.2, 0), (0, 0, 1.5)), ('wooden_crate_01', (1.6, -2.4, 0), (0, 0, 0.3)),
                           ('wooden_crate_01', (1.7, -2.35, 0.5), (0, 0, 0.8)), ('old_military_compressor', (-1.8, 3.0, 0), (0, 0, -0.6)),
                           ('metal_tool_chest', (-2.2, -2.8, 0), (0, 0, 0.9))]:
        try: K.model(name, loc, rot, 1.0)
        except Exception as e: print('model fail', name, e)
    K.area('key', (-1.4, -1.8, 2.8), 260, 1.2, (1.0, 0.9, 0.78), tgt=(0.2, 0, 0.5))
    K.area('rim', (1.2, 1.9, 2.0), 180, 0.8, (0.7, 0.82, 1.0), tgt=(0.2, 0, 0.4))
    return fl


def stand(piv_x=0.0, y0=0.0, wy=W):
    """heavy steel test stand the plate is bolted into (two posts + base rails)"""
    m = K.brushed('stand', col=(0.12, 0.125, 0.13), rough=0.4)
    for s in (-1, 1):
        K.box((piv_x + 0.15, y0 + s * (wy / 2 + 0.06), 0.03), (0.9, 0.1, 0.06), m, bevel=0.005, name='rail')
    return m


def cam(lens): return P.cam(lens)


def num(txt, t_in, t_out=None): K.overlay(txt, t_in, t_out, col=YEL)


def cut_plate(theta, x0=0.0):
    """plate cut in half along its width: the cut face (at y=0) shows the steel's thickness"""
    piv = A.plate(theta, x0=x0, half=True, m=armour_steel())
    cutm = K.mat('cutface', (0.55, 0.56, 0.58), 1.0, 0.18)
    f = K.box((T / 2, -0.0015, L / 2), (T, 0.003, L), cutm, name='cutface'); f.parent = piv
    return piv


def path(theta, t0, t1, x0=0.0):
    a, b = x0 + A.hit_x(theta), x0 + A.exit_x(theta)
    K.draw_in(K.line((x0 - 1.2, -0.006, H), (a, -0.006, H), 0.004, K.glow('appr', (0.95, 0.95, 1.0), 3.0), 'appr'), t0 - 0.45, t0)
    p = K.line((a, -0.007, H), (b, -0.007, H), 0.011, K.glow('path', HOT, 7.0), 'path'); K.draw_in(p, t0, t1)
    return p


# 1. Why is tank armour slanted?   (shell in slow motion an inch from a sloped plate, orbit)
def s0(dur):
    hall(); c = cam(40); A.plate(60, m=armour_steel()); stand()
    s = A.shell(); A.fly(s, [(0, A.SH0), (dur, (A.SH0[0] + 0.08, 0, H))], spin=0.6)
    K.path_cam(c, A.cam0, dur)


# 2. Take a steel plate one hundred millimetres thick.
def s1(dur):
    hall(); c = cam(35)
    piv = A.plate(0, m=armour_steel()); stand(); A.ruler(piv, 0.35)
    K.path_cam(c, lambda u: ((-1.25 + 0.3 * u, -1.9 + 0.4 * u, 0.75 + 0.3 * u), (0.0, 0, 0.72 + 0.1 * u)), dur)
    num('100 mm', dur * 0.3)


# 3. A shell flying level goes straight through those hundred millimetres.   (cut-away: straight path)
def s2(dur):
    hall(); c = cam(45); cut_plate(0); stand()
    s = A.shell(); A.fly(s, [(0, (-0.9, 0.12, H)), (dur, (0.55, 0.12, H))], spin=3)
    path(0, dur * 0.42, dur * 0.62)
    K.path_cam(c, lambda u: ((0.02 - 0.1 * u, -1.45 + 0.2 * u, H + 0.12), (0.02, 0, H)), dur)
    num('100 mm', dur * 0.6)


# 4. Now tilt the same plate sixty degrees.
def s3(dur):
    hall(); c = cam(35)
    piv = A.plate(0, m=armour_steel()); stand(); A.ruler(piv, 0.0)
    K.key(piv, 'rotation_euler', [(0.15, (0, 0, 0)), (dur * 0.8, (0, math.radians(60), 0))])
    A.arc(60, 0.15, dur * 0.8)
    K.path_cam(c, lambda u: ((-0.7 + 0.35 * u, -2.1 + 0.2 * u, 0.65), (0.2 + 0.1 * u, 0, 0.5)), dur)
    num('60°', dur * 0.55)


# 5. The shell now has to cross two hundred millimetres of steel.   (cut-away: long diagonal path)
def s4(dur):
    hall(); c = cam(42); cut_plate(60); stand()
    hx = A.hit_x(60)
    s = A.shell(); A.fly(s, [(0, (-0.7, 0.12, H)), (dur * 0.45, (hx - 0.05, 0.12, H)), (dur, (hx + 0.04, 0.12, H))], spin=1)
    path(60, dur * 0.4, dur * 0.7)
    mid = (hx + A.exit_x(60)) / 2
    K.path_cam(c, lambda u: ((mid - 0.4 + 0.25 * u, -1.6 + 0.3 * u, H + 0.28 - 0.08 * u), (mid - 0.05, 0, H + 0.05)), dur)
    num('200 mm', dur * 0.62)


# 6. The plate didn't get thicker. The path did.   (both cut plates side by side)
def s5(dur):
    hall(); c = cam(24)
    for x0, th in [(-0.65, 0), (0.05, 60)]:
        piv = cut_plate(th, x0=x0); A.ruler(piv, 0.1)
        a, b = x0 + A.hit_x(th), x0 + A.exit_x(th)
        K.draw_in(K.line((a, -0.007, H), (b, -0.007, H), 0.011, K.glow('path', HOT, 7.0), 'path'), 0.3, 0.8)
    stand(-0.3, wy=W)
    K.path_cam(c, lambda u: ((0.05 + 0.1 * u, -2.6 + 0.2 * u, 0.85 - 0.08 * u), (0.1 + 0.06 * u, 0.0, 0.5)), dur)
    num('SAME STEEL', dur * 0.15, dur * 0.55); num('LONGER PATH', dur * 0.58)


# 7. Hit steep enough, and shells can even bounce off.   (ricochet, sparks)
def s6(dur):
    hall()
    th = 75; c = cam(30); A.plate(th, m=armour_steel()); stand()
    hx = A.hit_x(th); hit = Vector((hx, 0, H)); n = Vector((-math.cos(math.radians(th)), 0, math.sin(math.radians(th))))
    d = Vector((1, 0, 0)); r = (d - 2 * d.dot(n) * n).normalized()
    th_ = dur * 0.4; s = A.shell()
    K.key(s, 'location', [(0, (hx - 1.3, 0, H)), (th_, tuple(hit - Vector((0.07, 0, 0)))), (dur, tuple(hit + r * 2.6 + Vector((0, -0.35, 0))))], interp='LINEAR')
    up = math.atan2(r.z, r.x)
    K.key(s, 'rotation_euler', [(0, (0, 0, 0)), (th_, (4 * math.pi, 0, 0)), (dur, (5 * math.pi, -up - 1.3, -0.4))], interp='LINEAR')
    K.sparks(tuple(hit), tuple(r + n * 0.4), th_, n=80, speed=2.6, spread=0.55)
    fl = K.point('flash', tuple(hit + n * 0.05), 0, (1.0, 0.6, 0.25))
    for t, e in [(th_ - 0.04, 0), (th_, 260), (th_ + 0.25, 0)]:
        fl.data.energy = e; fl.data.keyframe_insert('energy', frame=1 + int(t * K.FPS))
    cp = hit + r * 1.05 + Vector((0, -0.45, -0.15))
    K.path_cam(c, lambda u: (cp + Vector((-0.12 * u, 0.04 * u, 0.0)), hit.lerp(hit + r * 0.3, u)), dur)
    num('RICOCHET', th_ + 0.1)


# 8. That's why the T-34's forty-five millimetre front plate was set at sixty degrees.   (tank in a test yard)
def s7(dur):
    K.hdri('factory_yard', 1.0, 2.4)
    sc = bpy.context.scene; sc.view_settings.exposure = 0.25
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    bpy.ops.mesh.primitive_plane_add(size=200); gr = bpy.context.object; gr.data.materials.append(K.pbr('hangar_concrete_floor', scale=0.2))
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.6; sun.color = (1.0, 0.85, 0.65); sun.angle = math.radians(1.5)
    so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(-125))
    gx, gz = A.tank(t_glow=dur * 0.3)
    c = cam(26); c.data.clip_end = 400
    K.path_cam(c, lambda u: (Vector((-8.6 + 1.2 * u, -5.4 + 2.6 * u, 1.3 + 0.2 * u)), Vector((gx + 1.2, 0.0, 1.2))), dur)
    num('45 mm', dur * 0.3, dur * 0.62); num('AT 60° = ~90 mm', dur * 0.62)


# 9. And why almost every tank since is slanted.   (back to the slow-motion shell: loop)
def s8(dur):
    hall(); c = cam(40); A.plate(60, m=armour_steel()); stand()
    s = A.shell(); A.fly(s, [(0, (A.SH0[0] - 0.12, 0, H)), (dur, A.SH0)], spin=0.6)
    K.path_cam(c, lambda u: A.cam0(0.45 * (1 - u)), dur)        # orbit runs backwards into shot 1's first frame (loop)


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8]
