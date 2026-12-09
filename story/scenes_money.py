"""3D scenes for money stories (AH MARKETS reels). Same builder as look_a: each sc_* builds a scene and returns upd(t).

Gold vault story: street_dive, bedrock, gold_fly, bar_hero, cylinder_door, lock_rods, cages, owners, fee, transfer,
vault_out. Everything is modelled here from code (no logos, no real people)."""
import math
import os

import numpy as np

from story.look_a import ease

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANTON = os.path.join(ROOT, "assets", "fonts", "Anton-Regular.ttf")

GOLD = (1.0, 0.68, 0.26, 1)
STEEL = (0.42, 0.44, 0.47, 1)


# ---------------------------------------------------------------- helpers
def gold_mat(S):
    return S.mat("gold", GOLD, metal=1, rough=0.16)


def bar_verts(cx, cy, cz, rot=0.0, s=1.0):
    """A gold bar (bigger on top, like a cast bar): 8 corners."""
    bw, bd, tw, td, h = 0.22 * s, 0.055 * s, 0.25 * s, 0.075 * s, 0.045 * s
    c, sn = math.cos(rot), math.sin(rot)
    out = []
    for z, w, d in ((0, bw, bd), (h, tw, td)):
        for x, y in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)):
            out.append((cx + x * c - y * sn, cy + x * sn + y * c, cz + z))
    return out


BAR_FACES = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def bars(S, placements, name="bars", s=1.0):
    """Many bars as ONE mesh (fast to render): placements = [(x, y, z, rot)]."""
    verts, faces = [], []
    for k, (x, y, z, r) in enumerate(placements):
        verts += bar_verts(x, y, z, r, s)
        faces += [tuple(i + 8 * k for i in f) for f in BAR_FACES]
    o = S.mesh(S.uid(name), verts, faces, gold_mat(S), smooth=False)
    S.bevel(o, 0.006 * s, 2)
    return o


def stack(x0, y0, z0, nx=4, ny=3, layers=6, s=1.0):
    """A pallet stack: layers alternate direction like real gold stacks."""
    out = []
    for L in range(layers):
        z = z0 + L * 0.046 * s
        if L % 2 == 0:
            for i in range(nx):
                for j in range(ny):
                    out.append((x0 + i * 0.26 * s, y0 + j * 0.085 * s, z, 0.0))
        else:
            for i in range(int(nx * 0.26 / 0.085 + 0.5) - 1):
                for j in range(max(1, int(ny * 0.085 / 0.26 + 0.5))):
                    out.append((x0 + 0.04 * s + i * 0.085 * s * 0.98 + 0.0, y0 + 0.07 * s + j * 0.26 * s, z, math.pi / 2))
    return out


def text3d(S, s, loc, size=0.3, mat=None, rot=(math.radians(90), 0, 0), extrude=0.01, align="CENTER"):
    bpy = S.bpy
    cu = bpy.data.curves.new(S.uid("txt"), "FONT")
    cu.body = s
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.size = size
    cu.extrude = extrude
    try:
        cu.font = bpy.data.fonts.load(ANTON, check_existing=True)
    except Exception:
        pass
    o = bpy.data.objects.new(cu.name, cu)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    if mat is not None:
        cu.materials.append(mat)
    return o


def grid_panel(S, size, loc, rot, mat, cell=0.12, wire=0.012):
    """Steel mesh panel (cage wall)."""
    w, h = size
    nx, ny = max(1, int(w / cell)), max(1, int(h / cell))
    S.bpy.ops.mesh.primitive_grid_add(x_subdivisions=nx, y_subdivisions=ny, size=1, location=loc, rotation=rot)
    o = S.bpy.context.object
    o.scale = (w, h, 1)
    S.bpy.context.view_layer.update()
    S.apply_scale(o)
    wf = o.modifiers.new("w", "WIREFRAME")
    wf.thickness = wire
    o.data.materials.append(mat)
    return o


def vault_room(S, length=30.0, width=9.0, height=3.4):
    """Concrete floor, dark walls, rows of ceiling lights."""
    floor = S.add("plane", size=1, location=(0, 0, 0), mat=S.mat("vfloorD", (0.06, 0.065, 0.065, 1), rough=0.5))
    floor.scale = (length * 2, width * 2, 1)
    ceil = S.add("plane", size=1, location=(0, 0, height), mat=S.mat("vceil", (0.08, 0.085, 0.09, 1), rough=0.8))
    ceil.scale = (length * 2, width * 2, 1)
    ceil.rotation_euler = (math.pi, 0, 0)
    for y in (-width / 2, width / 2):
        w = S.add("cube", size=1, location=(0, y + (0.2 if y > 0 else -0.2), height / 2), mat=S.mat("vwall", (0.16, 0.2, 0.18, 1), rough=0.7))
        w.scale = (length * 2, 0.4, height)
    lm = S.emission("tube", (1, 0.93, 0.8, 1), 14)
    for x in np.arange(-length, length, 3.0):
        for y in (-width / 4, width / 4):
            t = S.add("cube", size=1, location=(x, y, height - 0.03), mat=lm)
            t.scale = (1.4, 0.08, 0.03)
    for x in np.arange(-length, length, 6.0):
        S.area((x, 0, height - 0.15), (x, 0, 0), energy=160, size=3, color=(1, 0.92, 0.8))


