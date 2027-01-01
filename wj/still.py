"""python still.py NAME scale spp out.exr : one full scene per picture"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *; import world as w
def glow(x, y, z, c=(1, .03, .01), e=30, r=.13, yaw=0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z)); bpy.context.object.scale.y = .35; m = flat(c, .4, e); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*[q * .06 for q in c], 1); bpy.context.object.data.materials.append(m)
def s1():      # tiger at the red light, the city behind it
    street(cross=(3,)); lamps(range(12, 150, 26)); sky('kloofendal_48d_partly_cloudy_puresky', 200, .9, sun=(-.9, -1.0, .95), sune=5)
    animal('tigA', (-1.25, -1.2, 0), 20, at=10); animal('eleB', (2.7, 15, 0), 10, at=20); animal('girA', (-5.2, 21, 0), 25, at=12); animal('zebA', (5.6, 6.6, 0), -25, at=10); animal('rhiB', (-3.4, 33, 0), 0, 'walking', 12); animal('beaB', (-9.2, 8, .15), 30, at=5); animal('girD', (8.8, 34, .15), -30, at=5)
    taxi(-4.6, 12, 0); tlight(.9, 4.2, 3.25); glow(.9, 4.0, 4.28)
    cam((.55, -6.0, .95), (.1, 6, 1.95), 27, 4, (-1.25, -1.2, .8)); return (40, 320)
def s2():      # giraffe at the second floor window
    street(cross=(-14,)); lamps(range(12, 150, 26)); sky('kloofendal_48d_partly_cloudy_puresky', 200, .9, sun=(.9, -1.0, .8), sune=5)
    animal('girA', (-9.3, 6, .15), -62, at=12, h=5.9); animal('eleB', (1, 30, 0), 10, at=20); animal('zebA', (4, 14, 0), 0, at=10); taxi(-3.6, 22, 0)
    cam((-5.6, -.9, 4.3), (-10.1, 8, 5.1), 30, 3.5, (-9.8, 6, 5)); return (40, 320)
def dusk():
    sky('kloppenheim_06_puresky', 120, .35, sun=(.5, 1.6, .25), sune=3.2, sunc=(1, .5, .25))
    for y in range(6, 150, 20):
        for x in (-7.9, 7.9):
            glow(x, y, 5.75, (1, .62, .28), 45, .13)
            if y < 60: l = bpy.data.lights.new('lp', 'POINT'); l.energy = 420; l.color = (1, .66, .34); l.shadow_soft_size = .3; o = bpy.data.objects.new('lp', l); w.S.collection.objects.link(o); o.location = (x * .93, y - .3, 5.5)
def s5(walk=0):      # the new owner: gorilla on the taxi, evening
    street(cross=(-3,)); lamps(range(6, 150, 20)); dusk()
    taxi(0, 4, 8); animal('gorB', (.05, 4.2, 1.5), 8, at=20); animal('tigA', (-3.1, 2.2, 0), 25, at=10); animal('tigB', (3.3, 3.0, 0), -25, at=300); animal('eleB', (3.6, 17, 0), 12, at=20); animal('rhiB', (-4.2, 14, 0), 10, 'walking', 12)
    for x in (-.74, .74): q = mu.Matrix.Rotation(math.radians(8), 3, 'Z') @ V((x, -2.36, .66)); glow(q.x, q.y + 4, q.z, (1, .8, .5), 16, .085)
    l = bpy.data.lights.new('k', 'AREA'); l.energy = 700; l.size = 3; l.color = (1, .78, .55); o = bpy.data.objects.new('k', l); S_().collection.objects.link(o); o.location = (-4, -4, 4.5); o.rotation_euler = (V((0, 4, 2)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    cam((.9, -4.6, .75), (.1, 5, 2.0), 30, 4, (0, 3.6, 2)); return (25, 200)
S_ = lambda: w.S
def forest(R, n=26, y0=8, y1=90, half=45, z=0, gap=2.2):
    P = plants(); g = tex('forest_ground_04', 3.5, tint=(.55, .6, .45)); bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=260, location=(0, 60, z)); o = bpy.context.object; o.data.materials.append(g); t = bpy.data.textures.new('g', 'CLOUDS'); t.noise_scale = 9; d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = 1.6; d.texture_coords = 'GLOBAL'
    for i in range(n):
        y = R.uniform(y0, y1); x = R.choice((-1, 1)) * R.uniform(gap + 1.3 + y * .12, half); put(P[R.choice(('jt', 'by', 'jt', 'palm'))], (x + (14 if x > 0 and z < -5 and y < 26 else 0), y, z - .8), R.uniform(0, 360), R.uniform(.8, 1.35))
    for i in range(n * 9):
        y = R.uniform(y0 - 6, y1 * .7); x = R.choice((-1, 1)) * R.uniform(gap + y * .05, half * .7); k = R.choice(('ban', 'fern', 'fern', 'pac', 'shr', 'cal', 'ant', 'ban')); put(P[k], (x, y, z - .3), R.uniform(0, 360), R.uniform(.8, 1.9))
    return P
def s3(frames=(0,), js=1):      # you, a branch, and something below
    R = random.Random(5); P = forest(R, 34, 4, 60, 34, -15); bk = tex('bark_brown_02', 1.6, tint=(.6, .55, .46), bump=1.5); sky('rooitou_park', 60, .22, sun=(-.5, .7, 1.2), sune=4.2, sunc=(.8, .95, 1), ang=2)
    limb([(-9, 1.0, -1.6), (-5, .4, -.6), (-1.5, 0, -.27), (1.5, .1, -.3), (5, .5, .1), (10, 1.6, 1.3)], [1.0, .6, .4, .34, .27, .16], bk); limb([(-9, 5.6, -4.4), (-4, 4.9, -3.6), (-.5, 4.5, -3.4), (3, 4.4, -3.4), (9, 4.9, -2.6)], [1, .6, .46, .4, .25], bk)
    limb([(-8, 5, -18), (-8.4, 4.6, -8), (-8, 4.2, 0), (-8.6, 4.6, 9), (-8, 5, 20)], [2.6, 1.9, 1.7, 1.6, 1.5], bk)
    man('real_dad', (.0, .33, -.40), 172, 'q_Sitting_Idle_Loop', 5, frames, h=1.8)
    for i in range(16): put(P[R.choice(('jt', 'by', 'jt'))], (R.uniform(-30, 30), R.uniform(-45, -14), -15.8), R.uniform(0, 360), R.uniform(.9, 1.4))
    for i in range(5): put(P['by'], (R.uniform(-26, 20), R.uniform(-20, -12), -14), R.uniform(0, 360), 1.3); animal('jagA', (4.3, 4.5, -2.92), -62, at=8, h=1.05, rng=(0, 58), speed=js)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for i in range(34):      # plants sit where a line straight down meets the bark
        u = i % 2; x = R.uniform(-6, 7); y = (.1 if not u else 4.55) + R.uniform(-.22, .22) + abs(x) * (.06 if not u else .03); z = 1.2 if not u else -1.4
        if (abs(x - .1) < .9 and not u) or (abs(x - 4.7) < 1.5 and u): continue
        ok, hit, _, _, ho, _ = S.ray_cast(dg, (x, y, z), (0, 0, -1), distance=3.5)
        if ok and ho.name.startswith('l') and len(ho.name) < 6: put(P[R.choice(('fern', 'cal', 'ant'))], hit - V((0, 0, .05)), R.uniform(0, 360), R.uniform(.25, .55))
    l = bpy.data.lights.new('fill', 'AREA'); l.energy = 90; l.size = 2.5; l.color = (.75, .92, 1); o = bpy.data.objects.new('fill', l); w.S.collection.objects.link(o); o.location = (2.2, 3.2, 2.4); o.rotation_euler = (V((0, .2, .5)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    l = bpy.data.lights.new('jl', 'AREA'); l.energy = 260; l.size = 1.6; l.color = (.95, 1, .86); o = bpy.data.objects.new('jl', l); w.S.collection.objects.link(o); o.location = (1.9, 3.3, .6); o.rotation_euler = (V((4.1, 4.5, -2.5)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    cam((-1.7, -2.5, 3.5), (1.5, 2.3, -1.15), 26, 5, (4.7, 4.5, -3)); return (5, 40)
def s4():      # the humans' new home
    R = random.Random(11); P = forest(R, 54, 11, 90, 40); sky('kloofendal_48d_partly_cloudy_puresky', 0, .75, sun=(.7, 1.1, 1.1), sune=8, sunc=(1, .88, .62))
    for i in range(90): x = R.choice((-1, 1)) * R.uniform(1.3, 9); put(P[R.choice(('fern', 'fern', 'cal', 'ant', 'shr'))], (x, R.uniform(1.6, 16), -.25), R.uniform(0, 360), R.uniform(.7, 1.4))
    man('real_mom', (-.75, 3.6, .0), 12, 'q_Walk_Loop', 6, h=1.68); man('real_dad', (.55, 4.9, .0), -4, 'q_Walk_Loop', 14, h=1.8); man('real_teen', (1.7, 6.6, .0), -12, 'q_Walk_Loop', 24, h=1.72)
    cam((.25, -.4, 1.05), (.1, 7, 2.0), 27, 4, (0, 4, 1.3)); return (7, 80)
if __name__ == '__main__':
    n, sc, sp, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; w.S = start(); S = w.S; m = globals()[n](); render(out, sc, sp, m, threads=int(os.environ.get('TH', 0)))
