"""The full story, 8 chapters after the opening. python full.py OUT PART PARTS [scale spp [step [shots]]] (kit of dark.py). Shots a* wound, b* river, c* city edge, d* street, e* pharmacy, f* tiger + herd, g* night, h* fire."""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *; import world as w, still as st, film as fm, dark as dk
from dark import dirty, light, dawn, avenue, herd, wood, MUD, FEAR, TIRED, moon, green
from film import go, path
RG = lambda n: range(0, n + 1)
CALM = dict(browInnerUp=.35, browDownLeft=.25, browDownRight=.25, eyeSquintLeft=.25, eyeSquintRight=.25)
def P_(who, loc, yaw, clip, at, n, v=0, h=None, face=None, step=1):
    e = man(who, loc, yaw, clip, at, range(0, n + 1, step), h=h or dict(real_dad=1.8, real_teen=1.45, real_mom=1.68)[who], face=face)
    if v: go(e, v, yaw, n)
    return e
dad = lambda *a, **k: P_('real_dad', *a, **k); son = lambda *a, **k: P_('real_teen', *a, **k); mom = lambda *a, **k: P_('real_mom', *a, **k)
COOL, WARM = (.82, .92, 1), (1, .72, .42)
def log(y=5, z=.2, x0=-4.5, x1=5): limb([(x0, y + .3, z - .1), (x0 * .45, y + .1, z), (.3, y, z + .02), (x1 * .5, y + .2, z), (x1, y + .6, z - .15)], [.34, .30, .28, .27, .2], tex('bark_brown_02', 1.6, tint=(.6, .55, .46), bump=1.5))
def cam_(n, a, b, lens=32, f=4, fo=None, **k): path(cam(a[0], a[1], lens, f), n, a, b, fo=fo or V(a[1]), **k)
GREY, DAWN, NIGHT = ((5, 60), 'grey'), ((8, 105), 'dawn'), ((4, 40), 'night')
# ---- a: the wound
def camp(n, sit=True, seed=23): wood(random.Random(seed), 1.8); log(); dad((.25, 4.78, 0), 20, 'q_Sitting_Idle_Loop', 5, n, face=TIRED); son((-.75, 4.80, 0), -8, 'q_Sitting_Idle_Loop', 30, n, face=TIRED); MUD(); light((-2.2, 1.8, 2.6), (-.2, 4.7, .9), 70, 1.6, COOL)
def a1(n): camp(n); cam_(n, ((2.1, 1.2, .9), (-.25, 4.8, .85)), ((1.2, 1.6, 1.0), (-.25, 4.8, .82)), 30, 3.5); return GREY
def a2(n): camp(n); cam_(n, ((-1.9, 2.7, 1.0), (-.95, 4.7, .82)), ((-1.75, 3.1, .98), (-.92, 4.7, .84)), 46, 2.8); return GREY
def a3(n):     # the boy lies down, the parents beside him
    wood(random.Random(29), 1.6); e = son((-.3, 5.0, .02), 80, 'sl_sleep', 10, n); mom((.75, 5.9, 0), 20, 'q_Fixing_Kneeling', 40, n, face=TIRED); dad((-1.2, 6.6, 0), -12, 'q_Idle_Loop', 10, n, face=FEAR); MUD(); light((-2.2, 2.2, 2.8), (0, 5.2, .5), 90, 1.8, COOL)
    cam_(n, ((1.5, 1.6, 1.5), (-.1, 5.4, .55)), ((.9, 2.2, 1.35), (-.1, 5.4, .6)), 32, 3.5); return GREY
def a4(n):     # the road to New York: dad alone looks at it
    dk.J1(n, who=[('real_dad', .35, 7.0, 176, 'q_Idle_Loop', 10, 0)]); c = w.S.camera; path(c, n, ((-.3, 2.2, 1.5), (.5, 40, 5.5)), ((-.6, 3.0, 1.7), (.7, 40, 5.5)), fo=(.3, 7, 1.3)); return (14, 900), 'grey'
# ---- b: the river
def river(R, n=50, sune=2.4):
    P = wood(R, sune, n=n); m = flat((.035, .04, .022), .07); b = m.node_tree.nodes['Principled BSDF']; N, L = m.node_tree.nodes, m.node_tree.links; nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 3; d = nz.inputs['W'].driver_add('default_value'); d.driver.expression = 'frame/70'; tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], nz.inputs['Vector']); bm = N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = .16; L.new(nz.outputs['Fac'], bm.inputs['Height']); L.new(bm.outputs[0], b.inputs['Normal'])
    box((0, -1, .32), (60, 15, .02), m); return P
def croc(loc, yaw, n, v=.28, at=10): e = animal('croA', loc, yaw, at=at, speed=.5, h=.5); go(e, v, yaw, n); return e
def b1(n):     # he leaves, they stay
    wood(random.Random(11), 2.2); dad((.35, 5.2, 0), 178, 'q_Walk_Loop', 4, n, v=.95); mom((-.55, 2.9, 0), 170, 'q_Idle_Loop', 10, n); MUD(); light((-2.2, 1.0, 3), (0, 4, 1.2), 80, 2, COOL); cam_(n, ((-1.3, .3, 1.55), (.2, 8, 1.2)), ((-1.1, .6, 1.5), (.25, 8, 1.2)), 34, 3, lambda t: V((.35, 5.2 + .95 * t, 1.2))); return GREY
def b2(n): river(random.Random(17)); dad((.9, 9.6, .1), 6, 'q_Walk_Loop', 2, n, v=.8); MUD(); light((-2.5, 2, 3), (.6, 8, 1), 130, 2, COOL); cam_(n, ((1.8, -1.4, 1.0), (.5, 8, 1.3)), ((1.2, -.9, .85), (.6, 8, 1.2)), 30, 4, (.8, 8.5, 1)); return GREY
def b3(n): river(random.Random(17)); dad((.6, 6.95, .1), 10, 'q_Crouch_Idle_Loop', 2, n, face=FEAR); MUD(); light((-1.6, 3.6, 2.4), (.6, 6.9, .9), 70, 1.4, COOL); cam_(n, ((-.5, 2.9, .62), (.55, 6.9, .72)), ((-.2, 3.5, .6), (.55, 6.9, .75)), 40, 3); return GREY
def b4(n): river(random.Random(19)); croc((-1.2, 2.6, -.06), 62, n, .3); light((-2.5, 0, 2.2), (0, 2.6, .4), 80, 2, COOL); cam_(n, ((1.9, .1, .44), (-.2, 2.9, .45)), ((1.7, .4, .42), (-.1, 2.9, .45)), 42, 3, (.2, 2.7, .45)); return GREY
def b5(n): river(random.Random(17)); croc((-.5, 1.9, -.03), 150, n, .22); dad((.7, 7.6, .1), 6, 'q_Idle_Loop', 20, n); MUD(); light((-2.5, 2, 3), (.6, 7, 1), 130, 2, COOL); light((1.5, 0, 1.6), (-.3, 1.9, .4), 40, 1.2, COOL); cam_(n, ((-.9, -1.2, .46), (.0, 4, .62)), ((-.8, -1.0, .45), (.05, 4, .62)), 34, 3, (-.4, 1.2, .45)); return GREY
def b6(n): river(random.Random(17)); croc((1.6, 3.4, -.03), -70, n, .35); dad((.3, 8.0, .1), 178, 'q_Walk_Loop', 2, n, v=.9); MUD(); light((-2.5, 2, 3), (.6, 7, 1), 130, 2, COOL); cam_(n, ((-1.8, -.6, .7), (.4, 7, 1.0)), ((-1.5, -.6, .62), (.4, 7, 1.0)), 34, 4, (.3, 8, 1)); return GREY
# ---- c: the edge of the city
def c0(n): road(31, ((-4.2, 9, 8), (4.4, 15, 186), (-4.8, 23, 20), (3.2, 31, 150)), 2.8); cam_(n, ((.4, -2.5, 1.1), (0, 14, 3.4)), ((.2, .5, 1.5), (0, 14, 4.4)), 24, None); return DAWN
def c1(n): avenue(5, 2.4, cross=(-14,)); dawn(sune=1.4); dad((.5, 3.4, 0), 178, 'q_Walk_Loop', 5, n, v=.8); dirty(('real',), .5, (.07, .05, .033), .9, 11); light((-2.5, 0, 3), (.4, 4, 1.2), 90, 2, COOL); cam_(n, ((-.5, -.6, 1.25), (.4, 14, 3.0)), ((-.3, .2, 1.15), (.4, 14, 3.2)), 24, 4, lambda t: V((.5, 3.4 + .8 * t, 1.2))); return DAWN
def tile():
    m = flat((.5, .5, .5), .22); N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; k = N.new('ShaderNodeTexBrick'); tc = N.new('ShaderNodeTexCoord'); g = N.new('ShaderNodeNewGeometry'); sx = N.new('ShaderNodeSeparateXYZ'); cb = N.new('ShaderNodeCombineXYZ'); L.new(g.outputs['Position'], sx.inputs[0]); L.new(sx.outputs[1], cb.inputs[0]); L.new(sx.outputs[2], cb.inputs[1]); L.new(cb.outputs[0], k.inputs['Vector'])
    for q, v in (('Color1', (.50, .52, .47, 1)), ('Color2', (.36, .40, .35, 1)), ('Mortar', (.035, .04, .035, 1)), ('Scale', 1), ('Mortar Size', .006), ('Brick Width', .3), ('Row Height', .15)): k.inputs[q].default_value = v
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .9; nz.inputs['Detail'].default_value = 8; L.new(g.outputs['Position'], nz.inputs['Vector']); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .38; cr.color_ramp.elements[0].color = (.12, .14, .09, 1); cr.color_ramp.elements[1].position = .62; L.new(nz.outputs['Fac'], cr.inputs[0]); L.new(k.outputs['Color'], mx.inputs[6]); L.new(cr.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color']); return m
def subway(n):
    """a drowned station: tiles, columns, black water, one shaft of daylight"""
    sky('kloofendal_overcast_puresky', 0, .03); t = tile(); cc = tex('concrete_pavement', 2.2, tint=(.5, .52, .48)); tl = flat((.03, .07, .055), .45); k = flat((.05, .055, .05), .6)
    for x in (-5.2, 5.2): box((x, 14, 1.6), (.3, 50, 5), t)
    box((0, 14, 4.0), (11, 50, .3), cc); box((0, 39, 1.6), (11, .3, 5), k)
    for i in range(9):
        for x in (-2.3, 2.3): box((x, 1.5 + i * 3.4, 2), (.34, .34, 4.2), tl, .03)
        box((0, 1.5 + i * 3.4, 3.72), (10.4, .25, .3), k)
    m = flat((.012, .018, .014), .04); b = m.node_tree.nodes['Principled BSDF']; N, L = m.node_tree.nodes, m.node_tree.links; nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 1.3; nz.inputs['W'].driver_add('default_value').driver.expression = 'frame/60'; bm = N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = .12; tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], nz.inputs['Vector']); L.new(nz.outputs['Fac'], bm.inputs['Height']); L.new(bm.outputs[0], b.inputs['Normal']); box((0, 14, .32), (10.2, 50, .02), m)
    bpy.ops.object.text_add(location=(-5.03, 8.6, 2.5), rotation=(math.radians(90), 0, math.radians(90))); o = bpy.context.object; o.data.body = '42 St'; o.data.size = .8; o.data.materials.append(flat((.8, .8, .78), .5)); box((-5.04, 9.5, 2.75), (.03, 2.9, 1.1), flat((.012, .012, .014), .5))
    k0 = set(bpy.data.objects); light((1.6, 9.5, 3.6), (-2.5, 9.5, .5), 900, 1.4, (.85, .97, 1)); light((-1.5, 21, 3.6), (1, 20, .3), 1600, 1.8, (.75, .95, 1)); light((1.2, 1, 3.2), (-.8, 6.5, .4), 90, 1.8, (.7, .9, 1))
    for o in set(bpy.data.objects) - k0: o.visible_glossy = False
    R = random.Random(4); P = dict(fern=proto('fern', f'{ROOT}/glb/cFern.glb', h=1.0))
    for i in range(18): put(P['fern'], (R.choice((-1, 1)) * R.uniform(4.6, 5.0), R.uniform(4, 30), R.uniform(3.2, 3.9)), R.uniform(0, 360), R.uniform(.5, 1), (3.0, 0))
