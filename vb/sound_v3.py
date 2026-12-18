"""Sound for the Villers-Bocage minute v3 (v2 + recorded CC0/CC-BY effects from vb/sfx_rec, see CREDITS.txt): synthesised effects (no samples) + the 3 credited music tracks + narration placed
from /tmp/v2/edit_v2.json. Writes bed.wav (music+sfx) and voice.wav; mix with ffmpeg sidechain (see bottom).
python3 vb/sound_v2.py /tmp/v2/edit_v2.json /tmp/v2/vp /tmp/t10/snd/mix.wav OUTDIR"""
import numpy as np, sys, wave, json, os, subprocess
SR = 48000; E = json.load(open(sys.argv[1])); VP, T10, OUT = sys.argv[2], sys.argv[3], sys.argv[4]; os.makedirs(OUT, exist_ok=True)
ev = E["ev"]; D = ev["total"]; n = int(SR * D); t = np.arange(n) / SR; rng = np.random.default_rng(5)
SEG = {s["name"]: (s["t0"], s["t1"]) for s in E["segs"]}
def win(a, b, fade=0.15): return np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)
def bpf(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)); return np.fft.irfft(X, len(x))
def env(t0, a, d): u = t - t0; return np.where(u < 0, 0, np.minimum(u / max(a, 1e-4), 1) * np.exp(-np.maximum(u, 0) / d))
N0 = rng.standard_normal(n); NL = bpf(N0, 25, 1200); NM = bpf(N0, 300, 5000); NB = bpf(N0, 30, 180); NH = bpf(N0, 1500, 9000)
fx = np.zeros(n)
def whoosh(tc, dur=0.45, amp=0.22):
    u = (t - (tc - dur * 0.6)) / dur; m = (u > 0) & (u < 1); e = np.where(m, np.sin(np.pi * np.clip(u, 0, 1)) ** 2, 0)
    return amp * e * (NM * 0.8 + NH * 0.4)
def explosion(t0, big=1.0):
    return big * (env(t0, 0.002, 0.5) * (NL * 1.3 + np.sin(2 * np.pi * 42 * t) * 0.8) + env(t0, 0.001, 0.05) * N0 * 0.5 + 0.3 * env(t0 + 0.3, 0.05, 1.0) * NB)
def clang(t0, a=0.35): return a * sum(np.sin(2 * np.pi * f * t) * env(t0, 0.001, d) for f, d in ((523, 0.4), (781, 0.3), (1290, 0.2), (2210, 0.12)))
# cold open: the hit, then whoosh into the map
fx += clang(0.46) + 1.0 * explosion(0.52) + 0.8 * env(0.46, 0.001, 0.08) * N0; fx += whoosh(1.5, 0.5, 0.3)
fx += 0.12 * bpf(N0, 60, 900) * np.clip((t - 0.6) / 0.3, 0, 1) * win(0.5, 1.5, 0.2)
# map: distant artillery, arrow swish
for k in (3.2, 5.6, 8.9): fx += 0.22 * env(k, 0.01, 0.7) * NB
fx += whoosh(1.5 + 7.6 / (302 / 24 / 8.8), 0.8, 0.12)
# dive: rising air, a thump on the pin, white flash whoosh into the street
d0, d1 = SEG["dive"]; r = np.clip((t - d0) / (d1 - d0), 0, 1) * (t < d1)
fx += 0.10 * r ** 2 * NM + 0.35 * env(d0 + 0.25, 0.003, 0.25) * np.sin(2 * np.pi * 55 * t) + whoosh(d1, 0.5, 0.35)
# the town: wind, birds, idling engines
s0, s1 = SEG["street"][0], SEG["pan"][1]
fx += bpf(N0, 80, 900) * 0.03 * win(s0, D)
for k in range(18):
    t0 = rng.uniform(s0, s1 - 1); f0 = rng.uniform(2800, 4200)
    for j in range(rng.integers(2, 5)):
        tt = t0 + j * 0.11; u = t - tt; m = (u > 0) & (u < 0.08)
        fx += np.where(m, 0.03 * np.sin(2 * np.pi * (f0 + 9000 * np.maximum(u, 0)) * np.maximum(u, 0)) * np.sin(np.pi * np.clip(u / 0.08, 0, 1)), 0)
ph = 2 * np.pi * np.cumsum(31 + 1.5 * np.sin(2 * np.pi * 0.3 * t)) / SR
fx += bpf(sum(np.sin(k * ph) / k for k in range(1, 8)) * 0.06, 25, 400) * win(s0, SEG["crew"][1], 0.3)
fx += 0.25 * env(ev["words"]["engines"] + 0.1, 0.01, 0.25) * NB   # engine cuts out
# whip whooshes on the cuts between 3D shots
for a, b in zip(E["segs"], E["segs"][1:]):
    if a["src"].startswith(("m_", "t10")) and b["src"].startswith(("m_", "t10")) and b["name"] not in ("hit", "burn"): fx += whoosh(b["t0"], 0.35, 0.2)
