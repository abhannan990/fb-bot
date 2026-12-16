# Composite the 30 s talking-officer reel "Why the white stripe on the BACK of his helmet?"
# usage: python3 -I comp_reel.py RL_DIR OUT_DIR  (RL_DIR has f_look/, f_normal/, timing.json, vo_full.wav)
import sys, os, json, wave
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

RL, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT + '/fr', exist_ok=True)
TM = json.load(open(os.path.join(RL, 'timing.json'))); FPS = 30; NF = int(TM['dur'] * FPS)
SEGS = [0, 3.30, 6.33, 9.60, 11.16, 13.45, 17.10, 21.18, 24.78, TM['dur']]
LINES = ["Why is there a white stripe on the back of my helmet?", "I'm a captain. France, 1944.", "Enemy snipers hunted one thing first. Leaders.",
         "So the front of my helmet says nothing.", "But my men are behind me. In smoke. In the dark.", "They see this white line, and they know who to follow.",
         "Sergeants wore it flat. Officers wore it straight up.", "So if you spot this stripe in an old war photo, that man was in charge."]
def frame(p, t): return cv2.imread(os.path.join(RL, p, f't_{t:.2f}.png'), cv2.IMREAD_COLOR)
H, W = frame('f_look', 0.0).shape[:2]
ys, xs = np.mgrid[0:H, 0:W].astype(np.float32); rng = np.random.default_rng(5)
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def paper(base, amt):
    n = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32); n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.2), (W, H))
    return (np.array(base, np.float32)[None, None] + n[..., None] * amt).clip(0, 255)
PAPER = paper((246, 238, 228), 7); BLUEP = paper((120, 62, 18), 4)
BLUEP[(xs.astype(int) % 54 == 0) | (ys.astype(int) % 54 == 0)] = (160, 98, 45)
CELBG = np.array((215, 170, 120), np.float32) * (1 - ys / H)[..., None] + np.array((120, 85, 55), np.float32) * (ys / H)[..., None]