def c2(n): subway(n); croc((-.5, 5.0, -.03), 22, n, .42); croc((1.5, 11, -.03), -30, n, .25, 300); k = set(bpy.data.objects); light((1.3, 3.0, 2.6), (-.4, 4.3, .4), 90, 1.0, (.8, .95, 1)); light((-3.5, 6, 2.8), (-.4, 4.5, .4), 60, .8, (.8, .95, 1)); [setattr(o, 'visible_glossy', False) for o in set(bpy.data.objects) - k]; cam_(n, ((1.1, .9, .78), (-.5, 5.4, .85)), ((.9, 1.2, .66), (-.5, 5, .8)), 27, 4, lambda t: V((-.4, 4.4 - .4 * t, .42))); return (4, 42), 'under'
def c3(n): avenue(12, 2.0); dawn(sun=(.9, .8, .5), sune=1.8); herd(n, [('eleB', -1.9, 9.5, 8, 1.1, None), ('eleB', 1.9, 13, -4, 1.1, None), ('eleB', .2, 20, 0, 1.1, None)]); light((2.6, 0, 3.6), (-1, 7, 2), 260, 2.5, COOL); cam_(n, ((3.0, 1.0, .35), (-.4, 9, 2.2)), ((2.6, .6, .35), (-.5, 8, 2.3)), 26, 4, lambda t: V((-1.7, 9 - 1.1 * t, 1.6))); return DAWN
def c4(n):     # the tiger on the roof of a dead taxi lane, from the side
    avenue(8, 2.2); dawn(sun=(-.9, .7, .5), sune=1.8); animal('tigA', (1.0, 3.6, 0), -58, at=330); light((-1.8, .6, 2.4), (.8, 3.5, .8), 90, 1.8, COOL); cam_(n, ((-2.6, 1.0, .9), (.9, 4.2, .85)), ((-2.0, 1.1, .8), (.8, 4.0, .85)), 34, 2.8, (.7, 3.4, .8)); return DAWN
def c5(n): avenue(5, 2.4); dawn(sune=1.4); dad((.1, 2.9, 0), -10, 'look_corner', 0, n, face=CALM); dirty(('real',), .5, (.07, .05, .033), .9, 11); light((-1.8, .8, 2.6), (.1, 2.9, 1.5), 60, 1.4, COOL); cam_(n, ((.9, .2, 1.45), (.1, 2.9, 1.35)), ((.7, .6, 1.5), (.1, 2.9, 1.4)), 36, 2.8); return DAWN
def c6(n): avenue(); dawn(sun=(-.9, .7, .5), sune=2.0); animal('tigA', (.15, .7, 0), 6, at=140); light((1.8, -2.6, 1.9), (0, -.4, .9), 60, 1.6, COOL); cam_(n, ((.35, -2.6, .82), (.08, 0, .90)), ((.25, -2.1, .85), (.08, 0, .92)), 52, 2.4, (.1, -.25, .95)); return DAWN
# ---- d: car to car
CARS = ((-3.3, 6.0, 8), (3.4, 11.5, 186), (-3.2, 17, 30), (4.6, 22, 176), (-4.9, 30, -8), (2.2, 36, 120))
def road(seed=4, cars=CARS, clear=2.6, sun=(.9, .8, .5), sune=1.7):
    P, R = avenue(seed, clear, cars=False); dawn(sun=sun, sune=sune)
    for c in cars: taxi(*c)
    dirty(('taxi',), .68, (.15, .135, .105), .9, 5)
    g = flat((.045, .05, .055), .32)
    for o in bpy.data.objects:
        if o.type == 'MESH' and 'taxi_glass' in o.name:
            for q in o.material_slots: q.material = g
    return P, R
DUST = lambda: dirty(('real',), .5, (.07, .05, .033), .9, 11)
def d1(n): road(); dad((-1.6, 8.6, 0), 8, 'q_Crouch_Fwd_Loop', 2, n, v=.95, face=CALM); DUST(); light((1.8, 2.5, 2.6), (-1.6, 7, .8), 90, 1.8, COOL); cam_(n, ((.9, 1.5, .7), (-1.5, 7.4, .95)), ((.5, 1.1, .7), (-1.4, 6.6, .95)), 32, 3.5, lambda t: V((-1.5, 8.4 - .95 * t, .9))); return DAWN
def d2(n): road(6, ((-3.3, 4.2, 8), (4.4, 16, 186), (-4.6, 24, 20), (4.6, 32, 176))); e = animal('rhiB', (1.5, 15, 0), -4, 'walking', 4); go(e, 1.0, -4, n); dad((-1.35, 3.6, 0), 176, 'q_Crouch_Idle_Loop', 2, n); DUST(); light((1.8, .5, 2.6), (-1.3, 3.6, .8), 60, 1.6, COOL); cam_(n, ((-1.9, .9, 1.25), (.3, 12, 1.0)), ((-1.75, 1.1, 1.2), (.4, 12, 1.0)), 30, 4, lambda t: V((1.4, 14 - t, 1))); return DAWN
def d3(n): road(6, ((4.6, 12, 186), (-4.6, 16, 20))); animal('rhiB', (-.1, 5.0, 0), 22, 'idle', 40); light((2.4, 1, 2.6), (0, 4.4, 1), 120, 2, COOL); cam_(n, ((1.7, .6, .8), (.0, 4.6, 1.0)), ((1.4, .9, .85), (.05, 4.5, 1.02)), 38, 3, (.3, 3.6, 1)); return DAWN
def d4(n): road(6, ((-3.3, 4.6, 8), (4.4, 12, 186), (-4.6, 24, 20))); dad((-.55, 3.9, 0), 4, 'look_corner', 20, n, face=FEAR); DUST(); light((-2.4, 1.4, 2.5), (-.5, 3.8, 1.5), 55, 1.3, COOL); cam_(n, ((.45, 1.3, 1.5), (-.5, 3.9, 1.45)), ((.3, 1.7, 1.52), (-.5, 3.9, 1.5)), 40, 2.8); return DAWN
def d5(n):     # the wind turns: leaves cross the road
    P, R = road(6, ((-3.6, 9, 8), (4.4, 14, 186), (-4.6, 24, 20))); animal('rhiB', (1.1, 13, 0), -6, 'idle', 200); m = flat((.30, .19, .06), .8)
    for i in range(150):
        bpy.ops.mesh.primitive_plane_add(size=R.uniform(.04, .09)); o = bpy.context.object; o.scale.x = .5; o.data.materials.append(m); y = R.uniform(.4, 10); z = R.uniform(.05, 1.9); x0 = R.uniform(-9, 3); v = R.uniform(2.5, 4.5); s = R.random() * 6
        for f in range(0, n + 1, 4): t = f / 30; o.location = (x0 + v * t, y, max(.03, z + .25 * math.sin(t * 3 + s))); o.rotation_euler = (s + t * 5, t * 4, s * 2 + t * 3); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    cam_(n, ((-.6, -.8, .55), (.5, 10, 1.1)), ((-.4, -.5, .55), (.6, 10, 1.1)), 30, 4, (.9, 12, 1)); return DAWN
