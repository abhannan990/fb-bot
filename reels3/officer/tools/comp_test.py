# Composite the 7.5 s style test: ink drawing -> cel-shaded wipe, shell flash, thermal cut-away, cel close-up, wipe back to ink (loop).
# usage: python3 -I comp_test.py FRAMES_DIR OUT_DIR   (FRAMES_DIR has f_look/ and f_normal/ from rtest.sh)
import sys, os, glob, wave
import numpy as np, cv2

FD, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT + '/fr', exist_ok=True)
FPS, NF = 30, 225
def frame(p, t): return cv2.imread(os.path.join(FD, p, f't_{t:.2f}.png'), cv2.IMREAD_COLOR)
t0 = frame('f_look', 0.0); H, W = t0.shape[:2]
ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
rng = np.random.default_rng(3)
def paper(base, amt):
    n = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32); n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.2), (W, H))
    return (np.array(base, np.float32)[None, None] + n[..., None] * amt).clip(0, 255)
PAPER = paper((246, 238, 228), 7)            # warm sketch paper (BGR), fixed so it never flickers
CELBG = (np.array((215, 170, 120), np.float32) * (1 - ys / H)[..., None] + np.array((120, 85, 55), np.float32) * (ys / H)[..., None])
THBG = np.full((H, W, 3), 18, np.float32)
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)

