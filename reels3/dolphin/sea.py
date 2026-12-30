"""Underwater world for the dolphin film. Fog, caustics and surface are shader maths (no volumes): clean and fast in Cycles."""
import bpy, math, random
from mathutils import Vector, Matrix
SUN = Vector((-.35, .25, 1)).normalized()

class N:
    """tiny helper for node maths"""
    def __init__(s, nt): s.nt, s.n, s.l = nt, nt.nodes, nt.links
    def new(s, t, **k):
        x = s.n.new(t)
        for a, b in k.items(): setattr(x, a, b)
        return x
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.l.new(v, sock)
        elif v is not None: sock.default_value = v
    def m(s, op, a, b=None, c=None, clamp=False):
        x = s.new('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)): s.put(x.inputs[i], v)
        return x.outputs[0]
    def v(s, op, a, b=None, scale=None):
        x = s.new('ShaderNodeVectorMath', operation=op); s.put(x.inputs[0], a)
        if b is not None: s.put(x.inputs[1], b)
        if scale is not None: s.put(x.inputs['Scale'], scale)
        return x.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH') else x.outputs[0]
    def sep(s, a):
        x = s.new('ShaderNodeSeparateXYZ'); s.put(x.inputs[0], a); return x.outputs
    def rng(s, a, f0, f1, t0, t1, smooth=False):
        x = s.new('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR')
        for i, v in enumerate((a, f0, f1, t0, t1)): s.put(x.inputs[i], v)
        return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.new('ShaderNodeMix', data_type='RGBA', blend_type=mode); s.put(x.inputs[0], f)
        s.put(x.inputs[6], a); s.put(x.inputs[7], b); return x.outputs[2]
    def noise(s, vec, scale, detail=3, w=None):
        x = s.new('ShaderNodeTexNoise', noise_dimensions='4D' if w is not None else '3D')
        s.put(x.inputs['Vector'], vec); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail
        if w is not None: s.put(x.inputs['W'], w)
        return x.outputs[0]

def rgb(h, a=1):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x < .04045 else ((x+.055)/1.055)**2.4 for x in c) + (a,)

SANDK = 1   # darker sand for the thriller
UP = [1, 1, 0]   # surface: speed, small ripple size, softness (looking straight up needs slower, calmer, softer)
LOOKS = {  # deep = colour looking down/level, up = colour looking to the light, k = fog per metre, sun, amb, caustic
 'day':   dict(deep='084a66', mid='157f98', up='a8f0e2', k=.032, sun=4.0, amb=.6, ca=1.0, sunc=(1, .98, .92), sky=3.2),
 'green': dict(deep='2c6350', mid='5d9a76', up='d2efb0', k=.075, sun=3.4, amb=.95, ca=.7, sunc=(1, .95, .75), sky=2.6),
 'dawn':  dict(deep='173a5e', mid='3d6f91', up='ffc894', k=.060, sun=2.4, amb=.75, ca=.6, sunc=(1, .72, .45), sky=2.2),
 'night': dict(deep='06182f', mid='12395c', up='5f9ac4', k=.045, sun=1.9, amb=.55, ca=.45, sunc=(.55, .75, 1), sky=.9),
 'danger':dict(deep='0d3540', mid='235f66', up='93c4ab', k=.062, sun=2.8, amb=.6, ca=.55, sunc=(.9, 1, .85), sky=1.9),
 'dusk':  dict(deep='1f3a5c', mid='4b6a8c', up='ffb07a', k=.055, sun=2.6, amb=.75, ca=.6, sunc=(1, .66, .4), sky=2.2),
}

def fogcol(h, L, direction):
    """water colour for a view direction (vector pointing away from camera)"""
    z = h.sep(direction)[2]
    c = h.mix(h.rng(z, -.55, .10, 0, 1, True), rgb(L['deep']), rgb(L['mid']))
    s = h.v('DOT_PRODUCT', direction, tuple(SUN))
    g = h.m('POWER', h.m('MAXIMUM', s, 0), 5)
    return h.mix(h.m('MULTIPLY', g, .85, clamp=True), c, rgb(L['up']))