def lines(N, L, face=True):
    M = (N.astype(int).sum(2) > 12).astype(np.uint8)
    e = cv2.Canny(cv2.GaussianBlur(N, (5, 5), 0), 35, 100) | cv2.Canny(M * 255, 50, 150)
    if face: e |= cv2.Canny(cv2.GaussianBlur(L, (5, 5), 0), 70, 170) & (M * 255)
    e = cv2.dilate(e, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    return cv2.GaussianBlur(e.astype(np.float32) / 255, (3, 3), 0), cv2.GaussianBlur(M.astype(np.float32), (3, 3), 0)
def cel(L, N):
    e, m = lines(N, L); out = L.astype(np.float32) * m[..., None] + CELBG * (1 - m[..., None])
    return out * (1 - e[..., None]) + np.array((22, 22, 26)) * e[..., None]
def ink(L, N):
    e, m = lines(N, L); g = cv2.cvtColor(L, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    hatch = (((xs + ys) % 11) < 2) & (g < 0.42) & (m > 0.5); hatch2 = (((xs - ys) % 11) < 2) & (g < 0.25) & (m > 0.5)
    k = np.clip(e + hatch * 0.45 + hatch2 * 0.45, 0, 1)[..., None]; return PAPER * (1 - k) + np.array((150, 70, 25), np.float32) * k
def wipe(A, B, k, t):
    x0 = -0.15 * W + k * 1.3 * W + np.sin(ys / 110 + t * 6) * 55
    mix = ((1 - np.clip((xs - x0) / 22, -1, 1)) / 2)[..., None]; out = A * (1 - mix) + B * mix
    glow = np.exp(-((xs - x0) / 10) ** 2)[..., None] * np.array((140, 235, 255)) + np.exp(-((xs - x0) / 45) ** 2)[..., None] * np.array((60, 140, 200))
    return out + glow * (0.12 < k < 0.999)
def stripe_mask(L, N):
    m = (N.astype(int).sum(2) > 12); b = L.astype(int)
    s = (b.min(2) > 200) & (np.abs(b[..., 0] - b[..., 2]) < 30) & m & (ys < H * 0.75)
    s = cv2.morphologyEx(s.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); return s
def glow_mask(mk, col, amt, r=18):
    g = cv2.GaussianBlur(mk.astype(np.float32), (0, 0), r)[..., None]; return g * np.array(col, np.float32) * amt

def text_layer(img, t):
    im = Image.fromarray(cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im)
    # spoken captions: 2-4 word chunks spread over each line, 66 % height, outlined
    for i, (s, e) in enumerate(TM['lines']):
        if s - 0.05 <= t < e + 0.15:
            w = LINES[i].split(); chunks = [];
            while w: n = 3 if len(w) > 4 else len(w); chunks.append(' '.join(w[:n])); w = w[n:]
            ci = min(len(chunks) - 1, int((t - s) / max(0.01, e - s) * len(chunks)))
            f = ImageFont.truetype(BOLD, 64); txt = chunks[ci].upper(); tw = d.textlength(txt, font=f)
            d.text(((W - tw) / 2, H * 0.66), txt, font=f, fill=(255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0))
    # pop labels (yellow, top third)
    LAB = [(0.0, 3.3, 'WHY THIS STRIPE?', 92), (4.45, 6.3, 'FRANCE 1944', 80), (8.55, 9.6, 'LEADERS FIRST', 84), (11.3, 13.4, 'FRONT: NOTHING', 78),
           (19.1, 21.15, 'FOLLOW ME', 96), (27.6, 29.78, 'HE WAS IN CHARGE', 76)]
    for a, b, txt, sz in LAB:
        if a <= t < b:
            u = t - a; sc = 1.0 if a == 0.0 or u >= 0.12 else min(1.0, 0.4 + u / 0.12 * 0.75)
            f = ImageFont.truetype(BOLD, int(sz * sc)); tw = d.textlength(txt, font=f)
            col = (255, 70, 60) if 'LEADERS' in txt else (255, 214, 40)
            d.text(((W - tw) / 2, H * 0.12), txt, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)

for i in range(int(os.environ.get('START', 0)), NF):
    t = i / FPS; L = frame('f_look', t); N = frame('f_normal', t)
    sg = max(j for j in range(9) if t >= SEGS[j]); st = t - SEGS[sg]
    if sg in (0, 1, 4, 6):
        out = cel(L, N)
        if sg == 1 and st < 1.4: out = wipe(ink(L, N), out, ease((st - 0.05) / 1.25), t)
        if sg == 6:
            sm = stripe_mask(L, N); pulse = 0.5 + 0.5 * np.sin(t * 6); out = out + glow_mask(sm, (180, 240, 255), 1.4 * pulse * ease((t - 18.6) / 0.6), 22)
        if sg == 0: out = out + glow_mask(stripe_mask(L, N), (170, 235, 255), 0.6 + 0.3 * np.sin(t * 7), 16) * (1 - ease((t - 2.2) / 0.8))
    elif sg == 2:   # sniper scope
        c = cel(L, N); c = cv2.GaussianBlur(c, (0, 0), 0.6); r = np.hypot(xs - W / 2, ys - H * 0.45)
        R = W * 0.47; c = c * np.clip((R - r) / 8, 0, 1)[..., None] * (1 - 0.35 * (r / R) ** 4)[..., None]
        out = c.astype(np.float32); col = (20, 20, 20)
        cv2.line(out, (int(W * 0.03), int(H * 0.45)), (int(W * 0.97), int(H * 0.45)), col, 3); cv2.line(out, (W // 2, int(H * 0.45 - R)), (W // 2, int(H * 0.45 + R)), col, 3)
        for k2 in range(-4, 5):
            if k2: cv2.line(out, (W // 2 + k2 * 48, int(H * 0.45) - 12), (W // 2 + k2 * 48, int(H * 0.45) + 12), col, 3)
        if t > 8.5: cv2.circle(out, (W // 2, int(H * 0.45)), 9, (40, 40, 230), -1)
    elif sg == 3:   # thermal flinch after the shot
        e, m = lines(N, L, False); g = cv2.GaussianBlur(cv2.cvtColor(L, cv2.COLOR_BGR2GRAY), (0, 0), 3)
        th = cv2.applyColorMap(g, cv2.COLORMAP_INFERNO).astype(np.float32); bg = cv2.applyColorMap(np.full_like(g, 25), cv2.COLORMAP_INFERNO).astype(np.float32)
        out = th * m[..., None] + bg * (1 - m[..., None]) + rng.normal(0, 5, th.shape); f = np.exp(-st * 7); out = out * (1 - f * 0.85) + 255 * f * 0.85
        out = np.clip(out, 0, 255).astype(np.uint8); cv2.putText(out, 'THERMAL', (130, 170), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (255, 255, 255), 4, cv2.LINE_AA)
        if int(t * 4) % 2 == 0: cv2.circle(out, (95, 152), 18, (40, 40, 255), -1)
        out = out.astype(np.float32)
    elif sg == 5:   # night vision from behind, drifting smoke, stripe glows
        c = cel(L, N); l = cv2.cvtColor(np.clip(c, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
        sm = stripe_mask(L, N).astype(np.float32)
        n1 = cv2.resize(rng.normal(0, 1, (24, 14)).astype(np.float32), (W, H)); smoke = cv2.GaussianBlur(np.roll(n1, int(t * 40), 1), (0, 0), 30)
        l = np.clip(l * 1.25 + 0.18 * smoke + sm * 0.9, 0, 1.3) + rng.normal(0, 0.06, l.shape); l *= 0.88 + 0.12 * (ys % 4 < 2)
        vig = np.clip(1.25 - np.hypot((xs - W / 2) / (W * 0.55), (ys - H / 2) / (H * 0.42)), 0, 1)
        out = np.stack([l * 0.25, l * 1.0, l * 0.35], -1) * 255 * vig[..., None] + glow_mask(sm, (120, 255, 150), 0.8, 20)
    elif sg == 7:   # blueprint: sergeant (flat) vs officer (straight up)
        e, m = lines(N, L, False); bp = BLUEP * (1 - e[..., None]) + np.array((255, 240, 225)) * e[..., None]
        sm = stripe_mask(L, N); bp[sm > 0] = BLUEP[sm > 0]
        half = cv2.resize(bp.astype(np.float32), (W // 2, H // 2)); smh = cv2.resize(sm, (W // 2, H // 2), interpolation=cv2.INTER_NEAREST)
        out = BLUEP.copy(); y0 = int(H * 0.2)
        ys2, xs2 = np.where(smh > 0); cy, cx = (int(np.median(ys2)), int(np.median(xs2))) if len(ys2) else (H // 6, W // 4)
        sh = int(np.percentile(ys2, 95) - np.percentile(ys2, 5)) if len(ys2) else 120; sw = max(10, int(np.percentile(xs2, 90) - np.percentile(xs2, 10))) if len(xs2) else 14
        a = ease(st / 0.5)
        for j, (lab, horiz) in enumerate([('SERGEANT', True), ('OFFICER', False)]):
            pnl = half.copy()
            if horiz: cv2.rectangle(pnl, (cx - int(sh * 0.45), cy - sw // 2), (cx + int(sh * 0.45), cy + sw // 2), (255, 245, 235), -1)
            else: cv2.rectangle(pnl, (cx - sw // 2, cy - sh // 2), (cx + sw // 2, cy + sh // 2), (255, 245, 235), -1)
            x0 = j * (W // 2); out[y0:y0 + H // 2, x0:x0 + W // 2] = pnl * a + out[y0:y0 + H // 2, x0:x0 + W // 2] * (1 - a)
            out = np.clip(out, 0, 255).astype(np.uint8)
            hl = (st > 0.9 and j == 0 and t < 23.2) or (j == 1 and t >= 23.2)
            cv2.putText(out, lab, (x0 + 70, y0 - 30), cv2.FONT_HERSHEY_SIMPLEX, 2.0, (40, 220, 255) if hl else (255, 240, 225), 5, cv2.LINE_AA); out = out.astype(np.float32)
    else:   # sg 8: old war photo (archive film)
        c = cel(L, N); g = cv2.cvtColor(np.clip(c, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
        sp = np.stack([g * 0.72, g * 0.9, g * 1.05], -1) + rng.normal(0, 12, (H, W, 3))
        for _ in range(5): x0 = int(rng.integers(0, W)); sp[:, x0:x0 + 2] += 55
        vig = np.clip(1.25 - np.hypot((xs - W / 2) / (W * 0.55), (ys - H / 2) / (H * 0.42)), 0, 1)
        sp = sp * (0.55 + 0.45 * vig[..., None]); dy = int(rng.integers(-3, 4)); sp = np.roll(sp, dy, 0)
        sm = stripe_mask(L, N); out = sp + glow_mask(sm, (150, 220, 255), 0.6 * ease((t - 27.5) / 0.6), 18)
        b = 26; out[:b] = out[-b:] = (230, 238, 242); out[:, :b] = out[:, -b:] = (230, 238, 242)
    if sg >= 1 and st < 0.12 and sg not in (3,): out = out * 0.8 + 255 * 0.2 * (1 - st / 0.12)   # quick white flick on every cut
    cv2.imwrite(f'{OUT}/fr/{i:04d}.png', text_layer(out, t))

# ---------------- sound: VO + pad + foley ----------------
SR = 48000; n = int(TM['dur'] * SR); tt = np.arange(n) / SR; a = np.zeros(n)
import soundfile as sf
vo, vsr = sf.read(os.path.join(RL, 'vo_full.wav')); vo = np.interp(np.arange(n) / SR, np.arange(len(vo)) / vsr, vo); a += vo * 1.0
noise = rng.normal(0, 1, n)
def lp(x, k): c = np.cumsum(np.r_[0, x]); return (c[k:] - c[:-k]) / k if len(x) > k else x
def add(t0, sig, g=1.0):
    s = int(t0 * SR); m = min(len(sig), n - s); a[s:s + m] += sig[:m] * g
pad = sum(np.sin(2 * np.pi * f * tt + p) for f, p in [(55, 0), (82.4, 1), (110, 2), (164.8, 0.5)]) * 0.012 * (0.7 + 0.3 * np.sin(tt * 0.4))
a += pad + np.pad(lp(noise, 500), (0, 499)) * 0.25
def whoosh(t0, d, g=0.5):
    m = int(d * SR); env = np.sin(np.linspace(0, np.pi, m)) ** 2; x = noise[:m] * env; k = np.linspace(80, 8, m).astype(int)
    c = np.cumsum(np.r_[0, x]); y = np.array([(c[j + 1] - c[max(0, j - k[j])]) / (j + 1 - max(0, j - k[j])) for j in range(m)]); add(t0, y * 6, g)
for c0 in SEGS[1:-1]: whoosh(c0 - 0.18, 0.4, 0.35)
whoosh(3.3, 1.3, 0.6)
m = int(2.0 * SR); e2 = np.exp(-np.arange(m) / SR * 2.5)                  # sniper crack + echo at the cut to thermal
add(9.6, (rng.normal(0, 1, m) * np.exp(-np.arange(m) / SR * 40) * 0.9 + lp(rng.normal(0, 1, m + 40), 40)[:m] * e2 * 1.5 + np.sin(2 * np.pi * 50 * np.arange(m) / SR) * e2 * 0.4))
for bt in (10.2, 10.6): add(bt, np.sin(2 * np.pi * 1700 * np.arange(int(0.06 * SR)) / SR) * 0.08)
add(13.45, np.sin(2 * np.pi * 120 * np.arange(int(3.6 * SR)) / SR) * 0.02)                  # night-vision hum
add(19.1, np.sin(2 * np.pi * np.linspace(440, 880, int(0.5 * SR)) * np.arange(int(0.5 * SR)) / SR) * np.linspace(0.12, 0, int(0.5 * SR)))  # follow-me shimmer
for k3 in range(int((TM['dur'] - 24.78) * 12)): add(24.78 + k3 / 12, rng.normal(0, 1, 200) * 0.05)   # projector clicks
a = a / np.max(np.abs(a)) * 0.95
with wave.open(f'{OUT}/sound.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
print('ok', NF)
