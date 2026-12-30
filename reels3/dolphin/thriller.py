"""the dark film.  python thriller.py SHOT out.png [percent] [spp]"""
import bpy, sys, os, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix
import sea, animals, still, film
V = Vector; lerp, ease = film.lerp, film.ease
sea.LOOKS['abyss'] = dict(deep='01080b', mid='07232a', up='8fc0b4', k=.105, sun=5.5, amb=.13, ca=.45, sunc=(.85, 1, .93), sky=2.4)
sea.LOOKS['blood'] = dict(deep='0a0808', mid='1d2a28', up='b9b49a', k=.13, sun=5.0, amb=.22, ca=.6, sunc=(1, .95, .82), sky=2.2)
animals.Dolphin.rake = 1
def light(loc, aim, e, size, col):
    l = bpy.data.lights.new('rim', 'AREA'); l.energy = e; l.size = size; l.color = col; o = bpy.data.objects.new('rim', l); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(aim)-V(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
def smoke(loc, size, col, dens, seed=0, stretch=(1, 1), rough=.6, glow=1.0):
    """a cloud in the water (blood, silt): soft noisy card that faces the camera, several stacked give depth"""
    cam = bpy.context.scene.camera
    for i in range(3):
        bpy.ops.mesh.primitive_plane_add(size=2); o = bpy.context.object; d = (cam.location-V(loc)).normalized(); o.location = V(loc)+d*(i-1)*size*.22; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.scale = (size*stretch[0], size*stretch[1], 1); o.visible_shadow = False
        m = bpy.data.materials.new('smoke'); m.use_nodes = True; h = sea.N(m.node_tree); h.n.clear(); g = h.new('ShaderNodeTexCoord').outputs['Object']; r = h.v('LENGTH', g) if False else None
        x, y, z = h.sep(g); r = h.m('SQRT', h.m('ADD', h.m('MULTIPLY', x, x), h.m('MULTIPLY', y, y)))
        w = h.new('ShaderNodeTexNoise', noise_dimensions='4D'); h.put(w.inputs['Vector'], g); w.inputs['W'].default_value = seed+i*3.7; w.inputs['Scale'].default_value = 1.7; w.inputs['Detail'].default_value = 7; w.inputs['Roughness'].default_value = rough; w.inputs['Distortion'].default_value = 1.4
        a = h.m('MULTIPLY', h.rng(w.outputs[0], .42, .72, 0, 1, True), h.rng(r, .15, .98, 1, 0, True)); a = h.m('MULTIPLY', h.m('POWER', a, 1.3), dens)
        t = h.new('ShaderNodeBsdfTransparent'); e = h.new('ShaderNodeEmission'); e.inputs[0].default_value = sea.rgb(col); e.inputs[1].default_value = glow; mx = h.new('ShaderNodeMixShader'); h.put(mx.inputs[0], h.m('MINIMUM', a, .97)); h.l.new(t.outputs[0], mx.inputs[1]); h.l.new(e.outputs[0], mx.inputs[2]); ou = h.new('ShaderNodeOutputMaterial'); h.l.new(mx.outputs[0], ou.inputs[0]); o.data.materials.append(m)
def bubbles(S, c, n, spread, rmax, seed=1, up=1.0):
    r = random.Random(seed); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1); b = bpy.context.object; b.hide_render = True
    for p in b.data.polygons: p.use_smooth = True
    m = bpy.data.materials.new('bub'); m.use_nodes = True; h = sea.N(m.node_tree); h.n.clear(); lw = h.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; t = h.new('ShaderNodeBsdfTransparent'); gl = h.new('ShaderNodeEmission'); gl.inputs[0].default_value = sea.rgb(S.L['up']); gl.inputs[1].default_value = .75
    mx = h.new('ShaderNodeMixShader'); h.put(mx.inputs[0], h.rng(lw.outputs['Facing'], .2, 1, .06, .55, True)); h.l.new(t.outputs[0], mx.inputs[1]); h.l.new(gl.outputs[0], mx.inputs[2]); ou = h.new('ShaderNodeOutputMaterial'); h.l.new(mx.outputs[0], ou.inputs[0]); b.data.materials.append(m)
    for i in range(n):
        q = V([r.gauss(0, 1)*spread for _ in range(3)]); q.z = q.z*.8+abs(q.z)*up; k = rmax*r.random()**3+.0025; o = bpy.data.objects.new('b', b.data); o.location = V(c)+q; o.scale = (k*r.uniform(.8, 1.3), k*r.uniform(.8, 1.2), k*r.uniform(.6, 1)); o.visible_shadow = False; bpy.context.collection.objects.link(o)