for nm in ("hillmap", "attack"): fx += whoosh(SEG[nm][0], 0.5, 0.28)
# dread: heartbeat from "nobody" to the first shot, low hits on the map reveals
for k in np.arange(ev["words"]["nobody"], ev["boom"] - 0.2, 0.72):
    fx += 0.35 * (env(k, 0.003, 0.06) + 0.6 * env(k + 0.17, 0.003, 0.06)) * np.sin(2 * np.pi * 50 * t)
hm = SEG["hillmap"][0]
for k, a in ((hm + 0.56, 0.6), (hm + 1.12, 0.8)): fx += a * env(k, 0.003, 0.9) * (np.sin(2 * np.pi * 36 * t) + 0.3 * NB)
# the Tiger: engine coughs to life on the hill, rumbles, turret whine
h0 = SEG["hill"][0]
for k in range(3): fx += 0.25 * env(h0 + 0.5 + k * 0.18, 0.005, 0.12) * bpf(N0, 40, 400)
ph2 = 2 * np.pi * np.cumsum(36 + 5 * np.clip((t - h0 - 0.9) / 1.5, 0, 1)) / SR
tig = sum(np.sin(k * ph2 + k) / k ** 0.8 for k in range(1, 10)) * (1 + 0.4 * np.sin(ph2 * 0.5))
fx += bpf(tig, 25, 700) * 0.13 * win(h0 + 0.8, ev["boom"], 0.4)
h2 = SEG["hill2"]; mv = win(h2[0] + 0.4, h2[0] + 2.0, 0.3)
fx += (np.sin(2 * np.pi * np.cumsum(300 + 120 * mv) / SR) * 0.05 + NH * 0.015) * mv
# attack map: tanks knocked out one after another
a0, a1 = SEG["attack"]
for k in range(9): fx += 0.25 * explosion(a0 + (a1 - a0) * (0.22 + 0.7 * k / 9), 0.5)
# the 88 fires, the hit, fire roar and crackle
fx += 0.8 * explosion(ev["boom"]) + 0.3 * env(ev["boom"] + 0.35, 0.05, 1.2) * NB
hi = ev["hit"]; fx += clang(hi) + 0.9 * env(hi, 0.001, 0.08) * N0 + 1.2 * explosion(hi + 0.1)
fx += whoosh(SEG["burn"][0], 0.3, 0.25) + 0.7 * explosion(SEG["burn"][0] + 0.05, 0.7)
fx += bpf(N0, 60, 900) * 0.12 * np.clip((t - hi - 0.2) / 0.8, 0, 1) * win(hi, SEG["tail"][0], 0.4)
pops = np.zeros(n)
for k in range(70):
    i = int(rng.uniform(hi + 0.3, SEG["tail"][0]) * SR); L = 300
    if i + L < n: pops[i:i + L] += rng.uniform(0.2, 1) * rng.standard_normal(L) * np.exp(-np.arange(L) / SR / 0.0015)
fx += bpf(pops, 1200, 9000) * 0.4
# British shells bounce off
for tt in ev["bounces"]:
    fx += 0.3 * env(tt - 0.25, 0.003, 0.25) * bpf(N0, 50, 900)
    fx += 0.5 * sum(np.sin(2 * np.pi * f * t) * env(tt, 0.001, d) for f, d in ((1650, 0.25), (2480, 0.18), (3900, 0.1))) + 0.6 * env(tt, 0.001, 0.03) * N0
    u = np.clip(t - tt, 0, 0.5); fx += 0.08 * np.sin(2 * np.pi * np.cumsum(np.where((t > tt) & (t < tt + 0.5), 3200 - 3800 * u, 0)) / SR) * env(tt, 0.002, 0.18)
b0, b1 = SEG["bounce"]; ph3 = 2 * np.pi * np.cumsum(38 + 0 * t) / SR; fx += bpf(sum(np.sin(k * ph3) / k for k in range(1, 9)), 25, 900) * 0.13 * win(b0, b1, 0.2)
# tail: the 10 s test's own sound from frame 125 on
w = wave.open(T10); A = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(np.float64) / 32768
tl0, tl1 = SEG["tail"]; s0_ = int(E["segs"][[s["name"] for s in E["segs"]].index("tail")]["s0"] * SR); i0 = int(tl0 * SR); L = min(int((tl1 - tl0) * SR), n - i0, len(A) - s0_)
fx[i0:i0 + L] += A[s0_:s0_ + L, 0] * 0.6 * np.minimum(1, np.arange(L) / (0.05 * SR))
et = SEG["end"][0]; fx += 0.8 * env(et, 0.003, 1.6) * (np.sin(2 * np.pi * 36 * t) + 0.4 * NB) + whoosh(et, 0.4, 0.25)
# ---- recorded effects (vb/sfx_rec) layered over the synth
RD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx_rec")
def rec(f, rate=1.0):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{RD}/{f}", "-ac", "1", "-ar", str(int(SR / rate)), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64); return x / (np.abs(x).max() + 1e-9)
def put(x, t0, g, dur=None, fin=0.005, fout=0.3):
    i0 = int(t0 * SR)
    if i0 >= n: return
    if i0 < 0: x = x[-i0:]; i0 = 0
    L = min(len(x), n - i0, int(dur * SR) if dur else 10 ** 9); x = x[:L].copy(); k = np.arange(L) / SR
    x *= np.minimum(1, k / fin) * np.minimum(1, (L / SR - k) / fout); fx[i0:i0 + L] += g * x
