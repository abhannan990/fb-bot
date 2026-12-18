"""WTW ep1 sound: synthesized foley/sfx (numpy) + music (Zander Noriega 'Perpetual Tension', CC-BY 3.0) + narration, ducked, -14 LUFS.
python3 sound.py narration.wav music.mp3 out.wav"""
import sys, os, math, json
import numpy as np, soundfile as sf, librosa
from scipy import signal
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edit import EDIT
SR = 48000; rng = np.random.default_rng(3)
nar, _ = librosa.load(sys.argv[1], sr=SR, mono=True); mus, _ = librosa.load(sys.argv[2], sr=SR, mono=True)
T = max(len(nar) / SR, EDIT[-1][1]) + 0.5; N = int(T * SR)
fx = np.zeros((N, 2), np.float32)
def bp(x, lo, hi, o=2): b, a = signal.butter(o, [lo / (SR / 2), hi / (SR / 2)], "band"); return signal.lfilter(b, a, x)
def lp(x, f, o=2): b, a = signal.butter(o, f / (SR / 2)); return signal.lfilter(b, a, x)
def hp(x, f, o=2): b, a = signal.butter(o, f / (SR / 2), "high"); return signal.lfilter(b, a, x)
def env(n, a=0.01, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR)); e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def put(t, x, g=1.0, pan=0.0):
    i = int(t * SR); x = np.asarray(x, np.float32) * g
    if x.ndim == 1: x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1)
    j = min(N, i + len(x)); 
    if i < N and j > i: fx[i:j] += x[: j - i]
# ---- sound makers
def whoosh(d=0.45, up=True):
    n = int(d * SR); x = rng.normal(0, 1, n); f = np.linspace(400, 3500, n) if up else np.linspace(3500, 300, n)
    out = np.zeros(n); seg = 1024
    for k in range(0, n, seg): out[k:k + seg] = bp(x[k:k + seg], max(100, f[k] * 0.6), min(20000, f[k] * 1.4))
    return out * np.sin(np.linspace(0, math.pi, n)) ** 2 * 0.5
def hit(d=1.4, f0=70):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * np.exp(-t * 2.5) + 28
    s = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2); b = lp(rng.normal(0, 1, n), 900) * np.exp(-t * 16) * 0.8
    return np.tanh((s + b) * 1.6) * 0.9
def beep(f=1500, d=0.07): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * math.pi * f * t) * env(n, 0.003, 0.02) * 0.35
def heartbeat(n_beats=4, bpm=80):
    out = np.zeros(int((n_beats * 60 / bpm + 1) * SR))
    for k in range(n_beats):
        for off, g in ((0, 1.0), (0.24, 0.7)):
            n = int(0.25 * SR); t = np.arange(n) / SR; s = np.sin(2 * math.pi * 52 * t) * np.exp(-t * 18) * g
            i = int((k * 60 / bpm + off) * SR); out[i:i + n] += s
    return np.tanh(out * 1.5) * 0.9
