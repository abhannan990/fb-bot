"""Villers-Bocage full video: edit (timeline from the narration word times), effects and big word-by-word subtitles.
python3 vb/assemble_full.py plan            -> /tmp/fc/edit.json (also read by vb/sound_full.py)
python3 vb/assemble_full.py frames a b [list] -> /tmp/fc/cut/cNNNNN.jpg
Inputs: /tmp/fc/sh/f_<shot>/fNNNN.png (Blender, vb/full.py), /tmp/m1/sh/m_<shot> (minute shots), /tmp/map/fr (gap map), /tmp/eu/fr (Europe), /tmp/mz/<dive|hill|attack>,
        /tmp/full/vp/ch<X>/words.json (narration after the silence cut) + vb/audio/full/ch<X>.json (script text for the subtitles)."""
import sys, os, json, math, re, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import assemble_v3 as A3
from maprender import font, shadow_text, arrow, smooth_path, german_cross
FPS = 24; W, H = 1920, 1080; ez = A3.ez; zoom = A3.zoom; bump = A3.bump; shake = A3.shake
VP = "/tmp/full/vp"; SCR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio/full")
CH = ["1", "2", "3", "4", "5", "6", "6b", "7", "8", "9"]
WD = {c: json.load(open(f"{VP}/ch{c}/words.json")) for c in CH}
NF = {"f_column": 108, "f_flags": 96, "f_night": 108, "a_alongside": 120, "a_firefly": 120, "a_rampage": 156, "a_run": 96, "a_reverse": 120, "a_wrecks": 132, "a_stalk": 144, "m_fire": 65, "paper": 9999, "f_dawn": 132, "f_tea": 108, "f_cup": 84, "f_barrel": 96, "f_hatch": 108, "f_bocage": 120, "f_hedge": 96, "europe": 67, "map": 302, "dive": 56}
NF.update({k: v for k, v in A3.NS.items() if k not in NF})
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

    # ---- chapters 3-9 (lines back to back, 0.3 s apart, 0.6 s at a chapter break)
    T_ = []; Y = (255, 222, 60); R = (235, 60, 45); Wt = (245, 240, 228)
    def tx(t, txt, kind="rise", size=96, col=Y, pos=(0.5, 0.13), fn="Anton-Regular.ttf", dur=0.32, until=None):
        T_.append(dict(t=round(t, 4), s=txt, kind=kind, size=size, col=col, pos=pos, fn=fn, dur=dur, until=until))
    def S_(name, src, t0, t1, a=0.0, b=None, **kw):
        b = NF[src] / FPS - 0.05 if b is None else b
        seg(name, src, t0, t1, a, (b - a) / max(t1 - t0, 0.05), **kw)
    t = g1 + 0.2
    for c, n in (("3", 5), ("4", 6), ("5", 6), ("6", 10), ("6b", 5), ("7", 6), ("8", 9), ("9", 7)):
        for i in range(n): line(c, i, t); t = end(c, i) + (0.3 if i < n - 1 else 0.6)
    # ch3 the plan
    a = g1; b = end("3", 0) + 0.15; S_("desert", "f_column", a, b, 0.0, 2.4, dim=0.5)
    tx(wt("3", 0, 5) - 0.1, "7TH ARMOURED DIVISION", "slam", 104, Wt, (0.5, 0.40), dur=0.24); tx(wt("3", 0, 10), "THE DESERT RATS", "rise", 96, Y, (0.5, 0.52)); tx(wt("3", 0, 15), "VETERANS OF NORTH AFRICA", "slide_l", 44, Wt, (0.5, 0.61), "Oswald.ttf", 0.5)
    c_ = end("3", 1) + 0.1; S_("plan", "map", b, c_, 5.8, 12.55); d_ = end("3", 2) + 0.2; S_("collapse", "map", c_, d_, 12.55, 12.55, push=(1.25, 0.8, 0.35))
    tx(wt("3", 2, 5), "THE WHOLE GERMAN LINE", "rise", 84, Wt, (0.5, 0.12)); tx(wt("3", 2, 9), "COULD COLLAPSE", "slam", 110, R, (0.5, 0.24), dur=0.22); ev["collapse"] = wt("3", 2, 9)
    e_ = end("3", 3) + 0.1; S_("rollin", "f_column", d_, e_, 1.5, 4.45); tx(d_ + 0.2, "13 JUNE 1944  ·  MORNING", "slide_l", 42, Wt, (0.5, 0.08), "Oswald.ttf", 0.45)
    f_ = end("3", 4) + 0.6; S_("flags", "f_flags", e_, f_, 0.45, 3.95)
    # ch4 the column stops
    a = end("4", 0) + 0.15; S_("street", "m_street", f_, a, 0.3, 3.3); tx(wt("4", 0, 1) - 0.05, "08:30", "slam", 150, Wt, (0.5, 0.40), dur=0.22)
    b = end("4", 1) + 0.15; S_("hill", "hill", a, b, 0.0, 2.2)
    c_ = end("4", 2) + 0.1; S_("pan", "m_pan", b, c_, 0.0, 4.45, count=(wt("4", 2, 8), 20, "+", "TANKS AND TRUCKS"))
    d_ = wt("4", 3, 4) - 0.05; S_("crew", "m_crew", c_, d_, 0.0, 2.35); e_ = end("4", 4) + 0.1; S_("cafe", "m_cafe", d_, e_, 0.2, 5.2)
    f_ = end("4", 5) + 0.6; S_("watch", "m_hill", e_, f_, 0.0, 3.15, dark=1); tx(wt("4", 5, 6), "SOMEONE WAS WATCHING", "rise", 90, R, (0.5, 0.13), dur=0.5)
    # ch5 Wittmann
    a = end("5", 0) + 0.1; S_("wittmann", "f_hatch", f_, a, 0.3, 4.4)
    tx(wt("5", 0, 3) - 0.05, "MICHAEL WITTMANN", "slam", 100, Wt, (0.5, 0.12), dur=0.24); tx(wt("5", 0, 6), "TIGER COMMANDER  ·  101ST SS HEAVY TANK BATTALION", "rise", 40, Y, (0.5, 0.21), "Oswald.ttf", 0.45)
    b = end("5", 1) + 0.1; S_("night", "f_night", a, b, 0.0, 4.45, gain=1.3); tx(a + 0.3, "THE NIGHT BEFORE", "slide_l", 44, Wt, (0.5, 0.08), "Oswald.ttf", 0.45)
    c_ = end("5", 2) + 0.15; S_("onetiger", "hill", b, c_, 2.2, 2.2, push=(1.5, 0.92, 0.34))
    d_ = end("5", 3) + 0.1; S_("armour", "m_bounce", c_, d_, 0.0, 2.2); tx(wt("5", 3, 7), "FRONT ARMOUR: 100 mm", "slide_r", 84, Wt, (0.5, 0.13), dur=0.4)
    e_ = end("5", 4) + 0.1; S_("gun", "m_sight", d_, e_, 0.0, 1.95, sight=1); tx(wt("5", 4, 3) - 0.05, "88 mm GUN", "slam", 110, Y, (0.5, 0.10), dur=0.22); tx(wt("5", 4, 12), "DEADLY AT MORE THAN 1 KM", "rise", 46, Wt, (0.5, 0.19), "Oswald.ttf", 0.45)
    f2 = wt("5", 5, 11) - 0.1; S_("decide", "m_hill2", e_, f2, 0.0, 3.15); f_ = end("5", 5) + 0.6; S_("decide2", "t10", f2, f_, 3.65, 6.75)
    # ch6 the attack
    a = wt("6", 0, 9) - 0.1; S_("oconnor", "a_alongside", f_, a, 0.0, 2.4); tx(wt("6", 0, 5) - 0.05, "SGT. O'CONNOR", "slide_l", 80, Wt, (0.5, 0.12), dur=0.4)
    b = end("6", 1) + 0.15; S_("quote", "a_alongside", a, b, 2.4, 4.95, dim=0.6, quote=1, nosubs=1)
    c_ = end("6", 2) + 0.05; S_("warn", "m_street", b, c_, 1.0, 3.3)
    d_ = end("6", 3) + 0.1; S_("open", "m_fire", c_, d_, 0.2, 2.6, flash=[c_ + 0.35])
    e2 = wt("6", 4, 5) - 0.1; S_("hit", "m_hit", d_, e2, 0.6, 2.2); e_ = end("6", 4) + 0.1; S_("firefly", "a_firefly", e2, e_, 0.0, 4.95)
    tx(wt("6", 4, 8), "SHERMAN FIREFLY", "slide_r", 84, Wt, (0.5, 0.12), dur=0.4); tx(wt("6", 4, 14), "THE ONE TANK THAT COULD HURT A TIGER", "rise", 44, Y, (0.5, 0.21), "Oswald.ttf", 0.45)
    f2 = end("6", 5) + 0.1; S_("blocked", "t10", e_, f2, 6.85, 9.95); tx(wt("6", 5, 3) - 0.05, "ROAD BLOCKED", "slam", 110, R, (0.5, 0.13), dur=0.22)
    g2 = end("6", 6) + 0.1; S_("rampage", "a_rampage", f2, g2, 0.0, 6.45)
    h2 = end("6", 7) + 0.1; S_("run", "a_run", g2, h2, 0.0, 3.95)
    i2 = end("6", 8) + 0.1; S_("reverse", "a_reverse", h2, i2, 0.0, 4.95)
    j2 = end("6", 9) + 0.6; S_("wrecks", "a_wrecks", i2, j2, 1.25, 5.45); tx(wt("6", 9, 3), "UNDER 15 MINUTES", "slam", 110, Y, (0.5, 0.13), dur=0.22)
    # ch6b Captain Dyas
    a = wt("6b", 0, 13) - 0.1; S_("dyas", "m_street", j2, a, 1.0, 3.3); tx(wt("6b", 0, 3) - 0.05, "CAPT. PAT DYAS", "slide_l", 84, Wt, (0.5, 0.12), dur=0.4)
    b = end("6b", 0) + 0.1; S_("past", "a_rampage", a, b, 1.5, 3.4)
    c_ = end("6b", 1) + 0.1; S_("follow", "a_stalk", b, c_, 0.0, 1.12); tx(wt("6b", 1, 13), "THINNER ARMOUR AT THE BACK", "rise", 64, Y, (0.5, 0.13), dur=0.45)
    d_ = end("6b", 2) + 0.1; S_("fire", "a_stalk", c_, d_, 1.12, 2.45)
    e_ = end("6b", 3) + 0.1; S_("nothing", "m_bounce", d_, e_, 1.0, 3.0)
    f2 = wt("6b", 4, 12) - 0.1; S_("swing", "a_stalk", e_, f2, 2.6, 5.95); f_ = end("6b", 4) + 0.6; S_("alive", "m_hit", f2, f_, 2.0, 3.5)
    # ch7 the mistake
    a = end("7", 0) + 0.15; S_("mistake", "f_hatch", f_, a, 3.0, 3.0, freeze=1); tx(wt("7", 0, 3) - 0.05, "MISTAKE", "slam", 150, R, (0.5, 0.40), dur=0.22)
    b = end("7", 1) + 0.1; S_("alone", "attack", a, b, 0.0, 1.0); tx(wt("7", 1, 9), "NO INFANTRY", "slam", 130, R, (0.5, 0.45), dur=0.22)
    c_ = end("7", 2) + 0.1; S_("atgun", "m_sight", b, c_, 0.0, 1.95, sight=1); tx(wt("7", 2, 6), "ANTI-TANK GUN", "slide_r", 96, Y, (0.5, 0.10), dur=0.4)
    d_ = end("7", 3) + 0.1; S_("trackhit", "m_bounce", c_, d_, 1.2, 3.6, flash=[wt("7", 3, 1)]); tx(wt("7", 3, 5), "TRACK HIT", "slam", 110, Y, (0.5, 0.13), dur=0.22)
    e_ = end("7", 4) + 0.1; S_("escape", "a_run", d_, e_, 0.5, 3.9); tx(wt("7", 4, 6), "ESCAPED ON FOOT", "rise", 90, Wt, (0.5, 0.13), dur=0.45)
    f_ = end("7", 5) + 0.6; S_("p213", "hill", e_, f_, 2.2, 2.2, push=(1.35, 0.68, 0.3)); tx(wt("7", 5, 13), "CAPTURED", "slam", 150, R, (0.5, 0.55), dur=0.22)
    # ch8 the afternoon
    a = end("8", 0) + 0.1; S_("back", "m_hill", f_, a, 0.0, 3.15); tx(f_ + 0.25, "THAT AFTERNOON", "slide_l", 80, Wt, (0.5, 0.12), dur=0.4)
    b = end("8", 1) + 0.1; S_("ready", "m_crew", a, b, 0.0, 2.35)
    c_ = end("8", 2) + 0.1; S_("piat", "f_flags", b, c_, 0.45, 3.95); tx(wt("8", 2, 7) - 0.05, "PIAT", "slam", 120, Y, (0.5, 0.11), dur=0.22); tx(wt("8", 2, 9), "ANTI-TANK LAUNCHERS IN THE WINDOWS", "rise", 44, Wt, (0.5, 0.20), "Oswald.ttf", 0.45)
    d2 = wt("8", 3, 8) - 0.05; S_("main", "m_fire", c_, d2, 0.0, 2.0); d_ = end("8", 3) + 0.1; S_("dead", "m_bounce", d2, d_, 1.5, 3.9, flash=[wt("8", 3, 13)])
    tx(wt("8", 3, 16) - 0.05, "STOPPED DEAD", "slam", 110, R, (0.5, 0.13), dur=0.22)
    e2 = wt("8", 4, 14) - 0.1; S_("corner", "m_cafe", d_, e2, 0.0, 2.6); tx(wt("8", 4, 1), "A FIREFLY IN A CORNER WINDOW", "slide_r", 70, Wt, (0.5, 0.12), dur=0.45)
    e3 = wt("8", 4, 21) - 0.1; S_("fpov", "m_sight", e2, e3, 0.0, 1.95, sight=1, flash=[wt("8", 4, 20)])
    e_ = end("8", 4) + 0.1; S_("finish", "t10", e3, e_, 6.85, 9.95)
    f2 = end("8", 5) + 0.1; S_("tigers", "t10", e_, f2, 3.65, 6.75, flash=[e_ + 0.5, e_ + 1.9], dark=1)
    g2 = end("8", 6) + 0.15; S_("won", "f_column", f2, g2, 0.0, 1.6)
    h2 = end("8", 7) + 0.1; S_("pullback", "map", g2, h2, 12.55, 12.55, retreat=(wt("8", 7, 10), 1.4)); tx(wt("8", 7, 13), "6 PM: PULL BACK", "slam", 110, Y, (0.5, 0.13), dur=0.22)
    i2 = end("8", 8) + 0.6; S_("over", "map", h2, i2, 12.55, 12.55, retreat=(h2 - 10, 1.0), xmark=wt("8", 8, 6)); tx(wt("8", 8, 6), "THE PLAN FAILED", "slam", 110, R, (0.5, 0.24), dur=0.22)
    # ch9 the legend
    a = end("9", 1) + 0.1; S_("paper", "paper", i2, a, 0.0, a - i2)
    b = end("9", 2) + 0.15; S_("fact", "paper", a, b, a - i2, a - i2 + (b - a), stamps=[wt("9", 2, 2), wt("9", 2, 5), wt("9", 2, 9)])
    c_ = end("9", 3) + 0.1; S_("loss", "a_wrecks", b, c_, 1.25, 5.45, count=(wt("9", 3, 7), 20, "+", "BRITISH TANKS LOST"))
    d_ = end("9", 4) + 0.2; S_("bomb", "f_dawn", c_, d_, 0.5, 4.5, bomb=wt("9", 4, 3)); tx(c_ + 0.2, "30 JUNE 1944", "slide_l", 44, Wt, (0.5, 0.08), "Oswald.ttf", 0.45)
    e_ = end("9", 5) + 0.2; S_("august", "map", d_, e_, 12.55, 12.55, cross=wt("9", 5, 9)); tx(wt("9", 5, 0), "8 AUGUST 1944", "slide_l", 80, Wt, (0.5, 0.12), dur=0.4)
    f_ = end("9", 6) + 0.5; S_("last", "f_hatch", e_, f_, 0.3, 4.4, dim=0.35)
    g_ = f_ + 3.2; S_("endcard", "endcard", f_, g_, 0.0, 3.2)
    ev.update(total=g_)
    for x in T_:
        if x["until"] is None: x["until"] = next(sg["t1"] for sg in S if sg["t0"] <= x["t"] + 0.01 < sg["t1"])
    E = dict(fps=FPS, segs=S, lines=L, ev=ev, tx=T_); os.makedirs("/tmp/fc", exist_ok=True); json.dump(E, open("/tmp/fc/edit.json", "w"), indent=1); return E

