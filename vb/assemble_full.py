"""Villers-Bocage full video: edit (timeline from the narration word times), effects and big word-by-word subtitles.
python3 vb/assemble_full.py plan            -> /tmp/fc/edit.json (also read by vb/sound_full.py)
python3 vb/assemble_full.py frames a b [list] -> /tmp/fc/cut/cNNNNN.jpg
Inputs: /tmp/fc/sh/f_<shot>/fNNNN.png (Blender, vb/full.py), /tmp/m1/sh/m_<shot> (minute shots), /tmp/map/fr (gap map), /tmp/eu/fr (Europe), /tmp/mz/<dive|hill|attack>,
        /tmp/full/vp/ch<X>/words.json (narration after the silence cut) + vb/audio/full/ch<X>.json (script text for the subtitles)."""
import sys, os, json, math, re, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble_v3 as A3
from maprender import font, shadow_text
FPS = 24; W, H = 1920, 1080; ez = A3.ez; zoom = A3.zoom; bump = A3.bump; shake = A3.shake
VP = "/tmp/full/vp"; SCR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio/full")
CH = ["1", "2"]
WD = {c: json.load(open(f"{VP}/ch{c}/words.json")) for c in CH}
NF = {"f_dawn": 132, "f_tea": 108, "f_cup": 84, "f_barrel": 96, "f_hatch": 108, "f_bocage": 120, "f_hedge": 96, "europe": 67, "map": 302, "dive": 56}
NF.update(A3.NS)
CAEN = (1448, 688)   # Caen dot in the gap map at src 4.2 s

def words_of(c, i):
    """script words of line i with times: whisper times interpolated by character position (whisper spells numbers/names differently)"""
    txt = json.load(open(f"{SCR}/ch{c}.json"))[i][1]; sw = txt.split(); wh = WD[c][i]["words"]
    if not wh: return [(w, 0.0, 0.3) for w in sw]
    pos = np.cumsum([0] + [len(w[0]) + 1 for w in wh]); pos = pos / pos[-1]; ts = [w[1] for w in wh] + [wh[-1][2]]
    sp = np.cumsum([0] + [len(w) + 1 for w in sw]); sp = sp / sp[-1]; out = []
    for k, w in enumerate(sw): out.append((w, float(np.interp(sp[k], pos, ts)), float(np.interp(sp[k + 1], pos, ts))))
    return out

def plan():
    S = []; L = []   # segments; narration lines (chapter, line, start)
    def seg(name, src, t0, t1, s0=0.0, sp=1.0, **kw): S.append(dict(name=name, src=src, t0=round(t0, 4), t1=round(t1, 4), s0=s0, sp=sp, **kw))
    def line(c, i, t0): L.append(dict(c=c, i=i, t=round(t0, 4), dur=WD[c][i]["dur"])); return t0
    def wt(c, i, k): l = next(x for x in L if x["c"] == c and x["i"] == i); return l["t"] + words_of(c, i)[k][1]
    def end(c, i): l = next(x for x in L if x["c"] == c and x["i"] == i); return l["t"] + l["dur"]
    ev = {}
    # ---- chapter 1: cold open
    line("1", 0, 0.55); line("1", 1, end("1", 0) + 0.35); line("1", 2, end("1", 1) + 0.25); line("1", 3, end("1", 2) + 0.3)
    c_tea = wt("1", 0, 4) - 0.12; c_cup = end("1", 0) + 0.2; c_bar = wt("1", 1, 10) - 0.12; c_hat = end("1", 1) + 0.15
    seg("dawn", "f_dawn", 0.0, c_tea, 0.6, 1.0, date=1)
    seg("tea", "f_tea", c_tea, c_cup, 0.4)
    seg("cup", "f_cup", c_cup, c_bar, 0.0, 3.4 / (c_bar - c_cup))
    seg("barrel", "f_barrel", c_bar, c_hat, 0.6, 3.3 / (c_hat - c_bar))
    t_true = wt("1", 3, 5); t_lie = wt("1", 3, 11)
    seg("hatch", "f_hatch", c_hat, t_true - 0.1, 0.2)
    seg("freeze", "f_hatch", t_true - 0.1, end("1", 3) + 0.25, 0.2 + (t_true - 0.1 - c_hat), 0.0, freeze=1)
    tt = end("1", 3) + 0.25; seg("title", "title", tt, tt + 2.6); ev.update(true=t_true, lie=t_lie, title=tt, rumble=c_cup + 1.4 / (3.4 / (c_bar - c_cup)))
    # ---- chapter 2: one week after D-Day (maps + the bocage)
    C = tt + 2.6
    line("2", 0, C + 0.25); line("2", 1, end("2", 0) + 0.35); line("2", 2, end("2", 1) + 0.25); line("2", 3, end("2", 2) + 0.3)
    line("2", 4, end("2", 3) + 0.3); line("2", 5, end("2", 4) + 0.35); line("2", 6, end("2", 5) + 0.2)
    seg("europe", "europe", C, C + 67 / 24)
    m1 = end("2", 1) + 0.1; seg("caen", "map", C + 67 / 24, m1, 4.2, 0.0, caen=1)
    m2 = end("2", 2) + 0.15; seg("line", "map", m1, m2, 4.2, 1.8 / (m2 - m1))
    d1 = m2 + 56 / 24; seg("dive", "dive", m2, d1)
    h0 = wt("2", 4, 0) - 0.15; seg("bocage", "f_bocage", d1, h0, 0.2, 4.6 / (h0 - d1), label="THE BOCAGE")
    h1 = end("2", 4) + 0.2; seg("hedge", "f_hedge", h0, h1, 0.0, 3.9 / (h1 - h0), slit=1)
    g1 = end("2", 6) + 0.6; seg("gap", "map", h1, g1, 6.0, 1.6 / (g1 - h1), gap=1)
    ev.update(caen=wt("2", 1, 8), fortress=wt("2", 2, 9), bocage_w=wt("2", 3, 19), gap_w=wt("2", 6, 1), nobody=wt("2", 6, 12), total=g1)
    E = dict(fps=FPS, segs=S, lines=L, ev=ev); os.makedirs("/tmp/fc", exist_ok=True); json.dump(E, open("/tmp/fc/edit.json", "w"), indent=1); return E

