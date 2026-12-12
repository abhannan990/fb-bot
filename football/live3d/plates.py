"""Before kick-off: render this match's 3D stadium views (home colours, both clubs on the LED boards) for the
live 3D pitch. Needs Blender as a Python module (pip install bpy, Python 3.13).

    python -m football.live3d.plates --league eng.1 --event 740000 OUTDIR
"""
import argparse
import json
import math
import os

from football.live3d import SCALE, SIZE, VIEWS


GK = [(250, 220, 30), (40, 200, 90), (230, 90, 200)]      # keeper kits: pick ones far from both teams


def _far(c, spec):
    return all(sum((x - y) ** 2 for x, y in zip(c, spec[s]["color"])) ** 0.5 > 150 for s in ("home", "away"))


def brighten_crowd(bpy, k=2.4):
    """The replay camera is close to the stands; the live views are far away, where the crowd reads as a dark mass.
    Lift the crowd colours and let them glow a little so the stands look full."""
    m = bpy.data.materials.get("crowd")
    if not m:
        return
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == "VALTORGB":
            for e in n.color_ramp.elements:
                e.color = tuple(min(1.0, c * k) for c in e.color[:3]) + (1,)
            b = nt.nodes["Principled BSDF"]
            nt.links.new(n.outputs["Color"], b.inputs["Emission Color"])
            for l in list(b.inputs["Emission Strength"].links):
                nt.links.remove(l)
            b.inputs["Emission Strength"].default_value = 0.35
    for name in ("roof", "flood"):          # seen from the high live cameras the roof edge is a hard white bar
        o = bpy.data.objects.get(name)
        if o:
            o.hide_render = True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--league", required=True)
    ap.add_argument("--event", required=True)
    ap.add_argument("out")
    ap.add_argument("--spp", type=int, default=int(os.environ.get("LIVE3D_SPP", "16")))
    a = ap.parse_args()
    from football.data import Match
    m = Match(a.league, a.event)
    m.load()
    info = m.info
    teams = {t["side"]: t for t in info["teams"]}
    col = lambda side: list((info.get("lineups") or {}).get(side, {}).get("kit") or teams[side].get("color") or (200, 30, 40))
    spec = {"home": {"name": teams["home"].get("short") or teams["home"]["name"], "color": col("home")},
            "away": {"name": teams["away"].get("short") or teams["away"]["name"], "color": col("away")},
            "league": info.get("league") or ""}
    render_all(spec, a.out, a.spp)


def render_all(spec, out, spp, views=True):
    os.makedirs(out, exist_ok=True)
    from football.replay3d.render import FONT, lin, textures
    from football.replay3d.stadium import Scene
    import bpy
    pitch, boards = textures(spec, os.path.join(out, "_tex"))
    sc = Scene((SIZE[0] * SCALE, SIZE[1] * SCALE), spp, lin(spec["home"]["color"]), pitch, boards, FONT)
    sc.ball.hide_render = True
    if os.environ.get("LIVE3D_THREADS"):          # leave CPU for a stream that may already be running
        sc.sc.render.threads_mode = "FIXED"
        sc.sc.render.threads = int(os.environ["LIVE3D_THREADS"])
    brighten_crowd(bpy)
    for name, (pos, at, lens) in (VIEWS.items() if views else ()):
        cam = sc.look(pos, at, lens)
        tmp = os.path.join(out, f"_{name}.png")
        sc.sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        json.dump(cam, open(os.path.join(out, f"{name}.json"), "w"))
        os.replace(tmp, os.path.join(out, f"{name}.png"))      # appears only when complete
        print(f"3D view {name} ready", flush=True)
    from football.replay3d.render import kit as kit3d
    from football.replay3d.spec import _kit
    keepers = ([c for c in GK if _far(c, spec)] + GK)[:2]
    gk = lambda c: {"shirt": c, "sleeve": c, "shorts": c, "socks": c, "num": (20, 20, 20)}
    kits = {"home": _kit(spec["home"]["color"]), "away": _kit(spec["away"]["color"]),
            "home_gk": gk(keepers[0]), "away_gk": gk(keepers[1])}
    sprites(sc, {k: kit3d({"kit": v}) for k, v in kits.items()}, out)


DIRS = 8                    # facing directions (every 45 degrees, 0 = running to the right of the screen)
PHASES = 6                  # running cycle steps; row 0 = standing
PXM = 100                   # sprite pixels per metre
ELEV = 24.0                 # degrees: about the height of the live cameras


def sprites(sc, kits, out):
    """All players for the live 3D pitch in one go: per kit a sheet of DIRS x (PHASES + 1) little 3D footballers,
    rendered from the live camera height on a transparent background -> kit_<name>.png + sprites.json."""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    for o in list(sc.sc.objects):
        if o is not sc.co:
            o.hide_render = True
    sc.sc.render.film_transparent = True
    sun = bpy.data.lights.new("spr_sun", "SUN")
    sun.energy = 4.5
    so = bpy.data.objects.new("spr_sun", sun)
    sc.sc.collection.objects.link(so)
    so.rotation_euler = (math.radians(40), 0, math.radians(-25))
    fill = bpy.data.lights.new("spr_fill", "SUN")
    fill.energy = 1.2
    fo = bpy.data.objects.new("spr_fill", fill)
    sc.sc.collection.objects.link(fo)
    fo.rotation_euler = (math.radians(60), 0, math.radians(160))
    CW, RS = 2.4, 7.0                                  # cell width, row spacing (metres)
    rows = PHASES + 1
    vstep = RS * math.sin(math.radians(ELEV))
    width_m, height_m = DIRS * CW, rows * vstep + 0.6
    sc.sc.render.resolution_x, sc.sc.render.resolution_y = int(width_m * PXM), int(height_m * PXM)
    cam = sc.cam
    cam.type = "ORTHO"
    cam.ortho_scale = max(width_m, height_m)
    el = math.radians(ELEV)
    cy = (rows - 1) * RS / 2
    centre = Vector((DIRS * CW / 2 - CW / 2, cy, 0.9))
    d = Vector((0, -math.cos(el), math.sin(el)))
    sc.co.location = centre + d * 80
    sc.co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    meta = {"dirs": DIRS, "phases": PHASES, "kits": {}}
    R = sc.sc.render
    for kname, kit in kits.items():
        sc.clear_players()
        cells = []
        for r in range(rows):
            for c in range(DIRS):
                run = 0.12 if r == 0 else 1.0
                ph = 0.0 if r == 0 else (r - 1) * 2 * math.pi / PHASES
                x, y = c * CW, r * RS
                sc.player({"x": x, "y": y, "face": c * 360 / DIRS, "phase": ph, "run": run}, kit, look=c + r * 3)
                foot = world_to_camera_view(sc.sc, sc.co, Vector((x, y, 0)))
                fx, fy = foot.x * R.resolution_x, (1 - foot.y) * R.resolution_y
                cells.append([int(fx - CW * PXM / 2), int(fy - 2.2 * PXM), int(CW * PXM), int(2.45 * PXM),
                              round(CW * PXM / 2, 1), round(2.2 * PXM, 1)])
        R.filepath = os.path.join(out, f"_kit_{kname}.png")
        bpy.ops.render.render(write_still=True)
        os.replace(R.filepath, os.path.join(out, f"kit_{kname}.png"))
        meta["kits"][kname] = cells
        print(f"3D players {kname} ready", flush=True)
    meta["pxm"] = PXM
    json.dump(meta, open(os.path.join(out, "sprites.json"), "w"))


if __name__ == "__main__":
    main()