def drone_buzz(d, f=172, doppler=None, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR; ff = np.full(n, f) if doppler is None else f * (1 + doppler * np.tanh((t - d / 2) * 2.5) * -1)
    ph = 2 * math.pi * np.cumsum(ff) / SR
    x = sum(np.sin(k * ph + rng.uniform(0, 6)) / k ** 0.9 for k in range(1, 14)) * (1 + 0.25 * np.sin(2 * math.pi * 7.3 * t))
    x += 0.15 * bp(rng.normal(0, 1, n), 2000, 7000)
    x = bp(x, 120, 6000); x /= np.abs(x).max() + 1e-9
    return x * env(n, 0.3, 0.4) * g * 0.45
def wind(d, g=1.0):
    n = int(d * SR); x = rng.normal(0, 1, n); m = lp(rng.normal(0, 1, n), 0.6) ; m = (m - m.min()) / (m.max() - m.min() + 1e-9)
    y = bp(x, 150, 900) * (0.4 + 0.6 * m); return y / (np.abs(y).max() + 1e-9) * env(n, 1.0, 1.0) * g
def crunch():
    n = int(0.16 * SR); x = rng.normal(0, 1, n) * (rng.random(n) < 0.25); return hp(bp(x, 800, 6000), 600) * env(n, 0.005, 0.1) * 0.6
def static(d):
    n = int(d * SR); x = bp(rng.normal(0, 1, n), 900, 3500) * (0.5 + 0.5 * (rng.random(n) < 0.02).astype(float).cumsum() % 2)
    return x / (np.abs(x).max() + 1e-9) * env(n, 0.05, 0.1) * 0.3
def tick(): n = int(0.03 * SR); return hp(rng.normal(0, 1, n), 2500) * np.exp(-np.arange(n) / SR * 200) * 0.4
def scribble(d):
    n = int(d * SR); t = np.arange(n) / SR; x = bp(rng.normal(0, 1, n), 1500, 7000) * (0.5 + 0.5 * np.abs(np.sin(2 * math.pi * 5.5 * t)))
    return x / (np.abs(x).max() + 1e-9) * env(n, 0.02, 0.05) * 0.35
def riser(d): n = int(d * SR); t = np.arange(n) / SR; x = whoosh(d, True) * 1.2 + np.sin(2 * math.pi * (60 + 140 * t / d) * t) * 0.3 * (t / d); return x * (t / d) ** 2
# ---- base beds
fx[:, 0] += wind(T, 0.08); fx[:, 1] += wind(T, 0.08)[::-1][:N] if False else wind(T, 0.08)
# ---- per shot cues
S = {e[3]: e for e in EDIT}
def st(n): return S[n][0]
def du(n): return S[n][1] - S[n][0]
for i, (a, b, src, n, x) in enumerate(EDIT):
    if i: put(a - 0.2, whoosh(0.4, i % 2 == 0), 0.22, 0.3 if i % 2 else -0.3)
put(st("b_note"), wind(2.6, 0.5)); put(st("b_note") + 0.2, static(0.4), 0.3)
put(st("g_help"), scribble(1.3), 0.9)
put(st("b_hold_ir"), drone_buzz(du("b_hold_ir"), 190, g=0.25)); put(st("b_hold_ir") + 0.5, beep(1800), 0.8); put(st("b_hold_ir") + 0.65, beep(1800), 0.8)
put(st("b_drone_low") - 0.3, drone_buzz(du("b_drone_low") + 0.6, 175, doppler=0.06, g=0.55))
put(st("g_front") + 1.55, hit(1.6, 60), 0.7)
put(st("s_search"), drone_buzz(du("s_search"), 160, g=0.2)); put(st("s_search") + 2.6, beep(900, 0.25), 0.9); put(st("s_search") + 2.6, hit(1.0, 90), 0.5)
put(st("b_fpv"), drone_buzz(du("b_fpv"), 240, doppler=0.1, g=0.6)); put(st("b_fpv") + 0.4, hit(0.9, 80), 0.45)
put(st("g_title") - 1.2, riser(1.2), 0.6); put(st("g_title"), hit(2.2, 55), 1.0); [put(st("g_title") + 0.9 + k * 0.02, tick(), 0.6) for k in range(34)]
put(st("m_zoom"), whoosh(1.2, False), 0.5); put(st("m_zoom") + 2.3, hit(1.2, 85), 0.35)
put(st("b_fields"), wind(du("b_fields"), 0.45)); put(st("b_fields"), drone_buzz(du("b_fields"), 150, g=0.12))
for k in range(8): put(st("g_watch") + 0.2 + k * 0.38, beep(1100 + 90 * k, 0.05), 0.5, (k % 3 - 1) * 0.5)
put(st("b_zone_ir") + 0.2, hit(1.6, 50), 0.6); put(st("b_zone_ir"), drone_buzz(du("b_zone_ir"), 165, g=0.18))
for k in range(18): put(st("g_groups") + 0.4 + k * 0.2, crunch(), 0.5, (k % 2) * 0.4 - 0.2)
put(st("b_inside"), drone_buzz(du("b_inside"), 180, doppler=0.05, g=0.35)); put(st("b_inside") + 0.6, hit(1.2, 45), 0.5)
put(st("b_supply"), drone_buzz(du("b_supply"), 185, doppler=0.05, g=0.45)); put(st("b_supply") + 1.95, hit(0.5, 120), 0.35)
put(st("g_days"), wind(du("g_days"), 0.7)); put(st("g_days") + 2.4, heartbeat(3, 60), 0.35)
put(st("g_op"), static(du("g_op")), 0.7); [put(st("g_op") + 0.2 + k * 0.025, tick(), 0.5) for k in range(28)]
put(st("b_scan"), drone_buzz(du("b_scan"), 168, g=0.2)); [put(st("b_scan") + 0.8 + k * 0.9, beep(1400), 0.5) for k in range(3)]
for k in range(3): put(st("g_strike") + 0.4 + k * 0.55, beep(1600, 0.09), 0.7)
put(st("g_strike") + du("g_strike") * 0.62, hit(1.0, 95), 0.5)
put(st("b_hunt_ir"), riser(du("b_hunt_ir")), 0.4); put(st("b_hunt_ir"), drone_buzz(du("b_hunt_ir"), 170, g=0.2))
put(st("b_stepout_ir") + 0.2, beep(700, 0.3), 0.6); put(st("b_stepout_ir"), drone_buzz(du("b_stepout_ir"), 170, g=0.18))
put(st("b_paper_eo"), wind(du("b_paper_eo"), 0.4))
for k in range(10): put(st("g_enhance") + k * 0.16, beep(2000 + k * 120, 0.04), 0.35)
put(st("g_helpred") + 1.45, heartbeat(2, 85), 0.8)
for k in range(3): put(st("g_count") + k * 0.8, tick(), 1.2)
put(st("g_count"), heartbeat(3, 95), 0.7)
put(st("g_trap"), static(du("g_trap")), 0.5); put(st("g_trap") + 0.2, hit(1.2, 65), 0.35)
put(st("b_second_ir"), drone_buzz(du("b_second_ir"), 170, g=0.2)); put(st("b_second_ir") + 3.9, hit(0.8, 90), 0.5)
for k in range(4): put(st("b_four") + 0.3 + k * 0.45, beep(1300 + k * 200, 0.08), 0.4)
put(st("s_drone"), drone_buzz(du("s_drone"), 200, g=0.3)); put(st("s_drone") + 1.8, hit(1.2, 75), 0.7)
put(st("b_lead"), drone_buzz(du("b_lead"), 210, g=0.55)); [put(st("b_lead") + k * 0.55, crunch(), 0.6) for k in range(4)]
put(st("b_walk_top"), drone_buzz(du("b_walk_top"), 175, g=0.25)); [put(st("b_walk_top") + k * 0.3, crunch(), 0.5, (k % 2) * 0.5 - 0.25) for k in range(7)]
for k in range(5): put(st("g_route") + k * 0.38, crunch(), 0.4)
for k in range(13): put(st("s_mines") + 0.5 + k * 0.07, beep(600, 0.05), 0.45)
put(st("b_other"), drone_buzz(du("b_other"), 230, doppler=0.08, g=0.6)); [put(st("b_other") + 1.0 + k * 0.35, beep(2400, 0.12), 0.5) for k in range(6)]
put(st("b_orbit"), drone_buzz(du("b_orbit"), 175, g=0.3)); put(st("b_orbit"), wind(du("b_orbit"), 0.35))
put(st("g_arrive") + 0.2, hit(1.6, 60), 0.6)
for k in range(3): put(st("b_kneel_ir") + 0.1 + k * 0.8, hit(0.9, 85), 0.28)
put(st("m_swap") + 0.3, hit(1.4, 60), 0.6); [put(st("m_swap") + 0.4 + k * 0.08, tick(), 0.25) for k in range(40)]
for k in range(7): put(st("g_home") + 0.6 + k * 0.22, beep(880, 0.12), 0.4)
put(st("s_grid"), drone_buzz(du("s_grid"), 150, g=0.35)); put(st("s_grid") + 0.6, hit(1.5, 50), 0.6)
put(st("b_paper_snow"), wind(du("b_paper_snow"), 0.6))
put(st("g_end"), hit(2.5, 50), 0.9)
# ---- music: under everything, silent on the two "Help." moments, swells at title and end
m = np.zeros(N); L = min(N, len(mus)); m[:L] = mus[:L]
g = np.full(N, 0.55)
def ramp(t0, t1, v0, v1):
    i0, i1 = int(t0 * SR), int(t1 * SR); g[i0:i1] = np.linspace(v0, v1, max(1, i1 - i0)); 
for t0, t1 in ((st("g_help") - 0.4, st("g_help") + du("g_help")), (st("g_helpred") - 0.3, st("g_helpred") + du("g_helpred"))):
    ramp(t0, t0 + 0.3, 0.55, 0.05); g[int((t0 + 0.3) * SR):int((t1 - 0.2) * SR)] = 0.05; ramp(t1 - 0.2, t1 + 0.4, 0.05, 0.55)
g[int(st("g_title") * SR):int((st("g_title") + du("g_title")) * SR)] = 0.9
ramp(st("g_end"), T, 0.9, 0.0)
# duck under narration
nv = np.abs(nar); nv = np.convolve(nv[: N] if len(nv) >= N else np.pad(nv, (0, N - len(nv))), np.ones(int(0.25 * SR)) / int(0.25 * SR), "same")
duck = 1 - 0.55 * np.clip(nv / (nv.max() * 0.25), 0, 1)
music = m * g * duck
narr = np.zeros(N); narr[: min(N, len(nar))] = nar[:N]
fduck = 1 - 0.6 * np.clip(nv / (nv.max() * 0.25), 0, 1)
bed = np.stack([music, music], 1) * 0.25 + fx * 0.25 * fduck[:, None]
# keep the voice on top: while speaking, bed stays >= 12 dB under the voice (smooth gain)
def env(x, sec=0.3):
    k = int(sec * SR); return np.sqrt(np.convolve(x ** 2, np.ones(k) / k, "same")) + 1e-6
ve = env(narr); be = env(bed.mean(1))
lim = np.where(ve > 0.01, np.minimum(1.0, ve * 10 ** (-12 / 20) / be), 1.0)
k = int(0.12 * SR); lim = np.convolve(lim, np.ones(k) / k, "same")
mix = np.stack([narr, narr], 1) * 1.0 + bed * lim[:, None]
sf.write("/tmp/wtw/mix_pre.wav", mix.astype(np.float32), SR)
os.system(f"ffmpeg -loglevel error -y -i /tmp/wtw/mix_pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 {sys.argv[3]}")
print("mixed", round(T, 1), "s")
