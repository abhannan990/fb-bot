"""Zimmerit ep2 compositor: timeline (zm/proc.py) + zm/plan.py -> segments. 3D from the zimm engine (render.mjs vranges, LONG=1 WIDE=1 DPR=1.5),
light-table cards in PIL (real photos pinned on a lit table, slow camera push, loupe, counters, stamps), captions, source chip, grain.
python3 zm/render.py segs | plan3d OUT.json | still T OUT.jpg | chunk K N OUT.mp4"""
import json, os, sys, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from shots import *
from plan import P as PLAN, SRC, STAMP
FPS = 30; CLIPS = os.environ.get("CLIPS", "/tmp/zm/clips"); PH = "/tmp/zm/ph"
TL = [e for e in json.load(open("/tmp/zm/timeline.json")) if e["kind"] == "line"]
END = TL[-1]["t1"] + 3.0
SIG = (255, 90, 31); INKC = (21, 23, 26); TABLE = (238, 236, 230)

def segments():
    items = []
    for e in TL:
        for kind, prm in PLAN[(e["part"], e["i"])]: items.append([max(0.0, e["t0"] - 0.12), kind, prm, e["part"], e["i"]])
    items[0][0] = 0.0; S = []; k = 0
    while k < len(items):
        g = [x for x in items[k:] if x[0] == items[k][0] and x[3:] == items[k][3:]]; nxt = items[k + len(g)][0] if k + len(g) < len(items) else END
        span = nxt - g[0][0]; ws = [x[2].get("dur") if x[1] != "3d" else None for x in g]
        fixed = sum(w for w in ws if w); free = [w is None for w in ws].count(True); a = g[0][0]
        for (s0, kind, prm, part, i), w in zip(g, ws):
            d = w if w else (span - fixed) / max(1, free)
            S.append(dict(a=a, b=a + d, kind=kind, p=prm, part=part, i=i, sec=part, id=f"seg_{len(S):03d}")); a += d
        k += len(g)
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

def caption(img, gt):
    for (a, b, s) in CAPS:
        if a - 0.03 <= gt < b + 0.05:
            f = font(O, 48); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); tw = f.getlength(s)
            d.rounded_rectangle([W / 2 - tw / 2 - 26, H - 130, W / 2 + tw / 2 + 26, H - 52], 12, fill=(0, 0, 0, 120))
            d.text((W / 2, H - 92), s, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0, 255))
            a_ = min(1, (gt - a) / 0.08); lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a_))); img.alpha_composite(lay); return