def d6(n): road(6, ((4.6, 12, 186), (-4.6, 16, 20))); animal('rhiB', (.1, 4.2, 0), 4, 'idle', 260); light((-2.2, .6, 2.2), (0, 3.2, 1), 110, 1.8, COOL); cam_(n, ((-.5, .2, .95), (.1, 3.4, 1.05)), ((-.3, .7, .98), (.1, 3.4, 1.1)), 42, 2.6, (.1, 2.9, 1.05)); return DAWN
def d7(n): road(6, ((-.2, 5.2, 90), (4.6, 16, 186), (-4.9, 20, 20))); e = animal('rhiB', (3.4, 8.2, 0), -78, 'walking', 4); go(e, 1.1, -78, n); dad((-.5, 3.75, 0), 168, 'q_Crouch_Idle_Loop', 2, n); DUST(); light((-2.4, .8, 2.6), (-.4, 3.6, .8), 80, 1.6, COOL); cam_(n, ((-1.5, .3, 1.5), (.1, 6, 1.0)), ((-1.1, .1, 1.6), (.1, 6, 1.0)), 30, 4, (-.4, 3.8, .9)); return DAWN
def d8(n): road(6, ((-3.3, 4.6, 8), (4.4, 12, 186), (-4.6, 24, 20))); e = animal('rhiB', (1.5, 8.0, 0), 176, 'walking', 4); go(e, 1.1, 176, n); dad((-1.0, 3.2, 0), 172, 'fb_tired', 40, n); DUST(); light((-2.4, .6, 2.6), (-.6, 3.2, 1.2), 80, 1.6, COOL); cam_(n, ((-1.3, .5, 1.3), (.4, 9, 1.1)), ((-1.9, .1, 1.45), (.4, 9, 1.1)), 32, 4, (-.6, 3.3, 1.2)); return DAWN
# ---- e: the pharmacy
def text(s, loc, size, m, rot=(90, 0, 0), ex=.02):
    bpy.ops.object.text_add(location=loc, rotation=[math.radians(q) for q in rot]); o = bpy.context.object; o.data.body = s; o.data.size = size; o.data.extrude = ex; o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'; o.data.materials.append(m); return o
def front():
    """shop front on the left sidewalk, facing the road (+X)"""
    dkf = flat((.05, .06, .055), .5); gl = flat((.02, .025, .025), .12); x = -9.2; wt = flat((.62, .62, .58), .6); gr = flat((.03, .22, .09), .5)
    for y, l in ((3.2, 2.8), (8.0, 3.4)): box((x, y, 1.75), (.12, l, 2.5), gl); box((x + .02, y, .4), (.2, l + .1, .55), dkf); box((x + .03, y, 3.05), (.16, l, .12), dkf)
    box((x - 1.2, 5.5, 3.75), (2.6, 9.4, 1.15), dkf); box((x - 1.5, 5.5, 4.6), (3, 9.6, .5), flat((.2, .19, .17), .8)); box((x - 1.6, 1.3, 1.9), (3, .9, 4), flat((.2, .19, .17), .8)); box((x - 1.6, 9.9, 1.9), (3, .5, 4), flat((.2, .19, .17), .8)); box((x - 1.9, 5.5, 1.8), (.1, 8, 3.6), flat((.006, .007, .007), .9))
    text('PHARMACY', (x + .14, 5.5, 3.72), .95, wt, (90, 0, 90)); box((x + .55, 2.0, 3.9), (1.0, .14, .3), gr); box((x + .55, 2.0, 3.9), (.3, .14, 1.0), gr)
def e1(n): road(9, ((2.9, 9, 186), (-3.8, 14, 20), (4.6, 20, 176)), 2.2); front(); dad((-3.6, 5.6, 0), -88, 'q_Crouch_Fwd_Loop', 2, n, v=.9); DUST(); light((-4, 1, 3.4), (-9, 5, 2.4), 200, 2, COOL); cam_(n, ((.2, 3.2, 1.3), (-8.6, 6.0, 2.2)), ((-.5, 3.5, 1.35), (-8.8, 5.9, 2.2)), 30, 5, (-5, 5.6, 1.5)); return DAWN
BOXC = ((.5, .5, .48), (.42, .46, .5), (.1, .2, .34), (.34, .08, .07), (.08, .26, .16), (.45, .36, .12))
def rack(x, y, L, R, full=.3, yaw=0, lv=5):
    """metal shelf along Y at x, with the few boxes nobody wanted"""
    mt = flat((.20, .21, .21), .45, 0, .6); M = [flat(c, .75) for c in BOXC]
    for z in range(lv):
        box((x, y, .25 + z * .42), (.46, L, .025), mt)
        k = -L / 2 + .15
        while k < L / 2 - .15:
            if R.random() < full: d = (R.uniform(.05, .11), R.uniform(.06, .15), R.uniform(.07, .17)); o = box((x + R.uniform(-.12, .12), y + k, .265 + z * .42 + d[2] / 2), d, R.choice(M)); o.rotation_euler.z = R.uniform(-.5, .5)
            k += R.uniform(.13, .34)
    for s in (-1, 1): box((x - .2, y + s * L / 2, 1.05), (.04, .04, 2.1), mt); box((x + .2, y + s * L / 2, 1.05), (.04, .04, 2.1), mt)
def bottle(loc, s=1.0, tx=('ANTIBIOTIC', '500 mg')):
    bpy.ops.mesh.primitive_cylinder_add(radius=.034 * s, depth=.085 * s, location=V(loc) + V((0, 0, .0425 * s)), vertices=48); o = bpy.context.object; o.data.materials.append(flat((.42, .12, .012), .18)); q = o.modifiers.new('b', 'BEVEL'); q.width = .004 * s; q.segments = 3
    bpy.ops.mesh.primitive_cylinder_add(radius=.036 * s, depth=.026 * s, location=V(loc) + V((0, 0, .1 * s)), vertices=48); o = bpy.context.object; o.data.materials.append(flat((.78, .78, .75), .4)); q = o.modifiers.new('b', 'BEVEL'); q.width = .004 * s; q.segments = 3
    bpy.ops.mesh.primitive_cylinder_add(radius=.0346 * s, depth=.05 * s, location=V(loc) + V((0, 0, .04 * s)), vertices=48); bpy.context.object.data.materials.append(flat((.72, .71, .66), .7)); k = flat((.02, .03, .05), .6); 
    for q, z, h in ((tx[0], .05, .0092), (tx[1], .034, .0078)):
        o = text(q, (0, 0, 0), h * s, k, (0, 0, 0), 0); o.data.resolution_u = 6; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); r = .0349 * s
        for v in me.vertices: a = v.co.x / r; v.co = V((r * math.sin(a), -r * math.cos(a), v.co.y))
        o = bpy.data.objects.new(q, me); w.S.collection.objects.link(o); o.location = V(loc) + V((0, 0, z * s)); o.visible_shadow = False
def lighter(loc, s=1.0):
    x, y, z = loc; o = box((x, y, z + .033 * s), (.026 * s, .014 * s, .066 * s), flat((.5, .03, .02), .2), .004 * s); box((x, y, z + .072 * s), (.024 * s, .012 * s, .014 * s), flat((.5, .5, .5), .3, 0, 1), .002 * s); bpy.ops.mesh.primitive_cylinder_add(radius=.006 * s, depth=.012 * s, location=(x - .004 * s, y, z + .083 * s), rotation=(math.radians(90), 0, 0)); bpy.context.object.data.materials.append(flat((.25, .25, .25), .4, 0, 1))
def street_pic(k=1):
    m = bpy.data.materials.new('pic'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o_ = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); im = N.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'street.jpg')); e.inputs[1].default_value = 1.5 * k; L.new(im.outputs[0], e.inputs[0]); L.new(e.outputs[0], o_.inputs[0]); bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 17.5, 1.5), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.scale = (10, 5.625, 1); o.data.materials.append(m); box((0, 14.9, -.06), (12, 5.6, .1), tex('asphalt_02', 3) if os.path.exists(f'{ROOT}/ph/asphalt_02/d.jpg') else flat((.06, .06, .065), .6))
