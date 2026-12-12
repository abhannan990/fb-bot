"""Blender (bpy) scene for the 3D replay: a floodlit bowl in the home team's colours, pitch-side LED boards,
goals with nets, and footballers built from simple shapes in each team's kit with real shirt numbers."""
import math
import random

import bpy  # noqa: I001  (bmesh and mathutils only exist once bpy is loaded)
import bmesh
from mathutils import Matrix, Vector

L, W, M = 105, 68, 6
SKINS = [(0.82, 0.62, 0.48), (0.55, 0.36, 0.24), (0.36, 0.22, 0.14), (0.93, 0.74, 0.6), (0.68, 0.47, 0.33)]
HAIRS = [(0.03, 0.02, 0.015), (0.12, 0.07, 0.03), (0.35, 0.22, 0.1), (0.02, 0.02, 0.02)]


class Scene:
    def __init__(self, res, spp, home_col, pitch_png, boards_png, font):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.sc = sc = bpy.context.scene
        sc.render.engine = "BLENDER_EEVEE"
        sc.render.resolution_x, sc.render.resolution_y = res
        sc.eevee.taa_render_samples = spp
        sc.eevee.shadow_pool_size = "1024"
        for k, v in (("use_shadows", True), ("use_raytracing", True)):
            try:
                setattr(sc.eevee, k, v)
            except Exception:
                pass
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
        sc.view_settings.exposure = -0.9
        self.home = home_col
        self.font = bpy.data.fonts.load(font)
        self._mats = {}
        self._pitch(pitch_png)
        self._bowl()
        self._boards(boards_png)
        self._goals()
        self._sky()
        cam = bpy.data.cameras.new("cam")
        self.cam = cam
        self.co = bpy.data.objects.new("cam", cam)
        sc.collection.objects.link(self.co)
        sc.camera = self.co
        cam.clip_end = 2000
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(0, 0, 0.11), segments=20, ring_count=12)
        self.ball = bpy.context.object
        self.ball.data.materials.append(self.mat("ball", (1, 1, 1), rough=0.3, emit=0.4))

    # ---------- helpers ----------
    def mat(self, name, col, emit=0.0, rough=0.6, metal=0.0, ecol=None):
        key = f"{name}{col}{emit}"
        if key in self._mats:
            return self._mats[key]
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        if emit:
            b.inputs["Emission Color"].default_value = (*(ecol or col), 1)
            b.inputs["Emission Strength"].default_value = emit
        self._mats[key] = m
        return m

    def obj(self, name, data, m=None):
        o = bpy.data.objects.new(name, data)
        self.sc.collection.objects.link(o)
        if m:
            o.data.materials.append(m)
        return o

    def img_mat(self, name, path, strength):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(path)
        b = nt.nodes["Principled BSDF"]
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if strength:
            nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = strength
        return m

    # ---------- the ground ----------
    def _pitch(self, png):
        bpy.ops.mesh.primitive_plane_add(size=1)
        p = bpy.context.object
        p.scale = (L + 2 * M, W + 2 * M, 1)
        m = self.img_mat("pitch", png, 0)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
        p.data.materials.append(m)
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.02))
        s = bpy.context.object
        s.scale = (150, 110, 1)
        s.data.materials.append(self.mat("ground", (0.03, 0.05, 0.035)))

    def ring(self, d, n=220):
        hx, hy, R = L / 2 + M + d, W / 2 + M + d, 14 + d * 0.9
        pts = []
        per = 2 * (hx - R + hy - R) * 2 + 2 * math.pi * R
        segs = [(2 * (hy - R), ("e",)), (math.pi * R / 2, ("c", 0)), (2 * (hx - R), ("n",)), (math.pi * R / 2, ("c", 1)),
                (2 * (hy - R), ("w",)), (math.pi * R / 2, ("c", 2)), (2 * (hx - R), ("s",)), (math.pi * R / 2, ("c", 3))]
        for i in range(n):
            s0 = per * i / n + (hy - R)
            kind = ("e",)
            for ln, kind in segs:
                if s0 <= ln:
                    break
                s0 -= ln
            else:
                s0, kind = 0, ("e",)
            if kind[0] == "e":
                pts.append((hx, -(hy - R) + s0))
            elif kind[0] == "n":
                pts.append((hx - R - s0, hy))
            elif kind[0] == "w":
                pts.append((-hx, hy - R - s0))
            elif kind[0] == "s":
                pts.append((-hx + R + s0, -hy))
            else:
                c = kind[1]
                a = s0 / R + c * math.pi / 2
                cx = [hx - R, -hx + R, -hx + R, hx - R][c]
                cy = [hy - R, hy - R, -hy + R, -hy + R][c]
                pts.append((cx + R * math.cos(a), cy + R * math.sin(a)))
        return pts

    def _band(self, name, d0, z0, d1, z1, m, n=220):
        bm = bmesh.new()
        a = [bm.verts.new((x, y, z0)) for x, y in self.ring(d0, n)]
        b = [bm.verts.new((x, y, z1)) for x, y in self.ring(d1, n)]
        k = len(a)
        for i in range(k):
            bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]))
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        return self.obj(name, me, m)

    def _tier(self, name, d0, z0, steps, tread, rise, m):
        bm = bmesh.new()
        rows, prof = [], []
        d, z = d0, z0
        for _ in range(steps):
            prof += [(d, z), (d, z + rise)]
            z += rise
            prof += [(d + tread, z)]
            d += tread
        for dd, zz in prof:
            rows.append([bm.verts.new((x, y, zz)) for x, y in self.ring(dd)])
        n = len(rows[0])
        for r in range(len(rows) - 1):
            for i in range(n):
                bm.faces.new((rows[r][i], rows[r][(i + 1) % n], rows[r + 1][(i + 1) % n], rows[r + 1][i]))
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        self.obj(name, me, m)
        return d, z

    def _crowd(self):
        H = self.home
        m = bpy.data.materials.new("crowd")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.9
        co = nt.nodes.new("ShaderNodeTexCoord")
        noise = nt.nodes.new("ShaderNodeTexWhiteNoise")
        noise.noise_dimensions = "3D"
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.25, 1.25, 1.25)
        nt.links.new(co.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        cr = ramp.color_ramp
        cr.interpolation = "CONSTANT"
        cr.elements[0].position = 0
        cr.elements[0].color = (0.015, 0.015, 0.02, 1)
        cr.elements[1].position = 0.97
        cr.elements[1].color = (*[c * 0.35 for c in H], 1)
        for pos, c in [(0.25, tuple(c * 0.5 for c in H)), (0.42, (0.5, 0.48, 0.45)), (0.52, (0.05, 0.05, 0.06)),
                       (0.66, (0.22, 0.14, 0.1)), (0.78, tuple(c * 0.7 for c in H)), (0.88, (0.08, 0.09, 0.14))]:
            e = cr.elements.new(pos)
            e.color = (*c, 1)
        n2 = nt.nodes.new("ShaderNodeTexWhiteNoise")
        n2.noise_dimensions = "3D"
        mp2 = nt.nodes.new("ShaderNodeMapping")
        mp2.inputs["Scale"].default_value = (3.1, 3.1, 3.1)
        nt.links.new(co.outputs["Object"], mp2.inputs["Vector"])
        nt.links.new(mp2.outputs["Vector"], n2.inputs["Vector"])
        gt = nt.nodes.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = 0.996
        nt.links.new(n2.outputs["Value"], gt.inputs[0])
        b.inputs["Emission Color"].default_value = (1, 0.95, 0.85, 1)
        nt.links.new(gt.outputs["Value"], b.inputs["Emission Strength"])
        nt.links.new(noise.outputs["Value"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
        return m

    def _bowl(self):
        H = self.home
        crowd = self._crowd()
        d1, z1 = self._tier("lower", 4, 0.9, 26, 0.85, 0.42, crowd)
        self._band("band", d1, z1, d1, z1 + 3.2, self.mat("band", tuple(c * 0.7 for c in H), emit=1.5, ecol=H))
        d2, z2 = self._tier("upper", d1 + 2.5, z1 + 3.2, 28, 0.8, 0.52, crowd)
        self._band("wall", d2, 0, d2, z2 + 6, self.mat("wall", tuple(c * 0.1 for c in H), emit=0.35, ecol=tuple(c * 0.8 for c in H)))
        self._band("roof", d1 - 6, z2 + 7, d2 + 1, z2 + 6, self.mat("roof", (0.75, 0.76, 0.8), rough=0.35, metal=0.6))
        self._band("flood", d1 - 5.8, z2 + 6.6, d1 - 5.8, z2 + 6.2, self.mat("flood", (1, 1, 1), emit=12.0, ecol=(1.0, 0.97, 0.9)))
        for i, (x, y) in enumerate(self.ring(d1 - 7, 16)):
            ld = bpy.data.lights.new(f"fl{i}", "SPOT")
            ld.energy, ld.spot_size, ld.color, ld.shadow_soft_size = 1.4e5, math.radians(80), (1, 0.97, 0.92), 2
            lo = bpy.data.objects.new(f"fl{i}", ld)
            self.sc.collection.objects.link(lo)
            lo.location = (x, y, z2 + 6)
            lo.rotation_euler = (Vector((x * 0.15, y * 0.15, 0)) - lo.location).to_track_quat("-Z", "Y").to_euler()

    def _boards(self, png):
        bm = bmesh.new()
        for (x0, y0, x1, y1) in [(-50, -W / 2 - 4, 50, -W / 2 - 4), (-50, W / 2 + 4, 50, W / 2 + 4)]:
            v = [bm.verts.new((x0, y0, 0)), bm.verts.new((x1, y1, 0)), bm.verts.new((x1, y1, 0.9)), bm.verts.new((x0, y0, 0.9))]
            bm.faces.new(v)
        me = bpy.data.meshes.new("boards")
        bm.to_mesh(me)
        bm.free()
        ob = self.obj("boards", me)
        me.uv_layers.new()
        for poly in me.polygons:
            for li, (u, v) in zip(poly.loop_indices, [(0, 0), (1, 0), (1, 1), (0, 1)]):
                me.uv_layers.active.data[li].uv = (u, v)
        ob.data.materials.append(self.img_mat("boards", png, 2.5))

    def _goals(self):
        white = self.mat("post", (0.95, 0.95, 0.95), rough=0.3)
        net = self.mat("net", (0.9, 0.9, 0.9), rough=0.8)
        for sx in (-1, 1):
            gx = sx * L / 2
            for yy in (-3.66, 3.66):
                bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=2.44, location=(gx, yy, 1.22))
                bpy.context.object.data.materials.append(white)
            bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=7.32, location=(gx, 0, 2.44), rotation=(math.pi / 2, 0, 0))
            bpy.context.object.data.materials.append(white)
            for (loc, rot, sz) in [((gx + sx * 2.0, 0, 1.22), (0, math.pi / 2, 0), (2.44, 7.32)),
                                   ((gx + sx * 1.0, 0, 2.44), (0, 0, 0), (2.0, 7.32)),
                                   ((gx + sx * 1.0, -3.66, 1.22), (math.pi / 2, 0, 0), (2.0, 2.44)),
                                   ((gx + sx * 1.0, 3.66, 1.22), (math.pi / 2, 0, 0), (2.0, 2.44))]:
                bpy.ops.mesh.primitive_grid_add(x_subdivisions=int(sz[0] * 7), y_subdivisions=int(sz[1] * 7), size=1,
                                                location=loc, rotation=rot)
                g = bpy.context.object
                g.scale = (sz[0], sz[1], 1)
                g.modifiers.new("w", "WIREFRAME").thickness = 0.012
                g.data.materials.append(net)

    def _sky(self):
        w = bpy.data.worlds.new("w")
        self.sc.world = w
        w.use_nodes = True
        bg = w.node_tree.nodes["Background"]
        bg.inputs["Color"].default_value = (0.006, 0.01, 0.03, 1)
        sun = bpy.data.lights.new("moon", "SUN")
        sun.energy, sun.color = 0.25, (0.6, 0.7, 1)
        so = bpy.data.objects.new("moon", sun)
        self.sc.collection.objects.link(so)
        so.rotation_euler = (0.9, 0.2, 0.6)

    # ---------- camera ----------
    def look(self, loc, at, lens):
        self.co.location = loc
        self.cam.lens = lens
        self.co.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        bpy.context.view_layer.update()
        return {"mw": [list(r) for r in self.co.matrix_world], "lens": self.cam.lens, "sensor": self.cam.sensor_width,
                "res": [self.sc.render.resolution_x, self.sc.render.resolution_y]}

    # ---------- players ----------
    def clear_players(self):
        for o in [o for o in self.sc.objects if o.name.startswith(("player", "num"))]:
            d = o.data
            bpy.data.objects.remove(o)
            if isinstance(d, bpy.types.Mesh):
                bpy.data.meshes.remove(d)
            elif d is not None:
                bpy.data.curves.remove(d)

    def player(self, pose, kit, number="", look=0):
        """kit = (shirt, sleeve, shorts, socks, number colour) as 0..1 RGB."""
        x, y, face, phase, run = pose["x"], pose["y"], pose["face"], pose["phase"], pose["run"]
        shirt, sleeve, shorts, socks, numcol = kit
        rnd = random.Random(look * 7919)
        mats = [self.mat("skin", SKINS[rnd.randrange(len(SKINS))], rough=0.6), self.mat("hair", HAIRS[rnd.randrange(len(HAIRS))], rough=0.8),
                self.mat("shirt", shirt, rough=0.55), self.mat("sleeve", sleeve, rough=0.55), self.mat("shorts", shorts, rough=0.55),
                self.mat("socks", socks, rough=0.55), self.mat("boot", (0.05, 0.05, 0.06), rough=0.3)]
        SK, HR, SH, SL, SO, SC, BT = range(7)
        bm = bmesh.new()

        def add(fn, Mx, mi, **kw):
            before = set(bm.faces)
            fn(bm, matrix=Mx, **kw)
            for f in set(bm.faces) - before:
                f.material_index = mi

        def cyl(p1, p2, r, mi):
            p1, p2 = Vector(p1), Vector(p2)
            d = p2 - p1
            Mx = Matrix.Translation((p1 + p2) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
            add(bmesh.ops.create_cone, Mx, mi, cap_ends=True, segments=10, radius1=r, radius2=r, depth=d.length)

        def sph(p, r, mi, s=(1, 1, 1)):
            add(bmesh.ops.create_uvsphere, Matrix.Translation(p) @ Matrix.Diagonal((s[0], s[1], s[2], 1)), mi,
                u_segments=14, v_segments=9, radius=r)

        def box(p, size, mi, rot_y=0.0):
            Mx = Matrix.Translation(p) @ Matrix.Rotation(rot_y, 4, "Y") @ Matrix.Diagonal((size[0], size[1], size[2], 1))
            add(bmesh.ops.create_cube, Mx, mi, size=1.0)

        a = math.radians(32) * run * math.sin(phase)
        lean = 0.12 * run
        for side, sa in ((-1, a), (1, -a)):
            hip = Vector((0, side * 0.1, 0.92))
            knee = hip + Vector((math.sin(sa) * 0.46 + 0.04 * run, 0, -0.46 * math.cos(sa)))
            bend = max(0, -sa) * 1.3 + 0.15 * run
            foot = knee + Vector((math.sin(sa - bend) * 0.46, 0, -0.46 * math.cos(sa - bend)))
            foot.z = max(foot.z, 0.07)
            cyl(hip, knee, 0.078, SK)
            mid = knee + (foot - knee) * 0.12
            cyl(knee, mid, 0.074, SK)
            cyl(mid, foot, 0.07, SC)
            box(foot + Vector((0.06, 0, -0.03)), (0.27, 0.1, 0.08), BT)
        add(bmesh.ops.create_cone, Matrix.Translation((0, 0, 0.93)) @ Matrix.Diagonal((0.85, 1.12, 1, 1)), SO,
            cap_ends=True, segments=16, radius1=0.19, radius2=0.2, depth=0.28)
        box((lean * 0.6, 0, 1.3), (0.25, 0.43, 0.56), SH, lean)
        sph((lean * 0.6, 0, 1.52), 0.2, SH, (0.7, 1.15, 0.45))
        for side, sa in ((-1, -a), (1, a)):
            s_ = Vector((lean * 0.9, side * 0.25, 1.5))
            el = s_ + Vector((math.sin(sa) * 0.3, side * 0.04, -0.28))
            hd = el + Vector((math.sin(sa) * 0.1 + 0.18 * run, side * 0.02, -0.2 + 0.1 * run))
            cyl(s_, s_ + (el - s_) * 0.55, 0.068, SL)
            cyl(s_ + (el - s_) * 0.55, el, 0.058, SK)
            cyl(el, hd, 0.05, SK)
            sph(s_, 0.075, SL)
        cyl((lean, 0, 1.56), (lean * 1.1, 0, 1.69), 0.055, SK)
        sph((lean * 1.2, 0, 1.79), 0.115, SK, (1, 0.9, 1.08))
        sph((lean * 1.2 - 0.025, 0, 1.845), 0.12, HR, (1.02, 0.94, 0.72))
        me = bpy.data.meshes.new("player")
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        for p in me.polygons:
            p.use_smooth = True
        body = bpy.data.objects.new("player", me)
        self.sc.collection.objects.link(body)
        body.location = (x, y, pose.get("z", 0.0))
        body.rotation_euler = (math.radians(pose.get("roll", 0.0)), math.radians(pose.get("pitch", 0.0)), math.radians(face))
        if number:
            fc = bpy.data.curves.new("n" + number, "FONT")
            fc.body, fc.align_x, fc.align_y, fc.size, fc.extrude, fc.font = number, "CENTER", "CENTER", 0.36, 0.004, self.font
            t = self.obj("num" + number, fc, self.mat("num", numcol, rough=0.5))
            t.parent = body
            t.location = (-0.13 - lean * 0.1, 0, 1.3)
            t.rotation_euler = (math.pi / 2, 0, -math.pi / 2)
        return body