# ---------------- light table ----------------
SC = 1.12; BW, BH = int(W * SC), int(H * SC)
def table():
    def mk():
        rng = np.random.default_rng(3); yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
        r = np.sqrt(((xx - BW / 2) / BW) ** 2 + ((yy - BH * 0.45) / BH) ** 2)
        base = np.array(TABLE, np.float32)[None, None] * np.clip(1.06 - r * 0.55, 0.62, 1.05)[..., None]
        n = rng.normal(0, 3.0, (BH // 4, BW // 4)).astype(np.float32); n = np.asarray(Image.fromarray(n).resize((BW, BH), Image.BILINEAR))
        img = Image.fromarray(np.clip(base + n[..., None], 0, 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(img)
        for x in range(0, BW, 96): d.line([(x, 0), (x, BH)], fill=(200, 204, 210, 60))
        for y in range(0, BH, 96): d.line([(0, y), (BW, y)], fill=(200, 204, 210, 60))
        return img
    return cached("table", mk).copy()
def card(w, h, col=(250, 248, 242), border=0):
    c = Image.new("RGBA", (w, h), (*col, 255))
    if border: ImageDraw.Draw(c).rectangle([0, 0, w - 1, h - 1], outline=(210, 205, 195, 255), width=2)
    return c
def pin(base, im, cx, cy, rot=0.0, blur=16, off=(8, 16)):
    im = im.rotate(rot, expand=True, resample=Image.BICUBIC); shadowed(base, im, (cx - im.size[0] / 2, cy - im.size[1] / 2), blur, off, 120)
def photo(name, w):
    def mk():
        p = Image.open(f"{PH}/{name}.jpg").convert("RGB"); h = int(p.size[1] * w / p.size[0]); p = p.resize((w, h), Image.LANCZOS)
        fr = card(w + 28, h + 28); fr.paste(p, (14, 14)); return fr
    return cached(("ph", name, w), mk)
def ttext(d, xy, s, f, col=INKC, anchor="mm"): d.text(xy, s, font=f, fill=(*col, 255), anchor=anchor)
def loupe(img, cx, cy, r, mag, a):
    if a <= 0: return
    src = img.crop((int(cx - r / mag), int(cy - r / mag), int(cx + r / mag), int(cy + r / mag))).resize((2 * r, 2 * r), Image.BICUBIC)
    m = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=int(255 * a)); lay = Image.new("RGBA", (2 * r + 40, 2 * r + 40), (0, 0, 0, 0))
    lay.paste(src, (20, 20), m); d = ImageDraw.Draw(lay); d.ellipse([14, 14, 2 * r + 26, 2 * r + 26], outline=(20, 20, 22, int(255 * a)), width=14); d.ellipse([20, 20, 2 * r + 20, 2 * r + 20], outline=(*SIG, int(255 * a)), width=4)
    hx, hy = 20 + r + r * 0.72, 20 + r + r * 0.72; shadowed(img, lay, (cx - r - 20, cy - r - 20), 14, (10, 18), int(140 * a))
    ImageDraw.Draw(img).line([(cx + r * 0.75, cy + r * 0.75), (cx + r * 1.3, cy + r * 1.3)], fill=(20, 20, 22, int(255 * a)), width=26)

def lt_static(sg):
    """the static table layer for a light-table segment (BW x BH)"""
    k, p = sg["kind"], sg["p"]; b = table(); d = ImageDraw.Draw(b); cx, cy = BW / 2, BH / 2
    if k == "photo":
        ph = photo(p["img"], {"bazooka": 640, "mine": 520}.get(p["img"], 900)); pin(b, ph, cx - 180, cy + 10, -2.5)
        t = card(560, 230); dt = ImageDraw.Draw(t); dt.rectangle([0, 0, 559, 12], fill=(*SIG, 255)); ttext(dt, (280, 95), p["title"], font(A, 72 if len(p["title"]) < 14 else 58)); ttext(dt, (280, 170), p["sub"], font(CV, 46), (60, 62, 66))
        pin(b, t, cx + 520, cy - 160, 3); ttext(d, (cx + 520, cy - 10), p["src"], font(O, 24), (90, 92, 96))
        sg["_ph"] = (cx - 180, cy + 10, ph.size)
    elif k in ("count", "stat"):
        c = card(1100, 560, border=1); dc = ImageDraw.Draw(c); dc.rectangle([0, 0, 1099, 14], fill=(*SIG, 255)); pin(b, c, cx, cy, -1.2)
        if k == "stat": ttext(d, (cx, cy - 40), p["big"], font(A, min(200, int(200 * 9 / max(9, len(p["big"])))))); ttext(d, (cx, cy + 130), p["sub"], font(CV, 64), (60, 62, 66)); ttext(d, (cx, cy + 240), p.get("src", ""), font(O, 26), (110, 112, 116))
    elif k == "words":
        pass
    elif k == "badge":
        c = card(1200, 620, border=1); pin(b, c, cx, cy, 1.0); ttext(d, (cx, cy - 210), "TANK DESTRUCTION BADGE", font(A, 70)); ttext(d, (cx, cy + 215), "one silver stripe for every tank destroyed by a man on foot", font(CV, 48), (60, 62, 66))
    elif k == "doc":
        c = card(1000, 720, (246, 240, 226), 1); dc = ImageDraw.Draw(c)
        for i, s in enumerate(p["lines"]): ttext(dc, (500, 120 + i * 100), s, font(BO, 66 if i < 2 else 54))
        dc.line([(120, 420), (880, 420)], fill=(40, 40, 40, 255), width=3)
        for j in range(5): dc.line([(140, 480 + j * 42), (140 + 600 - (j % 3) * 120, 480 + j * 42)], fill=(150, 150, 150, 255), width=8)
        pin(b, c, cx, cy, -2)
    elif k == "recipe":
        c = card(1240, 760, (252, 250, 244), 1); dc = ImageDraw.Draw(c); dc.rectangle([0, 0, 1239, 14], fill=(*SIG, 255)); ttext(dc, (620, 80), "ZIMMERIT: THE RECIPE", font(A, 64))
        for j in range(6): dc.line([(60, 150 + j * 100), (1180, 150 + j * 100)], fill=(176, 206, 230, 255), width=2)
        pin(b, c, cx, cy, -0.8)
    elif k == "men":
        c = card(1300, 640, border=1); pin(b, c, cx, cy, 0.6)
    elif k == "graph":
        c = card(1300, 720, border=1); dc = ImageDraw.Draw(c); dc.rectangle([0, 0, 1299, 14], fill=(*SIG, 255)); ttext(dc, (650, 80), "MAGNET GRIP vs DISTANCE", font(A, 60))
        dc.line([(150, 600), (1200, 600)], fill=(30, 30, 30, 255), width=4); dc.line([(150, 600), (150, 150)], fill=(30, 30, 30, 255), width=4)
        for mm in range(0, 11, 2): x = 150 + mm * 100; dc.line([(x, 600), (x, 615)], fill=(30, 30, 30, 255), width=3); ttext(dc, (x, 650), f"{mm} mm", font(O, 30))
        ttext(dc, (90, 380), "GRIP", font(O, 30)); pin(b, c, cx, cy, -0.6)
    elif k == "flags":
        for j, (n, s) in enumerate(p["rows"]):
            c = card(1100, 220, border=1); dc = ImageDraw.Draw(c); dc.rectangle([0, 0, 18, 219], fill=(120, 124, 130, 255)); ttext(dc, (60, 80), n, font(A, 80), anchor="lm"); ttext(dc, (64, 165), s, font(CV, 50), (60, 62, 66), anchor="lm")
            pin(b, c, cx - 60, cy - 150 + j * 300, (-1) ** j * 1.2)
    elif k == "order":
        c = card(1240, 740, (246, 240, 226), 1); dc = ImageDraw.Draw(c); ttext(dc, (620, 90), "ORDER: STOP ZIMMERIT", font(BO, 60))
        for j, (dte, s) in enumerate(p["rows"]): ttext(dc, (140, 260 + j * 210), dte, font(A, 80), anchor="lm"); ttext(dc, (720, 268 + j * 210), s, font(CV, 60), (50, 52, 56), anchor="lm")
        pin(b, c, cx, cy, -1.2)
    elif k == "stamp":
        c = card(1240, 640, (246, 240, 226), 1); dc = ImageDraw.Draw(c); ttext(dc, (620, 160), "RUMOUR:", font(BO, 70)); ttext(dc, (620, 250), "\"a hit sets the paste on fire\"", font(CV, 72), (40, 42, 46))
        pin(b, c, cx, cy, 1.2)
    elif k == "xcards":
        for j, s in enumerate(p["items"]):
            c = card(760, 360, border=1); ttext(ImageDraw.Draw(c), (380, 180), s, font(A, 96)); pin(b, c, cx - 430 + j * 860, cy - 20, (-1) ** j * 2.5)
    return b

def lt_frame(sg, t):
    dur = sg["b"] - sg["a"]; k, p = sg["kind"], sg["p"]
    st = cached(("st", sg["id"]), lambda: lt_static(sg))
    z = 1.0 + 0.06 * eo(t / max(1.0, dur)); sw, sh = BW / SC / z, BH / SC / z; ox = (BW - sw) / 2 + 30 * math.sin(t * 0.3); oy = (BH - sh) / 2
    img = st.crop((int(ox), int(oy), int(ox + sw), int(oy + sh))).resize((W, H), Image.BICUBIC)
    left = dur - t; cx, cy = W / 2, H / 2
    if k == "photo":
        u, v = p.get("loupe", (0.5, 0.5)); px, py, (pw, ph) = sg["_ph"]
        sx = (px - pw / 2 + 14 + u * (pw - 28) - ox) * W / sw; sy = (py - ph / 2 + 14 + v * (ph - 28) - oy) * H / sh
        loupe(img, sx, sy, 170, 2.2, eo((t - 0.8) / 0.4) * min(1, left / 0.25))
    elif k == "count":
        n = p["n"]; val = int(round(n * eo(t / max(0.4, dur * 0.7)))); s = f"{val:,}"
        mt(img, (cx, cy - 50), s, A, 230, INKC, t - 0.05, "slam", 0.25, left, stroke=0); mt(img, (cx, cy + 120), p["unit"], A, 80, SIG, t - 0.3, "rise", 0.3, left, stroke=0)
        mt(img, (cx, cy + 210), p.get("sub", ""), CV, 52, (60, 62, 66), t - 0.5, "rise", 0.3, left, stroke=0)
    elif k == "words":
        n = len(p["w"])
        for j, w in enumerate(p["w"]): mt(img, (cx, cy - (n - 1) * 90 + j * 180), w, A, 150, SIG if j == n - 1 else INKC, t - j * dur / (n + 0.6), "slam", 0.22, left, stroke=0)
    elif k == "badge":
        d = ImageDraw.Draw(img); nb = min(5, 1 + int(t / 0.55))
        for j in range(nb):
            y = cy - 120 + j * 62; d.rounded_rectangle([cx - 330, y, cx + 330, y + 50], 6, fill=(200, 204, 208, 255), outline=(60, 62, 66, 255), width=3)
            for q in range(14): d.line([(cx - 320 + q * 46, y + 6), (cx - 320 + q * 46 + 20, y + 44)], fill=(170, 174, 178, 255), width=3)
            d.rectangle([cx - 70, y + 14, cx + 60, y + 36], fill=(20, 20, 22, 255)); d.rectangle([cx - 30, y + 6, cx + 30, y + 18], fill=(20, 20, 22, 255)); d.line([(cx + 30, y + 12), (cx + 110, y + 10)], fill=(20, 20, 22, 255), width=5)
    elif k == "doc":
        stamp(img, (cx + 330, cy + 220), p["stamp"], t - 0.9, SIG, 110, -12)
    elif k == "recipe":
        R = [("BARIUM SULFATE", 40), ("PVA GLUE", 25), ("OCHRE", 15), ("ZINC SULFIDE", 10), ("SAWDUST", 10)]
        d = ImageDraw.Draw(img); x0, y0 = cx - 520, cy - 230
        for j, (nme, pc) in enumerate(R[:p["upto"]]):
            u = t - (0.15 + j * 0.45 if p["upto"] == 2 else (0.15 + (j - 2) * 0.55 if j >= 2 else -5)); a = cl(u / 0.3)
            if a <= 0: continue
            y = y0 + j * 100; d.text((x0, y), nme, font=font(A, 54), fill=(*INKC, int(255 * a)), anchor="lm")
            L = 420 * pc / 40 * eo(u / 0.5); d.rectangle([x0 + 520, y - 22, x0 + 520 + L, y + 22], fill=(*SIG, int(255 * a))); d.text((x0 + 540 + L, y), f"{pc}%", font=font(A, 50), fill=(*INKC, int(255 * a)), anchor="lm")
    elif k == "men":
        d = ImageDraw.Draw(img)
        for j in range(3):
            a = cl((t - 0.2 - j * 0.35) / 0.25)
            if a <= 0: continue
            x = cx - 330 + j * 330; y = cy + 10; c = (*INKC, int(255 * a))
            d.ellipse([x - 38, y - 210, x + 38, y - 134], fill=c); d.rounded_rectangle([x - 70, y - 124, x + 70, y + 60], 30, fill=c); d.rectangle([x - 60, y + 50, x - 12, y + 200], fill=c); d.rectangle([x + 12, y + 50, x + 60, y + 200], fill=c)
        mt(img, (cx, cy - 330), "200 KG OF PASTE", A, 96, SIG, t - 0.1, "slam", 0.25, left, stroke=0); mt(img, (cx, cy + 285), "= three grown men", CV, 60, (60, 62, 66), t - 1.3, "rise", 0.3, left, stroke=0)
    elif k == "graph":
        d = ImageDraw.Draw(img); u = eo(t / max(0.5, dur * 0.6)); pts = []
        gx0, gy0 = cx - 650 + 150, cy - 360 + 600
        for q in range(int(200 * u) + 1):
            mm = q / 20.0; g = 1 / (1 + mm / 1.2) ** 3; pts.append((gx0 + mm * 100, gy0 - 420 * g))
        if len(pts) > 1: d.line(pts, fill=(*SIG, 255), width=10, joint="curve")
        if t > dur * 0.55: a = cl((t - dur * 0.55) / 0.3); x6 = gx0 + 600; d.line([(x6, gy0), (x6, gy0 - 400)], fill=(30, 30, 30, int(255 * a)), width=4)
        mt(img, (gx0 + 760, gy0 - 300), "6 mm paste:", CV, 56, INKC, t - dur * 0.55, "rise", 0.3, left, stroke=0); mt(img, (gx0 + 760, gy0 - 230), "almost no grip", CV, 56, SIG, t - dur * 0.6, "rise", 0.3, left, stroke=0)
    elif k == "flags":
        for j in range(len(p["rows"])): stamp(img, (cx + 380, cy - 150 + j * 300), "NO", t - 0.4 - j * 0.6, (120, 124, 130), 90, -8)
    elif k == "order":
        for j in range(len(p["rows"])): stamp(img, (cx + 420, cy - 40 + j * 210 - 120), "STOP", t - 0.4 - j * 1.6, SIG, 80, -10)
    elif k == "stamp":
        stamp(img, (cx, cy + 90), p["text"], t - 0.5, SIG, 150, -9); mt(img, (cx, cy + 250), p["sub"], CV, 56, INKC, t - 1.2, "rise", 0.3, left, stroke=0)
    elif k == "xcards":
        d = ImageDraw.Draw(img)
        for j in range(len(p["items"])):
            a = eo((t - 0.6 - j * 0.35) / 0.2); x = cx - 430 + j * 860
            if a > 0: d.line([(x - 300, cy - 140), (x - 300 + 600 * a, cy + 100 - 240 * (1 - a) * 0)], fill=(*SIG, 255), width=22)
    return img

# ---------------- 3D frames ----------------
class Reader:
    def __init__(s, sg, fi):
        s.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{fi / FPS:.4f}", "-i", f"{CLIPS}/seg_{sg['n3']:03d}.mp4", "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        s.id = sg["id"]; s.last = None; s.fi = fi - 1
    def next(s):
        b = s.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: s.last = Image.frombuffer("RGB", (W, H), b).convert("RGBA")
        return s.last.copy() if s.last else Image.new("RGBA", (W, H), (0, 0, 0, 255))
n3 = 0
for s in SEGS:
    if s["kind"] == "3d": s["n3"] = n3; n3 += 1
RD = {}
def base(sg, t):
    if sg["kind"] != "3d": return lt_frame(sg, t)
    fi = int(round(t * FPS)); r = RD.get("r")
    if r is None or r.id != sg["id"] or r.fi != fi - 1:
        if r: r.p.kill()
        r = Reader(sg, fi); RD["r"] = r
    r.fi = fi; return r.next()

def frame(gt):
    k = next(i for i, s in enumerate(SEGS) if s["a"] <= gt < s["b"] or i == len(SEGS) - 1)
    sg = SEGS[k]; t = gt - sg["a"]; im = base(sg, t)
    if (sg["part"], sg["i"]) in STAMP and sg["kind"] == "3d":
        a, b2 = STAMP[(sg["part"], sg["i"])]; left = sg["b"] - gt
        tag(im, (90, 120), a, t - 0.3, left, AMB, 54); tag(im, (90, 200), b2, t - 0.6, left, WHITE, 34)
    s = SRC.get(sg["sec"])
    if s and sg["kind"] != "3d":
        source(im, s.replace("Source: ", ""), t - 0.4, sg["b"] - gt)
    caption(im, gt)
    im = grain(im, gt, 4, 0.3)
    if gt > END - 2.0: im = Image.blend(im.convert("RGB"), Image.new("RGB", (W, H)), min(1, (gt - END + 2.0) / 1.6)).convert("RGBA")
    if gt < 0.5: im = Image.blend(Image.new("RGB", (W, H)), im.convert("RGB"), gt / 0.5).convert("RGBA")
    return im

if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "segs":
        for s in SEGS: print(f'{s["a"]:7.2f} {s["b"]-s["a"]:5.2f} {s["part"]}:{s["i"]} {s["kind"]:7s} {s.get("p",{}).get("b","")}')
        n = sum(s["b"] - s["a"] for s in SEGS if s["kind"] == "3d"); print("END", round(END, 1), "segments", len(SEGS), "3d share", round(n / END, 2))
    elif cmd == "plan3d":
        out = [dict(start=round(s["a"], 4), end=round(s["b"] + 2 / FPS, 4), b=s["p"]["b"], p=s["p"]["p"]) for s in SEGS if s["kind"] == "3d"]
        json.dump(out, open(sys.argv[2], "w")); print(len(out), "3d shots", round(sum(x["end"] - x["start"] for x in out), 1), "s")
    elif cmd == "ranges":   # "i:from:to" list for render.mjs vranges, split into N groups
        N = int(sys.argv[2]); R = [(s["n3"], s["a"], s["b"] + 2 / FPS) for s in SEGS if s["kind"] == "3d"]; tot = sum(b - a for _, a, b in R); groups = [[] for _ in range(N)]; acc = 0
        for r in R: groups[min(N - 1, int(acc / tot * N))].append(f"{r[0]}:{r[1]:.4f}:{r[2]:.4f}"); acc += r[2] - r[1]
        for g in groups: print(",".join(g))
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
