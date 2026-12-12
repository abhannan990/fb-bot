"""AH MARKETS: Why Is the World's Biggest Pile of Gold Hidden Under New York?  (edited reel, low-poly, no advice)
Facts (Federal Reserve Bank of New York, 'Gold Vault' page): 80 ft below street level, 50 ft below sea level, on
Manhattan bedrock; as of 2024 about 507,000 bars, 6,331 metric tons; none of it belongs to the New York Fed (owners:
the US government, foreign governments, central banks, international organisations); only way in = a 90-ton steel
cylinder turning in a 140-ton frame, airtight + watertight; any move or opening (even changing a light bulb) needs a
three-person control group; scale reads to 1/100 of an ounce. Story + edit plan: first3.json 'vault'."""
import bpy, math, random
from mathutils import Vector
from story4 import kit as K
from story4.scenes import gunner as G
from story4.scenes.stripes import L3, mcam, lerp, glassish
from story4.scenes.planedoor import passenger

F = lambda t: 1 + int(round(t * K.FPS))
flat = G.flat
VZ = -24.0                                    # vault floor (80 ft = 24 m below the street)


def gold_mat():
    return bpy.data.materials.get('gold') or K.mat('gold', (0.95, 0.52, 0.04), 0.5, 0.22, emit=(1.0, 0.42, 0.02), es=0.35)


def bar(loc, rot=0.0, m=None, name='bar'):
    """one bar: a trapezoid brick (~25 x 9 x 4.5 cm, shown 2x so it reads)"""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); a, b, c, d, h = 0.26, 0.09, 0.22, 0.07, 0.09
    vs = [bm.verts.new(v) for v in ((-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-c, -d, h), (c, -d, h), (c, d, h), (-c, d, h))]
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([vs[i] for i in f])
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(m or gold_mat()); o.location = loc; o.rotation_euler = (0, 0, rot); o['no_ink'] = 1
    return o


def stack(origin, nx=4, ny=3, nz=6, parent=None, t_in=None, dur=None):
    """bars stacked in alternating layers (like the real compartments); t_in: they pop in layer by layer"""
    out = []; o = Vector(origin)
    for z in range(nz):
        for i in range(nx):
            for j in range(ny):
                if z % 2 == 0: p = o + Vector((i * 0.56, j * 0.2, z * 0.092)); r = 0.0
                else: p = o + Vector((i * 0.56 + 0.0, j * 0.2 + 0.0, z * 0.092)); r = 0.0
                b = bar(p, r)
                if parent: b.parent = parent
                if t_in is not None:
                    tz = t_in + 0.08 * z; b.scale = (0.001,) * 3; b.keyframe_insert('scale', frame=max(1, F(tz) - 1)); b.scale = (1,) * 3; b.keyframe_insert('scale', frame=F(tz) + 1)
                out.append(b)
    return out


def vault_room(n_cages=8, light=True):
    """long vault room at VZ: concrete floor, cage compartments with numbers, bars inside"""
    con = flat('concrete', (0.42, 0.42, 0.44), 0.9); cage = flat('cage', (0.15, 0.16, 0.18), 0.5); num = K.glow('cagenum', (0.95, 0.95, 0.9), 1.5)
    K.box((0, 0, VZ - 0.1), (30, 14, 0.2), con, name='vfloor'); K.box((0, 0, VZ + 4.6), (30, 14, 0.2), con, name='vceil')
    for sd in (-1, 1): K.box((0, sd * 7.0, VZ + 2.3), (30, 0.2, 4.6), con, name='vwall')
    rnd = random.Random(5)
    for k in range(n_cages):
        for sd in (-1, 1):
            x = -12 + 3.2 * k; y = sd * 4.6; c0 = Vector((x, y, VZ))
            for dx in (-1.4, 1.4):
                for dy in (-1.2, 1.2): K.box((x + dx, y + dy, VZ + 1.4), (0.08, 0.08, 2.8), cage, name='cage')
                K.box((x + dx, y, VZ + 2.8), (0.08, 2.4, 0.08), cage, name='cage')
            for j in range(9):
                b = K.cyl((x - 1.4 + 0.35 * j, y - sd * 1.2, VZ + 1.4), 0.02, 2.8, cage, v=6, name='cage'); b['no_ink'] = 1
            t = K.text3d(f'{rnd.randint(10, 99)}', (x, y - sd * 1.22, VZ + 2.6), 0.28, num, name='cagenum'); t.rotation_euler = (math.radians(90), 0, 0 if sd > 0 else math.pi); t['no_ink'] = 1
            stack((x - 0.9, y - 0.25, VZ), nx=4, ny=3, nz=5 + (k % 3))
    if light:
        for x in (-8, 0, 8):
            L = bpy.data.lights.new('vl', 'AREA'); L.energy = 900; L.size = 4; L.color = (1.0, 0.93, 0.8)
            o = bpy.data.objects.new('vl', L); bpy.context.scene.collection.objects.link(o); o.location = (x, 0, VZ + 4.3)


