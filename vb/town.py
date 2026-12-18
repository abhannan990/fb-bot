"""Villers-Bocage 1944 street in Blender (Cycles). Usage:
  python vb/town.py --shot street --out /tmp/vb/street.png [--w 1280 --h 720 --spp 48]
All textures Poly Haven CC0; models Sketchfab CC-BY (credited)."""
import bpy, bmesh, math, random, sys, os, argparse
from mathutils import Vector, Euler
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PH = f"{R}/story4/assets/polyhaven"; SF = f"{R}/story3/assets/sketchfab"
ap = argparse.ArgumentParser(); ap.add_argument("--shot", default="street"); ap.add_argument("--out", default="/tmp/vb/out.png")
ap.add_argument("--w", type=int, default=1280); ap.add_argument("--h", type=int, default=720); ap.add_argument("--spp", type=int, default=48)
ap.add_argument("--frames", default=""); ap.add_argument("--framelist", default=""); ap.add_argument("--blur", type=float, default=0.5)
ap.add_argument("--blend", default=""); A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
random.seed(13)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
# ---------------- materials ----------------
MAT = {}
def pbr(name, tex, scale=1.0, tint=None, rough=None, bump=0.6, disp=False):
    key = (name, tex, scale, tint)
    if key in MAT: return MAT[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    b = N["Principled BSDF"]; d = f"{PH}/tex/{tex}"
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / scale,) * 3
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    def img(f, col=True):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{d}/{f}", check_existing=True)
        if not col: t.image.colorspace_settings.name = "Non-Color"
        t.projection = "BOX"; t.projection_blend = 0.25; L.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    c = img("Diffuse.jpg")
    if tint:
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 1
        L.new(c.outputs["Color"], mix.inputs[6]); mix.inputs[7].default_value = (*tint, 1); L.new(mix.outputs[2], b.inputs["Base Color"])
    else: L.new(c.outputs["Color"], b.inputs["Base Color"])
    r = img("Rough.jpg", False); L.new(r.outputs["Color"], b.inputs["Roughness"])
    n = img("nor_gl.jpg", False); nm = N.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
    L.new(n.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], b.inputs["Normal"])
    MAT[key] = m; return m
