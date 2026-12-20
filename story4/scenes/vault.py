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
    return bpy.data.materials.get('gold') or K.mat('gold', (1.0, 0.58, 0.06), 0.65, 0.28, emit=(1.0, 0.45, 0.02), es=0.18)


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
    yl = flat('safety', (0.95, 0.75, 0.1), 0.6)                       # yellow safety lines + a wall band so rooms aren't flat grey
    for sd in (-1, 1):
        K.box((0, sd * 2.9, VZ + 0.005), (30, 0.12, 0.01), yl, name='safety')
        K.box((0, sd * 6.88, VZ + 1.0), (30, 0.04, 0.5), flat('band', (0.25, 0.35, 0.5), 0.7), name='band')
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
            stack((x - 0.9, y - 0.25, VZ), nx=4, ny=3, nz=11 + 2 * (k % 3))
    if light:
        for x in (-8, 0, 8):
            L = bpy.data.lights.new('vl', 'AREA'); L.energy = 1600; L.size = 5; L.color = (1.0, 0.93, 0.8)
            o = bpy.data.objects.new('vl', L); bpy.context.scene.collection.objects.link(o); o.location = (x, 0, VZ + 4.3)


def city(world=True, narrow=False):
    """street level: low-poly towers, a road with cars, sky. narrow: a diorama block x +-12, y -6..20 (cut-away shots)"""
    if world: G.world()
    if narrow:
        K.box((0, 7.0, -0.1), (24, 26, 0.2), flat('pave', (0.5, 0.5, 0.52), 0.9), name='pave')
        K.box((0, -1.0, 0.005), (24, 10.0, 0.02), flat('road', (0.16, 0.16, 0.18), 0.9), name='road')
        for x in (-8, -3, 2, 7):
            K.box((x, -1.0, 0.02), (2.0, 0.25, 0.01), flat('lane', (0.95, 0.85, 0.2), 0.5), name='lane')
        cols = [(0.55, 0.42, 0.35), (0.7, 0.66, 0.6), (0.35, 0.38, 0.45), (0.62, 0.52, 0.4)]
        for k, (x, y, w, h) in enumerate(((-8.5, 14, 6, 34), (8.5, 15, 6, 46), (-2, 17, 5, 22), (3, 18, 5, 58))):
            K.box((x, y, h / 2), (w, w, h), flat(f'bld{k % 4}', cols[k % 4], 0.8), name='bld')
            for r in range(int(h / 3)):
                K.box((x, y - w / 2 - 0.03, 2.0 + 3 * r), (w * 0.8, 0.05, 1.0), flat('bwin', (0.12, 0.13, 0.16), 0.4), name='bwin')
        K.box((0, 8.0, 6), (12, 6, 12), flat('fed', (0.6, 0.52, 0.42), 0.85), name='bld')
        for k in range(5):
            K.box((-4 + 2 * k, 4.97, 6), (0.8, 0.06, 2.6), flat('bwin', (0.12, 0.13, 0.16), 0.4), name='bwin')
        return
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


def cars(dur, n=8, seed=3, narrow=False):
    rnd = random.Random(seed)
    for k in range(n):
        y = -3.0 if k % 2 else 1.0; v = rnd.uniform(8, 14) * (1 if k % 2 else -1); x0 = rnd.uniform(-60, 60)
        if narrow:
            if k >= 4: continue
            v *= 0.35; x0 = (-8, 6, -2, 9)[k]
        c = K.empty((x0, y, 0.5), name='car'); col = rnd.choice([(0.9, 0.75, 0.05), (0.8, 0.1, 0.1), (0.1, 0.3, 0.8), (0.9, 0.9, 0.9)])
        b = K.box((0, 0, 0.1), (4.2, 1.8, 0.9), flat(f'car{k}', col, 0.4), bevel=0.15, name='carb'); b.parent = c
        t = K.box((0.2, 0, 0.8), (2.2, 1.6, 0.6), flat('carw', (0.12, 0.14, 0.2), 0.3), bevel=0.1, name='carb'); t.parent = c
        for t_ in (0, dur): c.location.x = x0 + v * t_; c.keyframe_insert('location', index=0, frame=F(t_))
        for fc in K.fcurves(c):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


