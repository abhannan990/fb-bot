"""Factory Inside 3D (Tier 1, Cycles): How are screws made?  (units: metres, real M6 screw, macro lenses)
Facts (Wikipedia: Threading (manufacturing), Cold heading): headed from wire at 60-400 parts/min; threads are ROLLED between flat dies
(one stationary, one sliding), no swarf; rolled threads up to 10-20 % stronger in tension than cut ones."""
import bpy, bmesh, math
from mathutils import Vector
from story4 import kit as K
from story4.scenes import pencil2 as P

RMAJ, RMIN, PITCH, SL = 0.003, 0.00245, 0.001, 0.030      # M6 x 30
HEAD_R, HEAD_H = 0.0056, 0.0025
YEL = (255, 214, 10)
Z0 = 0.95                                                  # working height above the floor (machine bed top)


def zinc(): return K.brushed('zinc', col=(0.72, 0.73, 0.74), rough=0.22, scale=(1.0, 1.0, 30.0))
def tool_steel(): return K.brushed('tool', col=(0.36, 0.37, 0.38), rough=0.26)
def oily(): return K.brushed('wire', col=(0.42, 0.40, 0.37), rough=0.3, scale=(1.0, 1.0, 40.0))


def threaded(loc, length=SL, m=None, name='thread'):
    """real helical thread: V profile turned by a Screw modifier around a core cylinder; root empty at the shank's top centre"""
    root = K.empty(loc, name=name)
    me = bpy.data.meshes.new(name + '_prof'); bm = bmesh.new()
    a = bm.verts.new((RMIN, 0, -PITCH / 2)); b = bm.verts.new((RMAJ, 0, 0)); c = bm.verts.new((RMIN, 0, PITCH / 2))
    bm.edges.new((a, b)); bm.edges.new((b, c)); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m or zinc())
    turns = int(length / PITCH) - 1
    sc = o.modifiers.new('screw', 'SCREW'); sc.axis = 'Z'; sc.screw_offset = -PITCH; sc.iterations = turns
    sc.steps = 24; sc.render_steps = 48; sc.use_smooth_shade = True; sc.use_merge_vertices = True
    o.location = (0, 0, -PITCH); o.parent = root
    core = K.cyl((0, 0, -length / 2), RMIN * 1.002, length, m or zinc(), v=48, name='core'); core.parent = root; core.location = (0, 0, -length / 2)
    tip = K.cone((0, 0, -length - 0.0012), RMIN, 0.0006, 0.0024, m or zinc(), rot=(math.pi, 0, 0), v=48, name='tip'); tip.parent = root
    tip.location = (0, 0, -length - 0.0012)
    return root


def head(root, cross=True, m=None, t_cross=None):
    """pan head on top of a shank root; cross recess cut by a cutter that can be keyed in"""
    h = K.sphere((0, 0, 0), 1.0, m or zinc(), name='head'); h.parent = root; h.location = (0, 0, 0.0002); h.scale = (HEAD_R, HEAD_R, HEAD_H)
    bpy.ops.object.select_all(action='DESELECT')
    bm_cut = K.box((0, 0, -HEAD_H), (HEAD_R * 3, HEAD_R * 3, HEAD_H * 2), name='headcut'); bm_cut.parent = root; bm_cut.location = (0, 0, -HEAD_H)
    bm_cut.display_type = 'WIRE'; bm_cut.hide_render = True
    b = h.modifiers.new('flat', 'BOOLEAN'); b.object = bm_cut; b.operation = 'DIFFERENCE'
    if cross:
        cut = K.empty(name='crosscut'); cut.parent = root
        for rz in (0, math.pi / 2):
            c = K.box((0, 0, 0), (0.0042, 0.0011, 0.004), name='cross'); c.parent = cut; c.rotation_euler = (0, 0, rz)
            c.display_type = 'WIRE'; c.hide_render = True
            bb = h.modifiers.new('x', 'BOOLEAN'); bb.object = c; bb.operation = 'DIFFERENCE'
        up = (0, 0, HEAD_H + 0.0035)
        if t_cross is None: cut.location = (0, 0, HEAD_H + 0.0006)
        else: K.key(cut, 'location', [(t_cross - 0.25, up), (t_cross, (0, 0, HEAD_H + 0.0006)), (t_cross + 0.2, (0, 0, HEAD_H + 0.0006))])
    return h


def sleeve(root, t0, t1, length=SL):
    """plain blank skin over the thread: shrinks from full blank radius to below the root -> the thread appears out of it"""
    s = K.cyl((0, 0, 0), 1.0, length * 0.985, zinc(), v=64, name='blank'); s.parent = root; s.location = (0, 0, -length / 2 - 0.0002)
    K.key(s, 'scale', [(t0, (RMAJ * 0.985, RMAJ * 0.985, 1.0)), (t1, (RMIN * 0.97, RMIN * 0.97, 1.0))])
    return s


