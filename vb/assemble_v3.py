"""Villers-Bocage minute v3 (v2 + modern Europe opening map, gunsight POV, moving soldiers, new explosions): faster cut driven by the narration word times, map zooms, mini-map, motion graphics and
camera-style editing on every shot (push-ins, punch-ins on key words, whip pans, slow motion, shake, flashes, colour split).
python3 vb/assemble_v2.py plan   -> /tmp/v3/edit_v3.json (also used by vb/sound_v2.py)
python3 vb/assemble_v2.py frames [a b]   -> /tmp/v2/cut/cNNNNN.jpg
Inputs: /tmp/m1/sh/m_<shot>/fNNNN.png (3D, Blender), /tmp/map/fr (maprender gap), /tmp/mz/<dive|hill|attack> (mapzoom), /tmp/t10/fr_g (10 s test, graded),
        /tmp/v2/vp/words.json (narration lines after vb/voice_post.py)"""
import sys, os, json, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mograph as MG
FPS = 24; W, H = 1920, 1080
WD = json.load(open("/tmp/v2/vp/words.json"))
# ---------------------------------------------------------------- timeline
GAPS = [None, 0.15, 0.25, 0.2, 0.55, None, None, None, None]
def plan():
    L = {}
    L[0] = 1.55
    for i in (1, 2, 3, 4): L[i] = L[i - 1] + WD[i - 1]["dur"] + GAPS[i]
    def w(i, k): return L[i] + [x[1] for x in WD[i]["words"]][k]
    S = []   # name, source, t0, t1, src_t0 (s, source time), speed, extra
    def seg(name, src, t0, t1, s0=0.0, sp=1.0, **kw): S.append(dict(name=name, src=src, t0=round(t0, 4), t1=round(t1, 4), s0=s0, sp=sp, **kw))
    seg("cold", "m_hit", 0.0, 1.5, 0.12, 0.5, title=1)
    seg("europe", "europe", 1.5, 1.5 + 67 / 24)
    seg("map", "map", 1.5 + 67 / 24, 10.3, 4.2, 8.4 / (10.3 - 1.5 - 67 / 24))
    seg("dive", "dive", 10.3, 10.3 + 56 / 24)
    t = 10.3 + 56 / 24
    e_eng = w(3, 4); seg("street", "m_street", t, e_eng - 0.3, 0.0, 1.0, mini="town")
    seg("crew", "m_crew", e_eng - 0.3, e_eng + 1.2, 0.3, 1.0, mini="town")
    e_cof = w(3, 12); seg("cafe", "m_cafe", e_eng + 1.2, L[4] + 0.05, 1.2, 1.0, mini="town")
    p0 = L[4] + 0.05; seg("pan", "m_pan", p0, p0 + 2.9, 0.4, 4.1 / 2.9, mini="hill")
    hm = p0 + 2.9; seg("hillmap", "hill", hm, hm + 54 / 24)
    L[5] = hm + 0.4; h1 = hm + 54 / 24
    seg("hill", "m_hill", h1, w(5, 15) - 0.25, 0.3)
    seg("hill2", "m_hill2", w(5, 15) - 0.25, w(5, 15) + 2.1, 0.0)
    L[6] = L[5] + WD[5]["dur"] + 0.3
    a0 = S[-1]["t1"]; f0 = w(6, 10) - 0.05; seg("attack", "attack", a0, f0, 0.0, 50 / 24 / (f0 - a0))
    boom = f0 + 0.65; seg("sight", "m_sight", f0, boom + 0.1, 0.85)
    seg("hit", "m_hit", boom + 0.1, w(6, 16) - 0.05, 0.25, 0.6)
    seg("burn", "t10", w(6, 16) - 0.05, w(6, 16) + 1.25, 164 / 24)
    b0 = S[-1]["t1"]; L[7] = b0 + 0.05
    seg("bounce", "m_bounce", b0, b0 + 3.2, 0.3)
    L[8] = S[-1]["t1"] + 0.25
    seg("tail", "t10", S[-1]["t1"], L[8] + 3.0, 125 / 24, 1.0)
    seg("end", "end", S[-1]["t1"], S[-1]["t1"] + 2.3)
    hit = S[[s["name"] for s in S].index("hit")]["t0"] + (0.35 - 0.25) / 0.6
    ev = dict(boom=boom, hit=hit, bounces=[b0 + (x - 0.3) for x in (0.55, 1.75, 2.95)], total=S[-1]["t1"],
              lines={str(i): L[i] for i in L}, words={"engines": e_eng, "nobody": w(4, 1), "one tank": L[8], "column": w(8, 5), "tiger": w(5, 9),
                                                     "wittmann": w(5, 15), "villers": w(2, 9), "explodes": w(6, 12)})
    E = dict(fps=FPS, segs=S, ev=ev); json.dump(E, open("/tmp/v3/edit_v3.json", "w"), indent=1); return E