def cutaway(dur, gold=True):
    """12 Dec v2: a clean cross-section DIAGRAM (like a textbook cut): narrow slab of ground cut at y = -6, banded soil,
    glowing sea-level line, dark bedrock with chunks, an elevator shaft from the street, the lit vault box full of gold,
    and a person for scale. Narrow (x +-12) so it fills a portrait frame."""
    s1_ = flat('soil', (0.52, 0.34, 0.2), 0.95); s2_ = flat('soil2', (0.42, 0.27, 0.16), 0.95)
    rock = flat('bedrock', (0.3, 0.31, 0.36), 0.9); rock2 = flat('bedrock2', (0.42, 0.43, 0.48), 0.9)
    water = K.glow('sealevel', (0.1, 0.55, 1.0), 3.0)
    def blk(x0, x1, y0, y1, z0, z1, m, nm):
        K.box(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), m, name=nm)
    X = 12.0; vb0, vb1 = VZ - 0.3, VZ + 5.3
    for k, (z0, z1) in enumerate(((-4, 0), (-8, -4), (-12, -8), (-15, -12))):     # soil bands
        blk(-X, X, -6, 20, z0, z1 - 0.02 * 0, s1_ if k % 2 == 0 else s2_, 'soil')
    blk(-X, X, -6, 20, -40, -15, rock, 'rock')                                   # bedrock (vault box drawn in front of it)
    rnd = random.Random(4)
    for k in range(26):                                                          # lighter rock chunks on the cut face
        x = rnd.uniform(-X + 1, X - 1); z = rnd.uniform(-39, -16)
        if abs(x) < 9.6 and vb0 - 0.6 < z < vb1 + 0.6: continue
        c = K.box((x, -6.05, z), (rnd.uniform(0.8, 2.2), 0.1, rnd.uniform(0.5, 1.2)), rock2, name='rockchip'); c.rotation_euler = (0, rnd.uniform(-0.4, 0.4), 0)
    w = K.box((0, -6.95, -15.0), (2 * X + 0.4, 0.1, 0.22), water, name='sealevel'); w['no_ink'] = 1
    sh = flat('shaft', (0.1, 0.1, 0.12), 0.6)                                    # elevator shaft street -> vault
    K.box((-7.0, -6.08, (0 + vb1) / 2), (1.6, 0.1, -vb1), sh, name='shaft')
    car = K.box((-7.0, -6.15, -6.0), (1.2, 0.1, 1.4), K.glow('lift', (1.0, 0.85, 0.4), 1.5), name='lift'); car['no_ink'] = 1
    for t, z in ((0, -2.0), (dur, -20.0)): car.location.z = z; car.keyframe_insert('location', index=2, frame=F(t))
    hole = flat('vaultin', (0.75, 0.74, 0.7), 0.8)                              # the vault: a bright room cut open
    K.box((0, -6.2, (vb0 + vb1) / 2), (19.0, 0.2, vb1 - vb0), hole, name='vaultbox')
    frame_m = flat('vaultframe', (0.08, 0.08, 0.1), 0.5)
    for z in (vb0, vb1): K.box((0, -6.9, z), (19.4, 0.12, 0.4), frame_m, name='vaultframe')
    for x in (-9.6, 9.6): K.box((x, -6.9, (vb0 + vb1) / 2), (0.4, 0.12, vb1 - vb0 + 0.4), frame_m, name='vaultframe')
    L = bpy.data.lights.new('vl', 'AREA'); L.energy = 2500; L.size = 12; o = bpy.data.objects.new('vl', L); bpy.context.scene.collection.objects.link(o); o.location = (0, -9, VZ + 4.5)
    if gold:
        for i in range(6): stack((-8.0 + 2.9 * i, -6.55, VZ), nx=4, ny=1, nz=14)
    p, _ = passenger((5.0, -6.9, VZ + 0.95), math.radians(90), dur, seed=7, shirt=(0.15, 0.2, 0.35))
    return car


# ------------------------------------------------------------------ shots
# 0 "Why is the world's biggest pile of gold hidden under New York?"  - glowing stacks, slow push along the cages
def s0(dur):
    G.world(); vault_room(); G.stylize()
    mcam(dur, [(0, dur, L3((-4.2, -3.75, VZ + 1.15), (-4.6, -3.85, VZ + 0.8)), L3((-5.4, -4.75, VZ + 0.3), (-5.7, -4.8, VZ + 0.3)), 24, 0.004)])