def group_fog(L):
    """node group: Shader in -> fogged Shader out"""
    g = bpy.data.node_groups.new('Fog', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    h = N(g); i = h.new('NodeGroupInput'); o = h.new('NodeGroupOutput')
    geo = h.new('ShaderNodeNewGeometry'); lp = h.new('ShaderNodeLightPath'); cam = h.new('ShaderNodeCameraData')
    away = h.v('SCALE', geo.outputs['Incoming'], scale=-1)
    f = h.m('SUBTRACT', 1, h.m('EXPONENT', h.m('MULTIPLY', cam.outputs['View Distance'], -L['k'])))
    f = h.m('MULTIPLY', f, lp.outputs['Is Camera Ray'])
    e = h.new('ShaderNodeEmission'); h.put(e.inputs[0], fogcol(h, L, away))
    mx = h.new('ShaderNodeMixShader'); h.put(mx.inputs[0], f); h.l.new(i.outputs[0], mx.inputs[1]); h.l.new(e.outputs[0], mx.inputs[2])
    h.l.new(mx.outputs[0], o.inputs[0]); return g

def group_caustic(L, t):
    """node group: -> light multiplier for the sun pattern at this world point"""
    g = bpy.data.node_groups.new('Caustic', 'ShaderNodeTree')
    g.interface.new_socket('Value', in_out='OUTPUT', socket_type='NodeSocketFloat')
    h = N(g); o = h.new('NodeGroupOutput'); geo = h.new('ShaderNodeNewGeometry')
    p = geo.outputs['Position']; x, y, z = h.sep(p)
    # slide along the sun ray to the surface so the pattern wraps bodies correctly
    q = h.v('ADD', p, h.v('SCALE', tuple(-SUN/SUN.z), scale=z))
    com = h.new('ShaderNodeCombineXYZ'); a = h.sep(q); h.put(com.inputs[0], a[0]); h.put(com.inputs[1], a[1])
    q = com.outputs[0]
    warp = h.new('ShaderNodeTexNoise', noise_dimensions='4D'); h.put(warp.inputs['Vector'], q); warp.inputs['Scale'].default_value = .9; warp.inputs['W'].default_value = t*.35
    q2 = h.v('ADD', q, h.v('SCALE', h.v('SUBTRACT', warp.outputs[1], (.5, .5, .5)), scale=.9))
    tot = None
    for sc, w, amp in ((.95, t*.55, 1), (1.7, 7+t*.7, .6)):
        vo = h.new('ShaderNodeTexVoronoi', voronoi_dimensions='4D', feature='DISTANCE_TO_EDGE')
        h.put(vo.inputs['Vector'], q2); vo.inputs['Scale'].default_value = sc; vo.inputs['W'].default_value = w
        c = h.m('MULTIPLY', h.m('POWER', h.m('SUBTRACT', 1, h.m('MULTIPLY', vo.outputs['Distance'], 5.5), clamp=True), 4), amp*3.4)
        tot = c if tot is None else h.m('ADD', tot, c)
    up = h.rng(h.v('DOT_PRODUCT', geo.outputs['Normal'], tuple(SUN)), -.05, .55, 0, 1, True)
    fade = h.rng(z, -14, -1, .35, 1)
    v = h.m('ADD', .62, h.m('MULTIPLY', h.m('MULTIPLY', tot, up), h.m('MULTIPLY', fade, L['ca'])))
    h.l.new(v, o.inputs[0]); return g

class Sea:
    def __init__(s, look='day', t=0, floor=-7, seed=1):
        s.L, s.t, s.floor = LOOKS[look], t, floor; s.rnd = random.Random(seed)
        s.fog, s.ca = group_fog(s.L), group_caustic(s.L, t); s.world(); s.sun(); 

    def wrap(s, mat):
        """put fog + caustics on any material"""
        h = N(mat.node_tree); out = next((n for n in h.n if n.type == 'OUTPUT_MATERIAL' and n.is_active_output), None)
        src = out.inputs[0].links[0].from_socket
        for b in [n for n in h.n if n.type == 'BSDF_PRINCIPLED']:
            i = b.inputs['Base Color']; ca = h.new('ShaderNodeGroup'); ca.node_tree = s.ca
            col = i.links[0].from_socket if i.links else tuple(i.default_value)
            h.put(i, h.mix(1.0, col, h.grey(ca.outputs[0]) if hasattr(h, 'grey') else ca.outputs[0], 'MULTIPLY'))
        f = h.new('ShaderNodeGroup'); f.node_tree = s.fog; h.l.new(src, f.inputs[0]); h.l.new(f.outputs[0], out.inputs[0])

    def world(s):
        w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; h = N(w.node_tree); h.n.clear()
        geo = h.new('ShaderNodeTexCoord'); d = h.v('NORMALIZE', geo.outputs['Generated']); lp = h.new('ShaderNodeLightPath')
        a = h.new('ShaderNodeBackground'); h.put(a.inputs[0], fogcol(h, s.L, d))
        b = h.new('ShaderNodeBackground'); z = h.sep(d)[2]   # soft light: bright from above, dim bounce from the sand
        h.put(b.inputs[0], h.mix(h.rng(z, -.4, .8, 0, 1, True), rgb(s.L['mid']), rgb(s.L['up']))); h.put(b.inputs[1], h.m('MULTIPLY', h.rng(z, -.6, .9, .16, 1.5, True), s.L['amb']))
        mx = h.new('ShaderNodeMixShader'); o = h.new('ShaderNodeOutputWorld')
        h.put(mx.inputs[0], lp.outputs['Is Camera Ray']); h.l.new(b.outputs[0], mx.inputs[1]); h.l.new(a.outputs[0], mx.inputs[2]); h.l.new(mx.outputs[0], o.inputs[0])

    def sun(s):
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = s.L['sun']; l.color = s.L['sunc']; l.angle = .12
        o = bpy.data.objects.new('sun', l); bpy.context.collection.objects.link(o); o.rotation_euler = SUN.to_track_quat('Z', 'Y').to_euler()

    def surface(s, z=0):
        """the water surface seen from below: bright window overhead, mirror of the deep around it, rippled"""
        bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, z)); o = bpy.context.object; o.name = 'surface'
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        m = bpy.data.materials.new('surface'); m.use_nodes = True; h = N(m.node_tree); h.n.clear()
        geo = h.new('ShaderNodeNewGeometry'); p = geo.outputs['Position']; away = h.v('SCALE', geo.outputs['Incoming'], scale=-1)
        hgt = h.m('ADD', h.m('MULTIPLY', h.noise(p, .35, 2, s.t*.25*UP[0]), 1.5), h.m('ADD', h.m('MULTIPLY', h.noise(p, 1.5, 3, s.t*.6*UP[0]), .42*UP[1]), h.m('MULTIPLY', h.noise(p, 5.5, 2, s.t*1.1*UP[0]), .07*UP[1])))
        bu = h.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = 1; bu.inputs['Distance'].default_value = .75; h.put(bu.inputs['Height'], hgt)
        c = h.m('ABSOLUTE', h.v('DOT_PRODUCT', bu.outputs[0], away))
        win = h.rng(c, .50-UP[2], .80+UP[2], 0, 1, True)
        spark = h.m('POWER', h.m('MAXIMUM', h.v('DOT_PRODUCT', h.v('NORMALIZE', h.v('ADD', away, h.v('SCALE', bu.outputs[0], scale=.55))), tuple(SUN)), 0), 26)
        mir = h.mix(h.rng(c, .1, .6, 0, 1), rgb(s.L['mid']), rgb(s.L['deep']))
        col = h.mix(win, mir, h.mix(.30, rgb(s.L['up']), (1, 1, 1, 1)))
        e = h.new('ShaderNodeEmission'); h.put(e.inputs[0], col); h.put(e.inputs[1], h.m('ADD', h.m('ADD', .95, h.m('MULTIPLY', win, s.L['sky']*.22)), h.m('MULTIPLY', spark, s.L['sky']*1.6)))
        o2 = h.new('ShaderNodeOutputMaterial'); f = h.new('ShaderNodeGroup'); f.node_tree = s.fog
        h.l.new(e.outputs[0], f.inputs[0]); h.l.new(f.outputs[0], o2.inputs[0]); o.data.materials.append(m)

    def seabed(s, size=90, res=360):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=res, y_subdivisions=res, size=size, location=(0, 0, s.floor)); o = bpy.context.object; o.name = 'sand'
        from mathutils import noise
        C = bpy.context.scene.camera.location; f = lambda a: a*(.22+.78*(2*a/size)**2)   # fine cells near the camera
        for v in o.data.vertices: v.co.x, v.co.y = f(v.co.x)+C.x, f(v.co.y)+C.y; v.co.z = s.hgt(v.co.x, v.co.y)
        for p in o.data.polygons: p.use_smooth = True
        m = bpy.data.materials.new('sand'); m.use_nodes = True; h = N(m.node_tree); b = h.n['Principled BSDF']
        p = h.new('ShaderNodeNewGeometry').outputs['Position']
        n1, n2 = h.noise(p, .22, 4), h.noise(p, 14, 4)
        col = h.mix(h.rng(n1, .38, .66, 0, 1, True), rgb('c4bb9c'), rgb('8b8868')); col = h.mix(h.rng(n2, .3, .75, 0, .45), col, rgb('6f6748')); col = h.mix(1.0, col, (SANDK, SANDK, SANDK*1.06, 1), 'MULTIPLY')
        h.put(b.inputs['Base Color'], col); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .1
        wv = h.new('ShaderNodeTexWave', wave_type='BANDS'); h.put(wv.inputs['Vector'], h.v('ADD', p, h.v('SCALE', h.new('ShaderNodeTexNoise').outputs[1], scale=0))); wv.inputs['Scale'].default_value = .8; wv.inputs['Distortion'].default_value = 5; wv.inputs['Detail'].default_value = 2; wv.inputs['Detail Scale'].default_value = .7
        bu = h.new('ShaderNodeBump'); bu.inputs['Distance'].default_value = .06; bu.inputs['Strength'].default_value = .45; h.put(bu.inputs['Height'], h.m('ADD', wv.outputs[1], h.m('MULTIPLY', n2, .5))); h.put(b.inputs['Normal'], bu.outputs[0])
        s.wrap(m); o.data.materials.append(m); return o

    def hgt(s, x, y):
        from mathutils import noise
        return noise.noise((x*.07, y*.07, 3))*1.1 + noise.noise((x*.3, y*.3, 9))*.18

    def grass(s, cen, r=5, n=260, clear=None):
        """seagrass meadow: curved blades leaning with the current"""
        m = bpy.data.materials.new('grass'); m.use_nodes = True; h = N(m.node_tree); p = h.n['Principled BSDF']; oi = h.new('ShaderNodeObjectInfo'); v = h.sep(h.new('ShaderNodeTexCoord').outputs['UV'])[1]
        h.put(p.inputs['Base Color'], h.mix(v, h.mix(oi.outputs['Random'], rgb('2d4a1c'), rgb('46602a')), h.mix(oi.outputs['Random'], rgb('6f8f3a'), rgb('9a9a4e')))); p.inputs['Roughness'].default_value = .5; p.inputs['Transmission Weight'].default_value = 0; s.wrap(m)
        T = []
        for k in range(10):
            V, F, U = [], [], []
            for b in range(16):
                x0, y0 = s.rnd.gauss(0, .13), s.rnd.gauss(0, .13); H = s.rnd.uniform(.25, .62); a = s.rnd.uniform(0, 6.28); w = s.rnd.uniform(.004, .008); ln = s.rnd.uniform(.1, .5)
                for i in range(8):
                    q = i/7; sway = ln*H*q*q + .05*q*math.sin(s.t*1.1+x0*9+q*2+k); px, py, pz = x0+sway*1.0+math.cos(a)*.08*q*q, y0+sway*.25+math.sin(a)*.08*q*q, H*q*(1-.15*q)
                    ww = w*(1-.6*q**3); V += [(px-math.sin(a)*ww, py+math.cos(a)*ww, pz), (px+math.sin(a)*ww, py-math.cos(a)*ww, pz)]; U += [(0, q), (1, q)]
                    if i: j = len(V)-4; F.append((j, j+1, j+3, j+2))
            me = bpy.data.meshes.new('tuft'); me.from_pydata(V, [], F); uv = me.uv_layers.new()
            for l in me.loops: uv.data[l.index].uv = U[l.vertex_index]
            me.materials.append(m); T.append(me)
        for i in range(n):
            a, q = s.rnd.uniform(0, 6.28), r*math.sqrt(s.rnd.random()); x, y = cen[0]+q*math.cos(a), cen[1]+q*math.sin(a)
            if math.sin(x*.9+3)*math.cos(y*.7)+s.rnd.uniform(-.5, .5) < -.25: continue
            o = bpy.data.objects.new('tuft', s.rnd.choice(T)); o.location = (x, y, s.floor+s.hgt(x, y)-.02); k = s.rnd.uniform(.7, 1.3); o.scale = (k, k, k); o.rotation_euler = (0, 0, s.rnd.uniform(-.5, .5)); bpy.context.collection.objects.link(o)

    def rays(s, cen, n=16, spread=9, strength=.045):
        """light shafts: soft tall sheets along the sun direction, facing the camera"""
        cam = bpy.context.scene.camera.matrix_world.translation
        m = bpy.data.materials.new('ray'); m.use_nodes = True; h = N(m.node_tree); h.n.clear(); tc = h.new('ShaderNodeTexCoord'); u, v, _ = h.sep(tc.outputs['UV'])
        oi = h.new('ShaderNodeObjectInfo'); edge = h.m('MULTIPLY', h.rng(u, 0, .5, 0, 1, True), h.rng(u, .5, 1, 1, 0, True)); ver = h.m('MULTIPLY', h.rng(v, 0, .6, 0, 1, True), h.rng(v, .55, 1, 1, 0, True))
        com = h.new('ShaderNodeCombineXYZ'); h.put(com.inputs[0], u); h.put(com.inputs[1], h.m('MULTIPLY', oi.outputs['Random'], 90))
        st = h.rng(h.noise(com.outputs[0], 7, 2, s.t*.3), .35, .7, 0, 1, True)
        e = h.new('ShaderNodeEmission'); e.inputs[0].default_value = rgb(s.L['up']); h.put(e.inputs[1], h.m('MULTIPLY', h.m('MULTIPLY', h.m('MULTIPLY', edge, ver), st), strength*s.L['sky']))
        tr = h.new('ShaderNodeBsdfTransparent'); ad = h.new('ShaderNodeAddShader'); o2 = h.new('ShaderNodeOutputMaterial'); h.l.new(e.outputs[0], ad.inputs[0]); h.l.new(tr.outputs[0], ad.inputs[1]); h.l.new(ad.outputs[0], o2.inputs[0])
        for i in range(n):
            c = Vector(cen) + Vector((s.rnd.uniform(-spread, spread), s.rnd.uniform(-spread, spread), 0)); w = s.rnd.uniform(.7, 2.6); H = 13
            axis = SUN; side = axis.cross((cam - c)).normalized(); a = Vector((c.x, c.y, 0)); top = a + axis*0; bot = a - axis*H
            me = bpy.data.meshes.new('ray'); me.from_pydata([bot-side*w, bot+side*w, top+side*w*.55, top-side*w*.55], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
            for k, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[k].uv = q
            me.materials.append(m); o = bpy.data.objects.new('ray', me); bpy.context.collection.objects.link(o); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False

    def snow(s, n=500, size=.0035):
        """floating specks between the camera and the subject"""
        sc = bpy.context.scene; M = sc.camera.matrix_world; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); b = bpy.context.object; b.hide_render = True; b.hide_set(True)
        m = bpy.data.materials.new('snow'); m.use_nodes = True; h = N(m.node_tree); p = h.n['Principled BSDF']; p.inputs['Base Color'].default_value = (.9, .95, .85, 1); p.inputs['Emission Color'].default_value = rgb(s.L['up']); p.inputs['Emission Strength'].default_value = .35; s.wrap(m); b.data.materials.append(m)
        for i in range(n):
            d = s.rnd.uniform(1.4, 9); q = M @ Vector((s.rnd.uniform(-.6, .6)*d, s.rnd.uniform(-.35, .35)*d, -d))
            if q.z > -.05: continue
            o = bpy.data.objects.new('sn', b.data); o.location = q + Vector((math.sin(s.t*.3+i), math.cos(s.t*.25+i*2), math.sin(s.t*.2+i*3)))*.05; r = size*s.rnd.uniform(.3, 1.2); o.scale = (r, r, r); o.visible_shadow = False; bpy.context.collection.objects.link(o)