def flat(name, col, rough=0.6, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = 2
    return m
GLASS = flat("glass", (0.0, 0.0, 0.0), rough=0.03); GLASS.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.55; GLASS.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.8
DARK = flat("dark", (0.035, 0.03, 0.025), 0.9)
CURT = [flat("lace", (0.75, 0.72, 0.62), 0.9), flat("lace2", (0.6, 0.55, 0.45), 0.9), flat("redcur", (0.35, 0.08, 0.06), 0.9)]
FRAME = flat("frame", (0.75, 0.73, 0.66), 0.55)
DOORS = [pbr("door%d" % i, "rough_pine_door", 1.0, c) for i, c in enumerate([(0.35, 0.22, 0.14), (0.3, 0.38, 0.32), (0.32, 0.38, 0.5), (0.55, 0.15, 0.1)])]
WOOD = pbr("wood", "rough_pine_door", 1.0, (0.55, 0.42, 0.3))
WALLS = [("plastered_stone_wall", 2.5, (1.15, 1.15, 1.12)), ("damaged_plaster", 2.0, (1.1, 1.1, 1.1)), ("plaster_stone_wall_01", 2.5, (0.85, 0.87, 0.9)), ("white_sandstone_bricks", 2.0, (1.0, 0.95, 0.85)), ("plastered_stone_wall", 2.5, (0.95, 0.9, 0.8)),
         ("plaster_stone_wall_01", 2.5, (0.9, 0.86, 0.78)), ("yellow_stone_wall", 2.0, (0.95, 0.9, 0.82)), ("damaged_plaster", 2.0, (0.92, 0.88, 0.8))]
SHUT = [(0.35, 0.45, 0.5), (0.3, 0.4, 0.3), (0.45, 0.35, 0.25), (0.55, 0.55, 0.5), (0.25, 0.32, 0.42)]
ROOF = pbr("slate", "patterned_slate_tiles", 1.6, (0.7, 0.72, 0.78))
ROOF2 = pbr("tiles", "ceramic_roof_01", 1.6, (0.75, 0.55, 0.45))
FONT = bpy.data.fonts.load(f"{R}/reels3/tiger/fonts/Oswald.ttf") if os.path.exists(f"{R}/reels3/tiger/fonts/Oswald.ttf") else None
SIGNS = ["BOULANGERIE", "CAFE DU MIDI", "EPICERIE", "HOTEL DU CHEVAL BLANC", "BOUCHERIE", "TABAC", "QUINCAILLERIE", "MERCERIE", "PHARMACIE"]
SIGNC = [(0.12, 0.2, 0.15), (0.35, 0.08, 0.06), (0.1, 0.12, 0.22), (0.2, 0.15, 0.1)]
# ---------------- helpers ----------------
def box(name, size, loc, mat, rot=(0, 0, 0), bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    if bevel:
        bv = o.modifiers.new("b", "BEVEL"); bv.width = bevel; bv.segments = 2
    o.data.materials.append(mat); return o
def prism(name, w, d, h, loc, mat, over=0.25):
    """gable roof along x: width w (x), depth d (y), ridge height h"""
    bm = bmesh.new(); x, y = w / 2 + over, d / 2 + over
    v = [bm.verts.new(p) for p in [(-x, -y, 0), (x, -y, 0), (x, 0, h), (-x, 0, h), (-x, y, 0), (x, y, 0)]]
    for f in [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2), (0, 4, 5, 1)]: bm.faces.new([v[i] for i in f])
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.08; o.data.materials.append(mat); return o
def window(px, py, z, face, ww=0.95, wh=1.45, shut=None):
    """face = +1 (wall facing +y... street side) -> window on plane y=py"""
    s = face
    box("win_back", (ww, 0.01, wh), (px, py + s * 0.005, z), DARK)
    if random.random() < 0.8:   # lace curtain / room behind the glass
        cm = CURT[random.randrange(len(CURT))]; cw = ww * random.uniform(0.3, 0.48)
        for dx in (-(ww - cw) / 2, (ww - cw) / 2): box("curtain", (cw, 0.01, wh - 0.1), (px + dx, py + s * 0.015, z), cm)
    box("win_glass", (ww - 0.04, 0.005, wh - 0.04), (px, py + s * 0.03, z), GLASS)
    for k in (1, 2): box("pane", (ww - 0.06, 0.025, 0.025), (px, py + s * 0.045, z - wh / 2 + wh * k / 3), FRAME)
    for dx in (-ww / 2, ww / 2): box("jamb", (0.07, 0.12, wh + 0.07), (px + dx, py + s * 0.05, z), FRAME)
    box("sill", (ww + 0.25, 0.2, 0.08), (px, py + s * 0.08, z - wh / 2 - 0.04), pbr("sill", "white_sandstone_bricks", 1.0, (1, 0.97, 0.9)))
    box("lintel", (ww + 0.2, 0.06, 0.14), (px, py + s * 0.03, z + wh / 2 + 0.07), pbr("sill", "white_sandstone_bricks", 1.0, (1, 0.97, 0.9)))
    box("mull", (0.04, 0.03, wh), (px, py + s * 0.045, z), FRAME)
    if shut:
        sm = pbr("shut%d" % hash(shut), "wood_shutter", 0.8, shut)
        for k, dx in enumerate((-ww * 0.78, ww * 0.78)):
            ang = (0.15 + random.random() * 0.5) * (1 if k else -1) * (1 if random.random() < 0.75 else 0)
            o = box("shutter", (ww / 2, 0.04, wh), (px + dx, py + s * 0.06, z), sm); o.rotation_euler.z = ang * s
def house(x0, width, depth, floors, side, seed):
    """side=+1: house on y>0 with its street face at y=+3.5 facing -y... side=-1 the other way"""
    random.seed(seed); fh = 3.0; H = floors * fh + 0.4
    tex, sc, tint = random.choice(WALLS); wall = pbr("wall%d" % seed, tex, sc, tuple(t * (0.92 + random.random() * 0.1) for t in tint))
    yf = side * 4.2   # street face line
    cy = yf + side * depth / 2
    box("house", (width, depth, H), (x0, cy, H / 2), wall)
    prism("roof", width, depth, depth * 0.55, (x0, cy, H), random.choice([ROOF, ROOF, ROOF2]), over=0.3).rotation_euler.z = 0
    for c in range(random.choice([1, 2])):
        cx = x0 + (random.random() - 0.5) * width * 0.7; box("chimney", (0.6, 0.9, 1.6), (cx, cy + side * depth * 0.15, H + depth * 0.45), wall)
    n = max(2, int(width / 2.6)); xs = [x0 - width / 2 + width * (i + 0.5) / n for i in range(n)]
    face = -side; sh = random.choice(SHUT)
    for f in range(floors):
        for i, xx in enumerate(xs):
            if f == 0 and i == n // 2:
                d = box("door", (1.0, 0.05, 2.2), (xx, yf + face * 0.03, 1.1), DOORS[seed % len(DOORS)])
                for dx in (-0.55, 0.55): box("djamb", (0.12, 0.14, 2.35), (xx + dx, yf + face * 0.05, 1.17), pbr("sill", "white_sandstone_bricks", 1.0, (1, 0.97, 0.9)))
                box("dlintel", (1.3, 0.14, 0.2), (xx, yf + face * 0.05, 2.4), pbr("sill", "white_sandstone_bricks", 1.0, (1, 0.97, 0.9)))
                for k in range(4): box("dpanel", (0.36, 0.02, 0.8), (xx + (-0.22 if k % 2 else 0.22), yf + face * 0.06, 0.6 + (k // 2) * 1.0), DOORS[seed % len(DOORS)])
                box("step", (1.4, 0.5, 0.18), (xx, yf + face * 0.25, 0.09), pbr("step", "white_sandstone_bricks", 1.0))
                continue
            window(xx, yf + face * 0.0, f * fh + 1.75, face, shut=sh if random.random() < 0.85 else None)
    if random.random() < 0.45:   # painted shop sign over the ground floor
        txt = random.choice(SIGNS); sb = box("signboard", (min(width - 1, 0.45 * len(txt) + 0.8), 0.06, 0.62), (x0, yf + face * 0.06, 2.95), flat("sign%d" % seed, random.choice(SIGNC), 0.7))
        cu = bpy.data.curves.new("t", "FONT"); cu.body = txt; cu.font = FONT; cu.size = 0.42; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.005
        t = bpy.data.objects.new("signtxt", cu); bpy.context.collection.objects.link(t); t.location = (x0, yf + face * 0.1, 2.95); t.rotation_euler = (math.pi / 2, 0, 0 if face < 0 else math.pi)
        t.data.materials.append(flat("signink", (0.85, 0.8, 0.62), 0.6))
    box("plinth", (width + 0.02, 0.12, 0.6), (x0, yf + face * 0.04, 0.3), pbr("plinth", "mossy_stone_wall", 1.5, (0.8, 0.8, 0.78)))
    box("gutter", (width + 0.5, 0.14, 0.1), (x0, yf + face * 0.32, H - 0.02), flat("zinc", (0.35, 0.36, 0.37), 0.5, 0.6))
    return H
# ---------------- street ----------------
def muddy(m, amt=0.45, scale=0.35):
    """dirt + wet patches over any pbr material (noise mask): brown mud, dark wet, glossy water in the lowest spots"""
    nt = m.node_tree; N = nt.nodes; L = nt.links; b = N["Principled BSDF"]
    base = b.inputs["Base Color"].links[0].from_socket; rgh = b.inputs["Roughness"].links[0].from_socket
    tc = N.new("ShaderNodeTexCoord"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8; nz.inputs["Roughness"].default_value = 0.65
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.5 - amt * 0.25; ramp.color_ramp.elements[1].position = 0.5 + amt * 0.1
    L.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    w = N.new("ShaderNodeValToRGB"); w.color_ramp.elements[0].position = 0.62; w.color_ramp.elements[1].position = 0.7; L.new(nz.outputs["Fac"], w.inputs["Fac"])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; L.new(ramp.outputs["Color"], mix.inputs["Factor"]); L.new(base, mix.inputs[6]); mix.inputs[7].default_value = (0.13, 0.1, 0.07, 1)
    L.new(mix.outputs[2], b.inputs["Base Color"])
    mr = N.new("ShaderNodeMix"); L.new(w.outputs["Color"], mr.inputs["Factor"]); L.new(rgh, mr.inputs[2]); mr.inputs[3].default_value = 0.04; L.new(mr.outputs[0], b.inputs["Roughness"])
    return m
road = box("road", (160, 7.0, 0.2), (0, 0, -0.1), muddy(pbr("cobble", "cobblestone_floor_01", 2.2, (0.85, 0.82, 0.78), bump=1.0)))
for s in (-1, 1):
    box("pavement", (160, 1.0, 0.16), (0, s * 3.7, 0.0), pbr("pave", "grey_stone_path" if os.path.exists(f"{PH}/tex/grey_stone_path") else "white_sandstone_bricks", 1.2, (0.7, 0.68, 0.64)))
    box("kerb", (160, 0.2, 0.2), (0, s * 3.2, 0.0), pbr("kerb", "white_sandstone_bricks", 0.8, (0.75, 0.73, 0.7)))
box("ground", (400, 400, 0.2), (0, 0, -0.25), pbr("grass", "leafy_grass", 2.5, (0.75, 0.9, 0.6)))
# mud/water puddles on the road: glossy dark decals
x = -70
seed = 1
for s in (-1, 1):
    x = -70
    while x < 70:
        w = random.uniform(6.5, 11); fl = random.choice([2, 2, 3])
        house(x + w / 2, w, random.uniform(7, 9), fl, s, seed); seed += 1; x += w + (0 if random.random() < 0.8 else random.uniform(2, 5))
# weeds: hair grass along the wall bases and in the kerb gutter
GRASSM = flat("weed", (0.16, 0.24, 0.07), 0.6)
def weeds(y, wdt, n, ln, seed, x0=-75, x1=75):
    """clumps of grass blades as real triangles (no particles): n clumps along a strip"""
    rnd = random.Random(seed); bm = bmesh.new()
    for i in range(n):
        cx = rnd.uniform(x0, x1); cy = y + rnd.uniform(-wdt / 2, wdt / 2)
        if rnd.random() < 0.35: continue   # gaps
        for k in range(rnd.randint(6, 18)):
            ang = rnd.uniform(0, math.tau); r = rnd.uniform(0, 0.08); bx, by = cx + math.cos(ang) * r, cy + math.sin(ang) * r
            h = ln * rnd.uniform(0.4, 1.3); lean = rnd.uniform(0, 0.5); la = rnd.uniform(0, math.tau); w = rnd.uniform(0.006, 0.014)
            px_, py_ = -math.sin(la) * w, math.cos(la) * w
            v1 = bm.verts.new((bx - px_, by - py_, 0.07)); v2 = bm.verts.new((bx + px_, by + py_, 0.07))
            v3 = bm.verts.new((bx + math.cos(la) * lean * h, by + math.sin(la) * lean * h, 0.07 + h))
            bm.faces.new((v1, v2, v3))
    me = bpy.data.meshes.new("weeds"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("weeds", me); bpy.context.collection.objects.link(o)
    m = bpy.data.materials.new("weed"); m.use_nodes = True; N = m.node_tree.nodes; bsdf = N["Principled BSDF"]
    oi = N.new("ShaderNodeObjectInfo"); geo = N.new("ShaderNodeNewGeometry"); ramp = N.new("ShaderNodeValToRGB")
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 3.0; m.node_tree.links.new(geo.outputs["Position"], noise.inputs["Vector"])
    ramp.color_ramp.elements[0].color = (0.10, 0.17, 0.04, 1); ramp.color_ramp.elements[1].color = (0.42, 0.40, 0.16, 1)
    m.node_tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"]); m.node_tree.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.55; bsdf.inputs["Subsurface Weight"].default_value = 0.0
    o.data.materials.append(m); return o
for s_ in (-1, 1):
    weeds(s_ * 4.1, 0.22, 2600, 0.32, 3 + s_)
    weeds(s_ * 3.08, 0.10, 1500, 0.14, 7 + s_)
# trees behind the houses (lumpy leaf clusters) + the street closes with a cross row of houses
LEAF = bpy.data.materials.new("leaf"); LEAF.use_nodes = True; _n = LEAF.node_tree.nodes; _b = _n["Principled BSDF"]
_tc = _n.new("ShaderNodeTexCoord"); _nz = _n.new("ShaderNodeTexNoise"); _nz.inputs["Scale"].default_value = 30; _nz.inputs["Detail"].default_value = 6
_rp = _n.new("ShaderNodeValToRGB"); _rp.color_ramp.elements[0].color = (0.05, 0.10, 0.02, 1); _rp.color_ramp.elements[1].color = (0.25, 0.36, 0.08, 1)
LEAF.node_tree.links.new(_tc.outputs["Object"], _nz.inputs["Vector"]); LEAF.node_tree.links.new(_nz.outputs["Fac"], _rp.inputs["Fac"]); LEAF.node_tree.links.new(_rp.outputs["Color"], _b.inputs["Base Color"])
_b.inputs["Roughness"].default_value = 0.8
BARK = flat("bark", (0.12, 0.09, 0.07), 0.9)
def tree(x, y, h, seed):
    """trunk + many small noisy leaf clumps -> reads as foliage, not blobs"""
    rnd = random.Random(seed); bm = bmesh.new()
    bpy.ops.mesh.primitive_cylinder_add(radius=0.22 * h / 12, depth=h * 0.65, location=(x, y, h * 0.32)); tr = bpy.context.object; tr.data.materials.append(BARK)
    for k in range(rnd.randint(45, 70)):
        r = h * rnd.uniform(0.05, 0.1); a = rnd.uniform(0, math.tau); rr = h * 0.28 * math.sqrt(rnd.random()); zz = h * (0.5 + 0.42 * rnd.random())
        cx, cy = x + math.cos(a) * rr, y + math.sin(a) * rr
        g = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        for v in g["verts"]:
            v.co.x += cx + rnd.uniform(-r, r) * 0.25; v.co.y += cy + rnd.uniform(-r, r) * 0.25; v.co.z += zz + rnd.uniform(-r, r) * 0.25
    me = bpy.data.meshes.new("leaves"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("leaves", me); bpy.context.collection.objects.link(o)
    o.data.materials.append(LEAF)
# telegraph poles + wires
POLE = pbr("pole", "rough_pine_door", 1.0, (0.4, 0.33, 0.27))
tops = []
for px in range(-70, 71, 18):
    if (A.shot == "t10" and px == 20) or (A.shot == "m_cafe" and px == 2): continue   # would stand right in front of the burning Cromwell in cut 3
    bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=8.5, location=(px, -3.4, 4.25)); o = bpy.context.object; o.data.materials.append(POLE)
    box("arm", (0.1, 1.2, 0.1), (px, -3.4, 8.0), POLE); tops.append((px, -3.4, 8.05))
WIRE = flat("wire", (0.05, 0.05, 0.05), 0.5)
for dy in (-0.5, 0.5):
    for a, b in zip(tops, tops[1:]):
        cu = bpy.data.curves.new("w", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.012; sp = cu.splines.new("POLY"); sp.points.add(10)
        for k in range(11):
            t = k / 10; sp.points[k].co = (a[0] + (b[0] - a[0]) * t, a[1] + dy, a[2] - 0.6 * math.sin(math.pi * t), 1)
        o = bpy.data.objects.new("wire", cu); bpy.context.collection.objects.link(o); o.data.materials.append(WIRE)
# ---------------- lights / world ----------------
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; N = w.node_tree.nodes
env = N.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(f"{PH}/hdri/kloppenheim_07_puresky_2k.hdr")
w.node_tree.links.new(env.outputs["Color"], N["Background"].inputs["Color"]); N["Background"].inputs["Strength"].default_value = 1.5
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(32), 0, math.radians(215))); sun = bpy.context.object; sun.data.energy = 6.0
sun.data.color = (1.0, 0.93, 0.82); sun.data.angle = math.radians(1.5)
# ---------------- models ----------------
def load_glb(slug, length=None, loc=(0, 0, 0), rotz=0.0):
    p = f"{SF}/{slug}.glb"
    if not os.path.exists(p): print("missing", slug); return None
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    if slug == "cart_horse":   # drop the cobble base plate the model ships with
        for o in list(new):
            if o.type == "MESH":
                bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
                if max(p.z for p in bb) - min(p.z for p in bb) < 0.3 and max(p.x for p in bb) - min(p.x for p in bb) > 8: new.remove(o); bpy.data.objects.remove(o)
    root = bpy.data.objects.new(slug, None); bpy.context.collection.objects.link(root)
    for o in new:
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ext = mx - mn; sc = (length / max(ext.x, ext.y)) if length else 1.0
    root.scale = (sc,) * 3; root.location = (-(mn.x + mx.x) / 2 * sc, -(mn.y + mx.y) / 2 * sc, -mn.z * sc)
    holder = bpy.data.objects.new(slug + "_h", None); bpy.context.collection.objects.link(holder); root.parent = holder
    holder.location = loc; holder.rotation_euler.z = rotz; return holder
# ---------------- real trees (Sketchfab CC-BY) as linked instances ----------------
def glb_parts(slug):
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{SF}/{slug}.glb"); new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update(); return new
TREES = []
def tree_kit():
    """split the 7-tree collection into separate instanceable trees (grouped by x position), plus the Lombardy poplar"""
    if TREES: return TREES
    new = glb_parts("trees_collection"); meshes = [o for o in new if o.type == "MESH"]
    cs = []
    for o in meshes:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; cx = sum(p.x for p in bb) / 8
        cs.append((cx, o, min(p.z for p in bb), max(p.z for p in bb), min(p.x for p in bb), max(p.x for p in bb), sum(p.y for p in bb) / 8))
    cs.sort(key=lambda t: t[0]); groups = []
    for c in cs:
        if groups and abs(c[0] - groups[-1][-1][0]) < 25: groups[-1].append(c)
        else: groups.append([c])
    for g in groups:
        col = bpy.data.collections.new("tree"); zmin = min(c[2] for c in g); zmax = max(c[3] for c in g); cx = sum(c[0] for c in g) / len(g); cy = sum(c[6] for c in g) / len(g)
        for c in g:
            o = c[1]; mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
            for cc in o.users_collection: cc.objects.unlink(o)
            col.objects.link(o)
        col.instance_offset = (cx, cy, zmin); TREES.append((col, zmax - zmin))
    for o in new:
        if o.type != "MESH" and o.name in bpy.data.objects:
            try: bpy.data.objects.remove(o)
            except Exception: pass
    newp = glb_parts("poplar_lombardy"); colp = bpy.data.collections.new("poplar")
    pts = [o.matrix_world @ Vector(c) for o in newp if o.type == "MESH" for c in o.bound_box]; zmin = min(p.z for p in pts); zmax = max(p.z for p in pts)
    for o in newp:
        if o.type == "MESH":
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
            for cc in o.users_collection: cc.objects.unlink(o)
            colp.objects.link(o)
    colp.instance_offset = (0, 0, zmin); TREES.append((colp, zmax - zmin, "poplar"))
    return TREES
def real_tree(x, y, h, kind=None, rotz=None):
    kit = tree_kit(); cand = [t for t in kit if (len(t) > 2) == (kind == "poplar")]
    t = random.choice(cand[:5]) if kind != "poplar" else cand[0]
    e = bpy.data.objects.new("treeinst", None); e.instance_type = "COLLECTION"; e.instance_collection = t[0]; bpy.context.collection.objects.link(e)
    sc = h / t[1]; e.scale = (sc,) * 3; e.location = (x, y, 0); e.rotation_euler.z = random.uniform(0, math.tau) if rotz is None else rotz; return e
# ---------------- shots ----------------
CHURCH = None
def church():
    return load_glb("church_spire", 34, (86, 4, 0), math.radians(90))

cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); bpy.context.collection.objects.link(cam); S.camera = cam
def look(c, t, lens=35, fstop=None, focus=None):
    cam.location = c; d = Vector(t) - Vector(c); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); cam_d.lens = lens
    if fstop: cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = fstop; cam_d.dof.focus_distance = focus or d.length
def smoke(loc, r=2.5, h=14, dens=1.2, dark=0.04, seed=1, fire=False):
    """static volumetric smoke column (noise-shaped), optional fire glow at the base"""
    bpy.ops.mesh.primitive_cylinder_add(radius=r * 2.2, depth=h, location=(loc[0], loc[1], loc[2] + h / 2)); o = bpy.context.object
    m = bpy.data.materials.new("smoke%d" % seed); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    N.remove(N["Principled BSDF"]); vol = N.new("ShaderNodeVolumePrincipled"); L.new(vol.outputs[0], N["Material Output"].inputs["Volume"])
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.9; nz.inputs["Detail"].default_value = 6; nz.inputs["Roughness"].default_value = 0.6
    mp = N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (seed * 3.1, seed * 1.7, 0); L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs[0], nz.inputs["Vector"])
    # radial falloff widening with height: rad = sqrt(x^2+y^2) / (r*(0.4+z/h))
    ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; cx = N.new("ShaderNodeCombineXYZ"); L.new(sep.outputs[0], cx.inputs[0]); L.new(sep.outputs[1], cx.inputs[1]); L.new(cx.outputs[0], ln.inputs[0])
    zz = N.new("ShaderNodeMath"); zz.operation = "MULTIPLY_ADD"; L.new(sep.outputs[2], zz.inputs[0]); zz.inputs[1].default_value = 1.0 / h * r * 1.4; zz.inputs[2].default_value = r * 1.1
    dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; L.new(ln.outputs["Value"], dv.inputs[0]); L.new(zz.outputs[0], dv.inputs[1])
    ns = N.new("ShaderNodeMath"); ns.operation = "MULTIPLY_ADD"; L.new(nz.outputs["Fac"], ns.inputs[0]); ns.inputs[1].default_value = 0.9; ns.inputs[2].default_value = 0.55
    sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; L.new(ns.outputs[0], sub.inputs[0]); L.new(dv.outputs[0], sub.inputs[1])
    cl_ = N.new("ShaderNodeMath"); cl_.operation = "MULTIPLY"; cl_.use_clamp = True; L.new(sub.outputs[0], cl_.inputs[0]); cl_.inputs[1].default_value = 3.0
    dd = N.new("ShaderNodeMath"); dd.operation = "MULTIPLY"; L.new(cl_.outputs[0], dd.inputs[0]); dd.inputs[1].default_value = dens; L.new(dd.outputs[0], vol.inputs["Density"])
    vol.inputs["Color"].default_value = (dark, dark, dark * 0.95, 1)
    if fire: flames((loc[0], loc[1], max(loc[2], 1.8)), r * 0.6, 3.8, seed)
    o.data.materials.append(m); return o
FIRE_R, FIRE_H, FIRE_E, FIRE_L = 1.5, 2.1, 40, 3.5   # 18 Dec: person wants fire clearly visible (tall flames)
def flames(loc, r, h, seed):
    """licking flames: emissive volume, noise stretched upward, fades with height; plus a warm point light"""
    r = r * FIRE_R; h = h * FIRE_H
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(loc[0], loc[1], loc[2] + h / 2)); o = bpy.context.object
    m = bpy.data.materials.new("fire%d" % seed); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    N.remove(N["Principled BSDF"]); vol = N.new("ShaderNodeVolumePrincipled"); L.new(vol.outputs[0], N["Material Output"].inputs["Volume"])
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0 / FIRE_R, 2.0 / FIRE_R, 0.55); mp.inputs["Location"].default_value = (seed, seed * 2, 0)
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.6; nz.inputs["Detail"].default_value = 8; nz.inputs["Distortion"].default_value = 0.6
    L.new(mp.outputs[0], nz.inputs["Vector"])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    hz = N.new("ShaderNodeMapRange"); L.new(sep.outputs[2], hz.inputs[0]); hz.inputs[1].default_value = -h / 2; hz.inputs[2].default_value = h / 2; hz.inputs[3].default_value = 0.45; hz.inputs[4].default_value = -0.75
    rl = N.new("ShaderNodeVectorMath"); rl.operation = "LENGTH"; cxy = N.new("ShaderNodeCombineXYZ"); L.new(sep.outputs[0], cxy.inputs[0]); L.new(sep.outputs[1], cxy.inputs[1]); L.new(cxy.outputs[0], rl.inputs[0])
    rr_ = N.new("ShaderNodeMapRange"); L.new(rl.outputs["Value"], rr_.inputs[0]); rr_.inputs[1].default_value = 0; rr_.inputs[2].default_value = r; rr_.inputs[3].default_value = 0.15; rr_.inputs[4].default_value = -0.42
    ad0 = N.new("ShaderNodeMath"); ad0.operation = "ADD"; L.new(nz.outputs["Fac"], ad0.inputs[0]); L.new(rr_.outputs[0], ad0.inputs[1])
    bz = N.new("ShaderNodeMapRange"); L.new(sep.outputs[2], bz.inputs[0]); bz.inputs[1].default_value = -h / 2; bz.inputs[2].default_value = -h / 2 + 0.7; bz.inputs[3].default_value = -0.6; bz.inputs[4].default_value = 0.0
    ad1 = N.new("ShaderNodeMath"); ad1.operation = "ADD"; L.new(ad0.outputs[0], ad1.inputs[0]); L.new(bz.outputs[0], ad1.inputs[1])
    ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; L.new(ad1.outputs[0], ad.inputs[0]); L.new(hz.outputs[0], ad.inputs[1])
    th = N.new("ShaderNodeMapRange"); L.new(ad.outputs[0], th.inputs[0]); th.inputs[1].default_value = 0.6; th.inputs[2].default_value = 0.85; th.clamp = True
    pw = N.new("ShaderNodeMath"); pw.operation = "POWER"; L.new(th.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 1.6
    em = N.new("ShaderNodeMath"); em.operation = "MULTIPLY"; L.new(pw.outputs[0], em.inputs[0]); em.inputs[1].default_value = FIRE_E
    L.new(em.outputs[0], vol.inputs["Emission Strength"]); vol.inputs["Density"].default_value = 0.0
    cr = N.new("ShaderNodeValToRGB"); L.new(th.outputs[0], cr.inputs[0]); E_ = cr.color_ramp.elements   # deep red edges -> orange -> yellow-white core
    E_[0].position = 0.0; E_[0].color = (0.85, 0.1, 0.01, 1); E_[1].position = 1.0; E_[1].color = (1.0, 0.85, 0.5, 1); E_.new(0.45).color = (1.0, 0.38, 0.04, 1)
    L.new(cr.outputs[0], vol.inputs["Emission Color"])
    o.data.materials.append(m)
    bpy.ops.object.light_add(type="POINT", location=(loc[0], loc[1], loc[2] + 1.0)); fl = bpy.context.object; fl.data.energy = 2500 * FIRE_L; fl.data.color = (1, 0.5, 0.18); fl.location.z = loc[2] + h * 0.35; fl.data.shadow_soft_size = 1.2
    return o
def soldier(loc, rotz, slug="brit_soldier_a"):
    return load_glb(slug, None, loc, rotz) if slug != "brit_soldier_a" else _sol(loc, rotz)
def _sol(loc, rotz):
    h = load_glb("brit_soldier_a", None, loc, rotz)
    if h: h.scale = (1.0,) * 3
    return h
random.seed(77)
for i in range(18): real_tree(random.uniform(74, 120), random.uniform(-28, 28), random.uniform(10, 16))
for i in range(12): real_tree(random.uniform(-40, 60), random.choice((-1, 1)) * random.uniform(15, 26), random.uniform(12, 17))
for i in range(8): real_tree(random.uniform(-60, 70), random.choice((-1, 1)) * random.uniform(28, 40), random.uniform(20, 25), "poplar")
if A.shot in ("street", "tiger", "burn", "t10") or A.shot.startswith(("m_", "f_", "a_")): church()
if A.shot in ("street", "tiger", "burn", "crew", "t10") or A.shot.startswith(("m_", "f_", "a_")):
    b = load_glb("bicycle", 1.75, (-1.5, 3.75, 0), 0.0)
    if b: b.rotation_euler = (math.radians(-12), 0, 0)   # leaning on the wall
    load_glb("cart_horse", 6.0, (34, 2.4, 0), math.radians(180)) if A.shot == "street" else None
if A.shot == "street":   # calm: the column parked in the street, crews outside
    for i, xx in enumerate((4, 13.5, 23)): load_glb("cromwell", 6.4, (xx, -1.0, 0), 0)
    for (sx, sy, rz) in ((0.6, -2.7, 1.9), (2.4, -3.0, -2.3), (10.5, -2.8, 1.4), (17.5, 1.1, 3.3)): _sol((sx, sy, 0.08 if abs(sy) > 2.5 else 0), rz)
    look((-7, 1.6, 1.65), (12, -1.0, 1.4), 40, 2.8, 12)
elif A.shot == "tiger":   # the Tiger comes down the street past a burning Cromwell
    load_glb("tiger1_miron", 6.3, (31, 0.6, 0), math.radians(-90))
    load_glb("cromwell", 6.4, (20, -2.2, 0), math.radians(200)); flames((19.4, -2.4, 1.7), 0.8, 3.2, 2); smoke((19.4, -2.4, 2.2), 1.5, 20, 1.2, 0.03, 2)
    smoke((44, 1.0, 0), 3.5, 14, 0.25, 0.3, 9)   # light dust haze behind the Tiger
    look((-2, 2.2, 0.6), (31, 0.2, 2.0), 55, 4.0, 33)
elif A.shot == "burn":
    load_glb("cromwell", 6.4, (10, -1.2, 0), math.radians(160)); smoke((10, -1.2, 1.0), 1.8, 18, 1.3, 0.025, 3, fire=True)
    load_glb("cromwell", 6.4, (24, 0.8, 0), math.radians(185)); smoke((24, 0.8, 1.0), 1.5, 14, 0.9, 0.05, 4)
    _sol((3, 2.3, 0), -0.6)
    look((-3, 2.8, 1.5), (12, -0.6, 2.8), 35, 4.0, 6)
elif A.shot == "crew":   # medium shot: crewman by his Cromwell, sun on the turret, DOF street behind
    load_glb("cromwell", 6.4, (4, -1.0, 0), math.radians(-20)); load_glb("cromwell", 6.4, (15, -1.0, 0), 0)
    _sol((0.9, 0.9, 0), -2.2)
    look((-2.6, 3.0, 1.55), (1.0, 0.6, 1.5), 65, 2.0, 4.0)
    bpy.ops.object.light_add(type="AREA", location=(-2.0, 2.6, 2.2)); fl = bpy.context.object; fl.data.size = 3; fl.data.energy = 260; fl.data.color = (1, 0.92, 0.82)
    fl.rotation_euler = (Vector((0.9, 0.9, 1.6)) - fl.location).to_track_quat("-Z", "Y").to_euler()
elif A.shot == "t10":   # 10 s moving test: Tiger drives down the street past a burning Cromwell (3 cuts)
    import t10
    t10.build(globals())
elif A.shot.startswith("a_"):   # full-video action shots (chapter 6)
    import action
    action.build(globals(), A.shot)
elif A.shot.startswith("f_"):   # full-video chapter shots
    import full
    full.build(globals(), A.shot)
elif A.shot.startswith("m_"):   # 1-minute story shots
    import minute
    minute.build(globals(), A.shot)
elif A.shot == "roof":
    for i, xx in enumerate((-20, -10, 0, 10, 20)): load_glb("cromwell", 6.4, (xx, -1.0 if i % 2 else 1.0, 0), math.radians(180))
    smoke((30, 0, 0), 2.5, 22, 1.0, 0.03, 5, fire=True)
    look((-38, 14, 16), (8, 0, 1), 30)
# ---------------- render ----------------
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = A.spp; S.cycles.use_denoising = True
S.render.resolution_x, S.render.resolution_y = A.w, A.h; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
S.cycles.max_bounces = 4; S.render.filepath = A.out; os.makedirs(A.out if (A.frames or A.framelist) else os.path.dirname(A.out), exist_ok=True)
S.view_layers[0].use_pass_mist = True; S.world.mist_settings.start = 15; S.world.mist_settings.depth = 160; S.world.mist_settings.falloff = "QUADRATIC"
S.render.film_transparent = False
if A.blend: bpy.ops.wm.save_as_mainfile(filepath=A.blend)
if A.frames or A.framelist:   # animation: render frames (range a-b or list f1,f2,..) as numbered PNGs into the --out directory
    if A.framelist: FL = [int(v) for v in A.framelist.split(",") if v]
    else: a, b = (int(v) for v in A.frames.split("-")); FL = list(range(a, b + 1))
    S.render.use_motion_blur = A.blur > 0; S.render.motion_blur_shutter = max(A.blur, 0.01)
    for f in FL:
        S.frame_set(f); S.render.filepath = os.path.join(A.out, "f%04d.png" % f)
        if os.path.exists(S.render.filepath): continue
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(write_still=True)
