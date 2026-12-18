"""Villers-Bocage full video: chapter shots f_* (local frames 1..N at 24 fps, every value keyframed). Built inside vb/town.py (G = its globals).
Reuses the helpers of minute.py (hill, tiger, fire, soldiers)."""
import bpy, math, random
from mathutils import Vector, Matrix
import minute as M
FPS = 24
LEN = {"f_dawn": 132, "f_tea": 108, "f_cup": 84, "f_barrel": 96, "f_hatch": 108, "f_bocage": 120, "f_hedge": 96, "f_column": 108, "f_flags": 96, "f_hatch2": 96, "f_night": 108, "f_broken": 108}
sm = M.sm

def mist(G, z1=7.0, dens=0.010, col=(0.95, 0.9, 0.85)):
    """low ground mist: a wide flat volume, thick near the ground and thinning upward"""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(60, 0, z1 / 2)); o = bpy.context.object; o.scale = (420, 300, z1); o.name = "mist"
    m = bpy.data.materials.new("mistv"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.remove(N["Principled BSDF"])
    v = N.new("ShaderNodeVolumePrincipled"); L.new(v.outputs[0], N["Material Output"].inputs["Volume"]); v.inputs["Color"].default_value = (*col, 1)
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.0; nz.inputs["Detail"].default_value = 3; L.new(tc.outputs["Object"], nz.inputs["Vector"])
    hr = N.new("ShaderNodeMapRange"); L.new(sp.outputs[2], hr.inputs[0]); hr.inputs[1].default_value = -0.5; hr.inputs[2].default_value = 0.5; hr.inputs[3].default_value = 1.0; hr.inputs[4].default_value = 0.0
    mu = N.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; L.new(hr.outputs[0], mu.inputs[0]); L.new(nz.outputs["Fac"], mu.inputs[1])
    d = N.new("ShaderNodeMath"); d.operation = "MULTIPLY"; L.new(mu.outputs[0], d.inputs[0]); d.inputs[1].default_value = dens * 2; L.new(d.outputs[0], v.inputs["Density"])
    o.data.materials.append(m); return o

def morning(G, elev=16, az=95, warm=(1.0, 0.78, 0.55), energy=4.0, bg=0.9):
    """low warm morning sun (az: degrees, light travels toward it; 95 = sun in the east lighting the street from +x)"""
    sun = G["sun"]; sun.rotation_euler = (math.radians(90 - elev), 0, math.radians(az)); sun.data.color = warm; sun.data.energy = energy
    bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = bg

def column(G, xs=(4, 13.5, 23, 32.5, 42, 51.5)):
    for i, xx in enumerate(xs): G["load_glb"]("cromwell", 6.4, (xx, -1.0 + 0.05 * (i % 2), 0), 0.03 * ((i * 7) % 3 - 1))

def mug(loc, name="mug"):
    """enamel tin mug with tea; returns (mug root, tea surface)"""
    root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(root); root.location = loc
    enamel = bpy.data.materials.new("enamel"); enamel.use_nodes = True; P = enamel.node_tree.nodes["Principled BSDF"]
    P.inputs["Base Color"].default_value = (0.86, 0.86, 0.82, 1); P.inputs["Roughness"].default_value = 0.25
    rim = bpy.data.materials.new("rim"); rim.use_nodes = True; rim.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.03, 0.06, 1)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.045, depth=0.09, location=(0, 0, 0.045)); c = bpy.context.object; c.data.materials.append(enamel)
    mo = c.modifiers.new("s", "SOLIDIFY"); mo.thickness = 0.003
    import bmesh
    bm = bmesh.new(); bm.from_mesh(c.data); top = [f for f in bm.faces if f.normal.z > 0.9]; bmesh.ops.delete(bm, geom=top, context="FACES"); bm.to_mesh(c.data); bm.free()
    for p in c.data.polygons: p.use_smooth = True
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0455, minor_radius=0.0025, location=(0, 0, 0.09)); r = bpy.context.object; r.data.materials.append(rim)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.025, minor_radius=0.005, location=(0.05, 0, 0.05), rotation=(math.pi / 2, 0, 0)); h = bpy.context.object; h.data.materials.append(enamel)
    tea = bpy.data.materials.new("tea"); tea.use_nodes = True; N = tea.node_tree.nodes; L = tea.node_tree.links; P = N["Principled BSDF"]
    P.inputs["Base Color"].default_value = (0.16, 0.06, 0.015, 1); P.inputs["Roughness"].default_value = 0.05
    tc = N.new("ShaderNodeTexCoord"); wv = N.new("ShaderNodeTexWave"); wv.wave_type = "RINGS"; wv.inputs["Scale"].default_value = 6; wv.name = "rip"
    L.new(tc.outputs["Object"], wv.inputs["Vector"]); bp = N.new("ShaderNodeBump"); bp.name = "ripb"; bp.inputs["Strength"].default_value = 0.0; bp.inputs["Distance"].default_value = 0.008
    L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs["Normal"], P.inputs["Normal"])
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=0.0425, fill_type="NGON", location=(0, 0, 0.075)); s = bpy.context.object; s.data.materials.append(tea)
    for o in (c, r, h, s): o.parent = root
    return root, tea

