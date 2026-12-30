import bpy, sys, time, math, random
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
import sea, animals
V = Vector
def start(look, t, cam, aim, lens=35, res=(960, 540), spp=24, fstop=None, focus=None, exp=0, surf=True, bed=True, **k):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = res
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = exp; sc.cycles.max_bounces = 3; sc.cycles.transparent_max_bounces = 24
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.lens = lens; c.data.clip_start = .02; c.data.clip_end = 2000
    c.location = cam; c.rotation_euler = (V(aim)-V(cam)).to_track_quat('-Z', 'Y').to_euler()
    if fstop: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop; c.data.dof.focus_distance = focus
    bpy.context.view_layer.update(); S = sea.Sea(look, t=t, **k); 
    if surf: S.surface()
    if bed: S.seabed()
    return S
def D(S, loc, dirn, ph=0, scale=1, roll=0, extra=None, amp=1.4, **k):
    d = animals.Dolphin(S, **k); d.pose(ph, amp, extra); return d.place(loc, dirn, roll, scale)

def s1():   # half asleep: side on, close, her open eye towards us, calf pressed beside her
    S = start('night', 2, (3.1, -1.5, -1.75), (0, -.25, -1.38), 38, exp=.6); D(S, (0, 0, -1.3), (.12, -1, .05), .1, amp=.5); D(S, (.52, .05, -1.62), (.12, -1, .05), .5, .5, amp=.6, calf=True); S.rays((0, 2, 0), 12, 8, .03); S.snow(260, .0022)
def s2():   # her open eye
    S = start('night', 2, (.95, -1.55, -1.40), (.08, -.93, -1.42), 60, exp=.7, fstop=2.2, focus=.98); D(S, (0, 0, -1.3), (.0, -1, .02), .1, amp=.5); S.snow(160, .0014)
def s3():   # the free ride: calf tucked beside mum's fin, sunlit
    S = start('day', 5, (3.5, -2.0, -2.75), (.15, -.1, -2.15), 40); D(S, (0, 0, -2.05), (.25, -1, .06), .3); D(S, (.50, .10, -2.32), (.25, -1, .06), .7, .5, calf=True); S.rays((0, 3, 0), 16, 9, .035); S.snow(260, .0022)
def s5():   # hunting: mullet runs over the grass, she is right behind
    S = start('green', 4, (2.0, -2.7, -3.05), (.2, -.75, -2.98), 30, floor=-4.0); D(S, (.1, .75, -2.95), (.28, -1, -.05), .2, extra={'jaw': (-9, 0, 0)}); F(S, 9, (.35, -1.75, -3.1), (.3, -1, .1), .55); S.grass((0, 0, 0), 7, 1300); S.rays((0, 3, 0), 10, 7, .02); S.snow(420, .0022)
def s6():   # play: a blade of seagrass on his nose
    S = start('day', 8, (1.15, -1.35, -2.62), (.05, -.30, -2.50), 38, floor=-3.6); d = D(S, (0, 0, -2.45), (.42, -1, .12), .4, .5, roll=8, calf=True); blade(S, d.root.matrix_world @ V((0, -1.19, -.135))); S.grass((-1, 2, 0), 7, 1300); S.rays((0, 3, 0), 12, 7, .035); S.snow(260, .0018)
def s7():   # the shape: the calf small in front, the tiger shark coming out of the haze
    S = start('danger', 3, (1.5, 2.3, -2.55), (-.15, -1.4, -2.5), 34); D(S, (1.05, .1, -2.85), (-.35, -1, .02), .4, .5, calf=True)
    t = animals.Tiger(S, 4.0); t.pose(.3); t.place((-1.35, -2.3, -2.2), (1, .62, -.04)); S.rays((0, -3, 0), 12, 9, .02); S.snow(380, .0022)
def s8():   # the wall
    S = start('danger', 3, (1.9, -3.9, -2.75), (.0, 0, -2.42), 32)
    for i, (x, y, z) in enumerate(((-1.75, .35, -2.15), (-.55, 0, -2.75), (.45, .1, -2.05), (1.55, .3, -2.7))): D(S, (x, y, z), (.12, -1, 0), .2*i, tone=1.05-.08*i)
    S.rays((0, 3, 0), 14, 9, .025); S.snow(300, .0022)