def cage(S, x, y, w=2.6, d=2.4, h=2.5, facing=1, fill=1.0, seed=0, door=True):
    """A steel-mesh cage with gold stacks inside; front faces +Y if facing=1 else -Y."""
    m = S.mat("cagesteel", (0.33, 0.35, 0.37, 1), metal=0.85, rough=0.4)
    frame = S.mat("cageframe", (0.22, 0.24, 0.26, 1), metal=0.8, rough=0.45)
    back_y = y - facing * d / 2
    grid_panel(S, (w, h), (x, back_y, h / 2), (math.radians(90), 0, 0), m)
    for sx in (-1, 1):
        grid_panel(S, (d, h), (x + sx * w / 2, y, h / 2), (math.radians(90), 0, math.radians(90)), m)
    front_y = y + facing * d / 2
    if door:
        grid_panel(S, (w, h), (x, front_y, h / 2), (math.radians(90), 0, 0), m)
    for sx in (-1, 1):
        for sy in (back_y, front_y):
            p = S.add("cube", size=1, location=(x + sx * w / 2, sy, h / 2), mat=frame)
            p.scale = (0.06, 0.06, h)
    top = S.add("cube", size=1, location=(x, front_y, h), mat=frame)
    top.scale = (w, 0.06, 0.06)
    rng = np.random.default_rng(seed)
    pl = []
    n = int(round(4 * fill))
    for k in range(n):
        px = x - w / 2 + 0.25 + (k % 2) * 1.15
        py = y - d / 2 + 0.35 + (k // 2) * 0.95
        pal = S.add("cube", size=1, location=(px + 0.5, py + 0.17, 0.06), mat=S.mat("pallet", (0.35, 0.24, 0.14, 1), rough=0.8))
        pal.scale = (1.1, 0.42, 0.12)
        pl += stack(px, py, 0.12, nx=4, ny=4, layers=int(rng.integers(5, 9)))
    if pl:
        bars(S, pl, "stack")
    return front_y


def padlock(S, loc, facing=1, scale=1.0):
    body = S.add("cube", size=1, location=loc, mat=S.mat("brass", (0.75, 0.55, 0.2, 1), metal=1, rough=0.3))
    body.scale = (0.09 * scale, 0.035 * scale, 0.08 * scale)
    S.bevel(body, 0.01, 2)
    sh = S.add("torus", major_radius=0.035 * scale, minor_radius=0.008 * scale, location=(loc[0], loc[1], loc[2] + 0.055 * scale),
               rotation=(math.radians(90), 0, 0), mat=S.mat("chrome", (0.8, 0.82, 0.85, 1), metal=1, rough=0.12))
    return body, sh


def dial(S, loc, facing=1, r=0.05):
    d = S.add("cylinder", vertices=32, radius=r, depth=0.025, location=loc, rotation=(math.radians(90), 0, 0),
              mat=S.mat("dialblack", (0.03, 0.03, 0.035, 1), metal=0.5, rough=0.3))
    rim = S.add("torus", major_radius=r, minor_radius=0.006, location=(loc[0], loc[1] + facing * 0.013, loc[2]),
                rotation=(math.radians(90), 0, 0), mat=S.mat("chrome", (0.8, 0.82, 0.85, 1), metal=1, rough=0.12))
    tick = S.add("cube", size=1, location=(loc[0], loc[1] + facing * 0.014, loc[2] + r * 0.6),
                 mat=S.emission("tickw", (1, 1, 1, 1), 2))
    tick.scale = (0.006, 0.004, r * 0.6)
    return d


def seal(S, loc):
    s = S.add("cylinder", vertices=24, radius=0.03, depth=0.012, location=loc, rotation=(math.radians(90), 0, 0),
              mat=S.mat("sealred", (0.6, 0.03, 0.03, 1), rough=0.5))
    return s


def worker(S, loc, rot_z=0.0):
    """A standing vault worker (simple toy-style figure)."""
    skin = S.mat("skin", (0.62, 0.42, 0.3, 1), rough=0.55)
    shirt = S.mat("workshirt", (0.12, 0.2, 0.4, 1), rough=0.85)
    trousers = S.mat("trousers", (0.06, 0.06, 0.08, 1), rough=0.8)
    hair = S.mat("hair", (0.03, 0.02, 0.015, 1), rough=0.6)
    parts = []
    for sy in (-0.1, 0.1):
        leg = S.add("cylinder", vertices=16, radius=0.075, depth=0.85, location=(0, sy, 0.43), mat=trousers)
        shoe = S.add("cube", size=1, location=(0.05, sy, 0.04), mat=S.mat("shoe", (0.02, 0.02, 0.02, 1), rough=0.5))
        shoe.scale = (0.26, 0.11, 0.08)
        parts += [S.smooth(leg), shoe]
    torso = S.add("uv_sphere", segments=32, ring_count=16, radius=0.25, location=(0, 0, 1.12), mat=shirt)
    torso.scale = (0.7, 1.0, 1.35)
    parts.append(S.smooth(torso))
    head = S.add("uv_sphere", segments=32, ring_count=16, radius=0.13, location=(0, 0, 1.62), mat=skin)
    head.scale = (1.0, 0.9, 1.12)
    hr = S.add("uv_sphere", segments=32, ring_count=16, radius=0.138, location=(-0.025, 0, 1.66), mat=hair)
    hr.scale = (1.0, 0.92, 1.0)
    parts += [S.smooth(head), S.smooth(hr)]
    for sy in (-1, 1):
        arm = S.add("cylinder", vertices=16, radius=0.055, depth=0.6, location=(0.18, sy * 0.27, 1.12),
                    rotation=(0, math.radians(55), 0), mat=shirt)
        parts.append(S.smooth(arm))
    g = S.group(parts)
    g.location = loc
    g.rotation_euler = (0, 0, rot_z)
    return g


def cart(S, loc, n_layers=3):
    parts = []
    m = S.mat("cartsteel", (0.3, 0.32, 0.35, 1), metal=0.8, rough=0.35)
    base = S.add("cube", size=1, location=(0, 0, 0.32), mat=m)
    base.scale = (1.1, 0.6, 0.05)
    parts.append(base)
    for sx in (-1, 1):
        for sy in (-1, 1):
            wh = S.add("cylinder", vertices=16, radius=0.08, depth=0.05, location=(sx * 0.45, sy * 0.25, 0.08),
                       rotation=(math.radians(90), 0, 0), mat=S.mat("rubber", (0.02, 0.02, 0.02, 1), rough=0.8))
            leg = S.add("cube", size=1, location=(sx * 0.45, sy * 0.25, 0.2), mat=m)
            leg.scale = (0.03, 0.03, 0.24)
            parts += [wh, leg]
    handle = S.add("cube", size=1, location=(-0.56, 0, 0.62), mat=m)
    handle.scale = (0.03, 0.6, 0.6)
    parts.append(handle)
    pl = stack(-0.45, -0.18, 0.35, nx=3, ny=4, layers=n_layers)
    parts.append(bars(S, pl, "cartbars"))
    g = S.group(parts)
    g.location = loc
    return g


# ---------------------------------------------------------------- scenes
def sc_street_dive(S, dur):
    from mathutils import Vector
    S.gradient_sky([(-1, (0.05, 0.05, 0.08, 1)), (0.0, (0.95, 0.55, 0.35, 1)), (0.12, (0.6, 0.45, 0.6, 1)),
                    (0.45, (0.15, 0.18, 0.4, 1)), (1, (0.03, 0.05, 0.15, 1))],
                   sun_dir=(0.2, 1, 0.05), sun_color=(1, 0.6, 0.35, 1), sun_glow=8)
    S.sun((0.2, 1, 0.12), energy=2.0, color=(1, 0.65, 0.4))
    road = S.add("plane", size=1, location=(0, 0, 0), mat=S.mat("asphalt", (0.05, 0.05, 0.055, 1), rough=0.45))
    road.scale = (14, 400, 1)
    for sx in (-1, 1):
        sw = S.add("cube", size=1, location=(sx * 9.5, 0, 0.1), mat=S.mat("sidewalk", (0.35, 0.34, 0.32, 1), rough=0.8))
        sw.scale = (5, 400, 0.2)
    lm = S.emission("lane", (0.95, 0.85, 0.5, 1), 1.5)
    for y in np.arange(-150, 150, 6):
        l = S.add("plane", size=1, location=(0, y, 0.01), mat=lm)
        l.scale = (0.15, 2.5, 1)
    # buildings with lit windows
    rng = np.random.default_rng(11)
    wmat = window_facade(S)
    for sx in (-1, 1):
        y = -120.0
        while y < 160:
            w = rng.uniform(14, 26)
            h = rng.uniform(30, 120)
            b = S.add("cube", size=1, location=(sx * (12 + 9), y + w / 2, h / 2), mat=wmat)
            b.scale = (18, w - 1.0, h)
            S.apply_scale(b)
            y += w
    # taxis
    taxi = S.mat("taxi", (0.95, 0.7, 0.05, 1), rough=0.3, coat=0.5)
    cars = []
    for k in range(10):
        c = S.add("cube", size=1, location=(rng.choice([-3.2, 3.2]), rng.uniform(-60, 80), 0.75), mat=taxi)
        c.scale = (1.9, 4.6, 1.2)
        S.bevel(c, 0.25, 3)
        cars.append((c, 6 if c.location.x > 0 else -6))
    # the manhole with gold light below
    mh = S.add("cylinder", vertices=48, radius=0.75, depth=0.04, location=(1.0, 10, 0.02),
               mat=S.mat("ironlid", (0.08, 0.07, 0.06, 1), metal=0.8, rough=0.5))
    glow = S.add("torus", major_radius=0.77, minor_radius=0.05, location=(1.0, 10, 0.03), mat=S.emission("goldglow", (1, 0.7, 0.25, 1), 25))
    pt = S.point((1.0, 10, 0.6), energy=150, color=(1, 0.7, 0.3), radius=0.3)
    a, b = Vector((0, -30, 30)), Vector((1.0, 7.5, 2.4))
    cam = S.camera(a, (0, 40, 0), lens=24)

    def upd(t):
        p = ease(t / max(dur, 0.1))
        cam.location = a.lerp(b, p)
        look = Vector((0, 60, 25)).lerp(Vector((1.0, 10.0, 0.0)), ease(min(1, p * 1.25)))
        S.aim(cam, look)
        for c, v in cars:
            c.location.y += v / 24.0
        g = 0.5 + 0.5 * math.sin(t * 5)
        pt.data.energy = 120 + 120 * g
    return upd


def window_facade(S):
    if "facade" in S.mats:
        return S.mats["facade"]
    m = S.bpy.data.materials.new("facade")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 0.4
    br.inputs["Mortar Size"].default_value = 0.12
    br.inputs["Brick Width"].default_value = 0.6
    br.inputs["Row Height"].default_value = 0.4
    br.inputs["Bias"].default_value = 0.25
    br.offset = 0.0
    br.inputs["Color1"].default_value = (1.0, 0.78, 0.45, 1)
    br.inputs["Color2"].default_value = (0.03, 0.04, 0.07, 1)
    br.inputs["Mortar"].default_value = (0.02, 0.02, 0.025, 1)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    com = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["Y"], com.inputs["X"])
    nt.links.new(sep.outputs["Z"], com.inputs["Y"])
    nt.links.new(sep.outputs["X"], com.inputs["Z"])
    nt.links.new(com.outputs[0], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(br.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.5
    S.mats["facade"] = m
    return m


def sc_bedrock(S, dur):
    from mathutils import Vector
    S.studio(top=(0.05, 0.08, 0.14, 1), bottom=(0.01, 0.015, 0.03, 1))
    # a cut-away slice of the ground: street, soil, water level, bedrock, and the vault on the rock
    W, D = 22.0, 6.0
    layers = [(0.0, -0.6, (0.04, 0.04, 0.045, 1)), (-0.6, -9.0, (0.16, 0.09, 0.05, 1)), (-9.0, -40.0, (0.12, 0.12, 0.13, 1))]
    for top, bot, col in layers:
        b = S.add("cube", size=1, location=(0, 0, (top + bot) / 2), mat=S.mat(S.uid("layer"), col, rough=0.9))
        b.scale = (W, D, top - bot)
    rock = S.brushed(S.mat("schist", (0.12, 0.12, 0.13, 1), rough=0.85), scale=(3, 3, 8), strength=0.6)
    rb = S.add("cube", size=1, location=(0, 0, -30), mat=rock)
    rb.scale = (W + 0.02, D + 0.02, 20)
    # vault box: 80 ft = 24.4 m down, on the rock
    vz = -24.4
    vault = S.add("cube", size=1, location=(0, D / 2 - 1.2, vz + 1.6), mat=S.mat("vaultconc", (0.5, 0.5, 0.48, 1), rough=0.8))
    vault.scale = (9, 2.6, 3.2)
    inner = S.add("cube", size=1, location=(0, D / 2 - 0.05, vz + 1.6), mat=S.emission("vaultgold", (1, 0.65, 0.25, 1), 5))
    inner.scale = (8.4, 0.1, 2.7)
    pl = []
    for k in range(6):
        pl += stack(-3.6 + k * 1.25, D / 2 + 0.02, vz + 0.2, nx=4, ny=1, layers=8)
    bars(S, pl, "vaultbars")
    # sea level line (15 m down: 50 ft below sea level at 80 ft depth)
    sl = S.add("cube", size=1, location=(0, D / 2 + 0.02, vz + 15.2), mat=S.emission("sealevel", (0.2, 0.6, 1, 1), 8))
    sl.scale = (W, 0.03, 0.06)
    txtm = S.emission("labelw", (1, 1, 1, 1), 3)
    text3d(S, "SEA LEVEL", (-W / 2 + 2.6, D / 2 + 0.05, vz + 15.8), 0.8, S.emission("labelb", (0.4, 0.75, 1, 1), 4))
    text3d(S, "STREET", (-W / 2 + 2.2, D / 2 + 0.05, 0.9), 0.8, txtm)
    text3d(S, "BEDROCK", (-W / 2 + 2.6, D / 2 + 0.05, -12), 0.8, txtm)
    # building on top
    bd = S.add("cube", size=1, location=(0, 0, 16), mat=window_facade(S))
    bd.scale = (14, D, 32)
    a, b = Vector((6, 30, 4)), Vector((3, 16, vz + 2.0))
    cam = S.camera(a, (0, 0, -2), lens=26)
    S.area((-8, 16, 4), (0, 0, -10), energy=1200, size=6, color=(1, 0.95, 0.9))
    S.area((10, 16, -22), (0, 0, -22), energy=900, size=6, color=(0.6, 0.75, 1))
    S.point((0, D / 2 + 1.5, vz + 1.6), energy=800, color=(1, 0.7, 0.3), radius=0.5)

    def upd(t):
        p = ease(t / max(dur, 0.1))
        cam.location = a.lerp(b, p)
        S.aim(cam, Vector((0, D / 2, 0)).lerp(Vector((0, D / 2, vz + 1.5)), p))
    return upd


def sc_gold_fly(S, dur):
    from mathutils import Vector
    S.flat_world((0.01, 0.01, 0.012, 1), 1)
    vault_room(S, length=30, width=10)
    for i, x in enumerate(np.arange(-24, 26, 3.0)):
        cage(S, x, -3.0, facing=1, seed=i, door=(i % 3 != 1))
        cage(S, x, 3.0, facing=-1, seed=i + 50, door=(i % 3 != 2))
    a, b = Vector((-22, -0.3, 2.2)), Vector((8, 0.4, 1.2))
    cam = S.camera(a, (0, 0, 1), lens=24)

    def upd(t):
        p = ease(t / max(dur, 0.1))
        cam.location = a.lerp(b, p)
        S.aim(cam, (cam.location.x + 6, 0.6 * math.sin(t * 0.6) - 1.2, 0.7), roll=0.04 * math.sin(t * 0.7))
    return upd


def sc_bar_hero(S, dur):
    from mathutils import Vector
    S.studio(top=(0.06, 0.04, 0.02, 1), bottom=(0.01, 0.008, 0.005, 1), strength=1.0)
    ped = S.add("cylinder", vertices=96, radius=0.32, depth=0.12, location=(0, 0, -0.06),
                mat=S.mat("velvet", (0.06, 0.005, 0.01, 1), rough=0.9))
    disp = S.add("cube", size=1, location=(0, -0.33, -0.06), mat=S.mat("scalebody", (0.06, 0.06, 0.07, 1), metal=0.5, rough=0.3))
    disp.scale = (0.3, 0.02, 0.09)
    num = text3d(S, "0.0 lb", (0, -0.345, -0.06), 0.06, S.emission("lcd", (0.3, 1, 0.5, 1), 6))
    bar = bars(S, [(0, 0, 0.0, 0.0)], "herobar", s=2.0)
    bar.location = (0, 0, 0)
    S.area((-1.4, 0.3, 0.5), (0, 0, 0), energy=40, size=0.4, color=(1, 0.92, 0.8))
    S.area((1.3, 0.6, 0.8), (0, 0, 0), energy=30, size=0.5, color=(1, 0.8, 0.6))
    S.area((0.3, 1.2, 1.2), (0, 0, 0), energy=15, size=0.4, color=(0.6, 0.7, 1))
    cam = S.camera((0.9, -1.1, 0.55), (0, 0, 0.05), lens=55, dof=(1.3, 2.8))

    def upd(t):
        p = t / max(dur, 0.1)
        drop = max(0.0, 1 - t / 0.6)
        bar.location.z = 0.35 * drop * drop
        bar.rotation_euler.z = 0.6 + 0.5 * p
        w = 27.0 * ease((t - 0.5) / 0.9) if t > 0.5 else 0.0
        num.data.body = f"{w:.1f} lb"
        a = math.radians(-40 + 50 * ease(p))
        cam.location = (1.3 * math.sin(a), -1.3 * math.cos(a), 0.5 - 0.1 * p)
        S.aim(cam, (0, 0, 0.04))
        cam.data.dof.focus_distance = cam.location.length
    return upd


def _door_scene(S, dur, closing=True, pull_out=False):
    from mathutils import Vector
    S.flat_world((0.01, 0.01, 0.012, 1), 1)
    conc = S.mat("frameconc", (0.14, 0.14, 0.13, 1), rough=0.85)
    steel = S.brushed(S.mat("doorsteel", (0.55, 0.57, 0.6, 1), metal=1, rough=0.3), scale=(30, 30, 1), strength=0.05)
    # frame: a big block with a round well for the cylinder; corridor opening in front and behind
    R, H = 1.6, 2.75
    fr = S.add("cube", size=1, location=(0, 0, 2.2), mat=conc)
    fr.scale = (7, 5, 4.4)
    well = S.add("cylinder", vertices=96, radius=R + 0.05, depth=H + 0.1, location=(0, 0, H / 2))
    pas = S.add("cube", size=1, location=(0, 0, 1.15))
    pas.scale = (1.3, 6, 2.3)
    cutaway = S.add("cube", size=1, location=(2.0, -1.9, 2.5))
    cutaway.scale = (4.0, 3.8, 5.2)
    S.bpy.context.view_layer.update()
    S.boolean(fr, [well, pas, cutaway])
    edge = S.emission("cutedge", (1, 0.55, 0.15, 1), 3)
    # the cylinder with a passage cut through it
    cyl = S.add("cylinder", vertices=128, radius=R, depth=H, location=(0, 0, H / 2), mat=steel)
    S.smooth(cyl)
    cut = S.add("cube", size=1, location=(0, 0, 1.15))
    cut.scale = (1.3, 4, 2.3)
    S.bpy.context.view_layer.update()
    S.boolean(cyl, [cut])
    rings = []
    for z in (0.15, H - 0.15):
        rg = S.add("torus", major_radius=R, minor_radius=0.04, major_segments=96, location=(0, 0, z),
                   mat=S.mat("chrome", (0.8, 0.82, 0.85, 1), metal=1, rough=0.12))
        rg.parent = cyl
        rings.append(rg)
    floor = S.add("plane", size=60, location=(0, 0, 0), mat=S.mat("vfloorD", (0.06, 0.065, 0.065, 1), rough=0.5))
    # gold glow behind (the vault)
    gl = S.add("plane", size=1, location=(0, 7, 1.3), rotation=(math.radians(90), 0, 0), mat=S.emission("vaultgold", (1, 0.65, 0.25, 1), 5))
    gl.scale = (4, 3, 1)
    pl = []
    for k in range(4):
        pl += stack(-1.4 + k * 0.75, 4.2, 0.0, nx=2, ny=3, layers=7)
    bars(S, pl, "behind")
    worker(S, (1.1, -2.9, 0.0), rot_z=math.radians(110))
    S.area((-3, -6, 4), (0, 0, 1), energy=120, size=1.5, color=(1, 0.93, 0.85))
    S.area((4.5, -3.5, 3.5), (0.5, 0, 1.3), energy=260, size=1.2, color=(0.75, 0.85, 1))
    S.area((1.5, -1.5, 5.5), (0.8, 0, 1.3), energy=200, size=1.0, color=(1, 0.95, 0.9))
    S.area((0, 5, 3), (0, 0, 1), energy=600, size=3, color=(1, 0.7, 0.3))
    if pull_out:
        a, b, lk = Vector((2.5, -4.5, 2.0)), Vector((5.0, -13, 3.2)), Vector((0.3, 0, 1.3))
    else:
        a, b, lk = Vector((6.5, -9.5, 2.6)), Vector((3.6, -5.6, 1.8)), Vector((0.3, 0, 1.3))
    cam = S.camera(a, lk, lens=26)

    def upd(t):
        p = ease(t / max(dur, 0.1))
        if closing:
            cyl.rotation_euler.z = math.radians(90) * ease((t - 0.4) / max(1.0, dur * 0.7))
        cam.location = a.lerp(b, p)
        S.aim(cam, lk)
    return upd


def sc_cylinder_door(S, dur):
    return _door_scene(S, dur, closing=True)


def sc_vault_out(S, dur):
    return _door_scene(S, dur, closing=True, pull_out=True)


def sc_lock_rods(S, dur):
    from mathutils import Vector
    S.flat_world((0.01, 0.01, 0.012, 1), 1)
    steel = S.brushed(S.mat("doorsteel", (0.55, 0.57, 0.6, 1), metal=1, rough=0.3), scale=(30, 30, 1), strength=0.05)
    wall = S.add("cube", size=1, location=(0, 0.3, 1.4), mat=steel)
    wall.scale = (4, 0.6, 2.8)
    holes = []
    for k, z in enumerate((0.6, 1.1, 1.7, 2.2)):
        h = S.add("cylinder", vertices=48, radius=0.09, depth=0.1, location=(0.6, -0.01, z), rotation=(math.radians(90), 0, 0),
                  mat=S.mat("holedark", (0.01, 0.01, 0.01, 1), rough=0.9))
        holes.append(h)
    rods = []
    rm = S.mat("chrome", (0.8, 0.82, 0.85, 1), metal=1, rough=0.12)
    for z in (0.6, 1.1, 1.7, 2.2):
        r = S.add("cylinder", vertices=48, radius=0.075, depth=1.6, location=(-1.4, -0.2, z), rotation=(0, math.radians(90), 0), mat=rm)
        rods.append(r)
    # time-lock clock
    face = S.add("cylinder", vertices=64, radius=0.32, depth=0.04, location=(-1.0, -0.05, 2.1), rotation=(math.radians(90), 0, 0),
                 mat=S.mat("clockface", (0.92, 0.9, 0.85, 1), rough=0.4))
    hand = S.add("cube", size=1, location=(-1.0, -0.08, 2.1), mat=S.mat("hand", (0.05, 0.05, 0.05, 1)))
    hand.scale = (0.02, 0.01, 0.26)
    hp = S.group([hand], (-1.0, -0.08, 2.1))
    hand.location = (0, 0, 0.11)
    led = S.add("uv_sphere", radius=0.05, location=(-1.0, -0.06, 1.65), mat=S.emission("ledg", (0.2, 1, 0.3, 1), 8))
    led_r = S.add("uv_sphere", radius=0.05, location=(-1.0, -0.06, 1.65), mat=S.emission("ledr", (1, 0.1, 0.05, 1), 15))
    S.area((-0.5, -3, 4.5), (-0.5, 0, 1.4), energy=90, size=0.6)
    S.area((3, -2, 1), (0, 0, 1.4), energy=60, size=1.0, color=(0.6, 0.75, 1))
    a, b = Vector((1.8, -3.0, 1.9)), Vector((0.6, -2.0, 1.5))
    cam = S.camera(a, (0, 0, 1.4), lens=35)

    def upd(t):
        p = ease(t / max(dur, 0.1))
        for k, r in enumerate(rods):
            q = ease((t - 0.3 - k * 0.35) / 0.7)
            r.location.x = -1.4 + 1.95 * q
            r.location.y = -0.2 + 0.25 * q
        hp.rotation_euler.y = -t * 1.6
        locked = t > 0.3 + 3 * 0.35 + 0.7
        led.hide_render = locked
        led_r.hide_render = not locked
        cam.location = a.lerp(b, p)
        S.aim(cam, (0.1, 0, 1.4))
    return upd


def sc_cages(S, dur):
    from mathutils import Vector
    S.flat_world((0.01, 0.01, 0.012, 1), 1)
    vault_room(S, length=14, width=9)
    fronts = []
    for i, x in enumerate(np.arange(-9, 10, 3.0)):
        fy = cage(S, x, -2.6, facing=1, seed=i + 7)
        fronts.append((x, fy))
    for x, fy in fronts:
        padlock(S, (x + 0.9, fy + 0.04, 1.15))
        dial(S, (x + 0.6, fy + 0.03, 1.35))
        dial(S, (x + 0.6, fy + 0.03, 1.15))
        seal(S, (x + 0.9, fy + 0.03, 1.38))
    a, b = Vector((-6.0, 1.8, 1.7)), Vector((0.9, -0.55, 1.3))
    cam = S.camera(a, (0, -1.4, 1.2), lens=30, dof=(2, 4))

    def upd(t):
        p = ease(t / max(dur, 0.1))
        cam.location = a.lerp(b, p)
        lk = Vector((-3.0, -1.4, 1.1)).lerp(Vector((0.85, fronts[3][1], 1.25)), p)
        S.aim(cam, lk)
        cam.data.dof.focus_distance = (cam.location - lk).length
    return upd


def sc_owners(S, dur):
    from mathutils import Vector
    S.flat_world((0.01, 0.01, 0.012, 1), 1)
    vault_room(S, length=14, width=9)
    tags = ["GOVERNMENT", "CENTRAL BANK", "GOVERNMENT", "CENTRAL BANK", "INTERNATIONAL", "GOVERNMENT", "CENTRAL BANK"]
    cols = [(0.25, 0.6, 1, 1), (1, 0.75, 0.25, 1), (0.4, 1, 0.6, 1), (1, 0.45, 0.4, 1), (0.8, 0.5, 1, 1), (0.3, 0.9, 1, 1),
            (1, 0.9, 0.4, 1)]
    signs = []
    for i, x in enumerate(np.arange(-9, 10, 3.0)):
        fy = cage(S, x, -2.6, facing=1, seed=i + 21)
        plate = S.add("cube", size=1, location=(x, fy + 0.05, 2.15), mat=S.mat("plate", (0.04, 0.04, 0.05, 1), rough=0.4))
        plate.scale = (2.3, 0.03, 0.5)
        tx = text3d(S, tags[i % len(tags)], (x, fy + 0.075, 2.15), 0.3, S.emission(f"tag{i}", cols[i % len(cols)], 5),
                    rot=(math.radians(90), 0, math.radians(180)))
        signs.append(tx)
    bank = text3d(S, "THE BANK", (0, 2.9, 2.2), 0.45, S.emission("bankw", (1, 1, 1, 1), 3),
                  rot=(math.radians(90), 0, math.radians(180)))
    xa = S.add("cube", size=1, location=(0, 2.85, 2.2), mat=S.emission("redx", (1, 0.1, 0.05, 1), 12))
    xa.scale = (1.8, 0.03, 0.08)
    xa.rotation_euler = (0, math.radians(18), 0)
    a, b = Vector((-6.0, 2.6, 1.9)), Vector((3.0, 2.6, 1.7))
    cam = S.camera(a, (0, -1.4, 1.6), lens=24)

    def upd(t):
        p = ease(t / max(dur, 0.1))
        cam.location = a.lerp(b, p)
        S.aim(cam, (cam.location.x + 0.8, -2.0, 1.6))
        xa.hide_render = True
    return upd


def sc_fee(S, dur):
    from mathutils import Vector
    S.studio(top=(0.06, 0.09, 0.06, 1), bottom=(0.01, 0.015, 0.01, 1))
    floor = S.add("plane", size=40, location=(0, 0, 0), mat=S.mat("vfloorD", (0.06, 0.065, 0.065, 1), rough=0.5))
    pl = []
    for k in range(3):
        pl += stack(-1.2 + k * 1.1, -0.2, 0.12, nx=4, ny=5, layers=9)
    bars(S, pl, "feestack")
    tag = S.add("cube", size=1, location=(0, -0.9, 1.3), mat=S.mat("tagpaper", (0.95, 0.93, 0.85, 1), rough=0.7))
    tag.scale = (1.1, 0.02, 0.6)
    S.bevel(tag, 0.05, 2)
    t0 = text3d(S, "$0", (0, -0.925, 1.38), 0.34, S.mat("ink", (0.05, 0.4, 0.15, 1), rough=0.5))
    t1 = text3d(S, "STORAGE", (0, -0.925, 1.12), 0.12, S.mat("ink2", (0.1, 0.1, 0.1, 1), rough=0.5))
    c = cart(S, (0.2, -2.0, -3.0))
    ft = text3d(S, "FEE", (0, -1.9, 0.0), 0.3, S.emission("feetxt", (1, 0.75, 0.3, 1), 6))
    S.area((-2, -4, 4), (0, 0, 0.5), energy=900, size=4, color=(1, 0.93, 0.85))
    S.area((3, -2, 2), (0, 0, 0.5), energy=300, size=3, color=(0.6, 0.8, 1))
    a, b = Vector((0.6, -4.6, 1.5)), Vector((0.1, -3.9, 1.25))
    cam = S.camera(a, (0, 0, 1.0), lens=30)

    def upd(t):
        p = ease(t / max(dur, 0.1))
        sw = 0.08 * math.sin(t * 2.2)
        for o in (tag, t0, t1):
            o.rotation_euler.y = sw
        tag.rotation_euler = (0, sw, 0)
        k = ease((t - dur * 0.45) / (dur * 0.45))
        c.location = (-4.5 + 4.3 * k, -2.0, 0.0)
        ft.location = (c.location.x, -2.6, 1.3)
        ft.hide_render = k <= 0.02
        cam.location = a.lerp(b, p)
        S.aim(cam, (0.0, -1.0, 0.9))
    return upd


def sc_transfer(S, dur):
    from mathutils import Vector
    S.flat_world((0.01, 0.01, 0.012, 1), 1)
    vault_room(S, length=12, width=9)
    fa = cage(S, -2.0, -2.4, facing=1, seed=3, fill=1.0, door=False)
    fb = cage(S, 2.0, -2.4, facing=1, seed=4, fill=0.5, door=False)
    for x, label, col in ((2.0, "COUNTRY A", (0.3, 0.7, 1, 1)), (-2.0, "COUNTRY B", (1, 0.7, 0.3, 1))):
        plate = S.add("cube", size=1, location=(x, fa + 0.05, 2.15), mat=S.mat("plate", (0.04, 0.04, 0.05, 1), rough=0.4))
        plate.scale = (2.3, 0.03, 0.5)
        text3d(S, label, (x, fa + 0.075, 2.15), 0.32, S.emission(S.uid("lab"), col, 5),
               rot=(math.radians(90), 0, math.radians(180)))
    c = cart(S, (2.0, -0.4, 0))
    c.rotation_euler = (0, 0, math.pi)
    w = worker(S, (2.9, -0.4, 0), rot_z=math.pi)
    arrow_m = S.emission("arrowgold", (1, 0.75, 0.3, 1), 6)
    arr = S.arrow(arrow_m, 1.0, 0.12)
    arr.rotation_euler = (0, math.radians(-90), 0)
    arr.location = (0.5, 0.4, 0.05)
    cam = S.camera((0, 3.6, 2.6), (0, -1.0, 0.9), lens=20)
    a, b = Vector((-1.0, 3.6, 2.6)), Vector((0.8, 3.2, 2.2))

    def upd(t):
        p = ease(t / max(dur, 0.1))
        k = ease((t - 0.4) / max(1.0, dur * 0.75))
        x = 2.0 - 4.0 * k
        c.location.x = x
        w.location.x = x + 0.9
        w.location.z = 0.03 * abs(math.sin(t * 6)) if 0 < k < 1 else 0
        arr.location.x = 0.5 - 1.5 * ((t * 0.5) % 1)
        cam.location = a.lerp(b, p)
        S.aim(cam, (x * 0.6, -1.0, 0.9))
    return upd