def city(world=True):
    """street level: low-poly towers, a road with cars, sky"""
    if world: G.world()
    K.box((0, 47.0, -0.1), (200, 106, 0.2), flat('pave', (0.5, 0.5, 0.52), 0.9), name='pave')
    K.box((0, -0.75, 0.005), (200, 10.5, 0.02), flat('road', (0.16, 0.16, 0.18), 0.9), name='road')
    rnd = random.Random(8); cols = [(0.55, 0.42, 0.35), (0.7, 0.66, 0.6), (0.35, 0.38, 0.45), (0.62, 0.52, 0.4)]
    for k in range(40):
        x = rnd.uniform(-90, 90); y = rnd.uniform(10, 70); h = rnd.uniform(15, 70); w = rnd.uniform(8, 16)
        if abs(x) < 10 and abs(y) < 14: continue
        K.box((x, y, h / 2), (w, w, h), flat(f'bld{k % 4}', cols[k % 4], 0.8), name='bld')
    K.box((0, 12.5, 12), (24, 8, 24), flat('fed', (0.6, 0.52, 0.42), 0.85), name='bld')         # the fortress-like bank building
    for k in range(6):
        K.box((-10 + 4 * k, 8.45, 6), (1.2, 0.1, 2.6), flat('bwin', (0.12, 0.13, 0.16), 0.4), name='bwin')


def cars(dur, n=8, seed=3):
    rnd = random.Random(seed)
    for k in range(n):
        y = -2.2 if k % 2 else 2.2; v = rnd.uniform(8, 14) * (1 if k % 2 else -1); x0 = rnd.uniform(-60, 60)
        c = K.empty((x0, y, 0.5), name='car'); col = rnd.choice([(0.9, 0.75, 0.05), (0.8, 0.1, 0.1), (0.1, 0.3, 0.8), (0.9, 0.9, 0.9)])
        b = K.box((0, 0, 0.1), (4.2, 1.8, 0.9), flat(f'car{k}', col, 0.4), bevel=0.15, name='carb'); b.parent = c
        t = K.box((0.2, 0, 0.8), (2.2, 1.6, 0.6), flat('carw', (0.12, 0.14, 0.2), 0.3), bevel=0.1, name='carb'); t.parent = c
        for t_ in (0, dur): c.location.x = x0 + v * t_; c.keyframe_insert('location', index=0, frame=F(t_))
        for fc in K.fcurves(c):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


def cutaway(dur):
    """side cut through the ground: street on top, soil, wet layer, grey bedrock, the vault box sitting on the rock"""
    soil = flat('soil', (0.45, 0.3, 0.18), 0.95); rock = flat('bedrock', (0.35, 0.36, 0.4), 0.9); water = K.glow('sealevel', (0.1, 0.45, 1.0), 1.2)
    def blk(x0, x1, y0, y1, z0, z1, m, nm):
        K.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, name=nm)
    blk(-30, 30, -6, 24, -15, 0, soil, 'soil')                                  # everything is cut at y = -6 (diorama face)
    vb0, vb1 = VZ - 0.2, VZ + 5.2
    blk(-30, -9.15, -6, 24, -49, -15, rock, 'rock'); blk(9.15, 30, -6, 24, -49, -15, rock, 'rock')
    blk(-9.15, 9.15, -6, 24, -49, vb0, rock, 'rock'); blk(-9.15, 9.15, -6, 24, vb1, -15, rock, 'rock'); blk(-9.15, 9.15, 6.2, 24, vb0, vb1, rock, 'rock')
    w = K.box((0, -6.05, -15.2), (60, 0.1, 0.25), water, name='sealevel'); w['no_ink'] = 1
    vb = flat('vaultbox', (0.12, 0.12, 0.14), 0.6)
    K.box((0, 6.0, VZ + 2.5), (18, 0.4, 5.0), vb, name='vaultbox'); K.box((0, 0, VZ - 0.1), (18, 12, 0.2), vb, name='vaultbox'); K.box((0, 0, VZ + 5.1), (18, 12, 0.2), vb, name='vaultbox')
    for sd in (-1, 1): K.box((sd * 9.0, 0, VZ + 2.5), (0.3, 12, 5.0), vb, name='vaultbox')
    L = bpy.data.lights.new('vl', 'AREA'); L.energy = 3000; L.size = 10; o = bpy.data.objects.new('vl', L); bpy.context.scene.collection.objects.link(o); o.location = (0, -2, VZ + 4.8)
    for i in range(5): stack((-7 + 3.0 * i, -3.0, VZ), nx=4, ny=4, nz=9)