def s9():   # the scar
    S = start('danger', 3, (2.5, .75, -1.95), (.1, .30, -2.2), 45); D(S, (0, 0, -2.2), (.05, -1, 0), .6, scar=True); S.snow(200, .002)
def F(S, n, cen, dirn, sp):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=animals.A+'mullet.glb'); new = [o for o in bpy.data.objects if o not in old]; ms = [o for o in new if o.type == 'MESH' and not o.name.startswith('Ico')]
    bpy.context.view_layer.update(); src = max(ms, key=lambda o: len(o.data.vertices)); M = src.matrix_world.copy(); P = [M @ v.co for v in src.data.vertices]; lo = V([min(p[i] for p in P) for i in range(3)]); hi = V([max(p[i] for p in P) for i in range(3)]); d = hi-lo; print('MULLET', [round(x, 3) for x in d])
    for o in new: o.hide_render = True
    import numpy as np
    me = src.data; ax = list(d).index(max(d)); L = max(d); c = (lo+hi)/2; r = random.Random(4)
    im = next(n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE'); m = bpy.data.materials.new('mullet'); m.use_nodes = True; nt = m.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; pb = nt.nodes['Principled BSDF']; nt.links.new(tx.outputs[0], pb.inputs['Base Color']); pb.inputs['Roughness'].default_value = .3; pb.inputs['Metallic'].default_value = .25; S.wrap(m); me.materials.clear(); me.materials.append(m)
    q0 = V((1, 0, 0) if ax == 0 else (0, 1, 0) if ax == 1 else (0, 0, 1)).rotation_difference(V((1, 0, 0)))
    for i in range(n):
        k = .36*r.uniform(.8, 1.15)/L; o = bpy.data.objects.new('mul', me); bpy.context.collection.objects.link(o)
        dd = (V(dirn)+V([r.uniform(-.22, .22) for _ in range(3)])).normalized(); loc = V(cen)+V((r.uniform(-1, 1)*sp, r.uniform(-1, 1)*sp, r.uniform(-.6, .6)*sp))
        from mathutils import Matrix
        o.matrix_world = Matrix.Translation(loc) @ dd.to_track_quat(FISH[0], FISH[1]).to_matrix().to_4x4() @ Matrix.Scale(k, 4) @ Matrix.Translation(-c) @ M
FISH = ('-X', 'Z')
def blade(S, p):
    import math
    Vv, Fc = [], []; n = 26
    for i in range(n):
        q = i/(n-1)-.5; c = V((q*.05+.05*q*q, q*.40*(1.25 if q > 0 else .8), -abs(q)**1.7*(.42 if q > 0 else .62)+.012+.02*math.sin(q*9)*abs(q))); w = .0085*(1-abs(q)*1.2); Vv += [c+V((w, 0, .002)), c-V((w, 0, 0))]
        if i: j = len(Vv)-4; Fc.append((j, j+1, j+3, j+2))
    me = bpy.data.meshes.new('blade'); me.from_pydata([tuple(v) for v in Vv], [], Fc); o = bpy.data.objects.new('blade', me); bpy.context.collection.objects.link(o); o.location = p; o.rotation_euler = (0, 0, 1.95)
    m = bpy.data.materials.new('bl'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = sea.rgb('4f7a22'); S.wrap(m); me.materials.append(m); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .002
if __name__ == '__main__':
    n = sys.argv[1]; P = len(sys.argv) > 2; t = time.time(); globals()[n](); sc = bpy.context.scene; sc.render.filepath = os.environ.get('OUT', '/tmp/s')+f'/{n}.png'; t1 = time.time(); sc.render.resolution_percentage = 200 if P else 60; sc.cycles.samples = 20 if P else 10; bpy.ops.render.render(write_still=True); print('TIME build', round(t1-t), 'render', round(time.time()-t1))