# 1 "Under this street, eighty feet down,"  - from the street, the camera sinks straight down through the cut-away ground
def s1(dur):
    city(narrow=True); cars(dur, narrow=True); cutaway(dur); G.stylize(); td = K.wl('eighty', dur * 0.4)
    mcam(dur, [(0, dur, lambda u: Vector((0.0, -34.0 + 6.0 * K.ease(u), 4.0 - 22.0 * K.ease(u))), lambda u: Vector((0.0, 0.0, 0.0 - 21.5 * K.ease(u))), 26, 0.004)])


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
    city(narrow=True); cars(dur, narrow=True); cutaway(dur); G.stylize(); tb = K.wl('bedrock', dur * 0.7)
    rm = bpy.data.materials.get('bedrock')
    if rm:
        p = rm.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (0.6, 0.75, 1.0, 1)
        K.pulse_emit(rm, [(0, 0.0), (tb - 0.05, 0.0), (tb + 0.15, 0.8), (tb + 0.6, 0.25)])
    mcam(dur, [(0, dur, L3((-6.0, -62.0, -14.0), (-3.0, -58.0, -15.0)), L3((0.0, 0.0, -16.0), (0.0, 0.0, -16.5)), 30, 0.004)])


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
    mcam(dur, [(0, dur, L3((-0.5, -1.2, VZ + 2.6), (-3.0, -1.0, VZ + 2.4)), L3((-9.0, -3.6, VZ + 1.6), (-11.0, -3.4, VZ + 1.8)), 20, 0.004)])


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
    K.box((0, 4.0, VZ + 2.3), (30, 0.2, 4.6), flat('concrete', (0.42, 0.42, 0.44), 0.9), name='vwall')
    K.box((0, 3.88, VZ + 1.0), (30, 0.04, 0.5), flat('band', (0.25, 0.35, 0.5), 0.7), name='band')
    tw = K.wl('weighed', 0.4); b = bar((0, 0, VZ + 2.2))
    dm = K.glow('lcdtxt', (0.02, 0.15, 0.05), 0.5)                       # readout: 0.00 until the bar lands, then 400.00
    for txt, t_on, t_off in (('0.00', 0.0, tw + 0.25), ('400.00', tw + 0.25, None)):
        tx = K.text3d(txt, (0, -0.535, VZ + 0.65), 0.18, dm, extrude=0.005, name='lcdtxt'); tx.rotation_euler = (math.radians(90), 0, 0); tx['no_ink'] = 1
        tx.scale = (1, 1, 1) if t_on == 0 else (0.001,) * 3; tx.keyframe_insert('scale', frame=1)
        if t_on: tx.scale = (0.001,) * 3; tx.keyframe_insert('scale', frame=F(t_on) - 1); tx.scale = (1, 1, 1); tx.keyframe_insert('scale', frame=F(t_on))
        if t_off: tx.scale = (1, 1, 1); tx.keyframe_insert('scale', frame=F(t_off) - 1); tx.scale = (0.001,) * 3; tx.keyframe_insert('scale', frame=F(t_off))
    for t, z in ((0, VZ + 2.2), (tw, VZ + 2.2), (tw + 0.25, VZ + 1.06), (tw + 0.3, VZ + 1.1), (tw + 0.35, VZ + 1.06)): b.location.z = z; b.keyframe_insert('location', index=2, frame=F(t))
    G.stylize()
    mcam(dur, [(0, dur, L3((1.0, -3.2, VZ + 1.8), (0.6, -2.6, VZ + 1.5)), L3((0, 0, VZ + 0.95), (0, 0, VZ + 0.9)), 28, 0.003)])


# 12 "The world's gold, hidden under a busy street."  - rise back up to the street, cars pass, pull back
def s12(dur):
    city(narrow=True); cars(dur, narrow=True); cutaway(dur); G.stylize()
    mcam(dur, [(0, dur, lambda u: Vector((0.0, -26.0 - 34.0 * K.ease(u), -21.0 + 10.0 * K.ease(u))), lambda u: Vector((0.0, 0.0, -21.0 + 6.0 * K.ease(u))), 26, 0.004)])


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]