def shark(S, loc, dirn, ph, amp=1.2, jaw=0, roll=0, L=4.2, bend=0, scale=1):
    t = animals.Tiger(S, L); t.pose(ph, amp, {'ORG-mouth': (-jaw, 0, 0), 'spine02': (0, 0, bend), 'spine03': (0, 0, bend)} if jaw or bend else None); t.place(loc, dirn, roll, scale); return t
def k1():   # it comes out of the black, straight at us
    S = still.start('abyss', 3, (.55, 2.75, -2.95), (-.02, 0, -2.72), 30, res=(1920, 1080), floor=-5.5, exp=.35); shark(S, (-.1, -.9, -2.7), (.16, 1, -.10), .3, 1.4, float(os.environ.get('JAW', 27)))
    light((-2.6, -1.8, -1.0), (0, .6, -2.7), 260, 1.4, (.62, .95, .9)); light((3.0, -.5, -1.2), (0, .9, -2.6), 60, 1.2, (.6, .85, 1)); S.rays((0, -3, 0), 16, 8, .05); film.snow(S, 1500, .003); smoke((1.3, 1.4, -3.4), .9, '4a0a08', .55, 2)
def k2():   # her face: every scar is a fight she survived. behind her, the shape
    S = still.start('abyss', 5, (1.55, -2.0, -2.12), (.15, -.92, -2.13), 46, res=(1920, 1080), floor=-5.5, exp=.45, fstop=2.0, focus=1.62); d = still.D(S, (0, 0, -2.0), (.10, -1, -.03), .1, amp=.5, scar=True, extra={'jaw': (-3, 0, 0)}, tone=.85)
    shark(S, (-3.4, .9, -1.75), (.55, -.6, -.05), .2, 1.3); light((-1.6, -2.6, -.9), (.1, -.9, -2.1), 200, .6, (.65, .95, .9)); light((.6, 1.6, -.6), (.1, -.7, -1.9), 90, .7, (.75, .95, 1)); S.rays((0, 1, 0), 14, 7, .05); film.snow(S, 1500, .0028); smoke((-.6, .1, -2.5), .8, '3c0706', .5, 5)
def k3():   # she hits it under the gills with everything she has
    S = still.start('abyss', 7, (3.7, -3.4, -2.95), (-.05, -.5, -2.42), 34, res=(1920, 1080), floor=-4.6, exp=.4)
    shark(S, (-.35, .15, -1.95), (.45, -1, .10), .55, 1.6, 24, roll=-14, bend=7); still.D(S, (.42, -.15, -3.22), (-.36, -.62, .62), .65, amp=1.7, scar=True, tone=.9, roll=10)
    light((-2.4, -2.2, -.7), (0, -.5, -2.5), 260, 1.2, (.65, .95, .9)); light((1.2, 2.2, -.8), (.1, 0, -2.8), 150, 1.0, (.75, .95, 1)); S.rays((0, 0, 0), 16, 7, .05); film.snow(S, 1600, .003); bubbles(S, (.0, -.75, -2.65), 1500, .34, .016); smoke((.05, -.8, -2.55), .85, '5a0b08', .8, 3); smoke((.8, .9, -4.3), 1.5, '3d4a3c', .7, 8, (1.6, .6))
def grade(p, out, seed=1):
    """film finish: deep blacks, cold shadows, vignette, grain, 2.39 frame"""
    import numpy as np; from PIL import Image, ImageFilter
    im = Image.open(p).convert('RGB'); W, H = im.size; a = np.asarray(im, float)/255; bl = np.asarray(im.filter(ImageFilter.GaussianBlur(W/70)), float)/255; a = 1-(1-a)*(1-np.clip(bl-.45, 0, 1)*.55); l = a.mean(2, keepdims=True)
    a = l+(a-l)*.82; a = np.clip((a-.035)/.93, 0, 1); a = a**1.12; a = a*(1.18-.18*a); sh = np.clip(1-l*3, 0, 1); a += sh*np.array([-.006, .004, .008]); y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x/W-.5)*1.05)**2+((y/H-.5)*.9)**2); a *= (1-np.clip(r-.28, 0, 1)*1.25)[..., None]
    a += np.random.default_rng(seed).normal(0, .013, (H, W, 1))*(1-.5*l); b = int((H-W/2.39)/2); a[:b] = 0; a[H-b:] = 0; Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).save(out, quality=95)
if __name__ == '__main__':
    n, out = sys.argv[1:3]; globals()[n](); sc = bpy.context.scene; sc.render.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 40; sc.cycles.samples = int(sys.argv[4]) if len(sys.argv) > 4 else 8; sc.render.filepath = '/tmp/raw_'+n+'.png'; bpy.ops.render.render(write_still=True); grade('/tmp/raw_'+n+'.png', out); print('done')