def shop(n, seed=3, door=1.0):
    """inside: 9 m wide, 14 m deep, door with fog light at y = 12. door < 1 dims the daylight"""
    R = random.Random(seed); sky('kloofendal_overcast_puresky', 90, .035); fl = tex('concrete_floor_02', 2.4, tint=(.6, .6, .56)) if os.path.exists(f'{ROOT}/ph/concrete_floor_02/d.jpg') else tex('concrete_pavement', 2.4, tint=(.5, .5, .48)); wl = tex('concrete_pavement', 3.5, tint=(.62, .66, .6)); wd = flat((.045, .04, .035), .7)
    box((0, 5, -.05), (9, 16, .1), fl); box((-4.5, 5, 1.6), (.1, 16, 3.3), wl); box((4.5, 5, 1.6), (.1, 16, 3.3), wl); box((0, -3, 1.6), (9, .1, 3.3), wl); box((0, 5, 3.2), (9, 16, .1), wl)
    for x, l in ((-2.95, 3.1), (2.95, 3.1)): box((x, 12, 1.6), (l, .16, 3.3), wd)
    box((0, 12, 2.85), (2.9, .16, .9), wd); street_pic(door)
    light((0, 13.2, 2.1), (0, 5, .3), 620 * door, 2.0, (.82, .92, 1)); light((-2.5, -1.5, 3.0), (0, 4, .8), 16, 2, (.6, .75, .9))
    for y in (1.8, 5.2, 8.6): rack(-3.9, y, 3.2, R); rack(3.9, y, 3.2, R)
    for y in (3.0, 7.0): rack(-1.55, y, 3.0, R, .26); rack(1.55, y, 3.0, R, .26)
    M = [flat(c, .8) for c in BOXC]
    for i in range(70): d = (R.uniform(.06, .16), R.uniform(.06, .16), R.uniform(.03, .09)); o = box((R.uniform(-4, 4), R.uniform(-1, 11.5), d[2] / 2), d, R.choice(M)); o.rotation_euler.z = R.uniform(0, 3)
    P = dict(fern=proto('fern', f'{ROOT}/glb/cFern.glb', h=1.0), cal=proto('cal', ph('calathea_orbifolia_01'), h=.7))
    for i in range(22): put(P[R.choice(('fern', 'fern', 'cal'))], (R.choice((-1, 1)) * R.uniform(.7, 4.2), R.uniform(9.6, 11.8), 0), R.uniform(0, 360), R.uniform(.35, .8))
    for i in range(7): o = box((R.uniform(-3, 3), R.uniform(0, 10), R.uniform(2.5, 2.95)), (1.1, .55, .03), wl); o.rotation_euler = (R.uniform(-.6, .6), R.uniform(-.7, .7), R.uniform(0, 3))
    green(); return R
SHOP = ((2, 26), 'shop')
def e2(n): shop(n); dad((0, 12.3, 0), 0, 'q_Walk_Loop', 2, n, v=.85, face=CALM); DUST(); cam_(n, ((.35, 1.2, 1.2), (0, 11, 1.3)), ((.15, 1.9, 1.15), (0, 11, 1.25)), 28, 4, lambda t: V((0, 12 - .85 * t, 1))); return SHOP
def e3(n): shop(n); dad((0, 5.6, 0), -52, 'q_Interact', 2, n, face=CALM); DUST(); light((1.6, 3.4, 2.5), (0, 5.5, 1.3), 26, 1.0, COOL); cam_(n, ((.75, 2.2, 1.4), (-.3, 5.8, 1.25)), ((.55, 2.7, 1.4), (-.3, 5.8, 1.25)), 34, 3, (0, 5.5, 1.3)); return SHOP
def e4(n): shop(n); light((.3, 3.6, 1.9), (-1.5, 4.5, 1.1), 14, .7, COOL); cam_(n, ((-.55, 2.0, 1.15), (-1.55, 3.2, 1.05)), ((-.55, 4.4, 1.15), (-1.55, 5.6, 1.0)), 30, 3, lambda t: V((-1.4, 3.2 + t * .7, 1.1)), ez=False); return SHOP
def table(extra=None):
    R = random.Random(7); wd = tex('concrete_floor_02', 1.2, tint=(.5, .5, .46)) if os.path.exists(f'{ROOT}/ph/concrete_floor_02/d.jpg') else tex('concrete_pavement', 1.2, tint=(.4, .4, .38)); box((0, 0, .985), (1.6, .46, .03), wd); M = [flat(c, .8) for c in BOXC]
    for x in (-.52, -.42, .46, .56): d = (R.uniform(.05, .08), R.uniform(.07, .1), R.uniform(.08, .14)); o = box((x, .1, 1 + d[2] / 2), d, R.choice(M)); o.rotation_euler.z = R.uniform(-.6, .6)
def close(n, lens, a, b, fo): shop(n); table(); bottle((-.02, .02, 1.0)); lighter((.115, -.02, 1.0)); light((-.5, -.6, 1.55), (0, 0, 1.05), 2.2, .35, (.8, .92, 1)); light((.55, .5, 1.45), (0, 0, 1.05), 3.5, .3, (.8, .92, 1)); cam_(n, a, b, lens, 5.6, fo, hand=.0015); return SHOP
def e5(n): return close(n, 50, ((-.13, -.62, 1.10), (-.01, .02, 1.055)), ((-.05, -.46, 1.08), (-.01, .02, 1.055)), (-.02, -.02, 1.05))
def e6(n): return close(n, 50, ((.02, -.5, 1.09), (.09, 0, 1.045)), ((.10, -.38, 1.07), (.10, 0, 1.042)), (.115, -.03, 1.04))
def e7(n):     # the light from the door goes
    shop(n); dad((.1, 3.6, 0), 4, 'look_corner', 10, n, face=FEAR); DUST(); light((-1.3, 1.9, 2.3), (.1, 3.6, 1.5), 12, .8, COOL)
    for o in w.S.objects:
        if o.type == 'LIGHT' and o.data.energy > 400:
            e = o.data.energy
            for f, v in ((0, e), (int(n * .45), e), (int(n * .62), e * .12)): o.data.energy = v; o.data.keyframe_insert('energy', frame=f)
    cam_(n, ((.75, 1.3, 1.5), (.0, 3.7, 1.45)), ((.6, 1.7, 1.52), (.0, 3.7, 1.5)), 34, 2.8); return SHOP
# ---- f: the tiger and the herd
def tig(loc=(0, 11.4, 0), yaw=0, at=40, k=1): return animal('tigA', loc, yaw, at=at, h=1.1)
def f1(n): shop(n); tig(); cam_(n, ((.3, 1.4, 1.25), (0, 11, 1.05)), ((.15, 2.6, 1.1), (0, 11, .95)), 30, 4, (0, 11, .9)); return SHOP
def f2(n): shop(n); tig((.1, 8.2, 0), 4, 140); light((1.5, 5.6, 1.8), (.1, 7.2, .9), 24, .9, COOL); cam_(n, ((-.35, 4.3, .85), (.1, 7.4, .92)), ((-.2, 4.9, .88), (.1, 7.4, .94)), 50, 2.6, (.1, 7.1, .95)); return SHOP
def f3(n): shop(n); dad((.1, 3.4, 0), 176, 'q_Idle_Loop', 10, n); DUST(); tig((-.1, 9.0, 0), 2, 20); cam_(n, ((.75, 1.3, 1.75), (-.1, 8, 1.0)), ((.6, 1.0, 1.75), (-.1, 8, 1.0)), 32, 3.5, (-.1, 8, .9)); return SHOP
def f4(n): shop(n); dad((.0, 4.0, 0), 2, 'q_Idle_Loop', 40, n, face=FEAR); DUST(); light((-1.2, 2.2, 2.2), (0, 4, 1.6), 20, .8, COOL); cam_(n, ((.55, 1.9, 1.6), (.0, 4, 1.58)), ((.4, 2.3, 1.62), (.0, 4, 1.6)), 44, 2.6); return SHOP
def f5(n): shop(n); tig((.0, 7.0, 0), 20, 1080); light((1.2, 4.4, 1.6), (.1, 6.2, .9), 26, .8, COOL); cam_(n, ((-.5, 3.6, .5), (.25, 6.2, 1.0)), ((-.4, 4.0, .52), (.25, 6.2, 1.02)), 42, 2.8, (.3, 6.0, .95)); return SHOP
def f6(n):     # the floor shakes: the shelf trembles
    r = close(n, 42, ((.1, -.66, 1.12), (.02, .05, 1.06)), ((.04, -.6, 1.11), (.02, .05, 1.06)), (0, 0, 1.05)); R = random.Random(2)
    for o in w.S.objects:
        if o.type == 'CAMERA' or o.type == 'LIGHT': continue
        if (o.location - V((0, 0, 1.05))).length < .75 and o.location.z > 1.0:
            p = o.location.copy()
            for f in range(0, n + 1, 2): q = math.exp(-((f % 22) / 5)); o.location = p + V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0, 1.3))) * .0035 * q; o.keyframe_insert('location', frame=f)
    return r
def f16(n):     # the floor shakes: the shelf trembles
    r = SHOP; shop(n); table(); [bpy.data.objects.remove(o) for o in list(w.S.objects) if o.type == 'MESH' and o.location.z > 1.02 and o.location.y < .15 and abs(o.location.x) < .7 and o.location.z < 1.1]; bottle((.44, .06, 1.0), 1.0, ('VITAMIN C', '100 mg')); bottle((.57, .13, 1.0), 1.25, ('ASPIRIN', '100')); bottle((.50, .22, 1.0), .9, ('ZINC', '50 mg')); tig((.05, 8.6, 0), 10, 20); light((.1, -.7, 1.6), (.5, .1, 1.05), 3, .35, (.8, .92, 1)); light((1.1, .5, 1.5), (.5, .1, 1.05), 4, .3, (.8, .92, 1)); cam_(n, ((.34, -.62, 1.16), (.36, 1, 1.08)), ((.30, -.55, 1.15), (.33, 1, 1.08)), 34, 4, (.5, .1, 1.05)); R = random.Random(2)
    for o in w.S.objects:
        if o.type == 'CAMERA' or o.type == 'LIGHT': continue
        if (o.location - V((0, 0, 1.05))).length < .9 and o.location.z > 1.0:
            p = o.location.copy(); R = random.Random(round(p.x * 100) * 31 + round(p.y * 100))
            for f in range(0, n + 1, 2): q = math.exp(-((f % 22) / 5)); o.location = p + V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0, 1.3))) * .0035 * q; o.keyframe_insert('location', frame=f)
    return r
