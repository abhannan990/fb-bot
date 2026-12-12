"""Military Tech Explained (Tier 1, Cycles): How a tank hits a target while racing over rocks (gun stabiliser).
MOTION-FIRST (lesson from the sub reel, "only zoom in / zoom out"): the tank is always driving at 50 km/h over real bumps,
the hull pitches from the actual ground under its front and rear wheels, the gun is held level by the stabiliser (counter-
rotation), dust trails, cameras track / whip / cut 2-3 times per beat. Cut-away turret with a spinning gyroscope, gunner's
sight OFF vs ON, firing on the move. Poly Haven CC0: derelict_airfield_01 HDRI, dry_ground_01, namaqualand_rocks_01."""
import bpy, math, random
from mathutils import Vector
from story4 import kit as K
from story4.scenes import armour as A
from story4.scenes.sub import multi_cam, arrows

YEL = (255, 214, 10)
V = 14.0                       # 50 km/h
L_WB = 5.0                     # front/rear wheel spacing used for pitch
TARGET = Vector((-520.0, 3.0, 2.2))
GUN_PIVOT = Vector((-1.45, 0.0, 1.70))


def h(x, y=0.0):
    """ground height: rolling bumps along the drive line (what the hull rides on) + rougher ground off the track"""
    z = 0.5 * math.sin(x * 0.45) + 0.35 * math.sin(x * 0.27 + 1.3) + 0.06 * math.sin(x * 1.9 + 0.4)
    off = max(0.0, abs(y) - 3.0)
    return z + min(off, 30) * 0.02 * math.sin(x * 0.11 + y * 0.3) + 0.2 * math.sin(y * 0.9 + x * 0.35) * min(off / 4, 1)


def tank_x(t, x0=0.0): return x0 - V * t


def pose(t, x0=0.0):
    """hull centre z and pitch (rad, + = nose up) from the ground under the front and rear wheels"""
    x = tank_x(t, x0); zf, zr = h(x - L_WB / 2), h(x + L_WB / 2)
    p = math.atan2(zf - zr, L_WB); tp = math.tan(p)
    zc = max(h(x + d) + d * tp for d in [k * 0.3 - 2.7 for k in range(19)])     # tracks rest on the highest ground: never sink or float
    return zc, p


def gun_elev(t, x0=0.0):
    """world elevation the stabiliser holds: aimed at the target"""
    x = tank_x(t, x0); z, p = pose(t, x0)
    mz = z + GUN_PIVOT.z
    return math.atan2(TARGET.z - mz, abs(TARGET.x - x)) if TARGET.x < x else 0.0


def world():
    sc = bpy.context.scene
    try: K.hdri('derelict_airfield_01', 1.0, rot=2.2)
    except Exception as e:
        print('hdri missing', e); K.studio(world=(0.5, 0.55, 0.6))
    sc.view_settings.exposure = 0.1
    try:                                                    # dust volumes: coarse steps, no volume bounces (render time)
        sc.cycles.volume_step_rate = 4.0; sc.cycles.volume_max_steps = 32; sc.cycles.volume_bounces = 0
    except Exception: pass
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.2; sun.color = (1.0, 0.9, 0.78); sun.angle = math.radians(1.5)
    so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(140))


def ground(x0=-600, x1=80, y0=-70, y1=70):
    """terrain mesh following h(x, y): fine along the drive line, coarse far out"""
    import bmesh
    xs = [x0 + i * 0.6 for i in range(int((x1 - x0) / 0.6) + 1)]
    ys = sorted({*(y0 + i * 4.0 for i in range(int((y1 - y0) / 4.0) + 1)), *(i * 0.75 for i in range(-10, 11))})
    me = bpy.data.meshes.new('ground'); bm = bmesh.new()
    vs = [[bm.verts.new((x, y, h(x, y))) for y in ys] for x in xs]
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('ground', me); bpy.context.scene.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    try: m = K.pbr('dry_ground_01', scale=0.25)
    except Exception: m = K.mat('dirt', (0.25, 0.2, 0.15), 0.0, 0.9)
    me.materials.append(m)
    rnd = random.Random(4)                          # rocks scattered off the track
    for k in range(14):
        x = rnd.uniform(x0 + 60, x1 - 10); y = rnd.choice((-1, 1)) * rnd.uniform(6, 40)
        try:
            r = K.model('namaqualand_rocks_01', (x, y, h(x, y) - 0.2), (0, 0, rnd.uniform(0, 6.3)), rnd.uniform(1.0, 2.6))
        except Exception: break
    return o


