"""Look A: a stylised 3D world built and rendered with Blender (free); every model is made here from code (nothing to license).

Stage 1 (render, can run as several parallel parts):
    python -m story.look_a render timeline.json --part 0 --parts 4 --frames frames/
Stage 2 (compose captions, titles and sound; encode):
    python -m story.look_a compose timeline.json --frames frames/ --out a.mp4
Test single frames:
    python -m story.look_a render timeline.json --only 0,3@1.5 --frames test/ --samples 8

Scenes (the story's beats name them in "a": {"scene": ...}):
  cabin / cabin_end   over the shoulder of a passenger at an oval window, clouds outside (push in / pull back)
  comet_fly           a 1950s-style jet with squarish windows above a sunset cloud sea
  breakup             the jet tears apart at a roof window over the sea and an island
  sea                 dusk sea with floating wreckage, a volcano on the horizon
  tank                the fuselage in a giant water tank, wings poking out, pressure pulsing
  crack / fatigue     a skin panel with a square window; one crack grows from a corner / cracks everywhere
  breathe             a cut-away cabin swelling with every pressure cycle, arrows pushing out
  flow_square/round   stress lines flowing around a square hole (red-hot corners) / an oval one (calm)
"""
import argparse
import json
import math
import os

import numpy as np

RW, RH, RFPS = 540, 960, 24