_C = {}
def load(src, i):
    i = max(1, min(NF[src], i)); k = (src, i)
    if k in _C: return _C[k]
    if src.startswith(("f_", "a_")):
        pth = f"/tmp/fc/sh/{src}/f{i:04d}.png"
        if not os.path.exists(pth): pth = pth[:-3] + "jpg"
        a = A3.grade(np.asarray(Image.open(pth).convert("RGB"), np.float32) / 255)
    else: a = A3.load(src, i)
    if len(_C) > 40: _C.clear()
    _C[k] = a; return a
def src_frame(src, ts):
    f = ts * FPS + 1; i = int(math.floor(f)); u = f - i; a = load(src, i)
    if u < 0.08 or src in ("map", "europe"): return a
    return a * (1 - u) + load(src, i + 1) * u

_SL = {}
def slit(a):
    """driver's vision block: dark steel all round, a narrow letterbox of light"""
    if "m" not in _SL:
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([140, 200, W - 140, H - 300], 40, fill=255); _SL["m"] = (np.asarray(m.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255)[..., None]
    return a * _SL["m"] + (1 - _SL["m"]) * np.array([0.035, 0.037, 0.03], np.float32)

def subs(img, E, T):
    """big word-by-word subtitles: groups of up to 3 words, the spoken word turns yellow and pops"""
    for l in E["lines"]:
        if not (l["t"] - 0.05 <= T < l["t"] + l["dur"] + 0.25): continue
        ws = words_of(l["c"], l["i"]); groups = []; g = []
        for w in ws:
            g.append(w)
            if len(g) == 3 or w[0][-1] in ".,!?": groups.append(g); g = []
        if g: groups.append(g)
        rt = T - l["t"]; cur = next((gg for gg in groups if rt < gg[-1][2] + 0.12), groups[-1])
        f = font("Anton-Regular.ttf", 76); d = ImageDraw.Draw(img); txt = [w[0].upper().strip('"') for w in cur]
        widths = [d.textlength(x + " ", font=f) for x in txt]; x = W / 2 - sum(widths) / 2; y = H - 175
        for (w, t0, t1), s, wd in zip(cur, txt, widths):
            on = t0 <= rt; col = (255, 214, 40) if (on and rt < t1 + 0.1) else ((255, 255, 255) if on else (255, 255, 255))
            al = 1.0 if on else 0.0
            if al <= 0: x += wd; continue
            pop = 1 + 0.18 * max(0, 1 - (rt - t0) / 0.12); fz = font("Anton-Regular.ttf", int(76 * pop))
            ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.text((x + wd / 2 - od.textlength(s, font=fz) / 2 + 4, y + 4 - 38 * (pop - 1)), s, font=fz, fill=(0, 0, 0, 190), stroke_width=6, stroke_fill=(0, 0, 0, 190))
            od.text((x + wd / 2 - od.textlength(s, font=fz) / 2, y - 38 * (pop - 1)), s, font=fz, fill=col + (255,), stroke_width=4, stroke_fill=(10, 10, 10, 255))
            img.alpha_composite(ov); x += wd
        return


# ---------------------------------------------------------------- motion rules (vb/MOTION_RULES.md)
def eob(x, k=1.7):   # ease-out-back: overshoots a little, then settles
    x = max(0.0, min(1.0, x)) - 1; return 1 + x * x * ((k + 1) * x + k)
def mt(img, xy, txt, fname, size, col, u, kind="rise", dur=0.32, left=99.0, outd=0.2):
    """text that enters with its own move (slam/rise/drop/slide_l/slide_r), settles, and leaves (fade + drift up) before the cut.
    u = seconds since its entry, left = seconds until the cut."""
    if u < 0 or left <= 0: return
    p = eob(u / dur, 2.2 if kind == "slam" else 1.7); a = min(1.0, u / (dur * 0.45)); q = 1 - min(1.0, left / outd)
    x, y = xy; s = 1.0
    if kind == "slam": s = 1.45 - 0.45 * p
    elif kind == "rise": y += 55 * (1 - p)
    elif kind == "drop": y -= 60 * (1 - p)
    elif kind == "slide_l": x -= 140 * (1 - p)
    elif kind == "slide_r": x += 140 * (1 - p)
    y -= 22 * q * q; a *= 1 - q
    shadow_text(img, (x, y), txt, font(fname, max(8, int(size * s))), col, alpha=a)

def title_card(img_bg, k):
    a = np.asarray(img_bg, np.float32) / 255; lum = a.mean(2, keepdims=True); a = (lum * 0.8 + a * 0.2) * 0.35
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    u = k / FPS   # staggered, each line its own move and speed
    mt(im, (W / 2, 430), "ONE TIGER", "Anton-Regular.ttf", 170, (245, 240, 228), u, "slam", 0.28)
    mt(im, (W / 2, 600), "AGAINST AN ARMY", "Anton-Regular.ttf", 120, (230, 60, 50), u - 0.32, "rise", 0.36)
    mt(im, (W / 2, 730), "VILLERS-BOCAGE  ·  13 JUNE 1944", "Oswald.ttf", 40, (210, 195, 165), u - 0.75, "slide_l", 0.5)
    return im

def frame(E, g):
    T = g / FPS; S = E["segs"]; ev = E["ev"]
    sg = next((s for s in S if s["t0"] <= T < s["t1"]), S[-1]); st = T - sg["t0"]; ts = sg["s0"] + st * sg["sp"]; nm = sg["name"]; L = sg["t1"] - sg["t0"]
    if sg["src"] == "title":
        im = title_card(Image.fromarray((np.clip(load("f_hatch", 30), 0, 1) * 255).astype(np.uint8)), int(st * FPS))
        if st < 0.12: im = Image.blend(im.convert("RGB"), Image.new("RGB", (W, H), (255, 245, 225)), 0.85 * (1 - st / 0.12)).convert("RGBA")
        subs(im, E, T); return im.convert("RGB")
    a = src_frame(sg["src"], ts)
    if nm == "europe" and st < 0.25: a = a * ez(st / 0.25)
    if nm == "dive" and st < 0.3: a = a * ez(st / 0.3) + src_frame("map", 6.0) * (1 - ez(st / 0.3))
    is3d = sg["src"].startswith(("f_", "m_"))
    push = 1.0
    if is3d and not sg.get("freeze"): push = 1.03 + 0.06 * (st / L)
    if sg.get("freeze"): push = 1.0 + 0.05 * ez(st / L)
    cx, cy = 0.5, 0.5
    if sg.get("caen"): push = 1.0 + 0.35 * ez(st / max(L, 0.1)); cx, cy = 0.73, 0.62
    if sg.get("gap"): push = 1.0 + 0.28 * ez(st / max(L, 0.1)); cx, cy = 0.375, 0.67
    if nm == "line": push = 1.0 + 0.35 * (1 - ez(st / 0.8)); cx, cy = 0.73, 0.62
    push += bump(T, ev["true"], 0.05, 0.05, 0.6) + bump(T, ev["lie"], 0.08, 0.04, 0.6)
    dx = dy = 0
    if nm == "cup" or nm == "barrel":   # the ground shakes as the Tiger comes
        k = max(0.0, T - ev["rumble"]); amp = min(6.0, 2.0 + k * 1.8) if T > ev["rumble"] else 0
        r = np.random.default_rng(g); dx, dy = r.uniform(-amp, amp), r.uniform(-amp, amp)
    if dx or dy: push = max(push, 1.03)
    a = zoom(a, push, cx, cy, dx, dy)
    for i in range(1, len(S)):   # whip pans between 3D shots
        c = S[i]["t0"]; p, n_ = S[i - 1], S[i]
        if p["src"].startswith(("f_", "m_")) and n_["src"].startswith(("f_", "m_")) and not n_.get("freeze"):
            d = (T - c) * FPS
            if -3 <= d < 3: k = 1 - abs(d + 0.5) / 3.5; a = A3.hblur(a, int(90 * k), int((1 if i % 2 else -1) * 220 * k * (1 if d < 0 else -1)))
    if sg.get("freeze"):   # colour drains out of the frozen moment
        u = ez(st / 0.5); lum = a.mean(2, keepdims=True); a = a * (1 - 0.8 * u) + lum * np.array([1.05, 0.98, 0.88], np.float32) * 0.8 * u
    if sg.get("slit"): a = slit(a)
    if is3d: a = a + np.random.default_rng(g).normal(0, 0.014, (H, W, 1)).astype(np.float32)
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(img)
    if sg.get("date"):   # typewriter place card
        s1 = "13 JUNE 1944"; s2 = "VILLERS-BOCAGE, NORMANDY"; k = int(st * 18)
        shadow_text(img, (W / 2, 140), s1[:k], font("Anton-Regular.ttf", 92), (245, 238, 220), alpha=min(1, (L - st) / 0.3))
        shadow_text(img, (W / 2, 228 + 30 * (1 - ez((st - 0.85) / 0.4)) if st < 1.3 else 228), s2[:max(0, k - len(s1))], font("Oswald.ttf", 40), (230, 200, 120), alpha=min(1, (L - st) / 0.3))
    if nm == "freeze":
        mt(img, (W / 2, H * 0.36), "TRUE?", "Anton-Regular.ttf", 130, (245, 240, 228), T - ev["true"], "slam", 0.22, sg["t1"] - T)
        mt(img, (W / 2, H * 0.52), "OR A LIE?", "Anton-Regular.ttf", 130, (235, 60, 45), T - ev["lie"], "slide_r", 0.3, sg["t1"] - T)
    if sg.get("caen") and T > ev["caen"] - 0.1:   # Caen glows: the day-one target
        u = T - ev["caen"] + 0.1; w_, h_ = W / push, H / push; x0 = min(max(0, cx * W - w_ / 2), W - w_); y0 = min(max(0, cy * H - h_ / 2), H - h_)
        px, py = (CAEN[0] - x0) * push, (CAEN[1] - y0) * push
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for k in range(3):
            r = 30 + ((u * 60 + k * 40) % 120); al = int(220 * (1 - ((u * 60 + k * 40) % 120) / 120)); od.ellipse([px - r, py - r, px + r, py + r], outline=(255, 210, 60, al), width=6)
        od.ellipse([px - 16, py - 16, px + 16, py + 16], fill=(255, 220, 80, 255)); img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(1)))
        mt(img, (px, py - 95), "CAEN: DAY ONE TARGET", "Anton-Regular.ttf", 58, (255, 222, 60), u - 0.15, "drop", 0.4, sg["t1"] - T)
        mt(img, (px, py + 95), "STILL GERMAN", "Anton-Regular.ttf", 58, (235, 60, 45), T - ev["caen"] - 1.6, "slam", 0.22, sg["t1"] - T)
    if sg.get("label") and T > ev["bocage_w"] - 0.1:
        mt(img, (W / 2, 160), sg["label"], "Anton-Regular.ttf", 120, (255, 222, 60), T - ev["bocage_w"] + 0.1, "rise", 0.34, sg["t1"] - T)
    if sg.get("gap") and T > ev["gap_w"] - 0.2:
        mt(img, (W / 2, 150), "A GAP IN THE LINE", "Anton-Regular.ttf", 96, (255, 222, 60), T - ev["gap_w"] + 0.2, "slide_l", 0.38, sg["t1"] - T)
        mt(img, (W / 2, 250), "ALMOST NOBODY GUARDING IT", "Oswald.ttf", 48, (245, 240, 228), T - ev["nobody"], "rise", 0.45, sg["t1"] - T)
    subs(img, E, T)
    return img.convert("RGB")

if __name__ == "__main__":
    if sys.argv[1] == "plan":
        E = plan()
        for s in E["segs"]: print(f'{s["name"]:8s} {s["src"]:9s} {s["t0"]:6.2f}-{s["t1"]:6.2f} src {s["s0"]:.2f} x{s["sp"]:.2f}')
        print(json.dumps(E["ev"]))
    else:
        E = json.load(open("/tmp/fc/edit.json")); N = int(E["ev"]["total"] * FPS); od = "/tmp/fc/cut"; os.makedirs(od, exist_ok=True)
        a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, N)
        only = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
        for g in (only or range(a, min(b, N))):
            p = f"{od}/c{g + 1:05d}.jpg"
            if only is None and os.path.exists(p): continue
            frame(E, g).save(p, quality=92)