def die(loc, length=0.11, m=None, name='die'):
    """flat thread-rolling die: steel block with fine horizontal ridges on its working face (-Y side is the face)"""
    root = K.empty(loc, name=name)
    blk = K.box((0, 0.012, 0), (length, 0.024, 0.04), m or tool_steel(), bevel=0.001, name='dieblock'); blk.parent = root; blk.location = (0, 0.012, 0)
    r = K.box((0, 0, 0), (length, 0.0007, 0.0007), m or tool_steel(), name='ridge'); r.parent = root; r.rotation_euler = (math.radians(45), 0, 0)
    r.location = (0, 0.0002, -0.017)
    ar = r.modifiers.new('arr', 'ARRAY'); ar.use_relative_offset = False; ar.use_constant_offset = True
    ar.constant_offset_displace = (0, PITCH / math.sqrt(2), PITCH / math.sqrt(2)); ar.count = 34      # offsets are in the ridge's rotated frame
    return root


def roll_rig(t0, t1, travel=0.05):
    """blank standing between two flat dies: front die fixed, back die slides +X; the blank rolls +X at half speed and turns"""
    gap = RMAJ
    fixed = die((0.02, -gap, Z0 + 0.02)); fixed.rotation_euler = (0, 0, math.pi)       # face toward +Y
    mov = die((0.02, gap, Z0 + 0.02))
    K.key(mov, 'location', [(t0, (0.02 - travel, gap, Z0 + 0.02)), (t1, (0.02 + travel, gap, Z0 + 0.02))], interp='LINEAR')
    root = threaded((0, 0, Z0 + 0.04)); head(root)
    K.point('gaplight', (0.09, 0.0, Z0 + 0.06), 2.5, (1.0, 0.95, 0.9), r=0.01)        # light down the die gap
    sleeve(root, t0, t1)
    K.key(root, 'location', [(t0, (-travel / 2, 0, Z0 + 0.04)), (t1, (travel / 2, 0, Z0 + 0.04))], interp='LINEAR')
    turns = travel / (2 * math.pi * RMAJ)
    K.key(root, 'rotation_euler', [(t0, (0, 0, 0)), (t1, (0, 0, -turns * 2 * math.pi))], interp='LINEAR')
    return root, fixed, mov


def shop():
    P.factory('machine_shop_02', 0.9, 0.6, props=True)
    return P.bench((0, 0.1, 0), (1.4, 0.7, Z0), top_mat=P.machine_bed())


cam = P.cam
num = lambda txt, t_in, t_out=None: K.overlay(txt, t_in, t_out, col=YEL)


# 1. Screw threads aren't cut. They're squeezed.   (macro: the thread grows out of the blank between the dies)
def s0(dur):
    shop(); roll_rig(0.0, dur)
    c = cam(90)          # looking down the gap between the die faces: the blank rolls toward the lens
    K.path_cam(c, lambda u: ((0.17 - 0.03 * u, -0.006, Z0 + 0.075 - 0.01 * u), (0.012 * u, 0, Z0 + 0.024)), dur)


# 2. It starts as a coil of steel wire.
def s1(dur):
    shop()
    m = oily(); n = 14; R = 0.32; pts = []
    for i in range(n * 48 + 1):
        a = i / 48 * 2 * math.pi; pts.append((-0.9 + R * math.cos(a), -0.5 + R * math.sin(a), 0.02 + 0.0065 * i / 48))
    K.poly_curve(pts, 0.0045, m, 'coil')
    feed = [(-0.9 + R, -0.5, 0.02 + 0.0065 * n), (-0.45, -0.25, 0.7), (-0.2, 0.0, Z0 + 0.03), (0.4, 0.0, Z0 + 0.03)]
    K.poly_curve(feed, 0.0045, m, 'feed')
    K.box((0.55, 0.0, Z0 + 0.1), (0.35, 0.3, 0.2), K.brushed('header', col=(0.16, 0.17, 0.18), rough=0.35), bevel=0.01, name='header')
    c = cam(35)
    K.path_cam(c, lambda u: ((-1.35 + 0.25 * u, -1.25 + 0.15 * u, 0.42 + 0.25 * u), (-0.85 + 0.35 * u, -0.45 + 0.15 * u, 0.08 + 0.35 * u)), dur)