# ---------------------------------------------------------------- sources
yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - 0.28 * np.clip(np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) - 0.55, 0, 1) ** 1.6)[..., None].astype(np.float32)
def grade(a):
    a = a ** 0.97; a = 0.5 + (a - 0.5) * 1.1; lum = a.mean(2, keepdims=True)
    a = a * np.array([1.04, 1.0, 0.94], np.float32) + (lum < 0.35) * np.array([-0.01, 0.0, 0.02], np.float32); a = lum + (a - lum) * 0.9; return a * VIG
NS = {"m_hit": 86, "m_street": 82, "m_crew": 58, "m_cafe": 127, "m_pan": 108, "m_hill": 77, "m_hill2": 77, "m_fire": 65, "m_bounce": 98, "map": 302, "europe": 67, "m_sight": 48, "dive": 56, "hill": 54, "attack": 50, "t10": 240}
_C = {}
def load(src, i):
    i = max(1, min(NS[src], i)); k = (src, i)
    if k in _C: return _C[k]
    if src.startswith("m_"): a = grade(np.asarray(Image.open(f"/tmp/m1/sh/{src}/f{i:04d}.png").convert("RGB"), np.float32) / 255)
    elif src == "map": a = np.asarray(Image.open(f"/tmp/map/fr/f_{i:05d}.png").convert("RGB"), np.float32) / 255
    elif src == "europe": a = np.asarray(Image.open(f"/tmp/eu/fr/f{i:04d}.jpg").convert("RGB"), np.float32) / 255
    elif src == "t10": a = np.asarray(Image.open(f"/tmp/t10/fr_g/g{i:04d}.jpg").convert("RGB"), np.float32) / 255
    else: a = np.asarray(Image.open(f"/tmp/mz/{src}/f{i:04d}.jpg").convert("RGB"), np.float32) / 255
    if len(_C) > 40: _C.clear()
    _C[k] = a; return a
def src_frame(src, ts):
    """fractional source time -> blended frame (smooth slow motion)"""
    f = ts * FPS + 1; i = int(math.floor(f)); u = f - i
    a = load(src, i)
    if u < 0.08 or src in ("map", "europe"): return a
    return a * (1 - u) + load(src, i + 1) * u
# ---------------------------------------------------------------- effects
def zoom(a, s, cx=0.5, cy=0.5, dx=0, dy=0):
    if abs(s - 1) < 1e-3 and dx == 0 and dy == 0: return a
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); w, h = W / s, H / s
    x0 = cx * W - w / 2 + dx; y0 = cy * H - h / 2 + dy; x0 = min(max(0, x0), W - w); y0 = min(max(0, y0), H - h)
    return np.asarray(im.transform((W, H), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC), np.float32) / 255
def hblur(a, r, shift=0):
    if r < 2: return np.roll(a, shift, 1) if shift else a
    c = np.cumsum(np.pad(a, ((0, 0), (r, r), (0, 0)), mode="edge"), 1); b = (c[:, 2 * r:] - c[:, :-2 * r]) / (2 * r)
    b = b[:, :W] if b.shape[1] >= W else np.pad(b, ((0, 0), (0, W - b.shape[1]), (0, 0)), mode="edge")
    return np.roll(b, shift, 1)