# ------------------------------------------------------------------ shots
# 0 "Why is the world's biggest pile of gold hidden under New York?"  - glowing stacks, slow push along the cages
def s0(dur):
    G.world(); vault_room(); G.stylize()
    mcam(dur, [(0, dur, L3((-4.2, -3.75, VZ + 1.15), (-4.6, -3.85, VZ + 0.8)), L3((-5.4, -4.75, VZ + 0.3), (-5.7, -4.8, VZ + 0.3)), 24, 0.004)])


# 1 "Under this street, eighty feet down,"  - from the street, the camera sinks straight down through the cut-away ground
def s1(dur):
    city(); cars(dur); cutaway(dur); G.stylize(); td = K.wl('eighty', dur * 0.4)
    mcam(dur, [(0, dur, lambda u: Vector((-2.0, -40.0 + 14.0 * K.ease(u), 3.0 - 24.5 * K.ease(u))), lambda u: Vector((0.0, 0.0, 1.0 - (22.5) * K.ease(u))), 24, 0.004)])


# 2 "sit about half a million gold bars."  - inside: compartment after compartment
def s2(dur):
    G.world(); vault_room(); G.stylize()
    mcam(dur, [(0, dur, L3((10.0, 0.0, VZ + 2.6), (-2.0, 0.0, VZ + 2.0)), L3((6.0, -4.6, VZ + 0.6), (-6.0, -4.6, VZ + 0.6)), 24, 0.004)])


# 3 "That's over six thousand tonnes."  - one compartment fills, layer by layer
def s3(dur):
    G.world(); vault_room(n_cages=2); ts = K.wl('six', 0.2)
    stack((-0.8, -0.3, VZ), nx=4, ny=3, nz=12, t_in=max(0.05, ts - 0.2)); G.stylize()
    mcam(dur, [(0, dur, L3((2.6, -3.6, VZ + 1.2), (2.0, -3.0, VZ + 1.5)), L3((0.0, 0.0, VZ + 0.4), (0.0, 0.0, VZ + 0.6)), 26, 0.004)])


# 4 "Why so deep? It sits right on Manhattan's solid bedrock."  - the side cut: rock layer lights up under the vault
def s4(dur):
    city(); cutaway(dur); G.stylize(); tb = K.wl('bedrock', dur * 0.7)
    rm = bpy.data.materials.get('bedrock')
    if rm:
        p = rm.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (0.6, 0.75, 1.0, 1)
        K.pulse_emit(rm, [(0, 0.0), (tb - 0.05, 0.0), (tb + 0.15, 0.8), (tb + 0.6, 0.25)])
    mcam(dur, [(0, dur, L3((-10.0, -34.0, -6.0), (-8.0, -30.0, -10.0)), L3((0.0, 0.0, -14.0), (0.0, 0.0, -17.0)), 26, 0.004)])


def door(dur, t_turn=None):
    """the only way in: a 90-ton steel cylinder standing in its frame; turns 90 degrees to close (slot lines up / not)"""
    st = K.mat('vaultsteel', (0.5, 0.52, 0.56), 0.9, 0.3); dk = flat('vaultdark', (0.08, 0.08, 0.1), 0.5)
    K.box((0, 2.0, VZ + 5.0), (40, 1.0, 12), flat('dframe', (0.2, 0.2, 0.22), 0.8), name='dframe')
    piv = K.empty((0, 0, VZ), name='cyl')
    c = K.cyl((0, 0, 1.4), 1.5, 2.8, st, v=40, name='cyl'); c.parent = piv
    slot = K.box((0, 0, 1.3), (3.2, 1.0, 2.2), dk, name='slot'); slot.parent = piv
    for k in range(12):
        bolt = K.cyl((1.5 * math.cos(k * math.pi / 6), 1.5 * math.sin(k * math.pi / 6), 2.85), 0.08, 0.06, flat('bolt', (0.8, 0.8, 0.82), 0.3), v=8, name='bolt'); bolt.parent = piv
    if t_turn is not None:
        for t, a in ((0, 0), (t_turn, 0), (t_turn + 1.0, 90)): piv.rotation_euler = (0, 0, math.radians(a)); piv.keyframe_insert('rotation_euler', frame=F(t))
    return piv