def f7(n): road(14, ((-4.6, 9, 8), (4.9, 15, 186)), 3.2); herd(n, [('eleB', -1.1, 7.5, 2, 1.25, None), ('eleB', 1.9, 10.5, 0, 1.25, None), ('eleB', -2.6, 14.5, 3, 1.25, None), ('eleB', .8, 19, 0, 1.2, None), ('eleB', 3.3, 23, -2, 1.2, None)]); light((2.6, -1, 3), (0, 6, 1.6), 240, 2.5, COOL); cam_(n, ((.5, -.6, .22), (-.2, 7, 1.5)), ((.4, -1.2, .22), (-.2, 6, 1.7)), 22, 5, lambda t: V((-1, 7 - 1.25 * t, 1.5)), hand=.03); return DAWN
def f8(n): shop(n); cam_(n, ((.3, 2.6, 1.3), (0, 11, 1.1)), ((.15, 3.6, 1.25), (0, 11, 1.1)), 30, 4, (0, 11, 1)); return SHOP
def walkers(n, y=0): road(14, ((-5.2, 13, 8), (5.3, 20, 186), (-5.3, 27, 4)), 4.2); herd(n, [('eleB', -2.7, 8 + y, 1, 1.15, None), ('eleB', 2.7, 9.3 + y, -1, 1.15, None), ('eleB', -2.4, 15 + y, 2, 1.15, None), ('eleB', 2.9, 17 + y, 0, 1.15, None), ('eleB', .2, 22 + y, 0, 1.15, None)]); dad((.1, 8.4 + y, 0), 0, 'q_Walk_Loop', 3, n, v=1.15, face=CALM); DUST()
def f9(n): walkers(n); light((0, 1.5, 3.4), (0, 7, 1.4), 200, 2, COOL); cam_(n, ((.3, .9, .8), (.05, 8, 1.7)), ((.2, -.6, .75), (.05, 7, 1.75)), 26, 4.5, lambda t: V((.1, 8.2 - 1.15 * t, 1.3))); return DAWN
def f10(n): walkers(n, 1); cam_(n, ((-3.6, -5.0, 8.6), (.1, 9, .8)), ((-2.4, -5.6, 7.8), (.1, 7.5, .8)), 30, 8, (.1, 8, 1)); return (10, 110), 'dawn'
def f11(n): road(15, ((3.0, 8.5, 186), (-3.8, 16, 20)), 2.4); animal('tigA', (-1.9, 4.6, 0), 58, at=330); herd(n, [('eleB', 3.3, 15, 2, 1.15, None), ('eleB', .9, 19, 0, 1.15, None), ('eleB', 4.4, 24, 0, 1.15, None)]); light((.5, 1, 2.6), (-1.7, 4.5, .9), 100, 1.8, COOL); cam_(n, ((-4.0, 1.0, 1.0), (-.2, 7.5, 1.35)), ((-3.7, .7, 1.0), (-.2, 7.5, 1.35)), 30, 4, (-1.7, 4.5, .9)); return DAWN
# ---- g: night comes
def dusk_(st_=.16, e=1.1): sky('kloofendal_overcast_puresky', 0, st_, sun=(.6, 1.2, .3), sune=e, sunc=(1, .62, .42), ang=4)
def nwood(seed, n=60, gap=1.6):
    R = random.Random(seed); P = st.forest(R, n, 7, 70, 34, gap=gap)
    for i in range(120): x = R.choice((-1, 1)) * R.uniform(1.1, 9); put(P[R.choice(('fern', 'fern', 'cal', 'ant', 'shr'))], (x, R.uniform(1.6, 18), -.25), R.uniform(0, 360), R.uniform(.7, 1.6))
    return R
def g1(n): R = nwood(34, 50, 2.2); dusk_(); dad((.15, 4.6, 0), 178, 'q_Walk_Loop', 4, n, v=.95); MUD(); light((-3, 12, 5), (0, 5, 1), 260, 2, (1, .7, .5)); cam_(n, ((-.5, .6, 1.5), (.2, 12, 1.7)), ((-.35, 1.2, 1.45), (.2, 12, 1.6)), 30, 4, lambda t: V((.15, 4.6 + .95 * t, 1.3))); return (5, 55), 'gloom'
def g2(n): R = nwood(35); moon(1.6, .06); dad((.1, 7.4, 0), 4, 'q_Walk_Loop', 4, n, v=.95, face=FEAR); MUD(); light((-2.4, 2.2, 3.0), (0, 5.6, 1.3), 80, 1.4, (.6, .76, 1)); cam_(n, ((.5, 1.2, 1.3), (.1, 6.5, 1.3)), ((.4, .5, 1.3), (.1, 6, 1.35)), 36, 3, lambda t: V((.1, 7.2 - .95 * t, 1.4))); return NIGHT
def g3(n): dk.branch(n); light((.6, 4.0, -1.0), (4.1, 4.5, -2.5), 26, .8, (.7, .85, 1)); c = w.S.camera; c.data.lens = 34; path(c, n, ((.9, 2.4, -3.3), (4.0, 4.5, -2.5)), ((1.4, 2.7, -3.2), (4.0, 4.5, -2.45)), fo=(3.7, 4.4, -2.4)); return (3, 26), 'night'
def clear(x0, x1, y0, y1):
    for o in [o for o in w.S.objects if o.type in ('MESH', 'EMPTY') and o.parent is None and x0 < o.location.x < x1 and y0 < o.location.y < y1 and o.location.z < 0]: bpy.data.objects.remove(o)
def eyes_(n, L, on=(.12, .1), off=None):
    for i, (x, y, z) in enumerate(L):
        m = flat((.9, .8, .3), .3, 0); b = m.node_tree.nodes['Principled BSDF']; k = b.inputs['Emission Strength']; b.inputs['Emission Color'].default_value = (1, .8, .3, 1); f0 = int(n * (on[0] + on[1] * i)); K = [(0, 0), (f0, 0), (f0 + 4, 9)] if on[1] >= 0 else [(0, 9)]
        if off is not None: f1 = int(n * (off[0] + off[1] * i)); K += [(f1, 9), (f1 + 4, 0)]
        for f, v in K: k.default_value = v; k.keyframe_insert('default_value', frame=f)
        for s in (-1, 1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.011 + .0007 * y, location=(x + s * (.045 + .0015 * y), y, z)); bpy.context.object.data.materials.append(m)
EYE = ((-1.5, 9.5, .85), (1.7, 10.5, .8), (-2.9, 11.5, 1.6), (.7, 13.5, .8), (3.3, 12.5, .95), (-.9, 15, .8), (2.5, 15.5, 2.0), (-4.2, 14, .9), (4.6, 16, .9))
def g4(n): nwood(37, gap=2.4); moon(1.5, .05); eyes_(n, EYE, (.1, .085)); light((-3.5, 11, 5), (0, 9, .5), 260, 1.5, (.55, .74, 1)); cam_(n, ((0, .6, 1.35), (.1, 11, 1.1)), ((.05, 1.3, 1.3), (.1, 11, 1.1)), 38, 4, (0, 11, 1)); return NIGHT
def hand(e, side='Right'):
    bpy.context.view_layer.update(); a = next(bpy.data.objects[o.name] for o in e.children_recursive if o.type == 'ARMATURE'); return a, side + 'Hand'
def flame(loc, h=.5, parent=None, seed=0, lit=None, e=3.2):
    """fire as crossed see-through cards with moving noise; lit = frames (off until, full at)"""
    m = bpy.data.materials.new('fl'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o_ = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission'); ad = N.new('ShaderNodeMixShader'); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['UV'], mp.inputs[0]); mp.inputs['Scale'].default_value = (3.2, 1.9, 1)
    d = mp.inputs['Location'].driver_add('default_value', 1); d.driver.expression = f'-frame*.075+{seed}'; nz = N.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 2.1; nz.inputs['Detail'].default_value = 4; nz.inputs['W'].driver_add('default_value').driver.expression = f'frame*.02+{seed}'; L.new(mp.outputs[0], nz.inputs['Vector']); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sp.inputs[0])
    def M(op, a, b=None, c=None):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    u = M('ABSOLUTE', M('SUBTRACT', sp.outputs[0], .5)); v = sp.outputs[1]; wd = M('MULTIPLY', M('POWER', M('SUBTRACT', 1.02, v), .8), M('ADD', .24, M('MULTIPLY', M('POWER', v, .4), .26))); body = M('SUBTRACT', 1, M('DIVIDE', u, wd)); f = M('ADD', body, M('MULTIPLY', M('SUBTRACT', nz.outputs['Fac'], .60), M('ADD', 1.4, M('MULTIPLY', v, 5.2)))); al = M('MINIMUM', M('MAXIMUM', M('MULTIPLY', f, 1.7), 0), 1); cr = N.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements; E[0].position = .05; E[0].color = (.6, .03, .0, 1); E[1].position = .9; E[1].color = (1, .55, .13, 1); x = E.new(.45); x.color = (1, .22, .02, 1); L.new(al, cr.inputs[0]); L.new(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = e; L.new(M('MULTIPLY', al, .6), ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1]); L.new(em.outputs[0], ad.inputs[2]); L.new(ad.outputs[0], o_.inputs[0])
    E0 = bpy.data.objects.new('flame', None); w.S.collection.objects.link(E0)
    for k in range(4):
        bpy.ops.mesh.primitive_plane_add(size=1, rotation=(math.radians(90), 0, math.radians(45 * k))); o = bpy.context.object; o.scale = (h * .72, h, 1); o.location = (0, 0, h / 2); o.data.materials.append(m); o.parent = E0; o.visible_shadow = False
    l = bpy.data.lights.new('fire', 'POINT'); l.color = (1, .46, .16); l.shadow_soft_size = .12; lo = bpy.data.objects.new('fire', l); w.S.collection.objects.link(lo); lo.parent = E0; lo.location = (0, 0, h * .55); R = random.Random(seed + 1); E0.location = loc; E0['l'] = lo.name
    def power(P_, n):
        for f in range(0, n + 1, 2):
            k = 1 if lit is None else min(1, max(0, (f - lit[0]) / max(1, lit[1] - lit[0]))); l.energy = P_ * k * R.uniform(.72, 1.15); l.keyframe_insert('energy', frame=f)
        if lit:
            for f, s in ((0, .001), (lit[0], .001), (lit[1], 1)): E0.scale = (s,) * 3; E0.keyframe_insert('scale', frame=f)
    return E0, power