WHITE_PAINT = (0.86, 0.87, 0.88, 1)
NAVY = (0.02, 0.07, 0.2, 1)
SILVER = (0.62, 0.64, 0.68, 1)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# ======================================================================= Blender side
class Scene:
    def __init__(self, samples=16, exposure=0.0):
        import bpy
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.bpy = bpy
        sc = self.sc = bpy.context.scene
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = samples
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 4
        sc.cycles.diffuse_bounces = 2
        sc.cycles.glossy_bounces = 2
        sc.cycles.transmission_bounces = 4
        sc.cycles.transparent_max_bounces = 6
        sc.render.resolution_x, sc.render.resolution_y = RW, RH
        sc.render.use_persistent_data = True
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 93
        for vt, look in (("AgX", "AgX - Medium High Contrast"), ("Filmic", "Medium High Contrast")):
            try:
                sc.view_settings.view_transform = vt
                sc.view_settings.look = look
                break
            except Exception:
                continue
        sc.view_settings.exposure = exposure
        self.mats = {}
        self.n = 0

    def uid(self, p):
        self.n += 1
        return f"{p}{self.n}"

    # ---------- materials ----------
    def mat(self, name, color=(0.8, 0.8, 0.8, 1), metal=0.0, rough=0.5, emit=None, strength=0.0, alpha=1.0,
            transmission=0.0, coat=0.0):
        key = (name, color, metal, rough, emit, strength, alpha, transmission, coat)
        if key in self.mats:
            return self.mats[key]
        m = self.bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes.get("Principled BSDF")
        b.inputs["Base Color"].default_value = color
        b.inputs["Metallic"].default_value = metal
        b.inputs["Roughness"].default_value = rough
        if emit is not None:
            b.inputs["Emission Color"].default_value = emit
            b.inputs["Emission Strength"].default_value = strength
        if transmission:
            b.inputs["Transmission Weight"].default_value = transmission
            b.inputs["IOR"].default_value = 1.33
        if coat:
            b.inputs["Coat Weight"].default_value = coat
        if alpha < 1:
            b.inputs["Alpha"].default_value = alpha
        self.mats[key] = m
        return m

    def brushed(self, m, scale=(60, 2, 2), strength=0.12):
        """Brushed / worn metal: stretched noise into roughness and bump."""
        nt = m.node_tree
        if any(n.bl_idname == "ShaderNodeBump" for n in nt.nodes):
            return m
        b = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = scale
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 4.0
        nz.inputs["Detail"].default_value = 8.0
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        rr = nt.nodes.new("ShaderNodeMapRange")
        rr.inputs["To Min"].default_value = 0.12
        rr.inputs["To Max"].default_value = 0.26
        nt.links.new(nz.outputs["Fac"], rr.inputs["Value"])
        nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = strength
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
        return m

    def emission(self, name, color, strength):
        key = ("E", name, color, strength)
        if key in self.mats:
            return self.mats[key]
        m = self.bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        for nd in list(nt.nodes):
            nt.nodes.remove(nd)
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs[0].default_value = color
        e.inputs[1].default_value = strength
        o = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(e.outputs[0], o.inputs[0])
        self.mats[key] = m
        return m

    def livery(self, R):
        """White top, navy cheat line under the windows, polished metal belly (by height on the body)."""
        if "livery" in self.mats:
            return self.mats["livery"]
        m = self.bpy.data.materials.new("livery")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = -R
        mr.inputs["From Max"].default_value = R
        nt.links.new(tc.outputs["Object"], sep.inputs[0])
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        ramps = []
        for stops in (((0.0, SILVER), (0.3, NAVY), (0.42, WHITE_PAINT)),
                      ((0.0, (1, 1, 1, 1)), (0.3, (0, 0, 0, 1)))):
            cr = nt.nodes.new("ShaderNodeValToRGB")
            cr.color_ramp.interpolation = "CONSTANT"
            els = cr.color_ramp.elements
            els[0].position, els[0].color = stops[0]
            els[1].position, els[1].color = stops[1]
            for pos, col in stops[2:]:
                e = els.new(pos)
                e.color = col
            nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
            ramps.append(cr)
        nt.links.new(ramps[0].outputs["Color"], b.inputs["Base Color"])
        nt.links.new(ramps[1].outputs["Color"], b.inputs["Metallic"])
        b.inputs["Roughness"].default_value = 0.22
        b.inputs["Coat Weight"].default_value = 0.3
        self.mats["livery"] = m
        return m

    # ---------- world ----------
    def gradient_sky(self, stops, sun_dir=(0, 1, 0.1), sun_color=(1, 0.8, 0.5, 1), sun_glow=6.0, sun_size=0.9985,
                     strength=1.0):
        """Stylised sky: colour by height (stops from -1 straight down to +1 straight up) and a soft sun disc."""
        w = self.bpy.data.worlds.new("sky")
        self.sc.world = w
        w.use_nodes = True
        nt = w.node_tree
        out = nt.nodes["World Output"]
        bg = nt.nodes["Background"]
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Normal"], sep.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = -1
        mr.inputs["From Max"].default_value = 1
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        els = cr.color_ramp.elements
        stops = [((p + 1) / 2, c) for p, c in stops]
        els[0].position, els[0].color = stops[0]
        els[1].position, els[1].color = stops[-1]
        for p, c in stops[1:-1]:
            e = els.new(p)
            e.color = c
        nt.links.new(mr.outputs["Result"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = strength
        # sun disc + glow
        d = np.array(sun_dir, float)
        d /= np.linalg.norm(d)
        dot = nt.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = tuple(d)
        nt.links.new(tc.outputs["Normal"], dot.inputs[0])
        disc = nt.nodes.new("ShaderNodeMapRange")
        disc.inputs["From Min"].default_value = sun_size
        disc.inputs["From Max"].default_value = sun_size + 0.0006
        nt.links.new(dot.outputs["Value"], disc.inputs["Value"])
        halo = nt.nodes.new("ShaderNodeMath")
        halo.operation = "POWER"
        clampd = nt.nodes.new("ShaderNodeMath")
        clampd.operation = "MAXIMUM"
        clampd.inputs[1].default_value = 0.0
        nt.links.new(dot.outputs["Value"], clampd.inputs[0])
        nt.links.new(clampd.outputs[0], halo.inputs[0])
        halo.inputs[1].default_value = 40.0
        add = nt.nodes.new("ShaderNodeMath")
        add.operation = "MULTIPLY_ADD"
        nt.links.new(halo.outputs[0], add.inputs[0])
        add.inputs[1].default_value = 0.35
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(disc.outputs["Result"], mul.inputs[0])
        mul.inputs[1].default_value = sun_glow
        nt.links.new(mul.outputs[0], add.inputs[2])
        sbg = nt.nodes.new("ShaderNodeBackground")
        sbg.inputs["Color"].default_value = sun_color
        nt.links.new(add.outputs[0], sbg.inputs["Strength"])
        mix = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(bg.outputs[0], mix.inputs[0])
        nt.links.new(sbg.outputs[0], mix.inputs[1])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        return d

    def flat_world(self, color=(0.05, 0.07, 0.12, 1), strength=1.0):
        w = self.bpy.data.worlds.new("flat")
        self.sc.world = w
        w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = color
        w.node_tree.nodes["Background"].inputs[1].default_value = strength

    def studio(self, top=(0.06, 0.1, 0.16, 1), bottom=(0.01, 0.015, 0.03, 1), strength=1.0):
        return self.gradient_sky([(-1, bottom), (0, bottom), (1, top)], sun_glow=0, strength=strength)

    def sun(self, direction, energy=3.0, color=(1, 0.9, 0.78), angle=1.5):
        from mathutils import Vector
        self.bpy.ops.object.light_add(type="SUN")
        l = self.bpy.context.object
        l.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
        l.data.energy = energy
        l.data.color = color
        l.data.angle = math.radians(angle)
        return l

    def area(self, loc, look=(0, 0, 0), energy=500, size=4, color=(1, 1, 1)):
        self.bpy.ops.object.light_add(type="AREA", location=loc)
        l = self.bpy.context.object
        l.data.energy, l.data.size, l.data.color = energy, size, color
        self.aim(l, look)
        return l

    def point(self, loc, energy=100, color=(1, 1, 1), radius=0.2):
        self.bpy.ops.object.light_add(type="POINT", location=loc)
        l = self.bpy.context.object
        l.data.energy, l.data.color, l.data.shadow_soft_size = energy, color, radius
        return l

    def camera(self, loc, look, lens=35, dof=None):
        bpy = self.bpy
        bpy.ops.object.camera_add(location=loc)
        cam = bpy.context.object
        cam.data.lens = lens
        cam.data.clip_start = 0.05
        cam.data.clip_end = 20000
        self.sc.camera = cam
        self.aim(cam, look)
        if dof:
            cam.data.dof.use_dof = True
            cam.data.dof.focus_distance = dof[0]
            cam.data.dof.aperture_fstop = dof[1]
        return cam

    @staticmethod
    def aim(obj, look, roll=0.0):
        from mathutils import Vector, Matrix
        d = Vector(look) - Vector(obj.location)
        q = d.to_track_quat("-Z", "Y")
        if roll:
            q = q @ Matrix.Rotation(roll, 4, "Z").to_quaternion()
        obj.rotation_euler = q.to_euler()

    # ---------- shapes ----------
    def add(self, kind, mat=None, **kw):
        getattr(self.bpy.ops.mesh, f"primitive_{kind}_add")(**kw)
        o = self.bpy.context.object
        if mat is not None:
            o.data.materials.append(mat)
        return o

    def mesh(self, name, verts, faces, mat=None, smooth=True):
        me = self.bpy.data.meshes.new(name)
        me.from_pydata([tuple(map(float, v)) for v in verts], [], faces)
        me.update()
        o = self.bpy.data.objects.new(name, me)
        self.bpy.context.collection.objects.link(o)
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        if mat is not None:
            me.materials.append(mat)
        return o

    def smooth(self, o):
        for p in o.data.polygons:
            p.use_smooth = True
        return o

    def bevel(self, o, w=0.03, seg=3):
        b = o.modifiers.new("bv", "BEVEL")
        b.width = w
        b.segments = seg
        b.limit_method = "ANGLE"
        return o

    def apply_scale(self, obj):
        bpy = self.bpy
        for o in bpy.context.selected_objects:
            o.select_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

    def apply(self, obj, mod):
        self.bpy.context.view_layer.objects.active = obj
        self.bpy.ops.object.modifier_apply(modifier=mod.name)

    def boolean(self, obj, cutters, op="DIFFERENCE"):
        bpy = self.bpy
        bpy.context.view_layer.objects.active = obj
        for c in cutters:
            m = obj.modifiers.new("b", "BOOLEAN")
            m.object = c
            m.operation = op
            m.solver = "EXACT"
            bpy.ops.object.modifier_apply(modifier=m.name)
        for c in cutters:
            bpy.data.objects.remove(c, do_unlink=True)

    def hole_cutter(self, shape, loc, rot, w, h, depth=1.2, corner=0.06):
        """A cutting prism: 'round' = oval; 'square' = squarish with small corner radius."""
        pts = window_outline(shape, w, h, corner)
        n = len(pts)
        verts = [(x, y, -depth / 2) for x, y in pts] + [(x, y, depth / 2) for x, y in pts]
        faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
        faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        o = self.mesh(self.uid("cut"), verts, faces, smooth=False)
        o.location, o.rotation_euler = loc, rot
        self.bpy.context.view_layer.update()
        return o

    def group(self, objs, loc=(0, 0, 0)):
        bpy = self.bpy
        bpy.ops.object.empty_add(location=(0, 0, 0))
        e = bpy.context.object
        for o in objs:
            o.parent = e
        e.location = loc
        return e

    # ---------- the jet ----------
    def jet(self, windows="square", x_range=None, wings=True, tail=True, roof_window=None, R=1.5):
        """A 1950s-style jet airliner along +X (nose at +14). x_range limits the body to a section (for the breakup)."""
        lv = self.livery(R)
        x0, x1 = x_range or (-14.0, 14.0)
        xs = [x for x in np.concatenate([np.linspace(-14, -6, 18), np.linspace(-6, 8, 30)[1:],
                                         np.linspace(8, 14, 26)[1:]]) if x0 - 1e-6 <= x <= x1 + 1e-6]
        if xs[0] > x0 + 1e-6:
            xs.insert(0, x0)
        if xs[-1] < x1 - 1e-6:
            xs.append(x1)
        N = 64
        verts, faces = [], []
        for x in xs:
            r, zc = body_profile(x, R)
            for k in range(N):
                a = 2 * math.pi * k / N
                verts.append((x, r * math.cos(a), zc + r * math.sin(a)))
        for j in range(len(xs) - 1):
            for k in range(N):
                a, b = j * N + k, j * N + (k + 1) % N
                faces.append((a, b, b + N, a + N))
        closed_nose = x1 >= 14 - 1e-6
        closed_tail = x0 <= -14 + 1e-6
        if closed_nose:
            verts.append((xs[-1] + 0.01, 0, body_profile(xs[-1], R)[1]))
            c = len(verts) - 1
            base = (len(xs) - 1) * N
            faces += [(base + k, base + (k + 1) % N, c) for k in range(N)]
        if closed_tail:
            verts.append((xs[0] - 0.01, 0, body_profile(xs[0], R)[1]))
            c = len(verts) - 1
            faces += [((k + 1) % N, k, c) for k in range(N)]
        body = self.mesh(self.uid("body"), verts, faces, lv)
        parts = [body]
        if not (closed_nose and closed_tail):
            sol = body.modifiers.new("s", "SOLIDIFY")
            sol.thickness = 0.06
            sol.offset = -1
            inner = self.mat("inside", (0.05, 0.05, 0.06, 1), rough=0.8)
            body.data.materials.append(inner)
            sol.material_offset = 1
        # windows (decals wrapped on the skin), both sides
        glass = self.mat("winglass", (0.01, 0.015, 0.025, 1), rough=0.06, emit=(1, 0.75, 0.45, 1), strength=0.08, coat=1.0)
        frame = self.mat("winframe", (0.75, 0.77, 0.8, 1), metal=1, rough=0.25)
        wins = []
        n_win = 16
        for i in range(n_win):
            x = -7.0 + i * 0.85
            if not (x0 + 0.4 < x < x1 - 0.4):
                continue
            for side in (-1, 1):
                wins.append(self.decal(windows, x, side, 0.28 * R, 0.36, 0.44, R + 0.012, frame, 0.07))
                wins.append(self.decal(windows, x, side, 0.28 * R, 0.36, 0.44, R + 0.02, glass))
        if roof_window is not None and x0 < roof_window < x1:
            o = self.decal("square", roof_window, 0, R, 0.4, 0.45, R + 0.015, glass, roof=True)
            wins.append(o)
        parts += wins
        # cockpit windscreen
        if closed_nose:
            for side in (-1, 1):
                for k in range(2):
                    x = 11.6 + k * 0.62
                    r, zc = body_profile(x, R)
                    parts.append(self.decal("square", x, side, zc + 0.55 * r - 0.0, 0.5, 0.36, None, glass, corner=0.05,
                                            radius_fn=lambda xx: body_profile(xx, R)[0] + 0.01, zc_fn=lambda xx: body_profile(xx, R)[1]))
        if wings and x0 < 0 < x1:
            parts += self.wings(lv)
        if tail and closed_tail:
            parts += self.tail(lv)
        return parts

    def decal(self, shape, x, side, z, w, h, radius, mat, extra=0.0, roof=False, corner=0.07, radius_fn=None, zc_fn=None):
        """A flat window shape wrapped onto the round body (no booleans: cheap and clean)."""
        pts = window_outline(shape, w + extra, h + extra, corner + extra * 0.5)
        verts = []
        for u, v in pts:
            xx = x + u
            if roof:
                rr = radius
                a = math.pi / 2 + v / rr
                verts.append((xx, rr * math.cos(a), rr * math.sin(a)))
                continue
            rr = radius_fn(xx) if radius_fn else radius
            zc = zc_fn(xx) if zc_fn else 0.0
            zz = z + v - zc
            zz = max(-rr * 0.98, min(rr * 0.98, zz))
            a = math.asin(zz / rr)
            verts.append((xx, side * rr * math.cos(a), zc + rr * math.sin(a)))
        cx = sum(p[0] for p in verts) / len(verts)
        cy = sum(p[1] for p in verts) / len(verts)
        cz = sum(p[2] for p in verts) / len(verts)
        verts.append((cx, cy, cz))
        c = len(verts) - 1
        n = len(pts)
        faces = [(i, (i + 1) % n, c) if side < 0 or roof else ((i + 1) % n, i, c) for i in range(n)]
        return self.mesh(self.uid("win"), verts, faces, mat, smooth=False)

    def wings(self, mat):
        out = []
        for s in (-1, 1):
            secs = []
            for (y, le, chord, t, z) in ((0.0, 4.2, 7.0, 0.55, -0.85), (3.6, 2.6, 5.2, 0.42, -0.7), (15.0, -1.6, 2.0, 0.14, 0.2)):
                secs.append([(le, y, z), (le - chord * 0.3, y, z + t * 0.55), (le - chord, y, z + 0.02),
                             (le - chord * 0.3, y, z - t * 0.35)])
            verts, faces = [], []
            for sec in secs:
                verts += [(x, s * y, z) for x, y, z in sec]
            for j in range(len(secs) - 1):
                for k in range(4):
                    a, b = j * 4 + k, j * 4 + (k + 1) % 4
                    faces.append((a, b, b + 4, a + 4) if s > 0 else (b, a, a + 4, b + 4))
            last = (len(secs) - 1) * 4
            faces.append((last, last + 1, last + 2, last + 3) if s > 0 else (last + 3, last + 2, last + 1, last))
            w = self.mesh(self.uid("wing"), verts, faces, self.mat("wingmetal", (0.7, 0.72, 0.76, 1), metal=1, rough=0.3))
            self.bevel(w, 0.04, 2)
            out.append(w)
        return out

    def tail(self, mat):
        out = []
        r, zc = body_profile(-12.0, 1.5)
        fin = [(-9.0, 0, zc + r - 0.3), (-13.8, 0, zc + r - 0.3), (-14.6, 0, zc + r + 3.6), (-12.9, 0, zc + r + 3.6)]
        verts = [(x, -0.14, z) for x, _, z in fin] + [(x, 0.14, z) for x, _, z in fin]
        verts[2] = (verts[2][0], -0.05, verts[2][2])
        verts[3] = (verts[3][0], -0.05, verts[3][2])
        verts[6] = (verts[6][0], 0.05, verts[6][2])
        verts[7] = (verts[7][0], 0.05, verts[7][2])
        faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        f = self.mesh(self.uid("fin"), verts, faces, self.mat("finpaint", NAVY, rough=0.3, coat=0.4), smooth=False)
        self.bevel(f, 0.05, 2)
        out.append(f)
        for s in (-1, 1):
            st = [(-11.6, 0.0, zc + 0.3), (-14.0, 0.0, zc + 0.3), (-14.7, 5.0, zc + 0.6), (-13.4, 5.0, zc + 0.6)]
            verts = [(x, s * y, z - 0.07) for x, y, z in st] + [(x, s * y, z + 0.07) for x, y, z in st]
            faces = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
            if s < 0:
                faces = [tuple(reversed(q)) for q in faces]
            h = self.mesh(self.uid("stab"), verts, faces, self.mat("wingmetal", (0.7, 0.72, 0.76, 1), metal=1, rough=0.3),
                          smooth=False)
            self.bevel(h, 0.03, 2)
            out.append(h)
        return out

    # ---------- nature ----------
    def cloud(self, loc, size, seed, mat, res=None, flat=0.45):
        """A puffy cumulus made of merging metaballs."""
        bpy = self.bpy
        rng = np.random.default_rng(seed)
        mb = bpy.data.metaballs.new(self.uid("CL"))
        mb.resolution = res or max(0.3, size * 0.12)
        mb.render_resolution = res or max(0.2, size * 0.07)
        mb.threshold = 0.6
        n = int(rng.integers(9, 16))
        for _ in range(n):
            e = mb.elements.new()
            dx, dy = rng.normal(0, size * 0.55), rng.normal(0, size * 0.35)
            rad = size * rng.uniform(0.35, 0.7) * (1.0 - 0.4 * min(1, (abs(dx) / size)))
            e.co = (dx, dy, rad * 0.25 + abs(rng.normal(0, size * 0.12)))
            e.radius = rad
        base = mb.elements.new()
        base.type = "ELLIPSOID"
        base.co = (0, 0, 0)
        base.radius = size * 0.9
        base.size_x, base.size_y, base.size_z = 1.2, 0.8, flat * 0.4
        o = bpy.data.objects.new(mb.name, mb)
        bpy.context.collection.objects.link(o)
        o.location = loc
        mb.materials.append(mat)
        return o

    def cloud_field(self, n, area, z, size, seed, mat, avoid=None):
        rng = np.random.default_rng(seed)
        out = []
        (xa, xb), (ya, yb) = area
        for k in range(n):
            x, y = rng.uniform(xa, xb), rng.uniform(ya, yb)
            if avoid and avoid(x, y):
                continue
            s = rng.uniform(*size) * (1 + 0.004 * max(0, y))
            out.append(self.cloud((x, y, z + rng.uniform(-1, 1) * s * 0.1), s, seed * 100 + k, mat))
        return out

    def cloud_deck(self, z, mat, size=4000, strength=8, scale=40):
        p = self.add("plane", size=size, location=(0, 0, z))
        sub = p.modifiers.new("s", "SUBSURF")
        sub.subdivision_type = "SIMPLE"
        sub.levels = sub.render_levels = 7
        dis = p.modifiers.new("d", "DISPLACE")
        tex = self.bpy.data.textures.new(self.uid("deck"), "CLOUDS")
        tex.noise_scale = 1.0
        tex.noise_depth = 3
        dis.texture = tex
        dis.texture_coords = "GLOBAL"
        dis.strength = strength
        mp = p.modifiers.new("m", "SUBSURF")
        mp.levels = mp.render_levels = 0
        dis.mid_level = 0.5
        p.scale = (1, 1, 1)
        tex.noise_scale = scale
        self.smooth(p)
        p.data.materials.append(mat)
        return p

    def ocean(self, z=0.0, size=60, repeat=40, color=(0.01, 0.05, 0.09, 1), choppy=1.2, scale=1.0, time=0.0):
        p = self.add("plane", size=2, location=(0, 0, z))
        oc = p.modifiers.new("o", "OCEAN")
        oc.resolution = 9
        oc.spatial_size = size
        oc.repeat_x = oc.repeat_y = repeat
        oc.choppiness = choppy
        oc.wave_scale = scale
        oc.time = time
        p.location = (-size * repeat / 2, -size * repeat / 2, z)
        p.data.materials.append(self.mat("seawater", color, rough=0.05, coat=0.0))
        self.smooth(p)
        return p, oc

    def island(self, loc, radius, height, seed, color=(0.08, 0.1, 0.07, 1), crater=False):
        rng = np.random.default_rng(seed)
        N, M = 64, 18
        verts, faces = [], []
        for j in range(M + 1):
            rr = radius * (1 - j / M)
            for k in range(N):
                a = 2 * math.pi * k / N
                wob = 1 + 0.18 * math.sin(3 * a + seed) + 0.1 * math.sin(7 * a + 2 * seed)
                hgt = height * (1 - (rr / radius) ** 1.6)
                if crater and j > M - 3:
                    hgt -= height * 0.06
                verts.append((loc[0] + rr * wob * math.cos(a), loc[1] + rr * wob * math.sin(a) * 0.6,
                              loc[2] + hgt + rng.normal(0, height * 0.01)))
        for j in range(M):
            for k in range(N):
                a, b = j * N + k, j * N + (k + 1) % N
                faces.append((a, b, b + N, a + N))
        return self.mesh(self.uid("isl"), verts, faces, self.mat("land", color, rough=0.95))

    # ---------- people & cabin ----------
    def person(self, loc, rot_z=0.0, head_turn=0.0, shirt=(0.55, 0.18, 0.12, 1)):
        skin = self.mat("skin", (0.62, 0.42, 0.3, 1), rough=0.55)
        cloth = self.mat("shirt", shirt, rough=0.85)
        hair = self.mat("hair", (0.03, 0.02, 0.015, 1), rough=0.6)
        parts = []
        torso = self.add("uv_sphere", segments=32, ring_count=16, radius=0.26, location=(0, 0, 0.62), mat=cloth)
        torso.scale = (0.75, 1.0, 1.25)
        parts.append(self.smooth(torso))
        neck = self.add("cylinder", vertices=16, radius=0.06, depth=0.16, location=(0, 0, 0.97), mat=skin)
        parts.append(self.smooth(neck))
        head = self.add("uv_sphere", segments=32, ring_count=16, radius=0.13, location=(0, 0, 1.14), mat=skin)
        head.scale = (1.0, 0.88, 1.15)
        self.smooth(head)
        hr = self.add("uv_sphere", segments=32, ring_count=16, radius=0.138, location=(-0.025, 0, 1.18), mat=hair)
        hr.scale = (1.0, 0.92, 1.05)
        self.smooth(hr)
        for s in (-1, 1):
            arm = self.add("cylinder", vertices=16, radius=0.055, depth=0.42, location=(0.1, s * 0.27, 0.62),
                           rotation=(0, math.radians(60), 0), mat=cloth)
            parts.append(self.smooth(arm))
        for o in (head, hr):
            o.location.z -= 1.0
        hg = self.group([head, hr], (0, 0, 1.0))
        hg.rotation_euler = (0, 0, head_turn)
        g = self.group(parts + [hg])
        g.location = loc
        g.rotation_euler = (0, 0, rot_z)
        return g

    def seat(self, loc, color=(0.05, 0.16, 0.32, 1), rot_z=0.0):
        m = self.mat("seatfabric", color, rough=0.9)
        cover = self.mat("headcover", (0.85, 0.84, 0.8, 1), rough=0.8)
        parts = []
        b = self.add("cube", size=1, location=(0.05, 0, 0.42), mat=m)
        b.scale = (0.48, 0.46, 0.14)
        back = self.add("cube", size=1, location=(-0.22, 0, 0.88), mat=m)
        back.scale = (0.13, 0.46, 0.86)
        back.rotation_euler = (0, math.radians(-8), 0)
        hc = self.add("cube", size=1, location=(-0.25, 0, 1.2), mat=cover)
        hc.scale = (0.15, 0.4, 0.2)
        hc.rotation_euler = (0, math.radians(-8), 0)
        for p in (b, back, hc):
            self.bevel(p, 0.05, 3)
            parts.append(p)
        g = self.group(parts)
        g.location = loc
        g.rotation_euler = (0, 0, rot_z)
        return g

    def curve(self, pts, width=0.02, mat=None):
        bpy = self.bpy
        cu = bpy.data.curves.new(self.uid("c"), "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = width
        cu.bevel_resolution = 2
        cu.use_fill_caps = True
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts):
            sp.points[i].co = (p[0], p[1], p[2], 1)
        o = bpy.data.objects.new(cu.name, cu)
        bpy.context.collection.objects.link(o)
        if mat:
            o.data.materials.append(mat)
        return o

    def arrow(self, mat, length=0.7, width=0.12):
        shaft = self.add("cylinder", vertices=16, radius=width * 0.35, depth=length * 0.65, location=(0, 0, length * 0.325), mat=mat)
        head = self.add("cone", vertices=16, radius1=width, radius2=0, depth=length * 0.35, location=(0, 0, length * 0.65 + length * 0.175),
                        mat=mat)
        return self.group([shaft, head])

    def render(self, path):
        self.sc.render.filepath = path
        self.bpy.ops.render.render(write_still=True)


def body_profile(x, R=1.5):
    """Radius and centre height of the fuselage at x (nose +14, tail -14)."""
    if x > 8:
        u = (x - 8) / 6
        r = R * max(0.0, 1 - u ** 2.2) ** 0.55
        zc = -0.18 * u * u * R
    elif x < -6:
        u = (-6 - x) / 8
        r = R * (1 - 0.82 * u ** 1.4)
        zc = 0.55 * R * u ** 1.6
    else:
        r, zc = R, 0.0
    return max(r, 0.02), zc


def window_outline(shape, w, h, corner=0.06, n=48):
    pts = []
    if shape == "round":
        for k in range(n):
            a = 2 * math.pi * k / n
            # an aircraft-style oval: straight-ish sides, round ends
            c, s = math.cos(a), math.sin(a)
            pts.append((w / 2 * math.copysign(abs(c) ** 0.8, c), h / 2 * math.copysign(abs(s) ** 0.9, s)))
        return pts
    cr = min(corner, w / 2, h / 2)
    q = n // 4
    for i, (cx, cy, a0) in enumerate(((w / 2 - cr, h / 2 - cr, 0), (-w / 2 + cr, h / 2 - cr, 90),
                                      (-w / 2 + cr, -h / 2 + cr, 180), (w / 2 - cr, -h / 2 + cr, 270))):
        for k in range(q):
            a = math.radians(a0 + 90 * k / (q - 1))
            pts.append((cx + cr * math.cos(a), cy + cr * math.sin(a)))
    return pts


# ======================================================================= scenes: build(S, dur) -> update(t)
CLOUD_WARM = (1.0, 0.86, 0.74, 1)


def sc_cabin(S, dur, end=False):
    from mathutils import Vector
    R = 1.9
    if end:
        S.gradient_sky([(-1, (0.25, 0.12, 0.12, 1)), (-0.05, (0.95, 0.45, 0.22, 1)), (0.02, (1.0, 0.62, 0.3, 1)),
                        (0.25, (0.35, 0.3, 0.5, 1)), (1, (0.06, 0.08, 0.2, 1))],
                       sun_dir=(0.6, -1, 0.05), sun_color=(1, 0.6, 0.3, 1), sun_glow=12)
        sun_d, sun_col, sun_e = (0.6, -1, 0.06), (1, 0.55, 0.3), 6
        cmat = S.mat("cloudwarm", (1.0, 0.75, 0.6, 1), rough=1)
    else:
        S.gradient_sky([(-1, (0.5, 0.62, 0.8, 1)), (-0.05, (0.75, 0.85, 0.95, 1)), (0.03, (0.78, 0.88, 1.0, 1)),
                        (0.35, (0.32, 0.55, 0.92, 1)), (1, (0.1, 0.25, 0.65, 1))],
                       sun_dir=(0.5, -1, 0.5), sun_color=(1, 0.95, 0.85, 1), sun_glow=8)
        sun_d, sun_col, sun_e = (0.5, -1, 0.5), (1, 0.95, 0.88), 5
        cmat = S.mat("cloudwhite", (1, 1, 1, 1), rough=1)
    # cabin shell with three oval windows on the -Y side
    bpy = S.bpy
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=R, depth=14, rotation=(0, math.radians(90), 0),
                                        end_fill_type="NOTHING")
    shell = bpy.context.object
    S.smooth(shell)
    sol = shell.modifiers.new("s", "SOLIDIFY")
    sol.thickness = 0.16
    S.apply(shell, sol)
    xs = (-2.0, 0.0, 2.0)
    WW, WH = 0.42, 0.6
    cuts = [S.hole_cutter("round", (x, -R, 0.45), (math.radians(90), 0, 0), WW, WH, depth=1.0) for x in xs]
    S.boolean(shell, cuts)
    shell.data.materials.append(S.mat("wallplastic", (0.86, 0.83, 0.77, 1), rough=0.55))
    wn = S.mat("bezel", (0.93, 0.92, 0.89, 1), rough=0.4)
    for x in xs:
        bz = S.add("torus", major_radius=1, minor_radius=0.05, major_segments=64, minor_segments=12,
                   location=(x, -R + 0.17, 0.45), rotation=(math.radians(90), 0, 0), mat=wn)
        bz.scale = (WW / 2 + 0.05, WH / 2 + 0.05, 1)
        S.smooth(bz)
        shade = S.add("cube", size=1, location=(x, -R + 0.13, 0.45 + WH / 2 + 0.12), mat=wn)
        shade.scale = (WW + 0.1, 0.02, 0.2)
    floor = S.add("plane", size=14, location=(0, 0, -1.15), mat=S.mat("carpet", (0.1, 0.12, 0.2, 1), rough=0.95))
    bins = S.add("cube", size=1, location=(0, -1.15, 1.35), mat=S.mat("bins", (0.9, 0.89, 0.86, 1), rough=0.5))
    bins.scale = (14, 0.9, 0.55)
    S.bevel(bins, 0.08, 4)
    for x in (-3.0, -0.95, 1.1, 3.15):
        S.seat((x, -1.22, -1.15))
        S.seat((x, -0.62, -1.15))
    S.person((-0.9, -1.2, -0.75), rot_z=0, head_turn=math.radians(-50))
    S.person((-0.9, -0.6, -0.75), rot_z=0, head_turn=math.radians(-10), shirt=(0.15, 0.32, 0.25, 1))
    # outside: cloud sea far below and cumulus
    S.cloud_deck(-160, cmat, strength=14, scale=60)
    S.cloud_field(45, ((-400, 400), (-700, -60)), -120, (14, 34), 3, cmat)
    S.sun(sun_d, energy=sun_e, color=sun_col, angle=0.8)
    S.area((0, -0.3, 1.75), (0, -0.3, -1), energy=420, size=6, color=(1, 0.9, 0.78))
    S.area((-3.5, 1.0, 1.2), (0, -R, 0.2), energy=120, size=2, color=(1, 0.85, 0.7))
    look = Vector((0.1, -R, 0.38))
    if end:
        a, b = Vector((0.05, -R + 0.6, 0.5)), Vector((-2.2, -0.2, 1.05))
    else:
        a, b = Vector((-2.2, -0.2, 1.05)), Vector((-0.05, -R + 0.7, 0.5))
    cam = S.camera(a, look, lens=26, dof=(2.5, 2.2))

    def upd(t):
        p = ease(t / max(dur, 0.1))
        cam.location = a.lerp(b, p)
        cam.location.z += 0.012 * math.sin(t * 1.7)
        S.aim(cam, look, roll=0.015 * math.sin(t * 0.9))
        cam.data.dof.focus_distance = max(0.4, (cam.location - look).length * 0.97)
    return upd


def sc_cabin_end(S, dur):
    return sc_cabin(S, dur, end=True)


def golden_sky(S, glow=10):
    return S.gradient_sky([(-1, (0.2, 0.2, 0.32, 1)), (-0.08, (0.7, 0.5, 0.45, 1)), (0.0, (1.0, 0.62, 0.32, 1)),
                           (0.06, (0.8, 0.55, 0.45, 1)), (0.22, (0.3, 0.38, 0.65, 1)), (1, (0.04, 0.08, 0.25, 1))],
                          sun_dir=(-1, 1.6, 0.08), sun_color=(1, 0.7, 0.4, 1), sun_glow=glow)


def sc_comet_fly(S, dur):
    from mathutils import Vector
    golden_sky(S)
    parts = S.jet("square")
    jet = S.group(parts)
    cm = S.mat("cloudgold", (1.0, 0.88, 0.8, 1), rough=1)
    S.cloud_deck(-45, cm, strength=22, scale=30)
    S.cloud_field(60, ((-500, 500), (-200, 900)), -32, (10, 26), 5, cm, avoid=lambda x, y: abs(x) < 40 and abs(y) < 60)
    S.sun((-1, 1.6, 0.12), energy=4.5, color=(1, 0.72, 0.45), angle=1)
    a, b = Vector((20, -19, 6)), Vector((1.5, -8.5, 0.6))
    cam = S.camera(a, (0, 0, 0), lens=40)

    def upd(t):
        p = ease(t / max(dur, 0.1))
        jet.location = (t * 0.6, 0, 0.25 * math.sin(t * 1.1))
        jet.rotation_euler = (math.radians(2.5 * math.sin(t * 0.8)), math.radians(-1.5), 0)
        cam.location = a.lerp(b, p) + Vector((t * 0.6, 0, 0))
        cam.data.lens = 40 + 6 * p
        S.aim(cam, (jet.location[0] + 2.5 * p, 0, 0.3 * p))
    return upd


def sc_breakup(S, dur):
    from mathutils import Vector
    S.gradient_sky([(-1, (0.04, 0.08, 0.14, 1)), (-0.05, (0.5, 0.4, 0.45, 1)), (0.02, (0.95, 0.62, 0.4, 1)),
                    (0.2, (0.45, 0.42, 0.6, 1)), (1, (0.08, 0.12, 0.3, 1))],
                   sun_dir=(-1, 1.2, 0.15), sun_color=(1, 0.7, 0.45, 1), sun_glow=8)
    split = 4.2
    front = S.jet("square", x_range=(split, 14), wings=False, tail=False, roof_window=split + 0.3)
    back = S.jet("square", x_range=(-14, split), roof_window=None)
    gf, gb = S.group(front), S.group(back)
    S.ocean(z=-700, size=120, repeat=60, color=(0.02, 0.07, 0.12, 1), choppy=1.0, scale=3)
    S.island((-500, 2600, -700), 900, 260, 2, color=(0.1, 0.14, 0.09, 1))
    S.island((900, 3800, -700), 500, 140, 6, color=(0.1, 0.13, 0.1, 1))
    S.sun((-1, 1.2, 0.25), energy=4, color=(1, 0.75, 0.5))
    rng = np.random.default_rng(9)
    deb = []
    dm = [S.mat("wingmetal", (0.7, 0.72, 0.76, 1), metal=1, rough=0.3), S.livery(1.5)]
    for k in range(46):
        d = S.add("cube", size=1, location=(split, 0, 1.2), mat=dm[k % 2])
        d.scale = tuple(rng.uniform([0.05, 0.05, 0.01], [0.6, 0.4, 0.05]))
        deb.append((d, rng.normal(0, 1, 3) * np.array([2.5, 3.5, 3.0]) + np.array([0, 0, 2.5]), rng.normal(0, 6, 3)))
    fire = S.emission("fire", (1, 0.55, 0.2, 1), 40)
    flash = S.add("ico_sphere", subdivisions=3, radius=1, location=(split, 0, 1.4), mat=fire)
    spark_m = S.emission("spark", (1, 0.7, 0.3, 1), 30)
    puffs = []
    for k in range(24):
        pz = S.add("uv_sphere", segments=8, ring_count=4, radius=0.06, location=(split, 0, 1.0), mat=spark_m)
        puffs.append((pz, rng.normal(0, 1, 3) * np.array([3, 4, 3]) + np.array([0, 0, 2])))
    lt = S.point((split, 0, 1.5), energy=0, color=(1, 0.6, 0.3), radius=1)
    T = min(1.1, dur * 0.3)
    a = Vector((16, -26, 6))
    cam = S.camera(a, (0, 0, 0), lens=42)

    def upd(t):
        k = max(0.0, t - T)
        gf.location = (2.4 * k, 0.3 * k, -0.9 * k * k + 0.6 * k)
        gf.rotation_euler = (math.radians(10 * k), math.radians(-22 * k), math.radians(8 * k))
        gb.location = (-0.8 * k, -0.2 * k, -0.7 * k * k)
        gb.rotation_euler = (math.radians(-6 * k), math.radians(9 * k), 0)
        for d, v, w in deb:
            if k <= 0:
                d.location = (split, 0, -9999)
            else:
                d.location = (split + v[0] * k, v[1] * k, 1.2 + v[2] * k - 4.9 * k * k)
            d.rotation_euler = tuple(w * k)
        s = 0.0 if t < T else 3.2 * math.exp(-(t - T) * 3.5) * (1 if t - T > 0.05 else (t - T) / 0.05)
        flash.scale = (s, s, s)
        flash.hide_render = s <= 0.02
        lt.data.energy = 30000 * s
        for pz, v in puffs:
            if k <= 0:
                pz.location = (split, 0, -9999)
            else:
                pz.location = (split + v[0] * k, v[1] * k, 1.2 + v[2] * k - 4.9 * k * k)
                g = max(0.01, 1.2 - 0.8 * k)
                pz.scale = (g, g, g)
        sh = 0.5 * math.exp(-k * 2.5) if t > T else 0.0
        cam.location = a + Vector((-3 * t / max(dur, 0.1) + sh * math.sin(t * 61), sh * math.cos(t * 53), sh * math.sin(t * 47)))
        S.aim(cam, (1.0, 0, -0.4 * k * k))
    return upd


def sc_sea(S, dur):
    from mathutils import Vector
    S.gradient_sky([(-1, (0.02, 0.03, 0.06, 1)), (-0.02, (0.45, 0.25, 0.25, 1)), (0.0, (0.95, 0.45, 0.25, 1)),
                    (0.08, (0.55, 0.3, 0.4, 1)), (0.35, (0.12, 0.13, 0.3, 1)), (1, (0.02, 0.03, 0.1, 1))],
                   sun_dir=(-0.3, 1, 0.02), sun_color=(1, 0.5, 0.25, 1), sun_glow=6)
    S.sc.view_settings.exposure = 0.7
    _, oc = S.ocean(z=0, size=40, repeat=60, color=(0.01, 0.03, 0.06, 1), choppy=1.0, scale=0.45)
    S.island((-120, 1500, -5), 520, 230, 4, color=(0.04, 0.035, 0.05, 1), crater=True)
    S.island((500, 2200, -5), 380, 60, 8, color=(0.04, 0.04, 0.05, 1))
    S.sun((-0.3, 1, 0.04), energy=2.5, color=(1, 0.5, 0.3))
    rng = np.random.default_rng(4)
    deb = []
    lv = S.livery(1.5)
    wm = S.mat("wingmetal", (0.7, 0.72, 0.76, 1), metal=1, rough=0.3)
    win = S.mat("winglass", (0.01, 0.015, 0.025, 1), rough=0.06, emit=(1, 0.75, 0.45, 1), strength=0.08, coat=1.0)
    for k in range(9):
        x, y = rng.uniform(-4, 4), rng.uniform(2, 16)
        d = S.add("cube", size=1, location=(x, y, 0.05), mat=wm if k % 3 else lv)
        d.scale = (rng.uniform(0.6, 2.0), rng.uniform(0.4, 1.0), 0.05)
        S.bevel(d, 0.02, 1)
        d.rotation_euler = (0, 0, rng.uniform(0, 3))
        kids = [d]
        if k % 3 == 0:
            for j in range(2):
                wv = S.add("cube", size=1, location=(x - 0.3 + j * 0.6, y, 0.085), mat=win)
                wv.scale = (0.3, 0.34, 0.01)
                wv.rotation_euler = d.rotation_euler
                kids.append(wv)
        deb.append((kids, rng.uniform(0, 6)))
    fin = S.add("cube", size=1, location=(-3.5, 13, 0.9), mat=S.mat("finpaint", NAVY, rough=0.3, coat=0.4))
    fin.scale = (2.6, 0.18, 2.6)
    fin.rotation_euler = (math.radians(8), math.radians(-28), math.radians(20))
    S.bevel(fin, 0.06, 2)
    seat = S.seat((2.0, 9, -0.25), rot_z=1.2)
    seat.rotation_euler = (math.radians(70), 0, 1.2)
    a, b = Vector((-1.5, -5.5, 1.8)), Vector((1.5, -1.0, 1.2))
    cam = S.camera(a, (0, 14, 0.2), lens=32)

    def upd(t):
        p = ease(t / max(dur, 0.1))
        oc.time = 3 + t * 0.9
        cam.location = a.lerp(b, p) + Vector((0, 0, 0.12 * math.sin(t * 0.9)))
        S.aim(cam, (0.5 * p, 14, 0.2), roll=0.03 * math.sin(t * 0.7))
        for kids, ph in deb:
            for o in kids:
                o.location.z = (0.18 if o is kids[0] else 0.215) + 0.12 * math.sin(t * 1.3 + ph)
        seat.location.z = -0.25 + 0.15 * math.sin(t * 1.3 + 2)
    return upd


def sc_tank(S, dur):
    from mathutils import Vector
    S.studio(top=(0.08, 0.1, 0.14, 1), bottom=(0.02, 0.02, 0.03, 1))
    parts = S.jet("square")
    jet = S.group(parts)
    body = parts[0]
    # the tank: concrete walls, open front shown as "glass" water
    con = S.mat("concrete", (0.32, 0.31, 0.3, 1), rough=0.9)
    L, Wd, Hh = 34, 8, 7
    for (loc, sc) in (((0, Wd / 2 + 0.3, 0.5), (L, 0.6, Hh)), ((-L / 2 - 0.3, 0, 0.5), (0.6, Wd + 1.2, Hh)),
                      ((L / 2 + 0.3, 0, 0.5), (0.6, Wd + 1.2, Hh)), ((0, 0, -Hh / 2 + 0.2), (L + 1.2, Wd + 1.2, 0.6))):
        w = S.add("cube", size=1, location=loc, mat=con)
        w.scale = sc
    water = S.add("cube", size=1, location=(0, 0, 0.3), mat=S.mat("water", (0.15, 0.55, 0.75, 1), rough=0.03, transmission=1.0))
    water.scale = (L, Wd, Hh - 0.4)
    ste = S.mat("steel", (0.18, 0.2, 0.24, 1), metal=0.9, rough=0.35)
    for x in np.linspace(-L / 2, L / 2, 9):
        for y in (-Wd / 2 - 0.1, Wd / 2 + 0.1):
            c = S.add("cube", size=1, location=(x, y, 0.5), mat=ste)
            c.scale = (0.3, 0.3, Hh + 0.6)
    beam = S.add("cube", size=1, location=(0, -Wd / 2 - 0.1, Hh / 2 + 0.85), mat=ste)
    beam.scale = (L + 0.4, 0.35, 0.35)
    floor = S.add("plane", size=400, location=(0, 0, -Hh / 2), mat=S.mat("hangarfloor", (0.12, 0.12, 0.13, 1), rough=0.6))
    for x in (-12, 0, 12):
        S.area((x, 0, 16), (x, 0, 0), energy=4000, size=6, color=(0.85, 0.92, 1))
    S.area((10, -25, 6), (0, 0, 0), energy=5000, size=10, color=(1, 0.85, 0.65))
    gm = S.emission("pressure", (1, 0.75, 0.3, 1), 10)
    arrows = []
    for k in range(7):
        x = -6 + k * 2.2
        for ang in (90, -90, 0):
            ar = S.arrow(gm, 0.9, 0.18)
            arrows.append((ar, x, math.radians(ang)))
    a = math.radians(-50)
    cam = S.camera((0, 0, 0), (0, 0, 0), lens=30)

    def upd(t):
        p = ease(t / max(dur, 0.1))
        ph = (math.sin(t * 2 * math.pi * 0.8 - math.pi / 2) + 1) / 2
        s = 1 + 0.03 * ph
        body.scale = (1, s, s)
        for ar, x, an in arrows:
            r = 1.55 + 0.5 * ph
            if an == 0:
                ar.location = (x, -r, 0)
                ar.rotation_euler = (math.radians(90), 0, 0)
            else:
                ar.location = (x, 0, r if an > 0 else -r)
                ar.rotation_euler = (0, 0, 0) if an > 0 else (math.radians(180), 0, 0)
            g = 0.3 + 0.9 * ph
            ar.scale = (g, g, g)
        ang = math.radians(-58 + 38 * p)
        cam.location = (36 * math.sin(ang), -36 * math.cos(ang), 11 - 4 * p)
        S.aim(cam, (0, 0, -0.5))
    return upd


def _panel(S, hole="square", size=6.0, corner=0.07):
    p = S.add("cube", size=1, location=(0, 0, 0))
    p.scale = (size, size * 1.5, 0.1)
    S.bpy.context.view_layer.update()
    c = S.hole_cutter(hole, (0, 0, 0), (0, 0, 0), 1.6, 2.1, depth=1, corner=corner)
    S.boolean(p, [c])
    S.bevel(p, 0.015, 2)
    p.data.materials.append(S.brushed(S.mat("panelalu", (0.62, 0.64, 0.68, 1), metal=1, rough=0.38)))
    rm = S.mat("rivet", (0.62, 0.64, 0.68, 1), metal=1, rough=0.22)
    for x in np.linspace(-size / 2 + 0.3, size / 2 - 0.3, 15):
        for y in (-size * 0.75 + 0.3, size * 0.75 - 0.3):
            r = S.add("uv_sphere", segments=12, ring_count=6, radius=0.06, location=(x, y, 0.05), mat=rm)
            r.scale = (1, 1, 0.45)
    for y in np.linspace(-size * 0.75 + 0.3, size * 0.75 - 0.3, 19):
        for x in (-size / 2 + 0.3, size / 2 - 0.3):
            r = S.add("uv_sphere", segments=12, ring_count=6, radius=0.06, location=(x, y, 0.05), mat=rm)
            r.scale = (1, 1, 0.45)
    # a dark cabin behind the hole
    back = S.add("plane", size=40, location=(0, 0, -3), mat=S.mat("void", (0.01, 0.012, 0.02, 1), rough=1))
    return p


def _crack_pts(seed, start, ang, n=26, step=0.11):
    rng = np.random.default_rng(seed)
    pts = [start]
    a = ang
    for _ in range(n):
        a += rng.normal(0, 0.3)
        pts.append((pts[-1][0] + math.cos(a) * step, pts[-1][1] + math.sin(a) * step, 0.052))
    return pts


def sc_crack(S, dur, many=False):
    from mathutils import Vector
    if many:
        S.studio(top=(0.12, 0.05, 0.04, 1), bottom=(0.02, 0.01, 0.01, 1))
    else:
        S.studio(top=(0.05, 0.1, 0.16, 1), bottom=(0.01, 0.015, 0.03, 1))
    S.sc.view_settings.exposure = -0.8
    _panel(S, "square", corner=0.05)
    S.area((-6, 1.5, 1.4), (0, 0.5, 0), energy=300, size=2, color=(1, 0.88, 0.75))
    S.area((5, 4, 1.5), (0, 0, 0), energy=250, size=3, color=(0.4, 0.65, 1) if not many else (1, 0.35, 0.25))
    red = S.emission("hot", (1, 0.18, 0.05, 1), 20)
    dark = S.mat("crackm", (0.0, 0.0, 0.0, 1), rough=1)
    hw, hh = 0.8, 1.05
    starts = [((hw - 0.02, hh - 0.02, 0.052), math.radians(40))]
    if many:
        starts += [((-hw + 0.02, hh - 0.02, 0.052), math.radians(140)), ((hw - 0.02, -hh + 0.02, 0.052), math.radians(-40)),
                   ((-hw + 0.02, -hh + 0.02, 0.052), math.radians(-140))]
        rng = np.random.default_rng(3)
        for k in range(10):
            x, y = rng.uniform(-2.6, 2.6), rng.uniform(-4, 4)
            if abs(x) < 1.2 and abs(y) < 1.5:
                continue
            starts.append(((x, y, 0.052), rng.uniform(0, 6.28)))
    cracks = []
    for i, (st, a) in enumerate(starts):
        pts = _crack_pts(5 + i, st, a, n=26 if i < 4 else 12)
        c = S.curve(pts, width=0.022 if i < 4 else 0.014, mat=dark)
        tip = S.add("uv_sphere", segments=16, ring_count=8, radius=0.06, location=st, mat=red)
        cracks.append((c, pts, tip, 0.0 if i < 4 else 0.25 + 0.05 * i))
    if many:
        a, b, look = Vector((-1.2, -4.8, 2.4)), Vector((1.4, -3.6, 1.6)), Vector((0, 0.2, 0))
        cam = S.camera(a, look, lens=32, dof=(4.5, 5.6))
    else:
        a, b, look = Vector((2.6, -2.8, 4.4)), Vector((1.7, -1.0, 2.8)), Vector((1.0, 1.3, 0))
        cam = S.camera(a, look, lens=36, dof=(4.0, 4.0))

    def upd(t):
        for c, pts, tip, delay in cracks:
            p = ease((t - 0.25 - delay * dur) / max(0.8, dur * (0.75 - delay)))
            c.data.bevel_factor_end = max(0.002, p)
            idx = min(len(pts) - 1, int(p * (len(pts) - 1)))
            tip.location = pts[idx]
            s = (0.6 + 0.6 * (0.5 + 0.5 * math.sin(t * 9))) * (1 if p < 0.999 else 0.6)
            tip.scale = (s, s, s)
            tip.hide_render = p <= 0.003
        q = ease(t / max(dur, 0.1))
        cam.location = a.lerp(b, q)
        S.aim(cam, look)
        cam.data.dof.focus_distance = (cam.location - look).length
    return upd


def sc_fatigue(S, dur):
    return sc_crack(S, dur, many=True)


def sc_breathe(S, dur):
    from mathutils import Vector
    S.studio(top=(0.05, 0.1, 0.18, 1), bottom=(0.01, 0.02, 0.04, 1))
    R, L = 2.0, 7.0
    lv = S.livery(R)
    # a section of fuselage, cut open toward the camera
    N = 96
    verts, faces = [], []
    a0, a1 = math.radians(215), math.radians(445)
    for x in (-L / 2, L / 2):
        for k in range(N + 1):
            a = a0 + (a1 - a0) * k / N
            verts.append((x, R * math.cos(a), R * math.sin(a)))
    for k in range(N):
        faces.append((k, k + 1, N + 1 + k + 1, N + 1 + k))
    shell = S.mesh("shell", verts, faces, lv)
    sol = shell.modifiers.new("s", "SOLIDIFY")
    sol.thickness = 0.1
    sol.offset = -1
    shell.data.materials.append(S.mat("inside", (0.85, 0.82, 0.76, 1), rough=0.6))
    sol.material_offset = 1
    S.bpy.context.view_layer.objects.active = shell
    floor = S.add("cube", size=1, location=(0, 0, -0.9), mat=S.mat("carpet", (0.1, 0.12, 0.2, 1), rough=0.95))
    floor.scale = (L, 3.3, 0.08)
    seats = []
    for x in np.linspace(-2.6, 2.2, 4):
        for y in (-1.1, -0.55, 0.55, 1.1):
            g = S.seat((x, y, -0.86))
            g.scale = (0.8, 0.8, 0.8)
            seats.append(g)
    air = S.add("cylinder", vertices=64, radius=R - 0.15, depth=L - 0.1, rotation=(0, math.radians(90), 0),
                mat=S.mat("air", (0.35, 0.7, 1.0, 1), rough=0.2, alpha=0.18, emit=(0.3, 0.6, 1, 1), strength=0.6))
    S.smooth(air)
    am = S.emission("arrowglow", (1, 0.8, 0.35, 1), 12)
    arrows = []
    for x in (-2.6, 0.0, 2.6):
        for k in range(6):
            a = a0 + 0.25 + (a1 - a0 - 0.5) * k / 5
            ar = S.arrow(am, 0.8, 0.16)
            arrows.append((ar, x, a))
    S.area((-4, -6, 6), (0, 0, 0), energy=900, size=6, color=(1, 0.95, 0.9))
    S.area((6, 3, 4), (0, 0, 0), energy=500, size=5, color=(0.5, 0.7, 1))
    a, b = Vector((8.5, -10.5, 3.5)), Vector((4.5, -7.5, 1.4))
    cam = S.camera(a, (0, 0, 0), lens=34)

    def upd(t):
        ph = (math.sin(t * 2 * math.pi * 0.7 - math.pi / 2) + 1) / 2
        s = 1 + 0.06 * ph
        shell.scale = (1, s, s)
        air.scale = (1, s, s)
        for ar, x, an in arrows:
            r = R * s + 0.1 + 0.35 * ph
            ar.location = (x, r * math.cos(an), r * math.sin(an))
            ar.rotation_euler = (an - math.pi / 2, 0, 0)
            g = 0.5 + 0.7 * ph
            ar.scale = (g, g, g)
        q = ease(t / max(dur, 0.1))
        cam.location = a.lerp(b, q)
        S.aim(cam, (0, 0, 0.2))
    return upd


def _streams(hole, hw, hh, cs, ys):
    """Stress lines around a hole (flow along Y): potential flow past a circle, with a squarish norm for square holes."""
    pw = 2.0 if hole == "round" else 9.0

    def rho(X, Y):
        return (abs(X) ** pw + abs(Y) ** pw) ** (1 / pw)

    def f(X, Y):
        r = rho(X, Y)
        return X * (1 - 1 / (r * r)) if r > 1e-6 else -1e9

    lines = []
    for c in cs:
        pts = []
        for y in ys:
            Y = y / hh
            lo, hi = 0.0, abs(c) / hw * 1.0 / hw + 4.0
            target = abs(c) / hw
            for _ in range(48):
                mid = (lo + hi) / 2
                if f(mid, Y) < target:
                    lo = mid
                else:
                    hi = mid
            X = (lo + hi) / 2
            if rho(X, Y) < 1.0:
                X = (1 - abs(Y) ** pw) ** (1 / pw) if abs(Y) < 1 else X
            pts.append((math.copysign(X * hw, c), y))
        lines.append(pts)
    return lines


def _flow(S, dur, hole):
    from mathutils import Vector
    S.studio(top=(0.04, 0.07, 0.12, 1), bottom=(0.01, 0.015, 0.03, 1))
    _panel(S, hole, size=6.2, corner=0.05)
    S.area((-3, -4, 7), (0, 0, 0), energy=150, size=4)
    S.area((4, 4, 3), (0, 0, 0), energy=220, size=4, color=(0.6, 0.8, 1))
    hw, hh = 0.8, 1.05
    ys = np.linspace(-4.4, 4.4, 160)
    cs = [s * v for v in (0.08, 0.22, 0.38, 0.56, 0.78, 1.05, 1.4, 1.85, 2.4) for s in (-1, 1)]
    lines = _streams(hole, hw, hh, cs, ys)
    hot_col = (1, 0.25, 0.08, 1)
    cool = (0.35, 0.8, 1, 1)
    mats = []
    for li, pts in enumerate(lines):
        # colour each line by how squeezed it gets near the hole
        close = min(math.hypot(x, y) for x, y in pts)
        near = abs(cs[li]) < 0.3
        col = hot_col if (hole == "square" and near) else ((0.4, 1, 0.65, 1) if (hole == "round" and near) else cool)
        m = S.emission(f"flow{li}", col, 3.5 if near else 2.2)
        S.curve([(x, y, 0.075) for x, y in pts], width=0.014, mat=m)
        mats.append(m)
    dot_m = S.emission("dot", (1, 1, 1, 1), 10)
    dots = []
    for pts in lines:
        for j in range(5):
            d = S.add("uv_sphere", segments=8, ring_count=4, radius=0.045, mat=dot_m)
            dots.append((d, pts, j / 5))
    hots = []
    if hole == "square":
        red = S.emission("hotspot", (1, 0.12, 0.04, 1), 25)
        for sx in (-1, 1):
            for sy in (-1, 1):
                g = S.add("uv_sphere", radius=0.13, location=(sx * (hw - 0.03), sy * (hh - 0.03), 0.08), mat=red)
                hots.append(g)
    else:
        ring = S.add("torus", major_radius=1, minor_radius=0.025, major_segments=96, location=(0, 0, 0.07),
                     mat=S.emission("calm", (0.35, 1, 0.6, 1), 6))
        ring.scale = (hw * 1.01, hh * 1.01, 1)
    a, b = Vector((2.6, -4.6, 6.2)), Vector((0.6, -2.4, 5.4))
    cam = S.camera(a, (0, 0, 0), lens=34)

    def upd(t):
        for d, pts, off in dots:
            u = (t * 0.16 + off) % 1
            x, y = pts[int(u * (len(pts) - 1))]
            d.location = (x, y, 0.08)
        for g in hots:
            s = 0.7 + 0.8 * (0.5 + 0.5 * math.sin(t * 10))
            g.scale = (s, s, s)
        q = ease(t / max(dur, 0.1))
        cam.location = a.lerp(b, q)
        S.aim(cam, (0, 0.2 * q, 0))
    return upd


def sc_flow_square(S, dur):
    return _flow(S, dur, "square")


def sc_flow_round(S, dur):
    return _flow(S, dur, "round")


def scene_fn(name):
    """Scene builders live here (plane story) and in story/scenes_*.py (other stories)."""
    if f"sc_{name}" in globals():
        return globals()[f"sc_{name}"]
    import importlib
    import pkgutil
    import story
    for m in pkgutil.iter_modules(story.__path__):
        if m.name.startswith("scenes_"):
            mod = importlib.import_module(f"story.{m.name}")
            if hasattr(mod, f"sc_{name}"):
                return getattr(mod, f"sc_{name}")
    raise SystemExit(f"no 3D scene called {name}")


def render_part(timeline, part, parts, out_dir, samples=16):
    """Every part renders every parts-th frame of the whole reel, so all machines finish at about the same time
    (scenes differ a lot in render cost)."""
    import time
    tl = json.load(open(timeline))
    os.makedirs(out_dir, exist_ok=True)
    g = 0
    for b in tl["beats"]:
        if not b.get("a") and b.get("s3"):
            continue                       # a three.js shot (story3/render.mjs renders it)
        i = b["i"]
        name = (b.get("a") or {}).get("scene", "comet_fly")
        dur = b["dur"]
        n = max(1, int(math.ceil(dur * RFPS)))
        mine = [f for f in range(n) if (g + f) % parts == part]
        g += n
        todo = [f for f in mine if not os.path.exists(os.path.join(out_dir, f"b{i:02d}_{f:04d}.jpg"))]
        if not todo:
            continue
        S = Scene(samples)
        upd = scene_fn(name)(S, dur)
        t0 = time.time()
        for f in todo:
            upd(f / RFPS)
            S.bpy.context.view_layer.update()
            S.render(os.path.join(out_dir, f"b{i:02d}_{f:04d}.jpg"))
        print(f"beat {i} {name}: {len(todo)} frames, {(time.time() - t0) / len(todo):.1f} s each", flush=True)


# ======================================================================= compose side
def compose(timeline, frames, out, story_path=None):
    import multiprocessing as mp
    from PIL import Image
    from explainer.render import fit_text, put, text_img, back, ease_io, clamp, wrap, YELLOW, WHITE
    from story import common as C
    tl = json.load(open(timeline))
    beats, total = tl["beats"], tl["total"]
    audio = np.fromfile(timeline.replace(".json", ".f32"), dtype="<f4").reshape(-1, 2)
    story = json.load(open(story_path)) if story_path else {}
    chs = C.chunks([dict(b, words=[tuple(w) for w in b["words"]]) for b in beats])
    cream = (255, 240, 214)

    def beat_at(t):
        cur = beats[0]
        for x in beats:
            if x["start"] <= t:
                cur = x
        return cur

    global _FRAME

    def frame(i):
        t = i / C.FPS
        b = beat_at(t)
        lt = t - b["start"]
        k = min(int(lt * RFPS), max(0, int(math.ceil(b["dur"] * RFPS)) - 1))
        path = os.path.join(frames, f"b{b['i']:02d}_{k:04d}.jpg")
        while not os.path.exists(path) and k > 0:
            k -= 1
            path = os.path.join(frames, f"b{b['i']:02d}_{k:04d}.jpg")
        im = Image.open(path).convert("RGB").resize((C.W, C.H), Image.LANCZOS) if os.path.exists(path) else \
            Image.new("RGB", (C.W, C.H), (10, 12, 20))
        img = im.convert("RGBA")
        if b["i"] == 0 and story.get("headline"):
            for j, ln in enumerate(wrap(story["headline"], 14)[:3]):
                put(img, fit_text(ln, "Anton-Regular.ttf", 128, 1000, fill=cream if j else WHITE, stroke=8), C.W / 2,
                    300 + j * 140, scale=max(0.01, back((lt - 0.1 - j * 0.12) / 0.4)))
        if b.get("big"):
            put(img, fit_text(b["big"], "Anton-Regular.ttf", 170, 1000, fill=cream, stroke=9), C.W / 2, 330,
                scale=max(0.01, back((lt - 0.15) / 0.4)))
        if b.get("counter"):
            a0, a1, label = b["counter"]
            v = a0 + (a1 - a0) * ease_io(clamp((lt - 0.3) / max(1.0, b["dur"] - 0.8)))
            put(img, fit_text(f"{v:,.0f}", "Anton-Regular.ttf", 190, 1000, fill=cream, stroke=9), C.W / 2, 300)
            put(img, text_img(label, "Anton-Regular.ttf", 64, fill=YELLOW, stroke=4), C.W / 2, 430)
        C.captions(img, t, chs)
        return np.asarray(img.convert("RGB")).tobytes()

    n = int(total * C.FPS)
    _FRAME = frame
    with mp.get_context("fork").Pool(max(1, os.cpu_count() or 1)) as pool:
        C.encode(pool.imap(_frame, range(n), chunksize=8), audio, total, out)
    print(f"Look A: {out}, {n} frames")


_FRAME = None


def _frame(i):
    return _FRAME(i)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["render", "compose"])
    ap.add_argument("timeline")
    ap.add_argument("--part", type=int, default=0)
    ap.add_argument("--parts", type=int, default=1)
    ap.add_argument("--frames", default="frames")
    ap.add_argument("--out", default="a.mp4")
    ap.add_argument("--story")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--only", help="test: render only these beat numbers, one frame each at this time, e.g. 0,3@1.5")
    a = ap.parse_args()
    if a.stage == "render":
        if a.only:
            beats_s, at = a.only.split("@")
            tl = json.load(open(a.timeline))
            for i in [int(x) for x in beats_s.split(",")]:
                b = tl["beats"][i]
                S = Scene(a.samples)
                upd = scene_fn(b["a"]["scene"])(S, b["dur"])
                upd(float(at))
                S.bpy.context.view_layer.update()
                os.makedirs(a.frames, exist_ok=True)
                S.render(os.path.join(a.frames, f"test_{i:02d}.jpg"))
        else:
            render_part(a.timeline, a.part, a.parts, a.frames, a.samples)
    else:
        compose(a.timeline, a.frames, a.out, a.story)
