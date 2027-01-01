"""3D shot: alone at night in a pine forest, looking for one small numbered post. OUT PART FRAMES N  or  OUT pc spp frames f,f"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3d import *
S = start(); R = np.random.RandomState(11); FOG = (.022, .062, .115); K = .042
bark = mat('bark', (.012, .010, .008), (.10, .075, .055), 9, (1, 1, .22), .95, 1, .06, FOG, K); ground = mat('ground', (.014, .011, .007), (.12, .075, .04), 7, (1, 1, 1), .95, 1, .08, FOG, K); leaf = mat('leaf', (.01, .022, .01), (.03, .06, .03), 3, fog=FOG, k=K)
n = 130; X = np.linspace(-32, 32, n); Y = np.linspace(-4, 62, n); H = lambda x, y: .35 * math.sin(x * .31 + 1) * math.cos(y * .23) + .10 * math.sin(x * 1.7 + y) + .012 * (abs(x) ** 1.7)
mesh(S, 'g', [(x, y, H(x, y)) for y in Y for x in X], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], ground)
T = []
while len(T) < 230:
    x, y = R.uniform(-26, 26), R.uniform(1.5, 60)
    if abs(x - .9 * math.sin(y * .16)) < 1.15 or any((x - a) ** 2 + (y - b) ** 2 < 2.2 for a, b in T) or (y > 20 and abs(x - 1.6) < 1.1 and y < 24): continue
    T.append((x, y))
v, f = [], []
def put(P, r, k=12):
    a, b = tube(P, r, k); o = len(v); v.extend(a); f.extend([tuple(i + o for i in q) for q in b])
for x, y in T:
    r = R.uniform(.11, .27); z = H(x, y); lx, ly = R.normal(0, .25, 2); hh = 17; P = [(x + lx * (q / hh) ** 1.5 + .05 * math.sin(q), y + ly * (q / hh) ** 1.5, z - .3 + q) for q in np.linspace(0, hh, 12)]; put(P, [r * (1.55 if i == 0 else 1.12 if i == 1 else 1 - .045 * i) for i in range(12)])
    for _ in range(R.randint(2, 7)):                     # dead twigs
        q = R.uniform(1.6, 9); a = R.uniform(0, 6.28); l = R.uniform(.5, 1.9); p0 = V((x, y, z + q)); d = V((math.cos(a), math.sin(a), R.uniform(-.25, .35))); put([p0 + d * l * s + V((0, 0, -.12 * s * s + .05 * math.sin(s * 9))) for s in (0, .35, .7, 1)], [.026, .019, .012, .004], 5)
mesh(S, 't', v, f, bark)
# ferns and grass close to the ground, needles high above
b = bpy.data.meshes.new('fern'); q, w = [], []
for i in range(16):
    a = R.uniform(0, 6.28); l = R.uniform(.25, .6)
    for s in range(5): u = s / 4; c = (math.cos(a) * l * u, math.sin(a) * l * u, l * .9 * math.sin(u * 2.2)); wd = .028 * (1 - u) + .002; q += [(c[0] - math.sin(a) * wd, c[1] + math.cos(a) * wd, c[2]), (c[0] + math.sin(a) * wd, c[1] - math.cos(a) * wd, c[2])]
    o = len(q) - 10; w += [(o + 2 * s, o + 2 * s + 1, o + 2 * s + 3, o + 2 * s + 2) for s in range(4)]
b.from_pydata(q, [], w); b.materials.append(leaf)
for i in range(520):
    x, y = R.uniform(-13, 13), R.uniform(0, 34)
    if abs(x - .9 * math.sin(y * .16)) < .45: continue
    o = bpy.data.objects.new('fern', b); S.collection.objects.link(o); o.location = (x, y, H(x, y) - .03); o.rotation_euler = (0, 0, R.uniform(0, 6)); o.scale = [R.uniform(.35, .8)] * 3
# the post: a short stake with an orange and white plate
white = mat('w', (.75, .75, .72), (.95, .95, .9), 30, bump=.1, rough=.5, fog=FOG, k=K * .6); org = mat('o', (.9, .17, .01), (1, .25, .02), 30, bump=.1, rough=.5, fog=FOG, k=K * .6); ink = mat('i', (.01,) * 3, (.01,) * 3, 1, bump=0, fog=FOG, k=K * .6)
PX, PY = 1.6, 22.; PZ = H(PX, PY)
def box(c, s, m): x, y, z = s; v = [(c[0] + a * x, c[1] + b * y, c[2] + d * z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]; return mesh(S, 'b', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False)
box((PX, PY, PZ + .6), (.045, .045, .75), white); box((PX, PY - .06, PZ + 1.25), (.27, .012, .27), white)
mesh(S, 'tri', [(PX - .27, PY - .076, PZ + .98), (PX + .27, PY - .076, PZ + .98), (PX + .27, PY - .076, PZ + 1.52)], [(0, 1, 2)], org, False)
t = bpy.data.curves.new('n', 'FONT'); t.body = '27'; t.font = bpy.data.fonts.load(os.path.dirname(os.path.abspath(__file__)) + '/assets/Inter-Black.ttf'); t.size = .30; t.align_x = 'CENTER'; t.align_y = 'CENTER'; t.extrude = .004; t.materials.append(ink); o = bpy.data.objects.new('n', t); S.collection.objects.link(o); o.location = (PX, PY - .086, PZ + 1.25); o.rotation_euler = (math.pi / 2, 0, 0)
light(S, 'SUN', (-9, 40, 24), (0, 8, 0), 5.5, (.50, .74, 1)); light(S, 'SUN', (10, -10, 20), (0, 10, 0), .32, (.45, .65, 1)); SP = light(S, 'SPOT', (-3, 14, 7), (PX, PY, PZ + 1.2), 420, (.75, .88, 1), .30)
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (*FOG, 1); W.node_tree.nodes['Background'].inputs[1].default_value = 1
C = cam(S, 30)
def pose(i, n):
    u = i / max(1, n - 1); s = i / 30; y = -1.5 + 15.5 * (.25 * u + .75 * ease(u)); x = .9 * math.sin(y * .16); z = H(x, y) + 1.62 + .035 * abs(math.sin(s * 5.2)); g = ease((u - .35) / .45); sw = .5 * math.sin(s * 1.5) * (1 - g); a = V((x + sw * 2.2 + .9 * math.cos(y * .16) * .8, y + 6, z - .15)).lerp(V((PX, PY, PZ + 1.27)), g); look(C, (x + .02 * math.sin(s * 2.6), y, z), a, .012 * math.sin(s * 2.6))
run(S, pose, 26, .55, 'AgX - High Contrast')