def bocage(G):
    """Normandy hedgerow field west of town: a high earth bank topped with bushes and trees, a Cromwell stuck facing it"""
    import bmesh
    rng = random.Random(5); soil = G["pbr"]("bank", "dry_ground_01", 0.8, (0.55, 0.45, 0.35))
    for (y0, x0, x1) in ((60.0, -190, -110), (30.0, -190, -110)):
        bm = bmesh.new(); nx, ny = 160, 10; V = []
        for j in range(ny + 1):
            for i in range(nx + 1):
                x = x0 + (x1 - x0) * i / nx; v = (j / ny - 0.5) * 4.2; hgt = 2.0 * max(0.0, 1 - (abs(v) / 2.1) ** 2.2) * (0.85 + 0.3 * math.sin(x * 0.31) * math.sin(x * 0.13 + 1)) + 0.15 * rng.random()
                V.append(bm.verts.new((x, y0 + v, hgt)))
        for j in range(ny):
            for i in range(nx):
                a = j * (nx + 1) + i; bm.faces.new((V[a], V[a + 1], V[a + nx + 2], V[a + nx + 1]))
        for f in bm.faces: f.smooth = True
        me = bpy.data.meshes.new("bank"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("bank", me); bpy.context.collection.objects.link(o); o.data.materials.append(soil)
        x = x0
        while x < x1:
            for row in (-0.7, 0.0, 0.7):   # three staggered rows of sunk bushes = a solid green wall on the bank
                G["real_tree"](x + rng.uniform(-0.4, 0.4) + row, y0 + row + rng.uniform(-0.2, 0.2), rng.uniform(3.4, 4.6)).location.z = rng.uniform(0.0, 0.5)
            x += rng.uniform(1.0, 1.5)
        for k in range(10): G["real_tree"](rng.uniform(x0, x1), y0 + rng.uniform(-0.8, 0.8), rng.uniform(10, 15)).location.z = 1.2
    G["load_glb"]("cromwell", 6.4, (-150.5, 54.0, 0), math.radians(-88))

def tricolour(loc, face_y, w=1.1, h=0.75, seed=0):
    """French flag hung from a window: subdivided plane, waves keyed by a moving displacement texture"""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=24, y_subdivisions=16, size=1, location=loc); o = bpy.context.object; o.scale = (w, h, 1)
    o.rotation_euler = (math.pi / 2, 0, 0 if face_y < 0 else math.pi)
    m = bpy.data.materials.new("flag%d" % seed); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; P = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sp.inputs[0])
    cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.interpolation = "CONSTANT"; E_ = cr.color_ramp.elements
    E_[0].position = 0.0; E_[0].color = (0.02, 0.08, 0.45, 1); E_[1].position = 2 / 3; E_[1].color = (0.75, 0.03, 0.04, 1); E_.new(1 / 3).color = (0.9, 0.88, 0.84, 1)
    L.new(sp.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], P.inputs["Base Color"]); P.inputs["Roughness"].default_value = 0.8
    try: P.inputs["Sheen Weight"].default_value = 0.4
    except KeyError: pass
    o.data.materials.append(m)
    tx = bpy.data.textures.new("wave%d" % seed, "CLOUDS"); tx.noise_scale = 0.35
    md = o.modifiers.new("d", "DISPLACE"); md.texture = tx; md.strength = 0.12; md.texture_coords = "OBJECT"
    e = bpy.data.objects.new("wv%d" % seed, None); bpy.context.collection.objects.link(e); md.texture_coords_object = e; e.location = (seed * 3.0, 0, 0)
    o.modifiers.new("s", "SUBSURF").levels = 1
    return o, e

def column_road(G):
    """country road running into the west end of the town"""
    G["box"]("road_w", (140, 6.5, 0.1), (-140, 0, -0.08), G["pbr"]("roadw", "muddy_tracks", 1.5, (0.7, 0.62, 0.5)))

