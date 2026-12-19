"""Spy-by-post compositor: timeline (spy_proc.py) + spy_plan -> segments; 3D clips from spy3d (render3d.cjs) + 2D map/number/quote cards,
text overlays, source chip, captions, grain -> mp4 chunks.
python3 spy_render.py segs | specs OUT.json | still T OUT.jpg | chunk K N OUT.mp4"""
import json, os, sys, subprocess
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import *
from spy_plan import P as PLAN, OV, SRC
FPS = 30; CLIPS = os.environ.get("CLIPS", "/tmp/spy/clips")
TL = json.load(open(os.environ.get("TL", "/tmp/spy/timeline.json")))
END = TL[-1]["t1"] + 3.0

def segments():
    S = []
    for k, e in enumerate(TL):
        nxt = TL[k + 1]["t0"] if k + 1 < len(TL) else END
        items = PLAN[e["part"]][e["i"]]; tot = sum(x[2] for x in items); a = 0.0 if not S else e["t0"] - 0.0
        if S: S[-1]["b"] = a
        span = nxt - a
        for j, (kind, p, share) in enumerate(items):
            b = nxt if j == len(items) - 1 else a + span * share / tot
            S.append(dict(a=a, b=b, kind=kind, p=p, part=e["part"], i=e["i"], id=f"seg_{len(S):03d}")); a = b
    return S
SEGS = segments()
CAPS = []
for e in TL:
    words = e["text"].split(); chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 7 or w.endswith((".", "?", ",", "...", ":")) and len(cur) >= 3: chunks.append(" ".join(cur)); cur = []
    if cur: chunks.append(" ".join(cur))
    L = sum(len(c) for c in chunks); t = e["t0"]
    for c in chunks:
        d = (e["t1"] - e["t0"]) * len(c) / L; CAPS.append((t, t + d, c)); t += d
LINE = {(e["part"], e["i"]): e for e in TL}

def caption(img, gt):
    for (a, b, s) in CAPS:
        if a - 0.03 <= gt < b + 0.05:
            f = font(O, 48); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
            d.text((W / 2, H - 92), s, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0, 255))
            a_ = min(1, (gt - a) / 0.08); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a_))); img.alpha_composite(lay); return

def overlay(img, sg, gt):
    key = (sg["part"], sg["i"]); ov = OV.get(key)
    if not ov: return
    e = LINE[key]; u = gt - e["t0"]; nxt = next((x["t0"] for x in TL if x["t0"] > e["t0"]), END); left = nxt - gt
    if ov[0] == "tag":
        tag(img, (90, H - 300), ov[1], u - 0.2, left, AMB, 50); tag(img, (90, H - 222), ov[2], u - 0.45, left, CY, 30)
    elif ov[0] == "big":
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle([0, 0, W, H], fill=(0, 0, 0, int(110 * min(1, u / 0.3) * min(1, left / 0.3))))
        img.alpha_composite(lay)
        mt(img, (W / 2, H / 2 - 50), ov[1], A, 150, RED if ov[1].startswith("NOT") else WHITE, u - 0.15, "slam", 0.3, left)
        mt(img, (W / 2, H / 2 + 70), ov[2], O, 44, CY, u - 0.5, "rise", 0.35, left)
    elif ov[0] == "words":
        n = len(ov[1]); dur = (e["t1"] - e["t0"])
        for j, w in enumerate(ov[1]):
            mt(img, (W / 2, H / 2 - (n - 1) * 70 + j * 140), w, A, 110, AMB if j == n - 1 else WHITE, u - j * dur / n, "slam", 0.25, left)

class Reader:
    def __init__(s, sg, start_frame):
        s.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{start_frame / FPS:.4f}", "-i", f"{CLIPS}/{sg['id']}.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        s.id = sg["id"]; s.last = None
    def next(s):
        b = s.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: s.last = Image.frombuffer("RGB", (W, H), b).convert("RGBA")
        return s.last.copy()
RD = {}
def base(sg, t):
    if sg["kind"] != "3d":
        return SHOTS[sg["kind"]](t, sg["b"] - sg["a"], **sg["p"])
    fi = int(round(t * FPS)); r = RD.get("r")
    if r is None or r.id != sg["id"] or r.fi != fi - 1:
        if r: r.p.kill()
        r = Reader(sg, fi); RD["r"] = r
    r.fi = fi; return r.next()

def frame(gt):
    k = next(i for i, s in enumerate(SEGS) if s["a"] <= gt < s["b"] or i == len(SEGS) - 1)
    sg = SEGS[k]; t = gt - sg["a"]
    im = base(sg, t)
    overlay(im, sg, gt)
    s = SRC.get(sg["part"])
    if s:
        first = next(x for x in SEGS if x["part"] == sg["part"]); last = [x for x in SEGS if x["part"] == sg["part"]][-1]
        source(im, s, gt - first["a"] - 0.8, last["b"] - gt)
    caption(im, gt)
    im = grain(im, gt, 4, 0.35)
    if gt > END - 2.0: im = Image.blend(im.convert("RGB"), Image.new("RGB", (W, H)), min(1, (gt - END + 2.0) / 1.6)).convert("RGBA")
    if gt < 0.6: im = Image.blend(Image.new("RGB", (W, H)), im.convert("RGB"), gt / 0.6).convert("RGBA")
    return im

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "segs":
        for s in SEGS: print(f'{s["a"]:7.2f} {s["b"]-s["a"]:5.2f} {s["part"]}:{s["i"]} {s["kind"]} {s["id"]}')
        n3 = sum(s["b"] - s["a"] for s in SEGS if s["kind"] == "3d"); print("END", round(END, 1), "segments", len(SEGS), "3d share", round(n3 / END, 2))
    elif cmd == "specs":
        out = []
        for s in SEGS:
            if s["kind"] == "3d": out.append(dict(s["p"], id=s["id"], dur=round(s["b"] - s["a"] + 3 / FPS, 3)))
        json.dump(out, open(sys.argv[2], "w")); print(len(out), "3d clips", round(sum(x["dur"] for x in out), 1), "s")
    elif cmd == "still":
        frame(float(sys.argv[2])).convert("RGB").save(sys.argv[3], quality=90)
    elif cmd == "chunk":
        K, N, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        nf = int(END * FPS); a = nf * K // N; b = nf * (K + 1) // N
        ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for gi in range(a, b):
            ff.stdin.write(np.asarray(frame(gi / FPS).convert("RGB"), np.uint8).tobytes())
            if (gi - a) % 600 == 0: print(K, gi - a, "/", b - a, flush=True)
        ff.stdin.close(); ff.wait()