# 5 "And there's only one way in:"  +  6 "a ninety-ton steel cylinder that turns to seal it shut."
def s5(dur):
    G.world(); door(dur)
    L = bpy.data.lights.new('dl', 'AREA'); L.energy = 1500; L.size = 5; o = bpy.data.objects.new('dl', L); bpy.context.scene.collection.objects.link(o); o.location = (0, -4, VZ + 5)
    K.box((0, 0, VZ - 0.1), (30, 30, 0.2), flat('concrete', (0.42, 0.42, 0.44), 0.9), name='vfloor'); G.stylize()
    mcam(dur, [(0, dur, L3((0.0, -9.0, VZ + 1.6), (0.0, -7.0, VZ + 1.5)), L3((0, 0, VZ + 1.4), (0, 0, VZ + 1.4)), 26, 0.004)])


def s6(dur):
    G.world(); tt = K.wl('turns', dur * 0.5); door(dur, t_turn=tt - 0.1)
    L = bpy.data.lights.new('dl', 'AREA'); L.energy = 1500; L.size = 5; o = bpy.data.objects.new('dl', L); bpy.context.scene.collection.objects.link(o); o.location = (0, -4, VZ + 5)
    K.box((0, 0, VZ - 0.1), (30, 30, 0.2), flat('concrete', (0.42, 0.42, 0.44), 0.9), name='vfloor')
    p, h = passenger((-2.6, -1.6, VZ + 0.95), math.radians(60), dur, seed=6, shirt=(0.15, 0.2, 0.35)); G.stylize()
    mcam(dur, [(0, dur, L3((-5.5, -7.5, VZ + 4.0), (-4.0, -6.2, VZ + 3.4)), L3((0, 0, VZ + 1.2), (0, 0, VZ + 1.3)), 24, 0.004)])


# 7 "Here's the strange part:"  - slow push on a single bar
def s7(dur):
    G.world(); vault_room(n_cages=3); G.stylize()
    mcam(dur, [(0, dur, L3((-4.4, -2.3, VZ + 1.0), (-5.0, -3.0, VZ + 0.8)), L3((-5.4, -4.6, VZ + 0.4), (-5.4, -4.6, VZ + 0.4)), 30, 0.002)])


# 8 "None of this gold belongs to the bank guarding it."  - big red NO over the stacks (stamp in compose), the cage door shuts
def s8(dur):
    G.world(); vault_room(n_cages=3); G.stylize()
    mcam(dur, [(0, dur, L3((-3.0, 0.0, VZ + 3.6), (-5.0, -0.5, VZ + 3.0)), L3((-8.8, -4.6, VZ + 0.4), (-10.0, -4.6, VZ + 0.4)), 22, 0.004)])


# 9 "It belongs to countries and central banks around the world."  - labelled tags pop up on each compartment
def s9(dur):
    G.world(); vault_room(n_cages=4); G.stylize(); tc = K.wl('countries', 0.5)
    tm = K.glow('tag', (0.1, 0.8, 0.35), 2.0)
    for k, x in enumerate((-12.0, -8.8, -5.6, -2.4)):
        for sd in (-1, 1):
            t = K.box((x, sd * 3.3, VZ + 3.4), (1.6, 0.05, 0.5), tm, name='tag'); t['no_ink'] = 1; ti = tc + 0.12 * (k * 2 + (sd > 0))
            t.scale = (0.001,) * 3; t.keyframe_insert('scale', frame=max(1, F(ti) - 1)); t.scale = (1,) * 3; t.keyframe_insert('scale', frame=F(ti) + 2)
    mcam(dur, [(0, dur, L3((2.0, 0.0, VZ + 2.4), (-0.5, 0.0, VZ + 2.2)), L3((-8.0, -1.0, VZ + 1.8), (-10.0, -1.0, VZ + 1.8)), 24, 0.004)])