def lines(N, L, face=True):
    M = (N.astype(int).sum(2) > 12).astype(np.uint8)
    e = cv2.Canny(cv2.GaussianBlur(N, (5, 5), 0), 35, 100) | cv2.Canny(M * 255, 50, 150)
    if face: e |= cv2.Canny(cv2.GaussianBlur(L, (5, 5), 0), 70, 170) & (M * 255)
    e = cv2.dilate(e, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
    return cv2.GaussianBlur(e.astype(np.float32) / 255, (3, 3), 0), cv2.GaussianBlur(M.astype(np.float32), (3, 3), 0)

def cel(L, N):
    e, m = lines(N, L)
    out = L.astype(np.float32) * m[..., None] + CELBG * (1 - m[..., None])
    return out * (1 - e[..., None]) + np.array((22, 22, 26)) * e[..., None]

def ink(L, N):
    e, m = lines(N, L)
    g = cv2.cvtColor(L, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    hatch = (((xs + ys) % 11) < 2) & (g < 0.42) & (m > 0.5)
    hatch2 = (((xs - ys) % 11) < 2) & (g < 0.25) & (m > 0.5)
    out = PAPER.copy(); blue = np.array((150, 70, 25), np.float32)
    k = np.clip(e * 1.0 + hatch * 0.45 + hatch2 * 0.45, 0, 1)[..., None]
    return out * (1 - k) + blue * k

def thermal(L, N):
    _, m = lines(N, L, False)
    g = cv2.GaussianBlur(cv2.cvtColor(L, cv2.COLOR_BGR2GRAY), (0, 0), 3)
    th = cv2.applyColorMap(g, cv2.COLORMAP_INFERNO).astype(np.float32)
    th = th * m[..., None] + cv2.applyColorMap(np.full_like(g, 25), cv2.COLORMAP_INFERNO).astype(np.float32) * (1 - m[..., None])
    th += rng.normal(0, 5, th.shape)
    return th

def hud_thermal(img, t):
    c = (255, 255, 255); cx, cy = W // 2, int(H * 0.36)
    cv2.drawMarker(img, (cx, cy), c, cv2.MARKER_CROSS, 70, 3)
    for sx, sy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        x0, y0 = W // 2 + sx * 420, H // 2 + sy * 760
        cv2.line(img, (x0, y0), (x0 - sx * 90, y0), c, 4); cv2.line(img, (x0, y0), (x0, y0 - sy * 90), c, 4)
    cv2.putText(img, f'{36.4 + 1.6 * min(1, (t - 4) / 1.2):.1f} C', (W - 330, 170), cv2.FONT_HERSHEY_SIMPLEX, 2.0, c, 4, cv2.LINE_AA)
    if int(t * 4) % 2 == 0: cv2.circle(img, (95, 152), 18, (40, 40, 255), -1)
    cv2.putText(img, 'THERMAL', (130, 170), cv2.FONT_HERSHEY_SIMPLEX, 1.8, c, 4, cv2.LINE_AA)

def wipe(A, B, k, t):
    # B revealed on the right of a wavy line that sweeps left->right as k goes 0->1; glowing seam
    x0 = -0.15 * W + k * 1.3 * W + np.sin(ys / 110 + t * 6) * 55
    a = np.clip((xs - x0) / 22, -1, 1); mix = ((1 - a) / 2)[..., None]   # 1 = left of seam (B)
    out = A * (1 - mix) + B * mix
    glow = np.exp(-((xs - x0) / 10) ** 2)[..., None] * np.array((140, 235, 255)) + np.exp(-((xs - x0) / 45) ** 2)[..., None] * np.array((60, 140, 200))
    return out + glow * (0.15 < k < 0.999)

for i in range(NF):
    t = i / FPS; L = frame('f_look', t); N = frame('f_normal', t)
    if t < 4.0 or t >= 6.0:
        C = cel(L, N)
        if t < 1.7:
            I = ink(L, N); k = ease((t - 0.35) / 1.3); out = wipe(I, C, k, t) if k > 0 else I
        elif t >= 6.95:
            I = ink(L, N); k = ease((t - 6.95) / 0.5); out = wipe(C, I, k, t)
        else: out = C
        if 3.93 <= t < 4.0: out = out * 0.3 + np.array((200, 235, 255)) * 0.7   # shell flash on the last frames before the cut
    else:
        out = thermal(L, N)
        f = np.exp(-(t - 4.0) * 7); out = out * (1 - f * 0.8) + 255 * f * 0.8
        out = out.clip(0, 255).astype(np.uint8); hud_thermal(out, t)
    cv2.imwrite(f'{OUT}/fr/{i:04d}.png', np.clip(out, 0, 255).astype(np.uint8))

# ---- sound (synth, 48 kHz): wind bed, whooshes on the wipes, shell boom + debris, thermal hum + beeps ----
SR = 48000; n = int(NF / FPS * SR); tt = np.arange(n) / SR; a = np.zeros(n)
def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
noise = rng.normal(0, 1, n)
a += lp(noise, 400) * 2.2 * (0.6 + 0.4 * np.sin(tt * 0.7))                   # wind bed
def whoosh(t0, d, up=True):
    s = int(t0 * SR); m = int(d * SR); env = np.sin(np.linspace(0, np.pi, m)) ** 2
    seg = noise[s:s + m].copy(); k = np.linspace(60, 6, m).astype(int) if up else np.linspace(6, 60, m).astype(int)
    y = np.array([0.0] * m); cs = np.cumsum(np.r_[0, seg])
    for j in range(m): kk = k[j]; lo = max(0, j - kk); y[j] = (cs[j + 1] - cs[lo]) / (j + 1 - lo)
    a[s:s + m] += y * env * 2.4
whoosh(0.3, 1.4); whoosh(6.9, 0.6, False)
s = int(4.0 * SR); m = int(2.2 * SR); e = np.exp(-np.arange(m) / SR * 2.2)
a[s:s + m] += (np.sin(2 * np.pi * 42 * np.arange(m) / SR * (1 - 0.3 * np.arange(m) / m)) * 1.4 + lp(noise[s:s + m], 30) * 3.0) * e
crack = (rng.random(m) < 0.0009) * rng.normal(0, 1, m) * 6 * np.exp(-np.arange(m) / SR * 1.2); a[s:s + m] += lp(crack, 8)
s2 = int(4.1 * SR); m2 = int(1.9 * SR); a[s2:s2 + m2] += np.sin(2 * np.pi * 120 * np.arange(m2) / SR) * 0.05
for bt in (4.6, 5.1, 5.6):
    s3 = int(bt * SR); m3 = int(0.07 * SR); a[s3:s3 + m3] += np.sin(2 * np.pi * 1800 * np.arange(m3) / SR) * 0.18
a = a / np.max(np.abs(a)) * 0.89
with wave.open(f'{OUT}/sound.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())
print('ok', NF)