_C = {}
def load(src, i):
    i = max(1, min(NF[src], i)); k = (src, i)
    if k in _C: return _C[k]
    if src.startswith(("f_", "a_")) or os.path.isdir(f"/tmp/fc/sh/{src}"):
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


VB302 = (1060, 712); GAP302 = (660, 440); SCAEN = (1545, 420)   # screen spots on the final gap map frame (src 12.55 s)
QUOTE = ['"FOR CHRIST\'S SAKE,', 'GET A MOVE ON!', "THERE'S A TIGER RUNNING", 'ALONGSIDE US,', 'FIFTY YARDS AWAY!"']
_P = {}
def newspaper():
    if "p" in _P: return _P["p"]
    w, h = 1180, 1500; p = Image.new("RGB", (w, h), (226, 216, 190)); d = ImageDraw.Draw(p); ink = (28, 24, 20)
    r = np.random.default_rng(3); n = (r.normal(0, 9, (h, w, 1)) + np.zeros((h, w, 3))).astype(np.float32)
    p = Image.fromarray(np.clip(np.asarray(p, np.float32) + n, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(p)
    d.text((w / 2, 95), "FRONTBERICHT", font=font("Anton-Regular.ttf", 120), fill=ink, anchor="mm")
    d.line([(60, 170), (w - 60, 170)], fill=ink, width=6); d.line([(60, 182), (w - 60, 182)], fill=ink, width=2)
    d.text((70, 205), "15. JUNI 1944", font=font("Oswald.ttf", 30), fill=ink); d.text((w - 70, 205), "PREIS 10 PF.", font=font("Oswald.ttf", 30), fill=ink, anchor="ra")
    d.text((w / 2, 330), "EIN TIGER", font=font("Anton-Regular.ttf", 150), fill=ink, anchor="mm")
    d.text((w / 2, 470), "VERNICHTET BRITISCHE", font=font("Anton-Regular.ttf", 96), fill=ink, anchor="mm")
    d.text((w / 2, 575), "PANZERKOLONNE", font=font("Anton-Regular.ttf", 96), fill=ink, anchor="mm")
    d.rectangle([70, 650, 560, 1000], fill=(70, 64, 56)); d.text((315, 825), "TIGER", font=font("Anton-Regular.ttf", 90), fill=(140, 130, 115), anchor="mm")
    for col in (0, 1):
        x0 = 70 if col else 600; y0 = 1030 if col else 660
        for k in range(26 if not col else 14):
            ln = r.uniform(0.6, 1.0) * (510 if not col else 490); d.rectangle([x0, y0 + k * 28, x0 + ln, y0 + k * 28 + 12], fill=(105, 98, 88))
    for k in range(14): ln = r.uniform(0.6, 1.0) * 510; d.rectangle([600, 1030 + k * 28 - 300 + 300, 600 + ln, 1030 + k * 28 + 12], fill=(105, 98, 88))
    _P["p"] = p; return p
def paper_frame(st, sg, T):
    """dark desk, the newspaper spins in and settles; a slow push"""
    bg = np.zeros((H, W, 3), np.float32) + np.array([0.07, 0.06, 0.05], np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.55 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2.2; bg = bg * v[..., None]
    im = Image.fromarray((np.clip(bg, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    u = eob(st / 0.7, 1.4); ang = (1 - u) * 340 - 4; sc = (0.16 + 0.42 * u) * (1 + 0.02 * st)
    p = newspaper().convert("RGBA"); p = p.resize((int(p.width * sc), int(p.height * sc)), Image.LANCZOS).rotate(ang, Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", p.size, (0, 0, 0, 0)); sh.putalpha(p.getchannel("A").point(lambda q: int(q * 0.6))); sh = sh.filter(ImageFilter.GaussianBlur(18))
    im.alpha_composite(sh, (W // 2 - p.width // 2 + 18, H // 2 - p.height // 2 + 26 - 60)); im.alpha_composite(p, (W // 2 - p.width // 2, H // 2 - p.height // 2 - 60))
    return np.asarray(im.convert("RGB"), np.float32) / 255
def stamp(img, xy, txt, u, col=(200, 30, 30), size=86, ang=-8):
    if u < 0: return
    s = 1.6 - 0.6 * eob(u / 0.16, 2.0); f = font("Anton-Regular.ttf", int(size * s)); tw = int(ImageDraw.Draw(img).textlength(txt, font=f)) + 60; th = int(size * s * 1.5)
    lay = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); a = int(235 * min(1, u / 0.06))
    fill = (230, 222, 198, int(a * 0.85)) if col[0] > col[1] + 60 else (18, 16, 14, int(a * 0.85))
    d.rounded_rectangle([4, 4, tw - 4, th - 4], 10, fill=fill, outline=col + (a,), width=8); d.text((tw / 2, th / 2), txt, font=f, fill=col + (a,), anchor="mm")
    lay = lay.rotate(ang, Image.BICUBIC, expand=True); img.alpha_composite(lay, (int(xy[0] - lay.width / 2), int(xy[1] - lay.height / 2)))
def overlays(img, E, sg, T, st, L, push, cx, cy):
    for x in E.get("tx", []):
        if x["t"] <= T < x["until"]:
            mt(img, (W * x["pos"][0], H * x["pos"][1]), x["s"], x["fn"], x["size"], tuple(x["col"]), T - x["t"], x["kind"], x["dur"], x["until"] - T)
    if sg.get("count"):
        t0, n, suf, lab = sg["count"]; u = T - t0
        if u >= 0:
            k = int(round(n * ez(u / 1.1))); left = sg["t1"] - T
            mt(img, (W / 2, H * 0.40), f"{k}{suf if k == n else ''}", "Anton-Regular.ttf", 220, (255, 222, 60), u, "slam", 0.25, left)
            mt(img, (W / 2, H * 0.56), lab, "Anton-Regular.ttf", 80, (245, 240, 228), u - 0.3, "rise", 0.4, left)
    if sg.get("quote"):   # O'Connor's radio call, typed out line by line
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); n = int((st - 0.15) * 20)
        for i, ln in enumerate(QUOTE):
            k = max(0, min(len(ln), n - sum(len(q) for q in QUOTE[:i])))
            if k: shadow_text(lay, (W / 2, 250 + i * 118), ln[:k], font("Anton-Regular.ttf", 96), (255, 222, 60) if i in (1, 4) else (245, 240, 228))
        shadow_text(lay, (W / 2, 880), "SGT. O'CONNOR ON THE RADIO, 13 JUNE 1944", font("Oswald.ttf", 34), (200, 190, 170), alpha=min(1, st / 0.4))
        img.alpha_composite(lay)
    if sg.get("retreat"):
        t0, du = sg["retreat"]; u = ez((T - t0) / du)
        arrow(img, smooth_path([VB302, (980, 560), (900, 400), (860, 250)]), u, (235, 60, 45), 20)
    if sg.get("xmark") and T > sg["xmark"]:
        u = ez((T - sg["xmark"]) / 0.25); d = ImageDraw.Draw(img); c = GAP302; r = 120
        d.line([(c[0] - r, c[1] - r), (c[0] - r + 2 * r * u, c[1] - r + 2 * r * u)], fill=(235, 60, 45), width=26)
        if u >= 1: v = ez((T - sg["xmark"] - 0.25) / 0.25); d.line([(c[0] + r, c[1] - r), (c[0] + r - 2 * r * v, c[1] - r + 2 * r * v)], fill=(235, 60, 45), width=26)
    if sg.get("cross") and T > sg["cross"] - 0.2:
        u = T - sg["cross"] + 0.2; ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov); px_, py_ = SCAEN
        for k in range(3):
            r = 30 + ((u * 60 + k * 40) % 120); al = int(220 * (1 - ((u * 60 + k * 40) % 120) / 120)); od.ellipse([px_ - r, py_ - r, px_ + r, py_ + r], outline=(235, 60, 45, al), width=6)
        img.alpha_composite(ov); fl = german_cross(70, 52).convert("RGBA"); img.alpha_composite(fl, (px_ - 35, py_ - 26))
        mt(img, (px_ - 130, py_ + 90), "TIGER DESTROYED", "Anton-Regular.ttf", 56, (235, 60, 45), u - 0.3, "drop", 0.35, sg["t1"] - T)
    if sg.get("stamps"):
        for (t0, txt, xy, ang, col) in zip(sg["stamps"], ("NOT TRUE", "OTHER TIGERS HELPED", "HE LOST HIS OWN TANK"), ((W / 2 + 120, 330), (W / 2 - 20, 620), (W / 2 + 30, 790)), (-10, 4, -5), ((210, 30, 30), (245, 240, 228), (245, 240, 228))):
            stamp(img, xy, txt, T - t0, col, 130 if txt == "NOT TRUE" else 72, ang)

def frame(E, g):
    T = g / FPS; S = E["segs"]; ev = E["ev"]
    sg = next((s for s in S if s["t0"] <= T < s["t1"]), S[-1]); st = T - sg["t0"]; ts = sg["s0"] + st * sg["sp"]; nm = sg["name"]; L = sg["t1"] - sg["t0"]
    if sg["src"] == "title":
        im = title_card(Image.fromarray((np.clip(load("f_hatch", 30), 0, 1) * 255).astype(np.uint8)), int(st * FPS))
        if st < 0.12: im = Image.blend(im.convert("RGB"), Image.new("RGB", (W, H), (255, 245, 225)), 0.85 * (1 - st / 0.12)).convert("RGBA")
        subs(im, E, T); return im.convert("RGB")
    if sg["src"] == "endcard":
        return A3.end_card(int(st * FPS), 0)
    if sg["src"] == "paper": a = paper_frame(st if nm == "paper" else ts, sg, T)
    else: a = src_frame(sg["src"], ts)
    if sg.get("sight"): a = A3.sight(a, ts, T, 0)
    if nm == "europe" and st < 0.25: a = a * ez(st / 0.25)
    if nm == "dive" and st < 0.3: a = a * ez(st / 0.3) + src_frame("map", 6.0) * (1 - ez(st / 0.3))
    is3d = sg["src"].startswith(("f_", "m_", "a_", "t10"))
    push = 1.0
    if is3d and not sg.get("freeze"): push = 1.03 + 0.06 * (st / L)
    if sg.get("freeze"): push = 1.0 + 0.05 * ez(st / L)
    cx, cy = 0.5, 0.5
    if sg.get("caen"): push = 1.0 + 0.35 * ez(st / max(L, 0.1)); cx, cy = 0.73, 0.62
    if sg.get("gap"): push = 1.0 + 0.28 * ez(st / max(L, 0.1)); cx, cy = 0.375, 0.67
    if sg.get("push"): pz, cx, cy = sg["push"]; push = 1.0 + (pz - 1.0) * ez(st / max(L, 0.1)) ** 0.8
    if nm == "line": push = 1.0 + 0.35 * (1 - ez(st / 0.8)); cx, cy = 0.73, 0.62
    push += bump(T, ev["true"], 0.05, 0.05, 0.6) + bump(T, ev["lie"], 0.08, 0.04, 0.6) + bump(T, ev["collapse"], 0.06, 0.04, 0.5)
    for fl in sg.get("flash", []): push += bump(T, fl, 0.1, 0.04, 0.5)
    dx = dy = 0
    if nm == "cup" or nm == "barrel":   # the ground shakes as the Tiger comes
        k = max(0.0, T - ev["rumble"]); amp = min(6.0, 2.0 + k * 1.8) if T > ev["rumble"] else 0
        r = np.random.default_rng(g); dx, dy = r.uniform(-amp, amp), r.uniform(-amp, amp)
    for fl in sg.get("flash", []):
        sx, sy = shake(T, fl, 22, 0.6, int(fl * 100)); dx += sx; dy += sy
    if sg.get("bomb") and T > sg["bomb"]:
        sx, sy = shake(T, sg["bomb"] + 0.6 * int((T - sg["bomb"]) / 0.6), 16, 0.6, 7); dx += sx; dy += sy
    if dx or dy: push = max(push, 1.03)
    a = zoom(a, push, cx, cy, dx, dy)
    for i in range(1, len(S)):   # whip pans between 3D shots
        c = S[i]["t0"]; p, n_ = S[i - 1], S[i]
        if p["src"].startswith(("f_", "m_", "a_", "t10")) and n_["src"].startswith(("f_", "m_", "a_", "t10")) and not n_.get("freeze") and not p.get("sight") and not n_.get("sight"):
            d = (T - c) * FPS
            if -3 <= d < 3: k = 1 - abs(d + 0.5) / 3.5; a = A3.hblur(a, int(90 * k), int((1 if i % 2 else -1) * 220 * k * (1 if d < 0 else -1)))
    if sg.get("freeze"):   # colour drains out of the frozen moment
        u = ez(st / 0.5); lum = a.mean(2, keepdims=True); a = a * (1 - 0.8 * u) + lum * np.array([1.05, 0.98, 0.88], np.float32) * 0.8 * u
    if sg.get("slit"): a = slit(a)
    for fl in sg.get("flash", []):
        d = T - fl
        if 0 <= d < 0.35: a = a + (1 - d / 0.35) ** 2 * 0.85 * np.array([1.0, 0.92, 0.75], np.float32)
    if sg.get("bomb") and T > sg["bomb"]:   # bombs: orange bursts and the colour drains out
        d = (T - sg["bomb"]) % 0.6; u = min(1, (T - sg["bomb"]) / 1.5); a = a + max(0, 1 - d / 0.25) * 0.5 * np.array([1.0, 0.6, 0.25], np.float32)
        lum = a.mean(2, keepdims=True); a = a * (1 - 0.7 * u) + lum * 0.7 * u * 0.85
    if sg.get("dim"): a = a * (1 - sg["dim"])
    if sg.get("gain"): a = np.clip(a * sg["gain"], 0, 1) ** 0.9
    if sg.get("dark"): a = a * 0.82
    if sg["name"] in ("last",): lum = a.mean(2, keepdims=True); a = a * 0.4 + lum * 0.6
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
    overlays(img, E, sg, T, st, L, push, cx, cy)
    if not sg.get("nosubs"): subs(img, E, T)
    if sg["name"] == "last": img = Image.blend(img, Image.new("RGBA", img.size, (8, 8, 8, 255)), max(0, min(1, (st - (L - 0.5)) / 0.5)))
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
            try: frame(E, g).save(p, quality=92)
            except FileNotFoundError: pass
