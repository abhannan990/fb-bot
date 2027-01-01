"""The serious opening: dead city at dawn, people in the jungle, night. python dark.py OUT PART PARTS [scale spp [step [shots]]]  (same kit as film.py)"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *; import world as w, still as st, film as fm
from film import go, path, mix, FPS
def dirty(words=None, k=.55, brown=(.17, .13, .09), rough=.9, scale=3.0, E=None):
    """dust and mud on a model: noise-mixed brown over the colour"""
    M = set()
    for o in ([bpy.data.objects[x] for x in E['obs']] if E is not None and 'obs' in E else bpy.data.objects):
        if o.type == 'MESH':
            for s in o.material_slots:
                if s.material and (not words or any(q in s.material.name.lower() or q in o.name.lower() for q in words)): M.add(s.material)
    for m in M:
        if m.get('dirt') or not m.use_nodes or any(q in m.name.lower() for q in ('high-poly', 'eyelash', 'teeth', 'tongue', 'eyebrow')): continue
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if not b: continue
        N, L = m.node_tree.nodes, m.node_tree.links; i = b.inputs['Base Color']; src = i.links[0].from_socket if i.links else None; c0 = tuple(i.default_value)
        tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 8; L.new(tc.outputs['Generated'], nz.inputs['Vector']); cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .32; cr.color_ramp.elements[1].position = .68; cr.color_ramp.elements[0].color = (k * .55,) * 3 + (1,); cr.color_ramp.elements[1].color = (min(1, k * 1.45),) * 3 + (1,); L.new(nz.outputs['Fac'], cr.inputs[0])
        x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(cr.outputs[0], x.inputs[0]); x.inputs[7].default_value = (*brown, 1)
        if src: L.new(src, x.inputs[6])
        else: x.inputs[6].default_value = c0
        L.new(x.outputs[2], i); b.inputs['Roughness'].default_value = rough; m['dirt'] = 1
def light(loc, at, e, size=2, c=(1, 1, 1)):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = c; o = bpy.data.objects.new('a', l); w.S.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(at) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def dawn(st_=.55, sun=(.35, 1.6, .22), sune=1.1): sky('kloofendal_overcast_puresky', 90, st_, sun=sun, sune=sune, sunc=(1, .78, .6), ang=8)
def avenue(seed=4, clear=1.9, cars=True, cross=(-14,)):
    """the street, years after the people left: dead taxis, grass in every crack, saplings on the sidewalk"""
    R = random.Random(seed); street(cross=cross); lamps(range(12, 150, 26)); P = plants()
    for i in range(800):
        y = R.uniform(-9, 75); e = R.random(); x = R.choice((-1, 1)) * (R.gauss(7.0, .25) if e < .45 else R.uniform(7.3, 11.9) if e < .75 else R.uniform(clear, 7)); k = R.choice(('fern', 'fern', 'shr', 'cal')) if e < .75 else 'fern'
        put(P[k], (x, y, .13 if abs(x) > 7.15 else -.02), R.uniform(0, 360), R.uniform(.3, .95) * (1 if e < .75 else .6))
    for i in range(16): put(P[R.choice(('jt', 'by', 'ban'))], (R.choice((-1, 1)) * R.uniform(8.6, 11), R.uniform(4, 90), .1), R.uniform(0, 360), R.uniform(.14, .3))
    if cars:
        for x, y, a in ((-4.9, 7.5, 6), (4.6, 12, 188), (-2.9, 19, 38), (5.0, 24, 176), (-5.1, 31, -8), (2.2, 36, 120), (4.9, 46, 180)): taxi(x, y, a)
    for i in range(26):      # creepers running down the fronts
        sd = R.choice((-1, 1)); y = R.uniform(1, 70); z = R.uniform(4, 13); dy = R.uniform(-.1, .1)
        for j in range(int(z / .42)): put(P['fern' if j % 3 else 'shr'], (sd * (12.25 + R.uniform(-.1, .15)), y + dy * j + R.uniform(-.35, .35), z - j * .42), R.uniform(0, 360), R.uniform(.5, 1.0), (0, -sd * 1.2))
    for m in bpy.data.materials:      # worn road paint
        if m.name.startswith('f') and m.use_nodes:
            b = m.node_tree.nodes.get('Principled BSDF'); c = b.inputs['Base Color'].default_value
            if abs(c[0] - .85) < .01 and abs(c[1] - .5) < .01: b.inputs['Base Color'].default_value = (.30, .20, .07, 1)
            if abs(c[0] - .72) < .01: b.inputs['Base Color'].default_value = (.27, .27, .26, 1)
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'taxi_glass' in o.name:
            g = flat((.045, .05, .055), .32)
            for q in o.material_slots: q.material = g
    dirty(('taxi',), .68, (.15, .135, .105), .9, 5); green()
    return P, R
def green(): dirty(('banana', 'leef'), .62, (.035, .055, .02), .8, 6); dirty(('fern', 'calathea', 'anthurium', 'pachira', 'shrub'), .35, (.04, .05, .02), .85, 5)
def herd(n, L):
    for nm, x, y, yw, v, act in L: e = animal(nm, (x, y, 0), yw, act, at=int(abs(x * 7 + y))); go(e, v, yw, n)
def deer(loc, yaw, n, v=0, act='Walk', at=0):
    E = animal('deeB', loc, yaw, act, at=at); m = flat((.16, .09, .045), .85)
    for o in E['obs']:
        o = bpy.data.objects[o]
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(m)
    if v: go(E, v, yaw, n)
    return E
# ---- the city
def N1(n): avenue(); dawn(); herd(n, [('eleB', .8, 44, 3, 1.1, None)]); c = cam((0, -5, 2), (0, 20, 3), 26); path(c, n, ((.9, -7.6, 3.4), (-.2, 20, 3.4)), ((.5, -4.6, 1.7), (0, 20, 3.3))); return (10, 120), 'dawn'
def N2(n): avenue(); dawn(sun=(-.9, .7, .5), sune=1.8); animal('tigA', (-.45, .6, 0), 14, at=40); light((2.8, -2.2, 2.6), (-.4, 0, .7), 90, 2.5, (.8, .9, 1)); c = cam((.5, -5, .6), (0, 6, 1.6), 32, 2.8); path(c, n, ((.95, -4.6, .42), (-.25, 4, 1.15)), ((.55, -3.3, .5), (-.35, 4, 1.05)), fo=(-.3, -.3, .8)); return (8, 110), 'dawn'
def N3(n): avenue(7, 3.4, cross=(-14,)); dawn(sune=1.6); herd(n, [('eleB', .2, 10.5, 2, 1.2, None), ('eleB', -3.0, 17.5, 4, 1.15, None), ('eleB', 3.1, 21, 0, 1.1, None), ('eleB', .2, 29, 0, 1.1, None)]); light((-3, -1, 4), (0, 8, 2), 260, 3, (.8, .9, 1)); c = cam((1.3, 0, .5), (0, 9, 2), 24, 5); path(c, n, ((1.5, .4, .4), (.1, 9, 2.0)), ((1.15, -.4, .45), (.1, 7, 2.15)), fo=lambda t: V((.2, 9 - 1.2 * t, 1.8))); return (8, 100), 'dawn'
def N4(n): avenue(9, 2.6); dawn(sun=(.9, .8, .5), sune=1.8); herd(n, [('beaB', -1.7, 5.4, 12, 1.15, None), ('rhiB', 2.3, 15, -3, 1.2, 'walking')]); light((2.6, -1.4, 2.6), (-1, 4, .8), 110, 2.5, (.8, .9, 1)); c = cam((.5, 0, .6), (0, 6, 1.2), 30, 3.5); path(c, n, ((.9, .2, .7), (-.8, 6, 1.0)), ((.6, -.5, .6), (-.6, 6, 1.0)), fo=lambda t: V((-1.5, 4.8 - 1.1 * t, .9))); return (8, 100), 'dawn'
def N5(n): avenue(); dawn(sun=(-.9, .7, .5), sune=2.0); animal('tigA', (-.1, .6, 0), 24, at=1080); light((1.8, -2.6, 1.9), (0, -.4, .9), 70, 1.6, (.8, .9, 1)); c = cam((.3, -3, .9), (0, .5, .9), 60, 2.8); path(c, n, ((-.45, -3.5, .42), (.22, -.3, .98)), ((-.35, -2.95, .44), (.25, -.3, 1.0)), fo=(.3, -.65, .95)); return (8, 90), 'dawn'
def N6(n):      # from above: the street is theirs
    avenue(5, 2.4); dawn(sune=1.4); herd(n, [('eleB', -.8, 17, 4, 1.2, None), ('eleB', 2.2, 24, 0, 1.15, None), ('eleB', -2.9, 29, 3, 1.1, None), ('rhiB', .9, 9.5, -6, 1.2, 'walking')])
    c = cam((0, -6, 9), (0, 14, 1), 26); path(c, n, ((-2.2, -5.5, 9.5), (0, 14, .6)), ((-1.2, -4.0, 8.2), (.1, 15, .8))); return (12, 110), 'dawn'
# ---- the jungle
def wood(R, sune=3.0, hdr='kloofendal_overcast_puresky', n=54, y1=90):
    P = st.forest(R, n, 11, y1, 40); sky(hdr, 0, .5, sun=(.6, 1.1, 1.0), sune=sune, sunc=(.95, .95, .85), ang=3)
    for i in range(110): x = R.choice((-1, 1)) * R.uniform(1.3, 9); put(P[R.choice(('fern', 'fern', 'cal', 'ant', 'shr'))], (x, R.uniform(1.6, 16), -.25), R.uniform(0, 360), R.uniform(.7, 1.5))
    return P
FEAR = dict(browInnerUp=1, browOuterUpLeft=.35, browOuterUpRight=.35, eyeWideLeft=.22, eyeWideRight=.22, mouthFrownLeft=.4, jawOpen=.16, mouthStretchLeft=.3)
TIRED = dict(browInnerUp=.55, mouthFrownLeft=.5, eyeSquintLeft=.5, eyeSquintRight=.5)
MUD = lambda: (dirty(('real', 'body', 'cloth', 'shirt', 'suit', 'jean', 'pant', 'shoe', 'dress', 'fedora', 'casual', 'sport', 'male', 'female', 'elegant', 'worksuit', 'top'), .52, (.07, .05, .033), .9, 11), green())
def J1(n, who=None):      # the edge of the jungle: the city they lost
    R = random.Random(21); P = st.forest(R, 40, 12, 60, 46, gap=9); sky('kloofendal_overcast_puresky', 0, .6, sun=(.9, 1.1, .4), sune=2.2, sunc=(1, .78, .6), ang=4)
    for i in range(150): y = R.uniform(1.5, 50); x = R.choice((-1, 1)) * R.uniform(1.0 + y * .12, 7 + y * .5); put(P[R.choice(('fern', 'fern', 'cal', 'ant', 'shr', 'fern'))], (x, y, -.25), R.uniform(0, 360), R.uniform(.7, 1.7))
    for x, y, k, s_ in ((-52, 215, 'bMid1', 1.5), (-20, 240, 'bMid1', 2.1), (4, 225, 'bLow2', 1.7), (24, 260, 'bMid1', 2.6), (52, 230, 'bLow4', 2.2), (74, 245, 'bMid1', 1.8), (-78, 240, 'bLow3', 2.0), (-38, 270, 'bLow2', 2.6)): put(proto(k, f'{ROOT}/glb/{k}.glb', .01), (x * 2.0, y * 2.3, -2), 0, s_)
    box((0, 620, -3), (1500, 900, 1), flat((.07, .09, .05), 1)); fr = range(0, n + 1)
    who = who or [('real_dad', .35, 4.6, 176, 'q_Walk_Loop', 6, .7), ('real_teen', -.5, 5.6, 178, 'q_Walk_Loop', 20, .7)]
    for nm, x, y, yw, cl, at, v in who: e = man(nm, (x, y, 0), yw, cl, at, fr, h=1.42 if nm == 'real_teen' else 1.8); go(e, v, yw, n) if v else None
    MUD()
    c = cam((0, 0, 2), (0, 9, 3), 30, 5); path(c, n, ((-.6, .9, 1.45), (.6, 40, 4.6)), ((-1.0, -.3, 1.95), (1.0, 40, 5.6)), fo=lambda t: V((.1, 4.6 + .7 * t, 1.3))); return (14, 900), 'grey'
def J2(n):
    R = random.Random(11); wood(R); fr = range(0, n + 1)
    for who, x, y, yw, at, h in (('real_mom', -.75, 5.2, 8, 6, 1.68), ('real_dad', .6, 6.4, -3, 14, 1.8), ('real_teen', -.2, 7.4, 2, 9, 1.45)): go(man(who, (x, y, 0), yw, 'q_Walk_Loop', at, fr, h=h, face=TIRED), .85, yw, n)
    MUD(); light((-2.5, 0, 3), (0, 5, 1.4), 120, 2.5, (.85, .95, 1)); c = cam((.25, -.4, 1.05), (.1, 7, 2), 27, 4); path(c, n, ((.35, -.3, .8), (.1, 7, 2.1)), ((.2, -1.1, 1.1), (.1, 7, 1.8)), fo=lambda t: V((0, 5.4 - .85 * t, 1.3))); return (5, 60), 'grey'
def J3(n, who='real_dad'):
    R = random.Random(5); wood(R, 2.0); man(who, (.15, 4.4, 0), -12, 'q_Idle_Loop', 10, range(0, n + 1), h=1.8, face=FEAR); MUD(); light((-1.6, 2.4, 2.4), (.15, 4.4, 1.6), 38, 1.2, (.85, .95, 1))
    c = cam((.5, 1.6, 1.6), (.1, 4.4, 1.5), 50, 2.4); path(c, n, ((.7, 2.5, 1.62), (.12, 4.4, 1.60)), ((.45, 2.95, 1.66), (.14, 4.4, 1.65)), fo=(.15, 4.25, 1.65)); return (4, 50), 'grey'
def J4(n):      # water, and what lives in it
    R = random.Random(17); P = wood(R, 2.4, n=50); m = flat((.035, .04, .022), .07); b = m.node_tree.nodes['Principled BSDF']; N, L = m.node_tree.nodes, m.node_tree.links; nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 3; tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], nz.inputs['Vector']); bm = N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = .16; L.new(nz.outputs['Fac'], bm.inputs['Height']); L.new(bm.outputs[0], b.inputs['Normal'])
    box((0, -1, .32), (60, 15, .02), m); e = animal('croA', (-.9, 2.9, .0), 118, at=10, speed=.5, h=.5); go(e, .28, 118, n)
    man('real_mom', (.9, 7.4, .1), 8, 'q_Idle_Loop', 10, range(0, n + 1), h=1.68, face=TIRED); MUD(); light((-2.5, 2, 3), (.6, 7, 1), 130, 2, (.85, .95, 1))
    c = cam((0, -.5, .8), (0, 6, 1), 32, 4); path(c, n, ((-.9, -.9, .62), (.3, 7, .95)), ((-.5, -.3, .58), (.35, 7, .95)), fo=(-.6, 2.6, .5)); return (5, 60), 'grey'
def J5(n):      # a small wound, and no doctor
    R = random.Random(23); wood(R, 1.8); fr = range(0, n + 1); bk = tex('bark_brown_02', 1.6, tint=(.6, .55, .46), bump=1.5); limb([(-4.5, 5.3, .1), (-2, 5.1, .2), (.3, 5, .22), (2.4, 5.2, .2), (5, 5.6, .05)], [.34, .30, .28, .27, .2], bk)
    man('real_dad', (.25, 4.78, .0), 14, 'q_Sitting_Idle_Loop', 5, fr, h=1.8, face=TIRED); man('real_teen', (-.75, 4.5, .0), 50, 'q_Idle_Loop', 20, fr, h=1.45, face=FEAR); MUD(); light((-2.2, 1.8, 2.6), (.1, 4.7, .9), 60, 1.6, (.85, .95, 1))
    c = cam((0, 1, 1), (0, 5, 1), 34, 3); path(c, n, ((.7, .6, .95), (-.1, 4.8, .88)), ((.35, 1.35, 1.0), (-.12, 4.8, .9)), fo=(.1, 4.6, 1.0)); return (4, 50), 'grey'
# ---- the night
def moon(e=1.5, st_=.07): sky('rooitou_park', 60, st_, sun=(-.5, .9, 1.1), sune=e, sunc=(.55, .72, 1), ang=1.2)
def branch(n, eyes_on=True):
    st.s3(frames=range(0, n + 1), js=.55); S = w.S
    for o in S.objects:
        if o.type == 'LIGHT': o.data.energy *= dict(SUN=.34, AREA=.34).get(o.data.type, 1); o.data.color = (.55, .72, 1)
    S.world.node_tree.nodes['Background'].inputs[1].default_value = .05; MUD()
def M1(n): branch(n); light((-2.6, 2.2, 3.4), (0, .3, .6), 60, 1.2, (.6, .76, 1)); c = w.S.camera; path(c, n, ((-2.3, -2.2, 2.3), (1.2, 2.5, -.6)), ((-1.6, -2.5, 3.5), (1.6, 2.4, -1.2)), fo=(.3, .2, .9)); return (4, 34), 'night'
def M2(n): branch(n); light((.6, 4.4, -1.2), (4.1, 4.5, -2.5), 22, .8, (.7, .85, 1)); c = w.S.camera; c.data.lens = 46; path(c, n, ((1.3, 3.1, -2.05), (4.0, 4.4, -2.4)), ((1.8, 3.3, -2.15), (3.8, 4.4, -2.3)), fo=(3.55, 4.3, -2.3)); return (3, 24), 'night'
def M3(n): branch(n); light((-1.3, 2.6, 1.9), (0, .3, .8), 34, .8, (.6, .76, 1)); c = w.S.camera; c.data.lens = 40; path(c, n, ((1.9, 2.5, .8), (0, .1, .62)), ((1.35, 2.2, .95), (.03, .1, .68)), fo=(0, .3, .85)); return (3, 24), 'night'
def M4(n):      # alone among the eyes
    R = random.Random(31); P = st.forest(R, 60, 7, 70, 34, gap=1.6); moon(1.7, .05)
    for i in range(120): x = R.choice((-1, 1)) * R.uniform(1.1, 9); put(P[R.choice(('fern', 'fern', 'cal', 'ant', 'shr'))], (x, R.uniform(1.6, 18), -.25), R.uniform(0, 360), R.uniform(.7, 1.6))
    go(man('real_dad', (.05, 4.2, 0), 178, 'q_Walk_Loop', 6, range(0, n + 1), h=1.8), .6, 178, n); MUD(); light((-3.5, 11, 5), (0, 5, 1), 420, 1.5, (.55, .74, 1)); q = random.Random(8)
    for i, (x, y, z) in enumerate(((-2.3, 8.5, .8), (2.7, 9.6, .75), (-3.9, 11, 1.7), (3.9, 12.5, .9), (1.5, 15, .8), (-1.6, 16, .85), (5.2, 14, 2.3))):
        m = flat((.9, .8, .3), .3, 0); k = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1, .8, .3, 1); f0 = int(n * (.12 + .1 * i))
        for f, v in ((0, 0), (f0, 0), (f0 + 5, 9)): k.default_value = v; k.keyframe_insert('default_value', frame=f)
        for s in (-1, 1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.011 + .0007 * y, location=(x + s * (.045 + .0015 * y), y, z)); bpy.context.object.data.materials.append(m)
    c = cam((0, 0, 1.4), (0, 9, 1.4), 30, 4); path(c, n, ((-.35, .9, 1.75), (.1, 10, 1.35)), ((-.1, 0, 1.55), (.05, 10, 1.3)), fo=lambda t: V((0, 4.2 + .6 * t, 1.3))); return (4, 40), 'night'
LEN = dict(N1=112, N2=56, N3=60, N4=100, N5=62, N6=58, J1=112, J2=78, J3=62, J4=72, J5=90, M1=66, M2=60, M3=42, M4=146)
if __name__ == '__main__': fm.LEN = LEN; fm.main(globals())