def torch(e, n, P_=60, lit=None, h=.42, stick=True):
    """a burning branch in the man's left hand"""
    a, _ = hand(e); b = 'LeftHand'; F, pw = flame((0, 0, 0), h, lit=lit, seed=3); pw(P_, n); k = bpy.data.objects.new('stk', None); w.S.collection.objects.link(k); br = tex('bark_brown_02', .4)
    bpy.ops.mesh.primitive_cylinder_add(radius=.018, depth=.62, location=(0, 0, -.2), vertices=14); s = bpy.context.object; s.data.materials.append(br); s.parent = F; F.scale = (1, 1, 1)
    for f in range(0, n + 1):
        w.S.frame_set(f); bpy.context.view_layer.update(); p = a.matrix_world @ a.pose.bones[b].tail; F.location = p + V((0, 0, .34)); F.keyframe_insert('location', frame=f)
    return F
def g5(n, clip='look_corner', at=5):
    nwood(37, gap=2.4); clear(-2.2, 2.6, 0, 5.2); moon(1.3, .05); e = dad((.1, 4.2, 0), 4, clip, at, n, face=FEAR); MUD(); light((-1.6, 2.0, 2.4), (.1, 4.2, 1.4), 26, .9, (.6, .76, 1)); cam_(n, ((.6, 1.9, 1.35), (.1, 4.2, 1.3)), ((.5, 2.2, 1.35), (.1, 4.2, 1.32)), 42, 2.6); w.E5 = e; return NIGHT
def g6(n):     # the lighter in his hand: sparks, nothing
    g5(n, 'q_Idle_Torch_Loop', 4); e = w.E5; R = random.Random(5); l = bpy.data.lights.new('sp', 'POINT'); l.color = (1, .7, .4); l.shadow_soft_size = .02; o = bpy.data.objects.new('sp', l); w.S.collection.objects.link(o); m = flat((1, .35, .06), .5, 14); L = []
    a, _ = hand(e); p0 = set(bpy.data.objects); lighter((0, 0, -.03), 1.0); rig = bpy.data.objects.new('rig', None); w.S.collection.objects.link(rig)
    for q in set(bpy.data.objects) - p0:
        if q is not rig: q.parent = rig
    for i in range(7): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0016, segments=8, ring_count=6); q = bpy.context.object; q.data.materials.append(m); L.append((q, V((R.uniform(-1, 1), R.uniform(-1, .4), R.uniform(.2, 1.6))) * .06))
    for f in range(0, n + 1):
        w.S.frame_set(f); bpy.context.view_layer.update(); p = a.matrix_world @ a.pose.bones['LeftHand'].tail; q = f / n; k = next((c for c in (.14, .34, .66, .82) if c < q < c + .055), None); l.energy = 11 * R.uniform(.4, 1) if k else 0; l.keyframe_insert('energy', frame=f); rig.location = p + V((.0, -.045, .03)); rig.keyframe_insert('location', frame=f); o.location = p + V((0, -.03, .09)); o.keyframe_insert('location', frame=f)
        for s_, d in L: s_.location = p + V((0, -.045, .12)) + d * ((q - k) / .055 if k else 0); s_.scale = (1,) * 3 if k else (.001,) * 3; s_.keyframe_insert('location', frame=f); s_.keyframe_insert('scale', frame=f)
    path(w.S.camera, n, ((.0, 2.45, 1.5), (.26, 4.0, 1.42)), ((.05, 2.65, 1.5), (.28, 4.0, 1.42)), fo=(.3, 3.9, 1.45)); return NIGHT
def g7(n): nwood(37, gap=2.4); moon(1.0, .04); e = dad((.0, 4.2, 0), 8, 'q_Idle_Torch_Loop', 4, n, face=CALM); MUD(); torch(e, n, 95, (4, 16)); cam_(n, ((-.3, 1.0, 1.35), (.15, 4.3, 1.4)), ((-.2, .4, 1.3), (.15, 4.3, 1.45)), 32, 3, (.1, 4.2, 1.5)); return NIGHT
def g8(n): nwood(37, gap=2.4); moon(1.0, .04); e = dad((-.1, 4.4, 0), 176, 'q_Idle_Torch_Loop', 4, n); MUD(); torch(e, n, 120); eyes_(n, EYE, (0, -1), (.2, .075)); cam_(n, ((-.9, .8, 1.6), (.2, 10, 1.2)), ((-.7, .5, 1.6), (.2, 10, 1.2)), 32, 4, (0, 6, 1.2)); return NIGHT
# ---- h: the fire
def fire_camp(n, P_=170, night=True, seed=41):
    R = nwood(seed, gap=2.9); clear(-2.6, 2.6, 0, 7); moon(1.0, .035) if night else dusk_(.34, 1.4); br = tex('bark_brown_02', .5)
    for i in range(9):
        a = i * .7; bpy.ops.mesh.primitive_cylinder_add(radius=.035 + .012 * (i % 3), depth=.8, location=(.24 * math.cos(a), 4.6 + .24 * math.sin(a), .13), rotation=(math.radians(62), 0, a + 1.57), vertices=12); bpy.context.object.data.materials.append(br)
    for i in range(12): a = i * .524; bpy.ops.mesh.primitive_ico_sphere_add(radius=.11 + .03 * (i % 3), subdivisions=3, location=(.55 * math.cos(a), 4.6 + .55 * math.sin(a), .04)); bpy.context.object.data.materials.append(tex('bark_brown_02', .6, tint=(.5, .5, .5)))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.2, location=(0, 4.6, .02)); bpy.context.object.scale.z = .3; bpy.context.object.data.materials.append(flat((1, .16, .01), .8, 5)); F, pw = flame((0, 4.6, .06), .85, seed=1); pw(P_, n); F, pw = flame((.07, 4.66, .04), .6, seed=5); pw(20, n); return R
def family(n, kid='sl_sleep'):
    log(6.1, .2); son((-1.35, 4.7, .03), 165, 'sl_sleep', 10, n); dad((.55, 5.88, 0), 8, 'q_Sitting_Idle_Loop', 5, n, face=CALM); mom((-.75, 5.95, 0), -14, 'q_Sitting_Idle_Loop', 40, n, face=TIRED); MUD()