# 10 "Even to change a light bulb, three people must be there."  - three workers by a ladder, one bulb flickering
def s10(dur):
    G.world(); vault_room(n_cages=3, light=False)
    L = bpy.data.lights.new('vl', 'AREA'); L.energy = 600; L.size = 4; o = bpy.data.objects.new('vl', L); bpy.context.scene.collection.objects.link(o); o.location = (-4, 0, VZ + 4.3)
    bm = K.mat('bulb', (1, 1, 0.9), 0.0, 0.3, emit=(1.0, 0.95, 0.8), es=0.0); b = K.sphere((0.0, 0.0, VZ + 4.3), 0.2, bm, name='bulb'); b['no_ink'] = 1
    K.pulse_emit(bm, [(i * 0.15, 8.0 if i % 3 else 0.0) for i in range(int(dur / 0.15) + 1)])
    lad = flat('ladder', (0.85, 0.6, 0.1), 0.5)
    for sd in (-1, 1): K.box((0.4, sd * 0.3, VZ + 1.8), (0.08, 0.08, 3.6), lad, name='ladder')
    for k in range(7): K.box((0.4, 0, VZ + 0.4 + 0.5 * k), (0.06, 0.6, 0.06), lad, name='ladder')
    tp = K.wl('three', dur * 0.6)
    for k, (x, y, f) in enumerate(((0.9, -0.2, 120), (-0.8, -1.0, 40), (1.2, -1.6, 140))):
        p, h = passenger((x, y, VZ + 0.95), math.radians(f), dur, seed=10 + k, shirt=(0.15, 0.2, 0.35))
        p.scale = (0.001,) * 3; p.keyframe_insert('scale', frame=max(1, F(tp + 0.15 * k) - 1)); p.scale = (1,) * 3; p.keyframe_insert('scale', frame=F(tp + 0.15 * k) + 2)
    G.stylize()
    mcam(dur, [(0, dur, L3((2.0, -6.5, VZ + 2.4), (1.4, -5.6, VZ + 2.2)), L3((0.2, 0, VZ + 2.0), (0.2, 0, VZ + 1.8)), 24, 0.004)])


# 11 "Every bar is weighed, to a hundredth of an ounce."  - a bar drops on the scale, the readout counts
def s11(dur):
    G.world(); K.box((0, 0, VZ - 0.1), (30, 30, 0.2), flat('concrete', (0.42, 0.42, 0.44), 0.9), name='vfloor')
    K.box((0, 0, VZ + 0.5), (1.4, 1.0, 1.0), flat('scalebody', (0.3, 0.32, 0.35), 0.4), bevel=0.04, name='scale')
    K.box((0, 0, VZ + 1.03), (1.0, 0.7, 0.06), flat('pan', (0.8, 0.8, 0.82), 0.3), name='scale')
    K.box((0, -0.51, VZ + 0.65), (0.9, 0.04, 0.3), K.glow('lcd', (0.2, 1.0, 0.4), 2.0), name='lcd')
    L = bpy.data.lights.new('sl', 'AREA'); L.energy = 500; L.size = 3; o = bpy.data.objects.new('sl', L); bpy.context.scene.collection.objects.link(o); o.location = (0, -2, VZ + 3)
    tw = K.wl('weighed', 0.4); b = bar((0, 0, VZ + 2.2))
    for t, z in ((0, VZ + 2.2), (tw, VZ + 2.2), (tw + 0.25, VZ + 1.06), (tw + 0.3, VZ + 1.1), (tw + 0.35, VZ + 1.06)): b.location.z = z; b.keyframe_insert('location', index=2, frame=F(t))
    G.stylize()
    mcam(dur, [(0, dur, L3((1.0, -3.2, VZ + 1.8), (0.6, -2.6, VZ + 1.5)), L3((0, 0, VZ + 0.95), (0, 0, VZ + 0.9)), 28, 0.003)])


# 12 "The world's gold, hidden under a busy street."  - rise back up to the street, cars pass, pull back
def s12(dur):
    city(); cars(dur); cutaway(dur); G.stylize()
    mcam(dur, [(0, dur, lambda u: Vector((-2.0, -40.0 - 15 * K.ease(u), -25.0 + 40.0 * K.ease(u))), lambda u: Vector((0.0, 0.0, -24.0 + 26.0 * K.ease(u))), 24, 0.004)])


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]