def tank_rig(dur, x0=0.0, stab=True, ghost=False, fire_at=None, f0=1, crew=(), inside=False):
    """the tank driving at V over h(x): 'drive' empty (x, z, pitch) -> all hull parts; 'gun' pivot counter-rotates
    (stab=False: gun locked to the hull). ghost: see-through turret with the gyroscope inside. returns (drive, gun, muzzle fn)"""
    before = set(bpy.data.objects)
    A.tank(t_glow=999.0)
    parts = [o for o in bpy.data.objects if o not in before]
    for o in parts:                                    # the WW2 test tank has its glacis glow overlay: keep it dark
        if o.name.startswith('gedge'): o.hide_render = True
    drive = K.empty((0, 0, 0), name='drive')
    gun = K.empty(tuple(GUN_PIVOT), name='gun'); gun.parent = drive
    for o in parts:
        if o.parent is None:
            if o.name.startswith(('barrel', 'mantlet')):
                o.parent = gun; o.location = Vector(o.location) - GUN_PIVOT
            else: o.parent = drive
    olive = bpy.data.materials.get('olive')
    brake = K.cyl((-4.25, 0, 1.70), 0.1, 0.32, olive, rot=(0, math.radians(90), 0), name='muzzlebrake'); brake.parent = gun
    brake.location = Vector((-4.25, 0, 1.70)) - GUN_PIVOT
    ev = K.cyl((-2.6, 0, 1.70), 0.095, 0.5, olive, rot=(0, math.radians(90), 0), name='evacuator'); ev.parent = gun
    ev.location = Vector((-2.6, 0, 1.70)) - GUN_PIVOT
    if inside: interior(drive)
    if crew: add_crew(drive, crew, int(round(dur * K.FPS)) + 2)
    if ghost:
        gm = ghost_mat()
        for o in parts:
            if o.name.startswith(('turret', 'hatch')): o.data.materials.clear(); o.data.materials.append(gm)
        gyro(drive, dur)
    n = int(round(dur * K.FPS))
    for f in range(0, n + 1):
        t = f / K.FPS; z, p = pose(t, x0)
        drive.location = (tank_x(t, x0), 0, z); drive.rotation_euler = (0, p, 0)
        drive.keyframe_insert('location', frame=f0 + f); drive.keyframe_insert('rotation_euler', frame=f0 + f)
        gun.rotation_euler = (0, (gun_elev(t, x0) - p) if stab else 0.0, 0)
        if fire_at is not None and t >= fire_at:       # recoil: barrel kicks back 0.45 m and returns
            a = t - fire_at; gun.location = GUN_PIVOT + Vector((0.45 * math.exp(-a * 7) * min(1.0, a * 40), 0, 0))
        else: gun.location = GUN_PIVOT
        gun.keyframe_insert('rotation_euler', frame=f0 + f); gun.keyframe_insert('location', frame=f0 + f)
    if __import__('os').environ.get('STAB_DUST', '1') == '1': dust(dur, x0, f0)
    muzzle = lambda: gun.matrix_world @ (Vector((-4.45, 0, 1.70)) - GUN_PIVOT)
    return drive, gun, muzzle


# ------------------------------------------------------------------ crew (people inside the machine: rule since 12 Dec)
CREW = {   # role: (cast name, hips in tank space, arms, seed)
    'commander': ('man_runner', (-0.1, 0.38, 1.78), 'lap', 3),
    'driver': ('man_african', (-1.95, -0.45, 0.62), 'yoke', 5),
    'gunner': ('man_south_asian', (-0.75, -0.42, 1.12), 'yoke', 7),
}


def olive_kit(new):
    """MPFB clothes -> olive tank-crew coveralls"""
    mats = {sl.material for o in new if o.type == 'MESH' for sl in o.material_slots if sl.material}
    for m in mats:
        n = m.name.lower()
        if not any(k in n for k in ('suit', 'shirt', 'jacket', 'pants', 'trouser', 'casual', 'elegant', 'tshirt', 'jeans')) or not m.use_nodes: continue
        pr = m.node_tree.nodes.get('Principled BSDF')
        if not pr: continue
        nt = m.node_tree; lk = pr.inputs['Base Color'].links
        if lk:
            src = lk[0].from_socket; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
            mx.inputs['Factor'].default_value = 1.0; mx.inputs['B'].default_value = (0.2, 0.24, 0.12, 1)
            nt.links.remove(lk[0]); nt.links.new(src, mx.inputs['A']); nt.links.new(mx.outputs['Result'], pr.inputs['Base Color'])
        else: pr.inputs['Base Color'].default_value = (0.06, 0.075, 0.035, 1)