def loop(f, t0, t1, g, rate=1.0):
    x = rec(f, rate); L = int((t1 - t0) * SR)
    if L <= 0: return
    y = np.tile(x, L // len(x) + 2)[:L]; put(y, t0, g, fin=0.3, fout=0.4)
pk = np.abs(fx).max()
put(rec("cannon_hit.ogg"), 0.46, 0.9 * pk); put(rec("explosion.wav"), 0.5, 0.7 * pk)                     # cold open
for k in (3.2, 5.6, 8.9): put(rec("distant_expl.wav"), k, 0.35 * pk)
loop("engine_heavy.wav", SEG["hill"][0] + 0.8, ev["boom"], 0.22 * pk, 1.0)                                   # the Tiger's Maybach
loop("engine_heavy.wav", SEG["bounce"][0], SEG["bounce"][1], 0.25 * pk, 0.92)
for k in range(9): put(rec("distant_expl.wav"), a0 + (a1 - a0) * (0.22 + 0.7 * k / 9), 0.18 * pk, dur=1.2)
put(rec("cannon_fire.ogg"), ev["boom"] - 0.02, 1.0 * pk); put(rec("cannon_hit.ogg"), ev["hit"], 1.0 * pk); put(rec("explosion.wav"), ev["hit"] + 0.1, 0.8 * pk)
put(rec("explosion.wav", 0.8), SEG["burn"][0] + 0.05, 0.6 * pk)
loop("fire.ogg", ev["hit"] + 0.3, SEG["tail"][1], 0.25 * pk)
for i, tt in enumerate(ev["bounces"]): put(rec("bing.wav" if i % 2 else "clink.wav"), tt, 0.6 * pk); put(rec("cannon_fire.ogg", 1.3), tt - 0.25, 0.25 * pk, dur=1.0)
s0_ = SEG["sight"][0]
for k in range(6): fx += 0.05 * pk * env(s0_ + 0.05 + k * 0.09, 0.001, 0.012) * NH * 3   # traverse/elevation hand-wheel clicks
fx /= np.abs(fx).max() * 1.05
# ---- music
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")
def load(f, start, dur):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", f"{M}/{f}", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
mus = np.zeros((n, 2))
def place(x, t0, gain, fin=0.3, fout=0.8):
    i0 = int(t0 * SR); L = min(len(x), n - i0); x = x[:L].copy(); k = np.arange(L) / SR
    x *= (np.minimum(1, k / fin) * np.minimum(1, (L / SR - k) / fout))[:, None] * gain; mus[i0:i0 + L] += x
p0 = SEG["pan"][0]
place(load("tread.ogg", 4.0, p0 + 0.6 - 1.5), 1.5, 0.8, 0.05, 0.6)
place(load("forge.mp3", 22.0, ev["boom"] - (p0 - 0.3) - 0.03), p0 - 0.3, 1.1, 1.0, 0.03)
place(load("epic.mp3", 0.0, D - ev["boom"]), ev["boom"], 1.0, 0.02, 1.2)
mus /= np.abs(mus).max() * 1.1
bed = np.stack([fx * 0.9 + mus[:, 0] * 0.55, fx * 0.9 + mus[:, 1] * 0.55], 1); bed /= np.abs(bed).max() * 1.05
with wave.open(f"{OUT}/bed.wav", "wb") as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((bed * 32767).astype("<i2").tobytes())
# ---- narration
import soundfile as sf
v = np.zeros(n)
for i, t0 in ev["lines"].items():
    x, sr = sf.read(f"{VP}/l{i}.wav"); i0 = int(t0 * SR); L = min(len(x), n - i0); v[i0:i0 + L] += x[:L]
sf.write(f"{OUT}/voice.wav", v / np.abs(v).max() * 0.9, SR)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/bed.wav", "-i", f"{OUT}/voice.wav", "-filter_complex",
                "[1:a]pan=stereo|c0=c0|c1=c0,volume=1.5,asplit=2[v][sc];[0:a][sc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=300[bd];"
                "[bd][v]amix=inputs=2:duration=first:normalize=0,acompressor=threshold=-16dB:ratio=2.5,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", f"{OUT}/mix.wav"], check=True)
print("ok", D)
