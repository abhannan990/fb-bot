"""Render the 3D replay frames for one spec (needs `pip install bpy`, Blender as a Python module).

    python -m football.replay3d.render SPEC.json OUTDIR --shard 0 --of 8     # this runner's share of the frames
    python -m football.replay3d.render SPEC.json OUTDIR --frames 0,8,16       # just these frames (one Blender process)

Blender keeps memory per rebuilt player, so a shard renders in small chunks, each in a fresh process."""
import argparse
import json
import os
import subprocess
import sys

from football.replay3d.choreo import FPS, Plan

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = os.path.join(ROOT, "assets", "fonts", "Anton-Regular.ttf")
GK_A = ((0.75, 0.9, 0.1), (0.75, 0.9, 0.1), (0.1, 0.1, 0.1), (0.75, 0.9, 0.1), (0.05, 0.05, 0.05))
GK_D = ((1.0, 0.45, 0.05), (1.0, 0.45, 0.05), (1.0, 0.45, 0.05), (1.0, 0.45, 0.05), (0.05, 0.05, 0.05))
REF = ((0.02, 0.02, 0.02),) * 4 + ((1, 0.85, 0.1),)


def lin(c):
    """sRGB 0..255 -> linear 0..1 (Blender colours are linear)."""
    def f(v):
        v = v / 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(v) for v in c)


def kit(team):
    k = team["kit"]
    return tuple(lin(k[n]) for n in ("shirt", "sleeve", "shorts", "socks", "num"))


def textures(spec, d):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(d, exist_ok=True)
    pitch = os.path.join(d, "pitch.png")
    if not os.path.exists(pitch):
        S, L, W, M = 20, 105, 68, 6
        im = Image.new("RGB", ((L + 2 * M) * S, (W + 2 * M) * S), (38, 104, 46))
        g = ImageDraw.Draw(im)
        for k in range(18):
            x0 = M * S + k * L * S / 18
            g.rectangle((x0, 0, x0 + L * S / 18, im.height), fill=(44, 122, 52) if k % 2 else (36, 104, 44))
        w = int(0.12 * S) + 1
        P = lambda x, y: (M * S + x * S, M * S + y * S)
        wh = (240, 240, 240)
        rect = lambda x0, y0, x1, y1: g.rectangle((*P(x0, y0), *P(x1, y1)), outline=wh, width=w)
        rect(0, 0, L, W)
        g.line((*P(L / 2, 0), *P(L / 2, W)), fill=wh, width=w)
        c, r = P(L / 2, W / 2), 9.15 * S
        g.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=wh, width=w)
        g.ellipse((c[0] - 6, c[1] - 6, c[0] + 6, c[1] + 6), fill=wh)
        for side in (0, 1):
            x, s = (0, 1) if side == 0 else (L, -1)
            rect(min(x, x + s * 16.5), W / 2 - 20.16, max(x, x + s * 16.5), W / 2 + 20.16)
            rect(min(x, x + s * 5.5), W / 2 - 9.16, max(x, x + s * 5.5), W / 2 + 9.16)
            ps = P(x + s * 11, W / 2)
            g.ellipse((ps[0] - 6, ps[1] - 6, ps[0] + 6, ps[1] + 6), fill=wh)
            a0, a1 = (-53, 53) if side == 0 else (127, 233)
            g.arc((ps[0] - r, ps[1] - r, ps[0] + r, ps[1] + r), a0, a1, fill=wh, width=w)
        im.save(pitch)
    boards = os.path.join(d, "boards.png")
    im = Image.new("RGB", (8000, 72), (6, 8, 20))
    g = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, 52)
    items = []
    for t in (spec["home"], spec["away"]):
        fg = (255, 255, 255) if sum(t["color"]) < 480 else (16, 24, 70)
        items.append((t["name"].upper(), tuple(t["color"]), fg))
    items.insert(1, ("AH FOOTBALL", (8, 12, 30), (0, 220, 255)))
    items.append(((spec.get("league") or "LIVE DATA").upper(), (40, 10, 80), (255, 255, 255)))
    x = i = 0
    while x < im.width:
        txt, bg, fg = items[i % len(items)]
        w = int(f.getlength(txt)) + 160
        g.rectangle((x, 0, x + w, 72), fill=bg)
        g.text((x + w / 2, 36), txt, font=f, fill=fg, anchor="mm")
        x += w
        i += 1
    im.save(boards)
    return pitch, boards


def render_frames(spec, out, frames, res, spp):
    from football.replay3d.stadium import Scene
    plan = Plan(spec)
    pitch, boards = textures(spec, os.path.join(out, "_tex"))
    sc = Scene(res, spp, lin(spec["home"]["color"]), pitch, boards, FONT)
    ka, kd = kit(spec["att"]), kit(spec["def"])
    for fi in frames:
        png = os.path.join(out, f"f{fi:04d}.png")
        if os.path.exists(png):
            continue
        t = fi / FPS
        sc.clear_players()
        b = plan.ball(t)
        sc.ball.location = b
        info = {"t": t, "ball": b, "players": {}}
        for p in plan.people:
            pose = plan.pose(p, t)
            k = REF if p["team"] == "R" else (GK_A if p["team"] == "A" else GK_D) if p["gk"] else (ka if p["team"] == "A" else kd)
            sc.player(pose, k, p["no"], p["look"])
            info["players"][p["id"]] = [pose["x"], pose["y"]]
        pos, at, lens = plan.camera(t)
        info.update(sc.look(pos, at, lens))
        sc.sc.render.filepath = png
        import bpy
        bpy.ops.render.render(write_still=True)
        json.dump(info, open(os.path.join(out, f"f{fi:04d}.json"), "w"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("out")
    ap.add_argument("--frames", default="")
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--of", type=int, default=1)
    ap.add_argument("--chunk", type=int, default=int(os.environ.get("REPLAY3D_CHUNK", "5")))
    ap.add_argument("--res", default=os.environ.get("REPLAY3D_RES", "1280x720"))
    ap.add_argument("--spp", type=int, default=int(os.environ.get("REPLAY3D_SPP", "8")))
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    os.makedirs(a.out, exist_ok=True)
    res = tuple(int(v) for v in a.res.split("x"))
    if a.frames:
        render_frames(spec, a.out, [int(v) for v in a.frames.split(",") if v], res, a.spp)
        return
    n = Plan(spec).nframes
    mine = list(range(a.shard, n, a.of))
    print(f"shard {a.shard}/{a.of}: {len(mine)} of {n} frames", flush=True)
    for i in range(0, len(mine), a.chunk):
        part = mine[i:i + a.chunk]
        for attempt in range(2):
            r = subprocess.run([sys.executable, "-m", "football.replay3d.render", a.spec, a.out, "--frames",
                                ",".join(map(str, part)), "--res", a.res, "--spp", str(a.spp)],
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
            if r.returncode == 0:
                break
            print(f"frames {part[0]}..: failed ({r.stderr[-400:]}), retry", flush=True)
        print(f"{min(i + a.chunk, len(mine))}/{len(mine)} done", flush=True)


if __name__ == "__main__":
    main()