def helmet(arm):
    """padded tanker helmet dome over the skull, parented to the head bone (after the headset)"""
    import bmesh
    from story4 import mocap
    tb = mocap.find_bones(arm); bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    pb = arm.pose.bones[tb['head']]; Mh = arm.matrix_world @ pb.matrix; hb = Mh.translation
    up = (Mh.to_3x3() @ Vector((0, 1, 0))).normalized()
    c = hb + up * 0.1
    m = K.mat('helmet', (0.05, 0.06, 0.035), 0.0, 0.7)
    o = K.sphere(tuple(c), 0.128, m, name='helmet')
    bm = bmesh.new(); bm.from_mesh(o.data)
    kill = [v for v in bm.verts if (o.matrix_world @ v.co - c).dot(up) < -0.035]
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free()
    o.scale = (1.0, 1.08, 0.95)
    mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = tb['head']; o.matrix_world = mw


def add_crew(drive, roles, frames, shake=0.6):
    """seat the crew while 'drive' is still at the origin, then parent them to it (they ride every bump)"""
    from witness import crew as C, face as FC
    for r in roles:
        name, hips, arms, seed = CREW[r]
        acts = [(0.0, {'shake': shake, 'lean': 0.05})]
        if r == 'commander': acts = [(0.0, {'shake': shake * 0.6, 'yaw': -0.1}), (1.2, {'yaw': 0.12}), (2.4, {'yaw': -0.05})]
        try:
            arm, new = C.seated(name, hips=hips, face=math.pi, frames=frames, arms=arms, seed=seed, acts=acts, idle=1.5)
        except Exception as e:
            import traceback; traceback.print_exc(); print('person FAILED', r, e, flush=True); continue
        olive_kit(new)
        try: FC.headset(arm); helmet(arm)
        except Exception as e: print('person kit failed', r, e, flush=True)
        for o in new:
            if o.parent is None: o.parent = drive
        print('person', r, name, flush=True)


def hullpt(t, x0, p):
    """tank-space point p -> world at time t (for cameras riding inside the hull)"""
    z, pit = pose(t, x0); v = Vector(p)
    c, s_ = math.cos(pit), math.sin(pit)
    return Vector((tank_x(t, x0) + v.x * c + v.z * s_, v.y, z - v.x * s_ + v.z * c))


def interior(drive):
    """dark steel crew compartment: red night lamp, a white-hot vision slit ahead of the driver"""
    lm = K.mat('slit', (1, 1, 1), 0.0, 0.3, emit=(1.0, 0.95, 0.85), es=14.0)
    sl = K.box((-2.55, -0.45, 1.18), (0.04, 0.42, 0.07), lm, name='vision_slit'); sl.parent = drive
    red = bpy.data.lights.new('nightlamp', 'POINT'); red.energy = 18; red.color = (1.0, 0.2, 0.12); red.shadow_soft_size = 0.1
    ro = bpy.data.objects.new('nightlamp', red); bpy.context.scene.collection.objects.link(ro); ro.parent = drive; ro.location = (-1.2, 0.3, 1.6)
    wl = bpy.data.lights.new('slitlight', 'AREA'); wl.energy = 40; wl.size = 0.3; wl.color = (1.0, 0.95, 0.88)
    wo = bpy.data.objects.new('slitlight', wl); bpy.context.scene.collection.objects.link(wo); wo.parent = drive
    wo.location = (-2.45, -0.45, 1.18); wo.rotation_euler = (0, math.radians(-90), 0)
    for nm, loc, size in (('panel', (-1.6, -0.9, 0.95), (0.6, 0.05, 0.35)), ('ammo', (-0.4, 0.75, 0.8), (0.7, 0.3, 0.5))):
        b = K.box(loc, size, K.mat(nm, (0.1, 0.11, 0.08), 0.5, 0.5), bevel=0.01, name=nm); b.parent = drive


def ghost_mat():
    m = bpy.data.materials.new('ghost'); m.use_nodes = True; nt = m.node_tree; out = nt.nodes['Material Output']
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.3, 0.85, 1.0, 1); em.inputs['Strength'].default_value = 1.6
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lw.outputs['Facing'], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