def build(G, shot):
    S = bpy.context.scene; N = LEN[shot]; S.render.fps = FPS; S.frame_start = 1; S.frame_end = N
    look, cam, cam_d, load_glb, _sol = G["look"], G["cam"], G["cam_d"], G["load_glb"], G["_sol"]
    asol, clip = M.asol, M.clip
    tg = piv = tur = None; wheels = []; tea = None; mg = None
    if shot in ("f_dawn", "f_tea", "f_cup", "f_barrel", "f_hatch"): morning(G, elev=24, az=215, energy=5.5)
    if shot == "f_night":   # moonlight: cold, dim, low
        morning(G, elev=22, az=140, warm=(0.55, 0.65, 1.0), energy=0.9, bg=0.07)
    if shot in ("f_dawn", "f_hatch", "f_hatch2", "f_broken"): M.hill(G)
    if shot in ("f_dawn", "f_tea", "f_cup"): column(G)
    if shot in ("f_dawn", "f_hatch", "f_barrel"): mist(G, dens=0.006 if shot == "f_barrel" else 0.03)
    if shot == "f_dawn":
        for (sx, sy, rz) in ((0.6, -2.7, 1.9), (2.4, -3.0, -2.3), (10.5, -2.8, 1.4), (17.5, 1.1, 3.3), (27, -3.1, 1.2)): _sol((sx, sy, 0.08 if abs(sy) > 2.5 else 0), rz)
    if shot in ("f_tea", "f_cup"):   # crew brewing up beside the second Cromwell (x 13.5)
        _sol((11.6, 2.0, 0), 2.2)
        _sol((13.9, 2.7, 0), 2.6)
        _sol((16.2, 2.3, 0), 2.9)
        wood = G["pbr"]("crate", "wood_planks_dirt", 0.6, (0.75, 0.6, 0.45))
        G["box"]("crate", (0.62, 0.42, 0.40), (12.9, 1.55, 0.20), wood); G["box"]("crate2", (0.5, 0.36, 0.30), (13.5, 1.75, 0.15), wood)
        mg, tea = mug((12.95, 1.5, 0.40), "mug"); mug((12.72, 1.62, 0.40), "mug2")
        bpy.ops.object.light_add(type="AREA", location=(10.5, 3.6, 2.2)); al = bpy.context.object; al.data.size = 3; al.data.energy = 350; al.data.color = (1, 0.9, 0.78)
        al.rotation_euler = (Vector((12.4, 1.8, 1.2)) - al.location).to_track_quat("-Z", "Y").to_euler()
    if shot == "f_barrel":
        column(G, xs=(-12, -2.5))
        tg, piv, tur, wheels = M.tiger(G, (34, 1.0, 0))
    if shot in ("f_hatch", "f_hatch2"):
        z = M.hz(M.TX, M.TY); tg, piv, tur, wheels = M.tiger(G, (M.TX, M.TY, z))
        bpy.context.view_layer.update(); mw = tur.matrix_world; P = [mw @ v.co for v in tur.data.vertices]; ztop = max(p.z for p in P)
        top = [p for p in P if p.z > ztop - 0.12]; cx = sum(p.x for p in top) / len(top); cy = sum(p.y for p in top) / len(top)   # cupola = highest part of the turret
        print("CUPOLA", cx, cy, ztop)
        wm = load_glb("german_black", None, (cx, cy, ztop + 0.08 - 1.45), math.radians(-90)); wm.scale = (1.78 / 180.5,) * 3   # model is in cm; shoulders just above the rim
        import bmesh
        bpy.context.view_layer.update()
        for o in [o for o in wm.children_recursive if o.type == "MESH"]:
            bm = bmesh.new(); bm.from_mesh(o.data); T = wm.matrix_world.inverted() @ o.matrix_world
            if len(bm.verts) < 1000: bm.free(); continue
            Q = [T @ v.co for v in bm.verts]; top = max(p.z for p in Q); hd = [p.x for p in Q if p.z > top - 15]; xc = sum(hd) / len(hd)
            kill = [v for v, p in zip(bm.verts, Q) if abs(p.x - xc) > 22 and p.z > top - 75]   # T-pose arms (model cm space): cut at the shoulder, they would stick out of the hatch
            bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(o.data); bm.free()
        for o in [o for o in bpy.data.objects if o.name.startswith("Icosphere")]: bpy.data.objects.remove(o)
    if shot in ("f_bocage", "f_hedge"): bocage(G)
    if shot == "f_hedge":   # a gap in the leaves, and a rifle barrel slides out of it: someone is there
        for o in [o for o in bpy.data.objects if o.type in ("MESH", "EMPTY") and o.parent is None and abs(o.location.x + 148.4) < 1.3 and 58.5 < o.location.y < 61.5 and o.name != "bank"]:
            if (o.dimensions.z if o.type == "MESH" else 4) < 6: bpy.data.objects.remove(o, do_unlink=True)
        stl = bpy.data.materials.new("rifle"); stl.use_nodes = True; P_ = stl.node_tree.nodes["Principled BSDF"]; P_.inputs["Base Color"].default_value = (0.03, 0.03, 0.035, 1); P_.inputs["Metallic"].default_value = 0.9; P_.inputs["Roughness"].default_value = 0.35
        bpy.ops.mesh.primitive_cylinder_add(radius=0.014, depth=0.9, location=(0, 0, 0)); rif = bpy.context.object; rif.data.materials.append(stl)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.022, depth=0.08, location=(0, 0, 0.45)); mz = bpy.context.object; mz.data.materials.append(stl); mz.parent = rif
        bpy.ops.object.light_add(type="AREA", location=(-150.2, 55.6, 3.2)); al = bpy.context.object; al.data.size = 5; al.data.energy = 900; al.data.color = (1, 0.86, 0.66)
        al.rotation_euler = (Vector((-149.5, 60.5, 2.0)) - al.location).to_track_quat("-Z", "Y").to_euler()
    movers = []
    if shot == "f_column":   # the column rolls in from the west, head-on, low on the road
        column_road(G)
        for k in range(6): movers.append(load_glb("cromwell", 6.4, (-70 - 13 * k, 0.6 * (k % 2) - 0.3, 0), math.pi))
    if shot == "f_night":   # Wittmann's company drives through the night on the country road, blackout lights only
        column_road(G); tig = []
        for k in range(3):
            tg_, pv_, tu_, wh_ = M.tiger(G, (-150 + 16 * k, 0.2, 0)); tig.append((tg_, wh_, -150 + 16 * k))
    if shot == "f_flags":   # tricolours hung from the windows as the tanks pass below
        flags = []
        for k, (x, z) in enumerate(((4.5, 4.4), (11.0, 4.4), (17.5, 7.4), (23.5, 4.4))): flags.append(tricolour((x, 4.15, z - 0.55), -1, seed=k))
        for k in range(3): movers.append(load_glb("cromwell", 6.4, (-6 - 12 * k, -1.0, 0), math.pi))
    nodes = M.fx_nodes(); lights = M.fire_lights()
    for f in range(1, N + 1):
        t = (f - 1) / FPS; S.frame_set(f)
        if shot == "f_dawn":   # drone sweep over the roofs toward the church, column parked below in the mist
            u = sm(t / (N / FPS)); c = Vector((-62, 3, 38)).lerp(Vector((-26, 1.5, 19)), u); tg_ = Vector((14, -1, 0)).lerp(Vector((34, -1, 0)), u); look(c, tg_, 30)
        elif shot == "f_tea":
            u = t / (N / FPS); c = Vector((7.6 + 0.9 * u, 3.7, 1.6)); look(c, (12.8, 1.4, 1.35), 42, 2.8, (Vector((12.4, 1.6, 1.4)) - c).length)
        elif shot == "f_cup":   # macro on the mug on the hull; the rumble starts at 1.4 s and grows
            u = t / (N / FPS); amp = max(0.0, t - 1.4) / 2.0; jit = Vector((0.0015 * math.sin(t * 97), 0.0012 * math.sin(t * 83 + 1), 0.001 * abs(math.sin(t * 61)))) * min(1, amp * 2)
            mg.location = Vector((12.95, 1.5, 0.40)) + jit; mg.keyframe_insert("location")
            b = tea.node_tree.nodes["ripb"]; b.inputs["Strength"].default_value = min(1.0, amp * 1.6); b.inputs["Strength"].keyframe_insert("default_value")
            w = tea.node_tree.nodes["rip"]; w.inputs["Phase Offset"].default_value = t * 25; w.inputs["Phase Offset"].keyframe_insert("default_value")
            c = Vector((12.55 + 0.05 * u, 2.25, 0.78 - 0.02 * u)); look(c, (12.98, 1.47, 0.45), 55, 2.0, (Vector((12.95, 1.5, 0.47)) - c).length)
        elif shot == "f_barrel":   # gun barrel slides into frame from the right, then the hull: the Tiger arrives
            x = 34 - 2.2 * t; tg.location = (x, 1.0, 0.01 * math.sin(t * 9)); tg.keyframe_insert("location")
            for w, r in wheels: w.rotation_euler.x = (34 - x) / r; w.keyframe_insert("rotation_euler")
            c = Vector((26.0, -3.6, 1.2)); look(c, (24.0, 2.5, 1.9), 28, 4.0, 5.0)
        elif shot == "f_hatch":   # behind Wittmann in the hatch, looking down at the town in the morning mist
            u = sm(t / (N / FPS)); z = M.hz(M.TX, M.TY)
            c = Vector((M.TX + 3.6 - 0.6 * u, M.TY - 1.25 + 0.15 * u, z + 3.25)); look(c, Vector((40, 4.0 + 3 * u, 3.0)), 30 + 6 * u, 5.6, 2.8)
        elif shot == "f_bocage":   # a Cromwell nosed up against a hedgerow bank it cannot see over
            u = sm(t / (N / FPS)); c = Vector((-157.5 + 2.5 * u, 45.5 + 1.0 * u, 1.1 + 0.5 * u)); look(c, Vector((-150.0, 58.0, 2.6)), 26, 5.6, 10)
        elif shot == "f_hedge":   # the driver's view: a wall of earth and leaves, nothing beyond
            u = t / (N / FPS); c = Vector((-150.2 + 0.15 * math.sin(t * 0.9), 55.8 + 0.4 * u, 1.55)); look(c, Vector((-149.0 + 0.4 * math.sin(t * 0.7), 62, 2.2)), 20)
            e = sm((t - 1.6) / 1.6); rp = Vector((-149.3 + 0.35 * e, 58.0 - 0.6 * e, 2.05)); rif.location = rp
            dv = c - rp; dv.z = 0; dv = Matrix.Rotation(math.radians(-42), 3, "Z") @ dv.normalized(); dv.z = -0.06
            rif.rotation_euler = dv.to_track_quat("Z", "Y").to_euler(); rif.scale = (1.7, 1.7, 1.0); rif.keyframe_insert("location"); rif.keyframe_insert("rotation_euler")
        elif shot == "f_column":
            for k, mv in enumerate(movers):
                x = -70 - 13 * k + 4.2 * t; mv.location = (x, mv.location.y, 0.012 * math.sin(t * 11 + k)); mv.rotation_euler.y = 0.006 * math.sin(t * 7 + k); mv.keyframe_insert("location"); mv.keyframe_insert("rotation_euler")
            c = Vector((-38.0 - 0.8 * t, -2.6, 0.55)); look(c, Vector((-75, 0.2, 1.4)), 55, 4.0, (Vector((-70 + 4.2 * t, 0, 1)) - c).length)
        elif shot == "f_flags":
            for k, mv in enumerate(movers):
                x = -6 - 12 * k + 3.8 * t; mv.location = (x, -1.0, 0.01 * math.sin(t * 10 + k)); mv.keyframe_insert("location")
            for k, (fo, e) in enumerate(flags): e.location = (k * 3.0 + 0.9 * t, 0.4 * t, 0); e.keyframe_insert("location")
            u = sm(t / (N / FPS)); c = Vector((2.0 + 2.0 * u, -3.4, 1.3)); look(c, Vector((12 + 2 * u, 4.2, 4.0 - 1.4 * u)), 24, None)
        elif shot == "f_night":
            for tg_, wh_, x0 in tig:
                x = x0 - 3.0 * t; tg_.location = (x, 0.2, 0.012 * math.sin(t * 9 + x0)); tg_.keyframe_insert("location")
                for w, r in wh_: w.rotation_euler.x = (x0 - x) / r; w.keyframe_insert("rotation_euler")
            xl = -150 - 3.0 * t; c = Vector((xl - 9.0 + 1.2 * t, -6.5 + 0.3 * t, 1.1)); look(c, Vector((xl + 7.0, 0.2, 1.7)), 24, None)
        elif shot == "f_hatch2":   # Wittmann's face: low three-quarter from the front, trees behind
            u = sm(t / (N / FPS)); z = M.hz(M.TX, M.TY); wp = Vector((wm.location.x, wm.location.y, wm.location.z + 1.62))
            c = wp + Vector((-3.4 + 0.5 * u, -1.6 + 0.6 * u, -0.9 + 0.1 * u)); look(c, wp + Vector((0, 0, -0.05)), 70 + 10 * u, 2.8, (wp - c).length)
        M.key_fx(nodes, t, lights)
        cam.keyframe_insert("location"); cam.keyframe_insert("rotation_euler"); cam_d.keyframe_insert("lens")
        if cam_d.dof.use_dof: cam_d.dof.keyframe_insert("focus_distance")
    M.finish(cam, cam_d, [o for o in bpy.data.objects])
