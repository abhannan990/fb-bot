"""Render the episode: timeline (proc.py) + plan -> segments -> frames (shots + camera drift + source chip + captions + grain) -> mp4 chunks.
python3 render.py segs                 # print segment list
python3 render.py chunk K N OUT.mp4    # render chunk K of N (video only)
python3 render.py still T OUT.jpg       # one frame at time T"""
import json, math, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import *
from plan import P as PLAN, HEAD, SRC
FPS = 30
TL = json.load(open(os.environ.get("TL", "/tmp/news/timeline.json")))
END = TL[-1]["t1"] + 2.5

def segments():
    S = []
    for k, e in enumerate(TL):
        nxt = TL[k + 1]["t0"] if k + 1 < len(TL) else END
        if e["kind"] == "head":
            num, title, sub = HEAD[(e["part"], e["i"])]
            S.append(dict(a=e["t0"], b=nxt, shot="header", p=dict(num=num, title=title, sub=sub, tint=TINT.get(e["part"], (24, 30, 44)), seed=len(S)), part=e["part"], i=e["i"], head=True)); continue
        items = PLAN[e["part"]][e["i"]]; tot = sum(x[2] for x in items); a = e["t0"]
        if not S and a > 0: a = 0.0
        if S and S[-1]["b"] < a: S[-1]["b"] = a
        for j, (shot, p, share) in enumerate(items):
            b = nxt if j == len(items) - 1 else a + (nxt - e["t0"]) * share / tot
            S.append(dict(a=a, b=b, shot=shot, p=p, part=e["part"], i=e["i"], head=False)); a = b
    return S
SEGS = segments()
CAPS = []
for e in TL:
    if e["kind"] != "line": continue
    words = e["text"].split(); chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 7 or w.endswith((".", "?", ",")) and len(cur) >= 3: chunks.append(" ".join(cur)); cur = []
    if cur: chunks.append(" ".join(cur))
    L = sum(len(c) for c in chunks); t = e["t0"]
    for c in chunks:
        d = (e["t1"] - e["t0"]) * len(c) / L; CAPS.append((t, t + d, c)); t += d

def caption(img, gt):
    for (a, b, s) in CAPS:
        if a - 0.03 <= gt < b + 0.05:
            f = font(O, 50); u = gt - a
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            tw = f.getlength(s); d.rounded_rectangle([W / 2 - tw / 2 - 26, H - 128, W / 2 + tw / 2 + 26, H - 56], 12, fill=(0, 0, 0, 150))
            d.text((W / 2, H - 92), s, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 255))
            a_ = min(1, u / 0.08); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a_))); img.alpha_composite(lay); return

def src_for(sg):
    return SRC.get((sg["part"], sg["i"])) or SRC.get(sg["part"])

def frame(gt):
    k = next(i for i, s in enumerate(SEGS) if s["a"] <= gt < s["b"] or i == len(SEGS) - 1)
    sg = SEGS[k]; t = gt - sg["a"]; dur = sg["b"] - sg["a"]
    im = SHOTS[sg["shot"]](t, dur, **sg["p"])
    # camera drift: alternate push-in / pull-out with a little pan, plus a 4-frame punch at the cut
    if not sg["head"]:
        z0, z1 = (1.0, 1.06) if k % 2 == 0 else (1.06, 1.0); z = lerp(z0, z1, ez(t / dur)) * (1 + 0.05 * max(0, 1 - t / 0.13))
        px = (k * 37 % 21 - 10) * 3 * ez(t / dur); py = (k * 53 % 13 - 6) * 2 * ez(t / dur)
        cw, ch = W / z, H / z; l = (W - cw) / 2 + px; u = (H - ch) / 2 + py
        l = min(max(l, 0), W - cw); u = min(max(u, 0), H - ch)
        im = im.crop((int(l), int(u), int(l + cw), int(u + ch))).resize((W, H), Image.BILINEAR)
    left = dur - t
    s = src_for(sg)
    if s and not sg["head"]:
        first = SEGS.index(next(x for x in SEGS if src_for(x) == s and not x["head"]));
        source(im, s, gt - SEGS[first]["a"] - 0.6, 99)
    caption(im, gt)
    im = grain(im, gt, 5, 0.45)
    if t < 2 / FPS and sg["head"]: im = flash(im, 0.35)
    return im

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "segs":
        for s in SEGS: print(f'{s["a"]:7.2f} {s["b"]-s["a"]:5.2f} {s["part"]}:{s["i"]} {s["shot"]}')
        print("END", END, "segments", len(SEGS))
    elif cmd == "still":
        frame(float(sys.argv[2])).convert("RGB").save(sys.argv[3], quality=90)
    elif cmd == "chunk":
        K, N, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        nf = int(END * FPS); a = nf * K // N; b = nf * (K + 1) // N
        if len(sys.argv) > 6: a, b = int(sys.argv[5]), int(sys.argv[6])
        ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for gi in range(a, b):
            ff.stdin.write(np.asarray(frame(gi / FPS).convert("RGB"), np.uint8).tobytes())
            if (gi - a) % 300 == 0: print(K, gi - a, "/", b - a, flush=True)
        ff.stdin.close(); ff.wait()