def gyro(parent, dur):
    """glowing gyroscope inside the turret: spinning rotor in two gimbal rings"""
    gm = K.mat('gyro', (1.0, 0.7, 0.1), 0.8, 0.25, emit=(1.0, 0.62, 0.08), es=4.0)
    rm = K.mat('gimbal', (0.9, 0.9, 0.95), 0.9, 0.2, emit=(0.6, 0.8, 1.0), es=1.5)
    c = K.empty((-0.25, 0.0, 1.78), name='gyro'); c.parent = parent
    rotor = K.cyl((0, 0, 0), 0.22, 0.06, gm, rot=(math.radians(90), 0, 0), v=32, name='rotor'); rotor.parent = c
    for k in range(6):                               # spokes make the spin readable
        s = K.box((0, 0, 0), (0.03, 0.07, 0.4), gm, name='spoke'); s.parent = rotor; s.rotation_euler = (0, 0, 0)
        s.rotation_euler = (0, math.radians(30 * k), 0); s.location = (0, 0, 0)
    sp = rotor.driver_add('rotation_euler', 2); sp.driver.expression = 'frame*0.9'
    for k, (rot, r) in enumerate((((0, 0, 0), 0.3), ((math.radians(90), 0, 0), 0.36))):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.014, location=(0, 0, 0), rotation=rot)
        g = bpy.context.object; g.name = 'gimbal'; g.data.materials.append(rm); g.parent = c
        d = g.driver_add('rotation_euler', 2 - k); d.driver.expression = f'sin(frame*0.{3 + k})*0.25'
    return c