def split(a, px):
    if px < 1: return a
    px = int(px); o = a.copy(); o[..., 0] = np.roll(a[..., 0], px, 1); o[..., 2] = np.roll(a[..., 2], -px, 1); return o
def ez(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def bump(T, t0, a=0.12, up=0.08, down=0.5):
    d = T - t0
    if d < 0 or d > up + down: return 0
    return a * (d / up if d < up else math.exp(-(d - up) / down * 3))
def shake(T, t0, amp, dur, seed):
    d = T - t0
    if d < 0 or d > dur: return 0, 0
    k = amp * (1 - d / dur) ** 2; r = np.random.default_rng(int(T * 1000) + seed); return r.uniform(-k, k), r.uniform(-k, k)
# ---------------------------------------------------------------- gunsight (TZF 9b style reticle, drawn by code)
_SM = {}
def sight(a, ts, T, boom):
    if "m" not in _SM:
        m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); r = int(H * 0.47); d.ellipse([W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r], fill=255)
        _SM["m"] = (np.asarray(m.filter(ImageFilter.GaussianBlur(18)), np.float32) / 255)[..., None]
        rt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(rt); cx, cy = W / 2, H / 2; k = (8, 8, 8, 255)
        d.polygon([(cx, cy), (cx - 26, cy + 52), (cx + 26, cy + 52)], fill=k)
        for i, s_ in enumerate((0.75, 0.6, 0.45)):
            for sg_ in (-1, 1):
                x = cx + sg_ * (110 + 95 * i); h = 52 * s_; d.polygon([(x, cy), (x - h / 2, cy + h), (x + h / 2, cy + h)], fill=k)
        d.line([(cx, cy + 70), (cx, cy + 420)], fill=k, width=4)
        for i in range(9):
            ang = math.radians(200 + i * 8.5); r0 = H * 0.40; x0, y0 = cx + r0 * math.cos(ang), cy + r0 * math.sin(ang); x1, y1 = cx + (r0 - 22) * math.cos(ang), cy + (r0 - 22) * math.sin(ang)
            d.line([(x0, y0), (x1, y1)], fill=k, width=3)
            if i % 2 == 0: d.text((x1 + 10 * math.cos(ang) - 12, y1 - 30 * math.sin(-ang) - 14), str(i * 4), font=font("Oswald.ttf", 24), fill=k)
        al = np.asarray(rt)[..., 3]; halo = Image.fromarray(al).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
        hl = Image.new("RGBA", (W, H), (235, 235, 225, 0)); hl.putalpha(halo.point(lambda v: int(v * 0.7))); hl.alpha_composite(rt); _SM["r"] = hl
    m = _SM["m"]; sc = 1.0
    small = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((int(W * sc), int(H * sc)), Image.LANCZOS)
    bg = Image.new("RGB", (W, H), (4, 4, 4)); bg.paste(small, ((W - small.width) // 2, (H - small.height) // 2)); a = np.asarray(bg, np.float32) / 255
    a = np.clip((a * 1.25) ** 0.9, 0, 1) * np.array([0.94, 0.98, 1.0], np.float32)
    a = a * m + (1 - m) * 0.015
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA"); im.alpha_composite(_SM["r"])
    return np.asarray(im.convert("RGB"), np.float32) / 255
# ---------------------------------------------------------------- mini map + titles
import mapzoom as MZ
from maprender import font, shadow_text
def mini_overlay(img, kind, t, seg_t):
    fr = MZ.mini("/tmp/mz/t", kind, t)
    s_in = ez(seg_t / 0.35) if kind == "hill" else 1.0
    x = int(W - 40 - 432 + (1 - s_in) * 500); img.alpha_composite(fr, (x, H - 40 - 292))
def end_card(k, n):
    im = Image.new("RGBA", (W, H), (8, 8, 8, 255)); a = min(1, k / 8)
    for i, (txt, f, y, col) in enumerate((("ONE TIGER.", font("Anton-Regular.ttf", 130), 400, (245, 240, 228)), ("ONE MORNING.", font("Anton-Regular.ttf", 130), 550, (230, 60, 50)),
                                          ("VILLERS-BOCAGE  -  13 JUNE 1944", font("Oswald.ttf", 38), 700, (200, 190, 170)))):
        ai = min(1, max(0, (k - i * 6) / 6)); s = 1 + 0.4 * (1 - ez(ai))
        if ai > 0: shadow_text(im, (W / 2, y), txt, font("Anton-Regular.ttf" if i < 2 else "Oswald.ttf", int((130 if i < 2 else 38) * s)), col, alpha=ai)
    return im.convert("RGB")
# ---------------------------------------------------------------- render
def frame(E, g):
    T = g / FPS; S = E["segs"]; ev = E["ev"]
    sg = next((s for s in S if s["t0"] <= T < s["t1"]), S[-1]); st = T - sg["t0"]; ts = sg["s0"] + st * sg["sp"]; nm = sg["name"]
    if sg["src"] == "end": return end_card(int(st * FPS), int((sg["t1"] - sg["t0"]) * FPS))
    a = src_frame(sg["src"], ts)
    if nm == "dive" and st < 0.3: a = a * ez(st / 0.3) + src_frame("map", 301 / 24) * (1 - ez(st / 0.3))
    if nm == "map" and st < 0.12: a = a * ez(st / 0.12) + src_frame("europe", 66 / 24) * (1 - ez(st / 0.12))
    # camera: slow push on every 3D shot, punch-ins on key words, shake on impacts
    L = sg["t1"] - sg["t0"]; push = 1.0
    if sg["src"].startswith("m_") or sg["src"] == "t10": push = 1.04 + 0.07 * (st / L) if sg["name"] not in ("cold",) else 1.06 + 0.10 * st / L
    W_ = ev["words"]
    push += bump(T, W_["engines"], 0.10) + bump(T, W_["nobody"] + 0.2, 0.08, 0.3, 1.5) + bump(T, W_["tiger"], 0.12) + bump(T, W_["wittmann"], 0.10)
    push += bump(T, ev["boom"], 0.10, 0.03, 0.4) + bump(T, ev["hit"], 0.16, 0.03, 0.6) + sum(bump(T, b, 0.06, 0.03, 0.3) for b in ev["bounces"])
    dx = dy = 0
    for t0, amp, dur, sd in [(0.46, 26, 0.8, 9), (ev["boom"], 22, 0.6, 1), (ev["hit"], 34, 1.0, 2), (ev["total"] - 2.3, 20, 0.5, 3)] + [(b, 10, 0.35, 4 + i) for i, b in enumerate(ev["bounces"])]:
        x, y = shake(T, t0, amp, dur, sd); dx += x; dy += y
    if dx or dy: push = max(push, 1.05)
    if nm == "hit" or nm == "cold": cx, cy = 0.62, 0.5
    else: cx, cy = 0.5, 0.5
    a = zoom(a, push, cx, cy, dx, dy)
    # whip pans across the cuts between 3D shots (3 frames each side)
    for i in range(1, len(S)):
        c = S[i]["t0"]; prev, nxt = S[i - 1], S[i]
        if not S[i].get("nowhip") and prev["src"].startswith(("m_", "t10")) and nxt["src"].startswith(("m_", "t10")) and nxt["name"] not in ("hit", "burn") and "sight" not in (prev["name"], nxt["name"]):
            d = (T - c) * FPS
            if -3 <= d < 3:
                k = 1 - abs(d + 0.5) / 3.5; dirn = 1 if i % 2 else -1
                a = hblur(a, int(90 * k), int(dirn * (220 * k) * (1 if d < 0 else -1)))
    # flashes
    fl = 0
    for t0, s_, d in [(0.46, 0.9, 0.25), (1.5, 1.0, 0.22), (ev["boom"], 0.75, 0.12), (ev["hit"], 0.95, 0.3), (S[[s["name"] for s in S].index("burn")]["t0"], 0.6, 0.15)] + [(b, 0.35, 0.08) for b in ev["bounces"]]:
        if 0 <= T - t0 < d: fl = max(fl, s_ * (1 - (T - t0) / d))
    if fl: a = a * (1 - fl) + fl * np.array([1.0, 0.97, 0.9], np.float32)
    sp = max(0, 14 * (1 - (T - ev["hit"]) / 0.5)) if 0 <= T - ev["hit"] < 0.5 else 0
    sp = max(sp, 8 * (1 - (T - ev["boom"]) / 0.3)) if 0 <= T - ev["boom"] < 0.3 else sp
    a = split(a, sp)
    if nm == "sight": a = sight(a, ts, T, ev["boom"])
    if sg["src"].startswith("m_") or sg["src"] == "t10": a = a + np.random.default_rng(g).normal(0, 0.014, (H, W, 1)).astype(np.float32)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    # motion graphics (3D-tracked tags etc.) in source time
    seg_name = {"cold": None, "burn": None}.get(nm, nm)
    words = {"engines": W_["engines"], "nobody": W_["nobody"], "one tank": W_["one tank"]}
    if seg_name in ("street", "crew", "cafe", "pan", "hill", "fire", "hit", "bounce"):
        im = MG.overlay(im, seg_name, ts, T, words, NS[sg["src"]] / FPS)
    if nm == "tail": im = MG.overlay(im, "tail", ts - 124 / 24, T, words, 5)
    img = im.convert("RGBA")
    if sg.get("mini"): mini_overlay(img, sg["mini"], T, st)
    if nm == "cold":
        shadow_text(img, (W / 2, 150), "HOW DID ONE TANK DO THIS?", font("Anton-Regular.ttf", int(96 * (1 + 0.5 * (1 - ez(st / 0.15))))), (255, 222, 60), alpha=min(1, st / 0.08))
    if nm == "sight":
        shadow_text(img, (W / 2, H - 70), "THROUGH WITTMANN'S GUNSIGHT", font("Oswald.ttf", 34), (255, 230, 140), alpha=min(1, st / 0.15))
    if nm == "hill2":
        img = MG_lower(img, st, L)
    if nm == "burn": MG.counter(ImageDraw.Draw(img), 3 if st > 0.4 else 2, 1)
    if nm == "tail":
        MG.kinetic(img, "AGAINST A WHOLE COLUMN.", (T - W_["column"] + 0.9) / 1.6, y=0.45, size=110, col=(255, 90, 70))
    return img.convert("RGB")
def MG_lower(img, st, L):
    k = st * FPS; n = L * FPS; a = min(1, k / 6) * min(1, (n - k) / 6)
    if a <= 0: return img
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); x, y = 110, H - 230
    d.rectangle((x - 22, y - 8, x - 14, y + 128), fill=(200, 40, 40, int(255 * a))); l1 = "MICHAEL WITTMANN"; l2 = "TIGER COMMANDER  -  SS HEAVY TANK BATTALION 101"
    k1 = int(len(l1) * min(1, k / 12))
    d.text((x + 3, y + 3), l1[:k1], font=font("Oswald.ttf", 64), fill=(0, 0, 0, int(160 * a))); d.text((x, y), l1[:k1], font=font("Oswald.ttf", 64), fill=(245, 240, 228, int(255 * a)))
    d.text((x, y + 84), l2, font=font("Oswald.ttf", 34), fill=(230, 200, 120, int(255 * a * min(1, max(0, k - 10) / 6))))
    img.alpha_composite(ov); return img
if __name__ == "__main__":
    if sys.argv[1] == "plan":
        E = plan()
        for s in E["segs"]: print(f'{s["name"]:8s} {s["src"]:9s} {s["t0"]:6.2f}-{s["t1"]:6.2f} src {s["s0"]:.2f} x{s["sp"]:.2f}')
        print(json.dumps(E["ev"]))
    else:
        E = json.load(open("/tmp/v3/edit_v3.json")); N = int(E["ev"]["total"] * FPS); od = "/tmp/v3/cut"; os.makedirs(od, exist_ok=True)
        a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, N)
        only = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
        for g in (only or range(a, min(b, N))):
            p = f"{od}/c{g + 1:05d}.jpg"
            if only is None and os.path.exists(p): continue
            frame(E, g).save(p, quality=92)