def h1(n): fire_camp(n); family(n); cam_(n, ((1.4, .6, 1.0), (-.1, 5.2, .75)), ((.9, .9, .95), (-.1, 5.2, .78)), 30, 3.5, (.2, 5.4, .8)); return NIGHT
def h2(n): fire_camp(n); family(n); eyes_(n, ((-3.2, 11.5, .9), (2.6, 12, .9), (3.9, 13, 1.6)), (0, -1)); cam_(n, ((1.5, 2.9, .95), (.35, 5.9, 1.0)), ((1.3, 3.1, .97), (.35, 5.9, 1.02)), 42, 2.8, (.5, 5.7, 1.0)); return NIGHT
def h3(n): fire_camp(n, 60, False); family(n); cam_(n, ((1.9, 1.0, 1.3), (-.5, 5.2, .6)), ((1.5, 1.4, 1.25), (-.5, 5.2, .62)), 32, 3.5, (-.6, 5, .6)); return (5, 55), 'gloom'
def h4(n): fire_camp(n, 110); box((-.62, 3.75, .1), (.5, .3, .05), tex('bark_brown_02', .5), .01); bottle((-.62, 3.74, .125), 1.0); cam_(n, ((-.95, 3.05, .3), (-.52, 3.95, .22)), ((-.88, 3.2, .27), (-.55, 3.9, .21)), 38, 3, (-.62, 3.72, .18), hand=.003); return NIGHT
def smoke(loc, h=60, r=3.5, seed=0, dens=.5):
    """a far smoke column: soft cards, lighter than the trees"""
    m = bpy.data.materials.new('sm'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); o_ = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (.045, .047, .05, 1); mx = N.new('ShaderNodeMixShader'); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.4, 4.5, 1); mp.inputs['Location'].driver_add('default_value', 1).driver.expression = f'-frame*.006+{seed}'; L.new(tc.outputs['UV'], mp.inputs[0]); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 7; L.new(mp.outputs[0], nz.inputs['Vector']); sp = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['UV'], sp.inputs[0])
    def M(op, a, b=0):
        q = N.new('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L.new(v, q.inputs[i])
        return q.outputs[0]
    v = sp.outputs[1]; cx = M('ADD', .5, M('MULTIPLY', M('SUBTRACT', nz.outputs['Fac'], .5), M('MULTIPLY', v, .9))); u = M('ABSOLUTE', M('SUBTRACT', sp.outputs[0], cx)); wd = M('ADD', .035, M('MULTIPLY', v, .3)); a = M('MAXIMUM', M('SUBTRACT', 1, M('DIVIDE', u, wd)), 0); a = M('MULTIPLY', M('MULTIPLY', a, M('MAXIMUM', M('SUBTRACT', 1, v), 0)), M('MULTIPLY', nz.outputs['Fac'], 2.2 * dens * 2)); L.new(M('MINIMUM', a, .9), mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o_.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(loc[0], loc[1], loc[2] + h / 2), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.scale = (r * 8, h, 1); o.data.materials.append(m); o.visible_shadow = False
def h5(n): avenue(); dawn(sun=(-.9, .7, .5), sune=2.0); animal('tigA', (-.9, 2.2, 0), 164, at=300); light((-2.8, -.2, 2.4), (-.8, 2, .8), 80, 1.8, COOL); cam_(n, ((.35, -1.4, .95), (.5, 14, 3.2)), ((.2, -1.0, 1.0), (.5, 14, 3.6)), 28, 4, (-.7, 2.0, .9)); return DAWN
def h6(n):     # the trees, and smoke above them
    R = random.Random(51); P = plants(); dawn(.6, sune=1.6); box((0, 200, -1), (900, 700, 1), flat((.05, .07, .04), 1))
    for i in range(150): y = R.uniform(18, 210); put(P[R.choice(('jt', 'by', 'jt', 'palm'))], (R.uniform(-1, 1) * (14 + y * .75), y, -2), R.uniform(0, 360), R.uniform(.8, 1.35))
    for i, (x, y) in enumerate(((-4, 92), (-38, 130), (34, 120), (64, 165), (-70, 175))): smoke((x, y, 17), 62, 2.6, i * 3.1, 1.6)
    green(); cam_(n, ((0, -14, 33), (0, 90, 31)), ((0, -4, 35), (0, 90, 36)), 30, None, (0, 60, 20)); return (30, 330), 'dawn'
def h7(n): dk.N1(n); return (10, 120), 'dawn'
# ---- more angles
def a5(n): wood(random.Random(61), 2.0); son((-.1, 6.4, 0), 6, 'q_Walk_Loop', 9, n, v=.9); MUD(); light((-2.2, 1.8, 2.8), (0, 5.2, 1), 80, 1.8, COOL); cam_(n, ((.6, 1.0, .75), (-.1, 6, .95)), ((.45, .7, .75), (-.1, 5, .95)), 36, 3, lambda t: V((-.1, 6.3 - .9 * t, 1.1))); return GREY
def a6(n):     # the thorn
    wood(random.Random(63), 2.4); R = random.Random(8); bk = flat((.10, .13, .045), .5); th = flat((.13, .05, .025), .35); P = [V((-.5 + i * .1, 1.5 + .05 * math.sin(i * .7), .95 + .09 * math.sin(i * .45) + .012 * i)) for i in range(12)]; limb([tuple(q) for q in P], [.011] * 12, bk)
    for i, q in enumerate(P[1:-1]):
        for s_ in (1, -1):
            d = V((.35 * s_, -.35, 1 if s_ > 0 else -.8)).normalized(); bpy.ops.mesh.primitive_cone_add(radius1=.0065, radius2=.0004, depth=.055, location=q + d * .034, vertices=18); o = bpy.context.object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(th)
    q = P[5] + V((.35, -.35, 1)).normalized() * .058; m = flat((.28, .004, .004), .08); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0062, location=q, segments=24, ring_count=16); o = bpy.context.object; o.scale.z = 1.25; o.data.materials.append(m); light((-.5, .9, 1.5), tuple(P[5]), 5, .4, COOL); light((.5, 1.9, 1.3), tuple(P[5]), 6, .3, COOL)
    cam_(n, ((.1, .95, 1.02), tuple(P[5] + V((.03, 0, .03)))), ((.05, 1.08, 1.02), tuple(P[5] + V((.02, 0, .04)))), 60, 3.5, tuple(q), hand=.0015); return GREY
def a7(n): camp(n, seed=27); cam_(n, ((1.15, 2.6, 1.05), (.28, 4.7, 1.12)), ((.95, 2.9, 1.08), (.28, 4.7, 1.14)), 50, 2.6); return GREY
def b8(n):     # floating logs
    river(random.Random(23)); br = tex('bark_brown_02', .8, tint=(.55, .5, .42))
    for x, y, a, l in ((-1.3, 1.6, 20, 1.5), (1.1, 2.9, -35, 1.9), (-.5, 4.6, 60, 1.6), (2.2, 5.2, 10, 1.3)):
        bpy.ops.mesh.primitive_cylinder_add(radius=.13, depth=l, location=(x, y, .30), rotation=(math.radians(90), 0, math.radians(a)), vertices=28); bpy.context.object.data.materials.append(br)
    croc((.1, 6.0, -.05), 15, n, .2); light((-2.5, 0, 2.6), (0, 3, .4), 120, 2, COOL); cam_(n, ((-1.5, -1.4, .9), (.3, 5, .5)), ((-.9, -1.3, .8), (.4, 5, .5)), 30, 4, (.2, 4, .4)); return GREY
def b9(n): river(random.Random(19)); croc((-.5, 5.2, -.03), 40, n, .3); light((-1.6, 1.4, 1.8), (.2, 3.6, .4), 50, 1.4, COOL); light((1.6, 2.6, 1.2), (.3, 2.6, .4), 20, .8, COOL); cam_(n, ((-.1, .3, .42), (.2, 3, .47)), ((-.05, .5, .41), (.2, 3, .47)), 50, 2.8, lambda t: V((.3, 3.5 - .3 * t, .45))); return GREY
def c7(n): road(21, ((-3.0, 7.5, 8), (4.2, 13, 186), (-4.6, 20, 20), (3.6, 28, 150)), 2.0); cam_(n, ((1.2, .2, .28), (-.2, 12, 1.9)), ((.6, .5, .28), (-.2, 12, 2.1)), 22, 5, (-1, 7, .8)); return DAWN
def c8(n): subway(n); croc((1.0, 7.0, -.03), -62, n, .5, 200); croc((-1.4, 3.4, -.03), 40, n, .2); k = set(bpy.data.objects); light((-.6, 1.4, 2.8), (-1, 3, .3), 90, 1, (.8, .95, 1)); light((3.4, 6, 3.0), (.5, 6.5, .3), 130, 1, (.8, .95, 1)); [setattr(o, 'visible_glossy', False) for o in set(bpy.data.objects) - k]; cam_(n, ((-.4, -.6, 1.5), (.2, 7, .5)), ((-.1, -.2, 1.35), (.2, 7, .5)), 24, 5, (0, 5, .4)); return (4, 42), 'under'
def c9(n): avenue(16, 2.2); dawn(sun=(.9, .8, .5), sune=1.8); herd(n, [('eleB', -1.0, 5.4, 62, .5, None), ('eleB', 3.0, 14, 20, .9, None)]); light((2.0, -.6, 3.4), (.2, 5, 1.8), 240, 2.4, COOL); cam_(n, ((1.9, .2, 1.1), (-.2, 5.4, 1.9)), ((1.6, .5, 1.2), (.0, 5.3, 2.0)), 34, 3.5, (.1, 4.8, 1.8)); return DAWN
def d9(n): road(6, ((4.6, 12, 186), (-4.6, 16, 20))); e = animal('rhiB', (.6, 8.5, 0), -6, 'walking', 30); go(e, 1.2, -6, n); light((2.4, 1.5, 2.6), (.2, 6.5, 1), 160, 2, COOL); cam_(n, ((-.7, .6, .5), (.3, 7, 1.05)), ((-.7, .3, .5), (.3, 6, 1.1)), 40, 3, lambda t: V((.4, 7 - 1.2 * t, 1))); return DAWN
def d10(n): road(6, ((-.5, 4.3, 90), (4.6, 16, 186), (-4.9, 20, 20))); dad((-.3, 2.95, 0), 28, 'q_Crouch_Idle_Loop', 2, n, face=FEAR); DUST(); light((-1.8, .6, 2.2), (-.2, 2.9, .9), 60, 1.2, COOL); cam_(n, ((.55, .9, .28), (-.25, 3.0, .88)), ((.45, 1.1, .26), (-.25, 3.0, .88)), 36, 2.8); return DAWN
def e8(n): shop(n, 5, .55); table(); bottle((.16, .02, 1.0)); cam_(n, ((-.5, -1.2, 1.35), (.1, 1, 1.08)), ((-.2, -.95, 1.25), (.13, 1, 1.07)), 36, 3.5, (.16, 0, 1.05)); return SHOP
def e9(n): R = shop(n); cam_(n, ((-.3, 2.2, .14), (.1, 11, .7)), ((.1, 3.4, .14), (.1, 11, .7)), 24, 3.5, lambda t: V((0, 3.6 + .5 * t, .1)), ez=False); return SHOP
def e10(n): shop(n, 8); light((-.3, 7.4, 2.0), (1.5, 6.4, 1), 14, .7, COOL); cam_(n, ((.5, 8.4, 1.5), (1.6, 7.0, 1.2)), ((.5, 6.0, 1.3), (1.6, 4.6, 1.1)), 28, 3, lambda t: V((1.4, 7.0 - .8 * t, 1.2)), ez=False); return SHOP
def e11(n): shop(n); table(); bottle((-.02, .02, 1.0)); lighter((.115, -.02, 1.0)); dad((.12, .95, 0), 4, 'q_Interact', 5, n, face=CALM); DUST(); light((-1.0, -.6, 1.9), (.1, .9, 1.4), 14, .7, COOL); cam_(n, ((.75, -1.5, 1.35), (.05, .8, 1.25)), ((.6, -1.25, 1.32), (.05, .8, 1.25)), 36, 3.2); return SHOP
def f12(n): shop(n); tig((0, 6.6, 0), 2, 110); light((-1.0, 4.0, 1.5), (0, 5.6, .9), 20, .7, COOL); light((1.3, 4.6, 1.6), (0, 5.6, .9), 12, .5, COOL); cam_(n, ((.1, 3.5, .9), (.02, 5.8, .93)), ((.06, 3.9, .91), (.02, 5.8, .95)), 75, 2.4, (.0, 5.55, .95)); return SHOP
def f13(n): shop(n); dad((-.3, 4.2, 0), 178, 'q_Idle_Loop', 30, n); DUST(); tig((.2, 8.6, 0), 0, 60); cam_(n, ((.2, 2.4, .5), (0, 8, 1.15)), ((.15, 1.7, .5), (0, 8, 1.15)), 26, 4, (.1, 7.8, .9)); return SHOP
def f14(n): shop(n); dad((0, 7.4, 0), 178, 'q_Walk_Loop', 2, n, v=1.0); DUST(); cam_(n, ((-.3, 4.0, 1.3), (0, 11, 1.25)), ((-.25, 5.2, 1.35), (0, 12, 1.3)), 32, 4, lambda t: V((0, 7.4 + t, 1.2))); return SHOP
def f15(n): road(14, ((-5.2, 13, 8), (5.3, 20, 186)), 4.2); herd(n, [('eleB', -1.6, 9.0, 0, 1.15, None), ('eleB', 2.6, 12.6, 0, 1.15, None), ('eleB', -1.4, 15.5, 0, 1.15, None)]); dad((.55, 8.0, 0), 0, 'q_Walk_Loop', 12, n, v=1.15, face=CALM); DUST(); light((2.8, 2, 3.0), (.3, 7, 1.6), 200, 2, COOL); cam_(n, ((3.3, 3.2, 1.2), (.0, 7.6, 1.5)), ((3.2, .6, 1.2), (.0, 5.1, 1.5)), 28, 4, lambda t: V((.5, 7.8 - 1.15 * t, 1.5)), ez=False); return DAWN
def g9(n): nwood(39, gap=2.0); moon(1.5, .05); cam_(n, ((-.5, .2, .7), (.2, 9, 1.6)), ((.1, 1.0, .75), (.2, 9, 1.5)), 26, 4, (0, 6, 1)); light((-3, 10, 5), (0, 8, .5), 240, 1.5, (.55, .74, 1)); return NIGHT
def h8(n): fire_camp(n, 45, False); son((.9, 5.75, .03), -88, 'sl_sleep', 10, n); dad((.45, 6.45, 0), -10, 'q_Fixing_Kneeling', 50, n, face=CALM); MUD(); light((2.0, 3.6, 2.4), (0, 5.8, .6), 50, 1.4, COOL); cam_(n, ((1.9, 3.3, 1.15), (.35, 6.0, .55)), ((1.6, 3.6, 1.1), (.35, 6.0, .55)), 36, 3.2); return (5, 55), 'gloom'
def h9(n): fire_camp(n, 30, False, 43); box((-.62, 3.75, .1), (.5, .3, .05), tex('bark_brown_02', .5), .01); bottle((-.66, 3.74, .125)); light((-1.8, 2.6, 1.6), (-.6, 3.7, .2), 9, .7, COOL); cam_(n, ((-.35, 2.95, .27), (-.64, 3.9, .2)), ((-.45, 3.1, .25), (-.64, 3.9, .2)), 42, 3, (-.66, 3.72, .18), hand=.003); return (5, 55), 'gloom'
def h10(n): road(25, ((-3.3, 12, 8), (3.4, 20, 186), (-3.2, 30, 30)), 2.6); herd(n, [('eleB', 1.0, 34, 0, 1.0, None), ('eleB', -2.6, 42, 0, 1.0, None)]); cam_(n, ((-1.5, -6, 13), (0, 40, 9)), ((-1.0, -2, 16), (0, 40, 10)), 26, None, (0, 30, 5)); return (30, 300), 'dawn'
def h11(n): fire_camp(n, 260, True, 47); family(n); cam_(n, ((.8, -3.6, 2.2), (-.1, 5.4, 1.5)), ((1.0, -5.2, 2.9), (-.1, 5.4, 1.9)), 28, None); return NIGHT
def arm(n, who='real_mom', side='Left', grow=(0, 1)):
    """his arm: red lines climb from the wrist to the elbow"""
    wood(random.Random(67), 2.2); e = man(who, (0, 4.0, 0), 8, 'q_Idle_Torch_Loop', 4, [0], h=1.68); a, _ = hand(e); w.S.frame_set(0); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); B = lambda b, t=0: a.matrix_world @ (a.pose.bones[side + b].tail if t else a.pose.bones[side + b].head)
    el, wr = B('ForeArm'), B('Hand'); ax_ = (el - wr).normalized(); dn = V((.35, -.1, 1)); dn = (dn - ax_ * dn.dot(ax_)).normalized(); C0 = (el + wr) / 2 + dn * .55; m = bpy.data.materials.new('inf'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.42, .012, .012, 1); b.inputs['Roughness'].default_value = .45; tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .62; L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0])
    ax = (el - wr); up = ax.normalized().cross((C0 - wr).normalized()).normalized(); R = random.Random(3)
    m2 = m.copy(); m2.node_tree.nodes['Mix Shader'].inputs[0].default_value = .10
    def line(*k): line_(*k); line_(*k, 3.2)
    def line_(u0, u1, off, amp, rad, ph, t0, t1, fat=0):
        P = []; rad *= (fat or .72)
        for i in range(41):
            u = u0 + (u1 - u0) * i / 40; c = wr + ax * u + up * (off(u) + amp * math.sin(u * 11 + ph) + amp * .35 * math.sin(u * 31 + ph * 2)); d = (c - C0).normalized(); ok, h_, nr, _, o, _ = w.S.ray_cast(dg, C0, d)
            if ok and (h_ - c).length < .12: P.append(h_ + nr * .0004)
        if len(P) < 4: return
        cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = rad; cu.bevel_resolution = 3; sp = cu.splines.new('NURBS'); sp.points.add(len(P) - 1); sp.use_endpoint_u = True
        for i, q in enumerate(P): sp.points[i].co = (*q, 1); sp.points[i].radius = 1.0 - .55 * i / len(P)
        o = bpy.data.objects.new('l', cu); w.S.collection.objects.link(o); cu.materials.append(m2 if fat else m); cu.bevel_factor_mapping_end = 'SPLINE'; cu.bevel_factor_end = 0; cu.keyframe_insert('bevel_factor_end', frame=int(n * t0)); cu.bevel_factor_end = 1; cu.keyframe_insert('bevel_factor_end', frame=int(n * t1))
    line(-.12, .98, lambda u: .002, .005, .0021, .4, .05, .85); line(.1, .9, lambda u: .006, .004, .0014, 2, .2, .9); line(.0, .7, lambda u: -.012, .004, .0015, 4, .12, .75); line(.3, .95, lambda u: -.004 - .014 * u, .003, .0011, 5, .35, .95); line(.25, .6, lambda u: .006 + .03 * (u - .25), .003, .001, 1, .3, .7)
    for o in e.children_recursive:
        if o.type == 'MESH':
            for q in o.material_slots:
                if any(x in (q.material.name + o.name).lower() for x in ('shirt', 'cloth', 'top', 'jean', 'pant', 'suit', 'shoe', 'casual')): q.material = flat((.035, .038, .036), .9)
    print('MATS', [(o.name, [q.material.name for q in o.material_slots]) for o in e.children_recursive if o.type == 'MESH'])
    light(tuple(C0 + V((-.8, -.3, .2))), tuple(wr), 9, .5, COOL); light(tuple(C0 + V((.9, .2, -.2))), tuple(wr), 4, .4, (1, .85, .7)); return wr, el, dn, up
def a8(n): wr, el, dn, up = arm(n); ax = el - wr; cam_(n, (tuple(wr + ax * .0 + dn * .36 - ax * .35), tuple(wr + ax * .18)), (tuple(wr + ax * .35 + dn * .42 - ax * .2), tuple(wr + ax * .62)), 42, 3.5, tuple(wr + ax * .45 + dn * .03), hand=.0015); return GREY
LEN = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'full_len.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'full_len.json')) else {}
ALL = [k for k in globals() if len(k) in (2, 3) and k[0] in 'abcdefgh' and k[1:].isdigit()]
for k in ALL: LEN.setdefault(k, 90)
if __name__ == '__main__':
    def wrap(f):
        def g(n): dk.S = st.S = globals()['S'] = w.S; return f(n)
        return g
    T = {k: wrap(globals()[k]) for k in ALL}; fm.LEN = LEN; fm.main(T)