# 3. A machine snips off a short piece and hammers one end into a head.   (cold heading: the head mushrooms out)
def s2(dur):
    shop(); ts = dur * 0.45
    blk = K.box((0, 0, Z0 + 0.02), (0.06, 0.06, 0.04), tool_steel(), bevel=0.002, name='dieblock')
    root = K.empty((0, 0, Z0 + 0.04 + SL), name='blank')
    K.cyl((0, 0, -SL / 2), RMAJ * 0.985, SL, zinc(), v=48, name='rod').parent = root
    stub = K.cyl((0, 0, 0.002), RMAJ * 0.985, 0.004, zinc(), v=48, name='stub'); stub.parent = root
    K.key(stub, 'scale', [(ts - 0.02, (1, 1, 1)), (ts + 0.06, (0.0, 0.0, 0.0))])
    h = head(root, cross=False); K.key(h, 'scale', [(ts - 0.02, (RMAJ, RMAJ, 0.0005)), (ts + 0.06, (HEAD_R, HEAD_R, HEAD_H))])
    punch = K.cyl((0, 0, 0), 0.012, 0.05, tool_steel(), v=48, name='punch')
    K.key(punch, 'location', [(0, (0, 0, Z0 + 0.13)), (ts, (0, 0, Z0 + 0.04 + SL + HEAD_H + 0.025)), (ts + 0.25, (0, 0, Z0 + 0.04 + SL + HEAD_H + 0.025)), (dur, (0, 0, Z0 + 0.12))])
    c = cam(85); tgt = Vector((0, 0, Z0 + 0.04 + SL + 0.004))
    K.path_cam(c, lambda u: (tgt + Vector((0.09 - 0.02 * u, -0.13 + 0.02 * u, 0.02)), tgt), dur)
    K.shake_impact(c, ts, amp=0.0015)
    num('UP TO 400 A MINUTE', dur * 0.55)


# 4. A second punch stamps the cross into the head.
def s3(dur):
    shop(); ts = dur * 0.5
    root = K.empty((0, 0, Z0 + 0.05), name='screw')
    K.cyl((0, 0, -SL / 2), RMAJ * 0.985, SL, zinc(), v=48, name='rod').parent = root
    head(root, cross=True, t_cross=ts)
    tool = K.empty(name='crosspunch'); tool.parent = root
    for rz in (0, math.pi / 2):
        t = K.box((0, 0, 0.012), (0.0042, 0.0011, 0.024), tool_steel(), name='blade'); t.parent = tool; t.rotation_euler = (0, 0, rz)
    K.cyl((0, 0, 0.034), 0.006, 0.022, tool_steel(), v=32, name='shank').parent = tool
    K.key(tool, 'location', [(0, (0, 0, HEAD_H + 0.02)), (ts, (0, 0, HEAD_H + 0.0006)), (ts + 0.15, (0, 0, HEAD_H + 0.0006)), (dur, (0, 0, HEAD_H + 0.02))])
    c = cam(100); tgt = Vector((0, 0, Z0 + 0.05 + HEAD_H))
    K.path_cam(c, lambda u: (tgt + Vector((0.05 + 0.02 * u, -0.07 + 0.03 * u, 0.06 - 0.01 * u)), tgt), dur)


# 5. Then it rolls between two steel dies. One fixed, one sliding.
def s4(dur):
    shop(); roll_rig(0.0, dur)
    c = cam(45)
    K.path_cam(c, lambda u: ((0.24 - 0.03 * u, -0.1 + 0.04 * u, Z0 + 0.16 - 0.03 * u), (0.0, 0, Z0 + 0.02)), dur)
    num('1 FIXED  ·  1 SLIDING', dur * 0.35)


# 6. The ridges press the steel into a thread. Nothing is cut away.   (macro from above the fixed die's edge)
def s5(dur):
    shop(); root, fixed, mov = roll_rig(0.0, dur)
    c = cam(100)
    K.path_cam(c, lambda u: ((0.12, -0.004 - 0.003 * u, Z0 + 0.03 + 0.012 * u), (0.0 + 0.02 * u, 0, Z0 + 0.022)), dur)
    num('0 CHIPS', dur * 0.45)


# 7. That makes rolled threads up to twenty percent stronger.   (two finished screws turning on the bed)
def s6(dur):
    shop()
    for y in (-0.008, 0.008):
        r = threaded((0.016, y, Z0 + HEAD_R * 0.98)); head(r)
        K.key(r, 'rotation_euler', [(0, (0.0, math.pi / 2, 0)), (dur, (0.9, math.pi / 2, 0))], interp='LINEAR')
    c = cam(80); tgt = Vector((0, 0, Z0 + 0.004))
    K.path_cam(c, lambda u: (tgt + Vector((-0.06 + 0.04 * u, -0.12 + 0.01 * u, 0.06 - 0.01 * u)), tgt), dur)
    num('UP TO 20% STRONGER', dur * 0.3)


# 8. Your screw was never cut. It was squeezed.   (back to the macro of shot 1: loop)
def s7(dur):
    shop(); roll_rig(-dur, 0.0001)                       # thread already formed; rig at the start pose of shot 1
    c = cam(90)
    K.path_cam(c, lambda u: ((0.15 + 0.02 * u, -0.006, Z0 + 0.07 + 0.005 * u), (0.0, 0, Z0 + 0.024)), dur)


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7]