def dust(dur, x0, f0=1, every=0.3, seed=2):
    """brown dust kicked up behind both tracks: volume puffs born at the rear wheels, growing and drifting"""
    m = bpy.data.materials.new('dust'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    vs = nt.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Color'].default_value = (0.55, 0.45, 0.33, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; nt.links.new(tc.outputs['Object'], gr.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.4; mr.inputs['From Max'].default_value = 0.75
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; nt.links.new(mr.outputs['Result'], mm.inputs[0]); nt.links.new(gr.outputs['Fac'], mm.inputs[1])
    mk = nt.nodes.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; mk.inputs[1].default_value = 1.4; nt.links.new(mm.outputs[0], mk.inputs[0])
    nt.links.new(mk.outputs[0], vs.inputs['Density']); nt.links.new(vs.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    rnd = random.Random(seed); tb = -1.4; life = 1.6; F = lambda t: f0 + int(round(t * K.FPS))
    def put(p, x, y, side, age):
        a = max(0.0, min(age, life)); sc = 0.5 + 2.7 * a / life
        p.scale = (sc * 1.3, sc, sc * 0.8); p.location = (x + a * 1.5, y + side * a * 1.1, h(x) + 0.3 + a * 0.9)
    while tb < dur:
        for side in (-1, 1):
            x = tank_x(tb, x0) + 2.9; y = side * 1.25
            p = K.sphere((x, y, h(x) + 0.3), 1.0, None, name='dust'); p.data.materials.append(m)
            if tb > 0:
                p.scale = (0.001,) * 3; p.keyframe_insert('scale', frame=max(1, F(tb) - 1))
            t0 = max(tb, 0.0); put(p, x, y, side, t0 - tb)
            p.keyframe_insert('scale', frame=F(t0)); p.keyframe_insert('location', frame=F(t0))
            put(p, x, y, side, life); p.keyframe_insert('scale', frame=F(tb + life)); p.keyframe_insert('location', frame=F(tb + life))
            p.scale = (0.001,) * 3; p.keyframe_insert('scale', frame=F(tb + life + 1.2))       # settles
        tb += every + rnd.uniform(-0.03, 0.03)


def target_hulk(x=TARGET.x, y=TARGET.y):
    """old burnt-out hulk on a ridge: what the gunner aims at"""
    rust = K.pbr('rusty_metal_02', scale=0.6)
    z = h(x, y)
    K.box((x, y, z + 1.0), (5.5, 3.2, 1.8), rust, bevel=0.15, name='hulk')
    K.cone((x + 0.3, y, z + 2.2), 1.2, 0.9, 0.7, rust, v=8, name='hulk_t')
    K.cyl((x + 2.3, y + 0.4, z + 2.25), 0.07, 2.4, rust, rot=(0, math.radians(80), math.radians(20)), name='hulk_gun')


def flash(pos_fn, t_fire, f0=1):
    """muzzle flash: glowing fireball + light burst for 3 frames, then a smoke ring that expands"""
    k = f0 + int(round(t_fire * K.FPS))
    bpy.context.scene.frame_set(k); p = pos_fn()
    fm = K.mat('flash', (1.0, 0.6, 0.2), 0.0, 0.5, emit=(1.0, 0.55, 0.15), es=60.0)
    fb = K.sphere(p, 0.9, fm, name='flash'); fb.scale = (2.2, 1.0, 1.0)
    for fr, s in ((k - 1, 0.001), (k, 1.0), (k + 2, 1.4), (k + 4, 0.001)):
        fb.scale = (2.2 * s, s, s) if s > 0.01 else (0.001,) * 3; fb.keyframe_insert('scale', frame=fr)
    li = bpy.data.lights.new('flashL', 'POINT'); li.shadow_soft_size = 0.5; lo = bpy.data.objects.new('flashL', li)
    bpy.context.scene.collection.objects.link(lo); lo.location = p
    for fr, e in ((k - 1, 0), (k, 4e5), (k + 3, 5e4), (k + 6, 0)): li.energy = e; li.keyframe_insert('energy', frame=fr)
    sm = bpy.data.materials.new('smoke'); sm.use_nodes = True; nt = sm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    vs = nt.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Color'].default_value = (0.7, 0.68, 0.64, 1); vs.inputs['Density'].default_value = 0.8
    nt.links.new(vs.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    for j in range(5):
        s = K.sphere(p + Vector((-1.0 * j, (j % 2 - 0.5) * 0.8, 0.2 * j)), 0.8, None, name='smoke'); s.data.materials.append(sm)
        for fr, sc in ((k - 1, 0.001), (k + 1, 0.6), (k + 20, 2.6 + 0.3 * j)):
            s.scale = (sc,) * 3; s.keyframe_insert('scale', frame=fr)
    return p


def shell_and_hit(p0, t_fire, t_hit, f0=1):
    """glowing tracer from the muzzle to the target, then a dirt + fire burst at the hulk"""
    tm = K.mat('tracer', (1.0, 0.8, 0.4), 0.0, 0.3, emit=(1.0, 0.7, 0.3), es=40.0)
    s = K.cyl((0, 0, 0), 0.08, 3.0, tm, rot=(0, math.radians(90), 0), name='tracer')
    k0, k1 = f0 + int(round(t_fire * K.FPS)), f0 + int(round(t_hit * K.FPS))
    s.scale = (0.001,) * 3; s.location = p0; s.keyframe_insert('scale', frame=k0); s.keyframe_insert('location', frame=k0)
    s.scale = (1, 1, 1); s.keyframe_insert('scale', frame=k0 + 1)
    s.location = TARGET + Vector((2.0, 0, -0.5)); s.keyframe_insert('location', frame=k1)
    s.scale = (0.001,) * 3; s.keyframe_insert('scale', frame=k1 + 1)
    d = TARGET - Vector(p0); s.rotation_euler = (0, math.radians(90) - math.atan2(d.z, abs(d.x)) * 0, 0)
    for fc in K.fcurves(s):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    hm = K.mat('blast', (1.0, 0.5, 0.15), 0.0, 0.5, emit=(1.0, 0.45, 0.1), es=30.0)
    b = K.sphere(TARGET + Vector((1.5, 0, 0)), 2.0, hm, name='blast')
    for fr, sc in ((k1, 0.001), (k1 + 2, 1.6), (k1 + 8, 2.4), (k1 + 12, 0.001)):
        b.scale = (sc,) * 3; b.keyframe_insert('scale', frame=fr)
    li = bpy.data.lights.new('blastL', 'POINT'); lo = bpy.data.objects.new('blastL', li); bpy.context.scene.collection.objects.link(lo)
    lo.location = TARGET + Vector((3, 0, 3))
    for fr, e in ((k1, 0), (k1 + 1, 2e6), (k1 + 10, 2e5), (k1 + 18, 0)): li.energy = e; li.keyframe_insert('energy', frame=fr)
    dm = K.mat('dirtchunk', (0.2, 0.15, 0.1), 0.0, 0.9); rnd = random.Random(9)
    for j in range(26):
        c = K.box(TARGET, (0.3, 0.3, 0.3), dm, name='chunk'); v = Vector((rnd.uniform(-6, 9), rnd.uniform(-6, 6), rnd.uniform(6, 16)))
        for fr in range(k1 - 1, k1 + 40, 2):
            a = max(0.0, (fr - k1) / K.FPS)
            c.location = TARGET + v * a + Vector((0, 0, -4.9 * a * a)) if fr >= k1 else TARGET + Vector((0, 0, -3))
            c.keyframe_insert('location', frame=fr)


def cam(lens=30):
    c = K.camera(lens, None); c.data.clip_start = 0.05; c.data.clip_end = 3000
    bpy.context.scene.render.motion_blur_shutter = 0.18        # speed reads as motion blur on the ground / dust
    return c


def num(txt, t_in, t_out=None, y=0.17, col=YEL): K.overlay(txt, t_in, t_out, col=col, y=y)


def T(t):                                                         # tank centre in world at time t
    z, p = pose(t); return Vector((tank_x(t), 0, z))


def rel(t, dx, dy, dz):                                           # point that travels with the tank (camera cars)
    c = T(t); return (c.x + dx, c.y + dy, c.z + dz)


# ------------------------------------------------------------------ beats
# 0 "This tank is racing over rocks at fifty kilometres an hour."  (low ground skim as it thunders past; then camera car alongside)
def s0(dur):
    world(); ground(); target_hulk(); tank_rig(dur, x0=0.0, crew=('commander',))
    A_ = lambda u, t: ((-13.0 + 1 * u, -4.6, h(-13, -4.6) + 0.4), rel(t, -1.0, 0, 1.3))      # low cam at the track edge: tank roars past
    B_ = lambda u, t: (rel(t, -3.0 + 2.0 * u, -9.0 + 1.5 * u, 1.6 + 0.6 * u), rel(t, -1.5, 0, 1.4))       # tracking car alongside
    multi_cam([(0, 1.35, A_, 17, 0.04), (1.35, dur, B_, 26, 0.05)], dur)
    num('50 KM/H', 1.4)


# 1 "The hull bounces like a boat in a storm. But look at the gun."  (side tracking, long lens: hull pitches, barrel stays level)
def s1(dur):
    world(); ground(); target_hulk(); tank_rig(dur, x0=-40.0, crew=('commander', 'driver'), inside=True)
    T1 = lambda t: Vector((tank_x(t, -40.0), 0, pose(t, -40.0)[0]))
    A_ = lambda u, t: ((T1(t).x + 1.0, -16.0, T1(t).z + 1.6), (T1(t).x - 0.5, 0, T1(t).z + 1.3))
    B_ = lambda u, t: (hullpt(t, -40.0, (-1.55, 0.35, 1.42)), hullpt(t, -40.0, (-2.15, -0.45, 1.3)))   # inside: driver fighting the levers
    multi_cam([(0, 1.3, A_, 50, 0.03), (1.3, dur, B_, 16, 0.05)], dur, jolts=[(1.5, 0.05), (2.1, 0.05)])


# 2 "It doesn't move. It stays locked on the target."  (camera locked to the barrel: hull heaves around a rock-steady gun; laser line to the hulk)
def s2(dur):
    world(); ground(); target_hulk(); drive, gun, muzzle = tank_rig(dur, x0=-80.0)
    lm = K.mat('laser', (1.0, 0.1, 0.05), 0.0, 0.3, emit=(1.0, 0.08, 0.03), es=25.0)
    las = K.cyl((0, 0, 0), 0.02, 1.0, lm, rot=(0, math.radians(90), 0), name='laser')
    T2 = lambda t: Vector((tank_x(t, -80.0), 0, pose(t, -80.0)[0]))
    n = int(round(dur * K.FPS))
    for f in range(n + 1):                         # laser from the muzzle to the target, every frame
        t = f / K.FPS; bpy.context.scene.frame_set(1 + f); m = muzzle(); d = TARGET - m
        las.location = m + d / 2; las.scale = (1, 1, d.length)
        las.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        for dp in ('location', 'scale', 'rotation_euler'): las.keyframe_insert(dp, frame=1 + f)
    A_ = lambda u, t: ((T2(t).x - 2.0, 2.6, pose(t, -80.0)[0] + GUN_PIVOT.z + 0.6), (T2(t).x - 12.0, 0, pose(t, -80.0)[0] + GUN_PIVOT.z + 0.1))
    num('LOCKED ON', 0.4)
    multi_cam([(0, dur, A_, 24, 0.0)], dur)


# 3 "Inside the turret, a gyroscope feels every bump."  (see-through turret, spinning glowing gyro, camera orbits in close)
def s3(dur):
    world(); ground(); target_hulk(); drive, gun, _ = tank_rig(dur, x0=-120.0, ghost=True)
    T3 = lambda t: Vector((tank_x(t, -120.0), 0, pose(t, -120.0)[0]))
    def A_(u, t):
        a = math.radians(-60 + 80 * u); r = 4.8 - 0.8 * u; c = T3(t)
        return (c.x - 0.3 + r * math.sin(a), -r * math.cos(a), c.z + 3.2 - 0.6 * u), (c.x - 0.3, 0, c.z + 1.8)
    multi_cam([(0, dur, A_, 26, 0.03)], dur)
    num('GYROSCOPE', 0.35)


# 4 "Then motors push the gun the opposite way. Many times every second."  (red hull arrow vs yellow gun arrow flip with every bump)
def s4(dur):
    world(); ground(); target_hulk(); drive, gun, muzzle = tank_rig(dur, x0=-160.0, ghost=True)
    hm = K.mat('arw_hull', (1.0, 0.15, 0.1), 0.0, 0.3, emit=(1.0, 0.12, 0.08), es=4.0)
    gm = K.mat('arw_gun', (1.0, 0.8, 0.05), 0.0, 0.3, emit=(1.0, 0.75, 0.05), es=4.0)
    ah = K.cone((0, 0, 0), 0.45, 0.0, 0.8, hm, v=4, name='arw_hull'); ah.parent = drive; ah.location = (-2.9, -1.3, 1.6)
    ag = K.cone((0, 0, 0), 0.35, 0.0, 0.65, gm, v=4, name='arw_gun'); ag.parent = gun; ag.location = (-3.6 + 1.45, 0, 0.45)
    n = int(round(dur * K.FPS))
    for f in range(n + 1):
        t = f / K.FPS; dp = pose(t + 0.02, -160.0)[1] - pose(t - 0.02, -160.0)[1]
        up = dp > 0
        ah.rotation_euler = (0, 0, 0) if up else (math.pi, 0, 0)
        ag.rotation_euler = (math.pi, 0, 0) if up else (0, 0, 0)
        for o in (ah, ag): o.keyframe_insert('rotation_euler', frame=1 + f)
    for o in (ah, ag):
        for fc in K.fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    T4 = lambda t: Vector((tank_x(t, -160.0), 0, pose(t, -160.0)[0]))
    A_ = lambda u, t: ((T4(t).x - 1.2, -9.5 + 1.0 * u, T4(t).z + 2.2), (T4(t).x - 1.8, 0, T4(t).z + 1.5))
    B_ = lambda u, t: ((T4(t).x - 9.0, -6.0 + 2 * u, T4(t).z + 3.4), (T4(t).x - 1.0, 0, T4(t).z + 1.4))
    multi_cam([(0, dur * 0.55, A_, 30, 0.03), (dur * 0.55, dur, B_, 28, 0.04)], dur)
    num('OPPOSITE WAY', 0.3)


# 5 "Nose up, gun down. Nose down, gun up."  (punchy cuts on the rhythm: side, front, low rear)
def s5(dur):
    world(); ground(); target_hulk(); tank_rig(dur, x0=-200.0, crew=('commander',))
    T5 = lambda t: Vector((tank_x(t, -200.0), 0, pose(t, -200.0)[0]))
    A_ = lambda u, t: ((T5(t).x - 0.5, -11.0, T5(t).z + 1.4), (T5(t).x - 1.0, 0, T5(t).z + 1.4))
    B_ = lambda u, t: ((T5(t).x - 16.0 + 1.5 * u, -2.5, T5(t).z + 1.2), (T5(t).x, 0, T5(t).z + 1.5))
    C_ = lambda u, t: ((T5(t).x + 9.0, 5.5, T5(t).z + 0.8), (T5(t).x - 2.0, 0, T5(t).z + 1.6))
    d3 = dur / 3
    multi_cam([(0, d3, A_, 40, 0.03), (d3, 2 * d3, B_, 30, 0.05), (2 * d3, dur, C_, 24, 0.05)], dur)
    num('NOSE UP · GUN DOWN', 0.1, d3 * 1.5)
    num('NOSE DOWN · GUN UP', d3 * 1.5)


# 6 "So in the gunner's sight, the target barely moves."  (sight view: OFF = locked to the bouncing hull, then ON = steady)
def s6(dur):
    world(); ground(); target_hulk(); drive, gun, _ = tank_rig(dur, x0=-240.0, crew=('gunner',), inside=True)
    c = cam(140); c.data.clip_start = 0.5
    n = int(round(dur * K.FPS)); g_end = min(0.8, dur * 0.3); split = g_end + (dur - g_end) * 0.45
    for f in range(n + 1):
        t = f / K.FPS; z, p = pose(t, -240.0); x = tank_x(t, -240.0)
        if t < g_end:                               # gunner pressing his face to the sight, red light, every jolt
            loc = hullpt(t, -240.0, (-1.15, 0.25, 1.95)); tgt = hullpt(t, -240.0, (-0.95, -0.42, 1.85)); c.data.lens = 18
        else:
            loc = Vector((x - 1.0, 0.45, z + 2.15)); c.data.lens = 140
            el = gun_elev(t, -240.0) if t >= split else gun_elev(t, -240.0) + p - pose(0, -240.0)[1]   # OFF: aim swings with the hull
            tgt = loc + Vector((-math.cos(el), 0.0, math.sin(el))) * 100
        K.look_at(c, loc, tgt); c.keyframe_insert('location', frame=1 + f); c.keyframe_insert('rotation_euler', frame=1 + f)
        c.data.keyframe_insert('lens', frame=1 + f)
    for idb in (c, c.data):
        for fc in K.fcurves(idb):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
    xm = K.mat('reticle', (1.0, 0.35, 0.1), 0.0, 0.3, emit=(1.0, 0.3, 0.08), es=8.0)          # reticle fixed in the sight
    ret = []
    for size in ((0.0006, 0.012, 0.0006), (0.012, 0.0006, 0.0006), (0.0045, 0.0004, 0.0004)):
        r = K.box((0, 0, 0), size, xm, name='reticle'); r.parent = c; r.location = (0, -0.002 if size[0] == 0.0045 else 0, -0.9); ret.append(r)
    for r in ret:                                   # hide the reticle during the gunner close-up
        for t, v in ((0, True), (g_end, False)):
            r.hide_render = v; r.keyframe_insert('hide_render', frame=1 + int(round(t * K.FPS)))
    num('STABILISER OFF', g_end, split, y=0.8, col=(255, 80, 60))
    num('STABILISER ON', split, None, y=0.8, col=(90, 255, 120))


# 7 "And it fires. Without stopping."  (muzzle blast + recoil from the front quarter, then the long lens hit on the hulk)
def s7(dur):
    world(); ground(); target_hulk(); tf = 0.35
    drive, gun, muzzle = tank_rig(dur, x0=-280.0, fire_at=tf)
    p = flash(muzzle, tf); shell_and_hit(p, tf, tf + 0.45)
    T7 = lambda t: Vector((tank_x(t, -280.0), 0, pose(t, -280.0)[0]))
    A_ = lambda u, t: ((T7(t).x - 11.0, -6.5, T7(t).z + 1.5), (T7(t).x - 2.5, 0, T7(t).z + 1.7))
    B_ = lambda u, t: ((TARGET.x + 40, TARGET.y - 22 + 2 * u, TARGET.z + 2.0), (TARGET.x, TARGET.y, TARGET.z + 0.8))
    multi_cam([(0, 1.05, A_, 24, 0.05), (1.05, dur, B_, 70, 0.02)], dur, jolts=[(tf, 0.35), (tf + 0.45, 0.25)])
    num('FIRE!', tf)


# 8 "This trick goes back to World War Two. Today every modern tank has it."  (drone rises behind as it races on through its own dust)
def s8(dur):
    world(); ground(); target_hulk(); tank_rig(dur, x0=-300.0, crew=('commander',))
    T8 = lambda t: Vector((tank_x(t, -300.0), 0, pose(t, -300.0)[0]))
    A_ = lambda u, t: ((T8(t).x + 14 + 10 * u, 9 + 8 * u, T8(t).z + 3 + 16 * u), (T8(t).x - 6, 0, T8(t).z + 1))
    multi_cam([(0, dur, A_, 26, 0.02)], dur)
    num('SINCE WW2', dur * 0.25, dur * 0.6)
    num('EVERY MODERN TANK', dur * 0.6)


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8]
