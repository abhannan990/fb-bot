"""Realism test reel: "How A Cochlear Implant Lets Deaf People Hear" (~25 s, vertical, narrator). Zack D-style STUDIO look:
plain blue gradient backdrop, soft key/rim light, one realistic man in close-ups (skin pores, wet eyes, shallow depth of
field), X-ray cut-aways and glowing graphics. This file starts with the realism probe shots (face, macro, wide)."""
import bpy, math, random
from mathutils import Vector
from story4 import kit as K
from witness import crew

ACTOR = 'man_heavy'          # bald middle-aged man in the main cast
HIPS = (0.0, 0.0, 0.55)      # seated on an invisible stool, facing -Y (towards the camera side)
FACE = -math.pi / 2


# ------------------------------------------------------------------ studio
def studio(top=(0.10, 0.42, 0.62), bottom=(0.02, 0.10, 0.18)):
    """seamless blue backdrop (curved cove) + soft key, fill and rim: the face is the only thing to look at"""
    w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (*bottom, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.4
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0)); fl = bpy.context.object; fl.name = 'floor'
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 2.6, 0), rotation=(math.pi / 2, 0, 0)); bd = bpy.context.object; bd.name = 'backdrop'
    m = bpy.data.materials.new('studio'); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = 3.5
    nt.links.new(tc.outputs['Position'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = (*top, 1)
    nt.links.new(ramp.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.9
    bd.data.materials.append(m); fl.data.materials.append(m)
    K.area('key', (-1.3, -1.6, 2.1), 120, 1.2, (1.0, 0.9, 0.8), tgt=(0, 0, 1.45))
    K.area('fill', (1.6, -1.4, 1.5), 25, 2.0, (0.85, 0.92, 1.0), tgt=(0, 0, 1.4))
    K.area('rim', (0.9, 1.1, 2.0), 180, 0.8, (0.8, 0.9, 1.0), tgt=(0, 0, 1.5))
    K.area('bg_glow', (0, 2.0, 0.6), 120, 3.0, (0.5, 0.8, 1.0), tgt=(0, 3.5, 1.5))


# ------------------------------------------------------------------ skin realism
def _principled(tree, depth=0):
    """(tree, Principled BSDF) in this node tree or in a node group inside it (MPFB skins wrap the BSDF in groups)"""
    for x in tree.nodes:
        if x.type == 'BSDF_PRINCIPLED': return tree, x
    if depth < 3:
        for x in tree.nodes:
            if x.type == 'GROUP' and x.node_tree:
                r = _principled(x.node_tree, depth + 1)
                if r[1]: return r
    return tree, None


def skin_detail(objs, pores=0.18, scale=900.0):
    """pores + fine wrinkles as a micro bump on every skin material, uneven shine, more light through the skin"""
    done = set()
    for o in objs:
        if o.type != 'MESH': continue
        for m in o.data.materials:
            if not m or m.name in done or not m.use_nodes: continue
            n = (m.name + ' ' + o.name).lower()
            print('dbg mat', o.name, m.name, flush=True)
            if not any(k in n for k in ('.body', '.ears', '.lips', 'high-poly', 'skin')) or any(k in n for k in ('eye', 'teeth', 'tongue', 'hair', 'brow', 'lash', 'suit', 'shirt', 'jean', 'pant', 'shoe', 'cloth', 'nail')): continue
            nt, bs = _principled(m.node_tree)
            if not bs:
                print('dbg no principled', m.name, [x.type for x in m.node_tree.nodes], flush=True); continue
            done.add(m.name)
            tc = nt.nodes.new('ShaderNodeTexCoord')
            vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = scale
            noi = nt.nodes.new('ShaderNodeTexNoise'); noi.inputs['Scale'].default_value = scale * 0.25; noi.inputs['Detail'].default_value = 6
            nt.links.new(tc.outputs['Object'], vor.inputs['Vector']); nt.links.new(tc.outputs['Object'], noi.inputs['Vector'])
            mix = nt.nodes.new('ShaderNodeMath'); mix.operation = 'ADD'
            nt.links.new(vor.outputs['Distance'], mix.inputs[0]); nt.links.new(noi.outputs['Fac'], mix.inputs[1])
            bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = pores; bump.inputs['Distance'].default_value = 0.0004
            nt.links.new(mix.outputs[0], bump.inputs['Height'])
            old = bs.inputs['Normal'].links[0].from_socket if bs.inputs['Normal'].links else None
            if old is not None: nt.links.new(old, bump.inputs['Normal'])
            nt.links.new(bump.outputs['Normal'], bs.inputs['Normal'])
            bc = bs.inputs['Base Color']; src = bc.links[0].from_socket if bc.links else None
            if src is not None:
                cn = nt.nodes.new('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 25; cn.inputs['Detail'].default_value = 4
                nt.links.new(tc.outputs['Object'], cn.inputs['Vector'])
                blot = nt.nodes.new('ShaderNodeMix'); blot.data_type = 'RGBA'; blot.blend_type = 'MULTIPLY'
                nt.links.new(cn.outputs['Fac'], blot.inputs['Factor']); blot.inputs['Factor'].default_value = 0.5
                nt.links.new(src, blot.inputs[6]); blot.inputs[7].default_value = (0.86, 0.62, 0.52, 1)
                tone = nt.nodes.new('ShaderNodeHueSaturation'); tone.inputs['Saturation'].default_value = 1.15; tone.inputs['Value'].default_value = 0.82
                nt.links.new(blot.outputs[2], tone.inputs['Color']); nt.links.new(tone.outputs['Color'], bc)
            # uneven shine: T-zone oilier, cheeks drier
            rn = nt.nodes.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value = 40
            rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = 0.32; rr.inputs['To Max'].default_value = 0.55
            nt.links.new(tc.outputs['Object'], rn.inputs['Vector']); nt.links.new(rn.outputs['Fac'], rr.inputs['Value'])
            if not bs.inputs['Roughness'].links: nt.links.new(rr.outputs['Result'], bs.inputs['Roughness'])
            try:
                bs.inputs['Subsurface Weight'].default_value = max(bs.inputs['Subsurface Weight'].default_value, 0.35)
                bs.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
                bs.inputs['Subsurface Scale'].default_value = 0.012
                bs.inputs['Specular IOR Level'].default_value = 0.45
                bs.inputs['Coat Weight'].default_value = 0.08; bs.inputs['Coat Roughness'].default_value = 0.35
            except Exception as e: print('dbg sss', e, flush=True)
            print('dbg skin detail', o.name, m.name, flush=True)
        for m in o.data.materials:        # wet eyes / lips
            if m and m.use_nodes and any(k in m.name.lower() for k in ('eye', 'cornea')):
                bs = next((x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)
                if bs:
                    try: bs.inputs['Coat Weight'].default_value = 1.0; bs.inputs['Coat Roughness'].default_value = 0.02
                    except Exception: pass


def actor(frames):
    arm, new = crew.seated(ACTOR, hips=HIPS, face=FACE, frames=frames, arms='lap', idle=1.0, seed=4)
    for o in new:                     # bald, clean-shaven look; plain teal tee (our own colour)
        if any(k in o.name.lower() for k in ('beard', 'moustache', 'mustache')): o.hide_render = True
        if o.type == 'MESH' and any(k in o.name.lower() for k in ('casualsuit', 'tshirt', 't-shirt', 'shirt')):     # plain mustard tee, no printed logo
            tm = K.mat('tee', (0.42, 0.26, 0.04), 0.0, 0.85)
            o.data.materials.clear(); o.data.materials.append(tm)
    skin_detail(new)
    return arm, new


def dof_cam(lens, loc, tgt, fstop=2.0, focus=None):
    c = K.camera(lens); K.look_at(c, loc, tgt); c.data.clip_start = 0.01
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop
    bpy.ops.object.empty_add(location=focus or tgt); e = bpy.context.object; e.name = 'focus'; c.data.dof.focus_object = e
    bpy.context.scene.camera = c
    return c


# ------------------------------------------------------------------ probe shots (realism test)
def p_face(dur):        # 3/4 face close-up, eyes in focus
    studio(); arm, new = actor(int(dur * 24))
    h = crew.head_pos(arm)
    eye = (h.x - 0.03, h.y - 0.09, h.z + 0.07)
    dof_cam(85, (h.x - 0.35, h.y - 0.85, h.z + 0.1), (h.x - 0.02, h.y - 0.05, h.z + 0.04), 2.0, eye)
    print('dbg head', tuple(round(v, 3) for v in h), flush=True)


def p_macro(dur):       # macro: cheek, ear and the side of the head (where the implant magnet sits)
    studio(); arm, new = actor(int(dur * 24))
    h = crew.head_pos(arm)
    tgt = (h.x - 0.075, h.y + 0.0, h.z + 0.06)
    dof_cam(100, (h.x - 0.38, h.y - 0.22, h.z + 0.09), tgt, 2.8, tgt)


def p_wide(dur):        # medium shot in the studio
    studio(); arm, new = actor(int(dur * 24))
    h = crew.head_pos(arm)
    dof_cam(50, (h.x - 0.4, h.y - 2.2, h.z - 0.1), (h.x, h.y, h.z - 0.3), 4.0, (h.x, h.y - 0.05, h.z))


SHOTS = [p_face, p_macro, p_wide]
