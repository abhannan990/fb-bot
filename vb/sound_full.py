"""Sound for the Villers-Bocage full video (chapters so far): synthesised ambience/whooshes + recorded CC0/CC-BY effects (vb/sfx_rec) + credited music (vb/music) + narration
placed from /tmp/fc/edit.json; narration ducks the bed (sidechain), loudness -14 LUFS.  python3 vb/sound_full.py /tmp/fc/edit.json /tmp/full/vp OUTDIR"""
import numpy as np, sys, wave, json, os, subprocess
import soundfile as sf
SR = 48000; E = json.load(open(sys.argv[1])); VP, OUT = sys.argv[2], sys.argv[3]; os.makedirs(OUT, exist_ok=True)
ev = E["ev"]; D = ev["total"] + 0.4; n = int(SR * D); t = np.arange(n) / SR; rng = np.random.default_rng(7)
SEG = {s["name"]: (s["t0"], s["t1"]) for s in E["segs"]}
HERE = os.path.dirname(os.path.abspath(__file__))
def win(a, b, fade=0.15): return np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)
def bpf(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)); return np.fft.irfft(X, len(x))
def env(t0, a, d): u = t - t0; return np.where(u < 0, 0, np.minimum(u / max(a, 1e-4), 1) * np.exp(-np.maximum(u, 0) / d))
N0 = rng.standard_normal(n); NM = bpf(N0, 300, 5000); NB = bpf(N0, 30, 180); NH = bpf(N0, 1500, 9000); NW = bpf(N0, 80, 900)
fx = np.zeros(n)
def whoosh(tc, dur=0.45, amp=0.22):
    u = (t - (tc - dur * 0.6)) / dur; m = (u > 0) & (u < 1); e = np.where(m, np.sin(np.pi * np.clip(u, 0, 1)) ** 2, 0); return amp * e * (NM * 0.8 + NH * 0.4)
def birds(a, b, k, amp=0.03):
    global fx
    for _ in range(k):
        t0 = rng.uniform(a, b - 0.5); f0 = rng.uniform(2800, 4300)
        for j in range(rng.integers(2, 5)):
            tt = t0 + j * 0.11; u = t - tt; m = (u > 0) & (u < 0.08)
            fx += np.where(m, amp * np.sin(2 * np.pi * (f0 + 9000 * np.maximum(u, 0)) * np.maximum(u, 0)) * np.sin(np.pi * np.clip(u / 0.08, 0, 1)), 0)
RD = os.path.join(HERE, "sfx_rec")
def rec(f, rate=1.0):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{RD}/{f}", "-ac", "1", "-ar", str(int(SR / rate)), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).astype(np.float64); return x / (np.abs(x).max() + 1e-9)
def put(x, t0, g, dur=None, fin=0.005, fout=0.3):
    global fx
    i0 = int(t0 * SR)
    if i0 >= n: return
    if i0 < 0: x = x[-i0:]; i0 = 0
    L = min(len(x), n - i0, int(dur * SR) if dur else 10 ** 9); x = x[:L].copy(); k = np.arange(L) / SR
    x *= np.minimum(1, k / fin) * np.minimum(1, (L / SR - k) / fout); fx[i0:i0 + L] += g * x
def loop(f, t0, t1, g, rate=1.0, fin=0.3, fout=0.4, ramp=None):
    x = rec(f, rate); L = int((t1 - t0) * SR)
    if L <= 0: return
    y = np.tile(x, L // len(x) + 2)[:L]
    if ramp: y = y * np.linspace(ramp[0], ramp[1], L)
    put(y, t0, g, fin=fin, fout=fout)
# ---- chapter 1: quiet dawn, tea, then the ground starts to shake
c1 = SEG["title"][0]
fx += NW * 0.025 * win(0, c1, 0.5); birds(0.2, SEG["cup"][1], 16)
tea0, tea1 = SEG["tea"]
for k in range(5): fx += 0.04 * env(tea0 + 0.4 + k * 0.55, 0.001, 0.02) * NH * 2      # spoon on tin
r0 = ev["rumble"]; ramp = np.clip((t - r0) / (SEG["hatch"][0] - r0), 0, 1)
fx += bpf(N0, 20, 90) * 1.2 * ramp ** 1.5 * win(r0, SEG["freeze"][0], 0.2)                         # sub rumble of a 56-ton tank
for k in np.arange(r0 + 0.4, SEG["barrel"][1], 0.33): fx += 0.05 * env(k, 0.001, 0.02) * NH * 2 * min(1, (k - r0) / 2)   # mug rattles
fx += whoosh(SEG["tea"][0], 0.35, 0.12) + whoosh(SEG["barrel"][0], 0.4, 0.2) + whoosh(SEG["hatch"][0], 0.4, 0.15)
fz = SEG["freeze"][0]; fx += 0.5 * env(fz, 0.002, 0.5) * NB + 0.2 * env(fz, 0.001, 0.08) * NH                    # freeze hit
for k in (ev["true"], ev["lie"]): fx += 0.35 * env(k, 0.002, 0.4) * (np.sin(2 * np.pi * 45 * t) + 0.4 * NB)
fx += whoosh(c1, 0.6, 0.35) + 1.0 * env(c1, 0.002, 1.8) * (np.sin(2 * np.pi * 34 * t) + 0.5 * NB)            # title boom
# ---- chapter 2: maps, the bocage
m0 = SEG["europe"][0]; fx += whoosh(m0, 0.5, 0.25)
for k in (m0 + 1.2, SEG["caen"][0] + 0.8, SEG["line"][0] + 0.6, SEG["line"][0] + 2.2): pass
fx += 0.4 * env(ev["caen"], 0.003, 0.7) * (np.sin(2 * np.pi * 40 * t) + 0.3 * NB)
fx += 0.45 * env(ev["fortress"], 0.003, 0.9) * (np.sin(2 * np.pi * 36 * t) + 0.4 * NB)
d0, d1 = SEG["dive"]; r = np.clip((t - d0) / (d1 - d0), 0, 1) * (t < d1); fx += 0.10 * r ** 2 * NM + whoosh(d1, 0.5, 0.3)
b0, b1 = SEG["bocage"]; fx += NW * 0.035 * win(b0, SEG["hedge"][1], 0.3); birds(b0, b1, 8, 0.025)
h0, h1 = SEG["hedge"]; ph = 2 * np.pi * np.cumsum(29 + 1.2 * np.sin(2 * np.pi * 0.4 * t)) / SR
fx += bpf(sum(np.sin(k * ph) / k for k in range(1, 8)) * 0.1, 25, 400) * win(b0 + 0.5, h1, 0.4)               # Cromwell idling
fx += 0.05 * bpf(N0, 200, 3000) * win(h0, h1, 0.1) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.25 * t))                  # leaves brushing the hull
fx += whoosh(SEG["gap"][0], 0.5, 0.25) + 0.4 * env(ev["gap_w"], 0.003, 0.8) * (np.sin(2 * np.pi * 42 * t) + 0.3 * NB)
pk = np.abs(fx).max()
loop("engine_heavy.wav", r0 + 0.8, SEG["freeze"][0], 0.35 * pk, 0.85, fin=1.5, fout=0.05, ramp=(0.2, 1.0))         # the Maybach, closer and closer
put(rec("cannon_fire.ogg", 1.25), c1, 0.7 * pk); put(rec("distant_expl.wav"), c1 + 0.1, 0.5 * pk)
for k in (m0 + 1.0, m0 + 2.0, SEG["line"][0] + 0.8, SEG["line"][0] + 2.0): put(rec("distant_expl.wav"), k, 0.3 * pk, dur=1.5)

# ---- chapters 3-9
SG = {s_["name"]: s_ for s_ in E["segs"]}
def at(nm, src_t): g = SG[nm]; return g["t0"] + (src_t - g["s0"]) / max(g["sp"], 1e-6)
def boom(tc, g=1.0, low=40): put(rec("cannon_fire.ogg"), tc, 0.8 * g * pk); put(rec("explosion.wav"), tc + 0.06, 0.6 * g * pk)
def hit(tc, g=0.45, f=40):
    global fx; fx += g * env(tc, 0.003, 0.7) * (np.sin(2 * np.pi * f * t) + 0.3 * NB)
for nm in ("desert", "plan", "hill", "onetiger", "alone", "p213", "pullback", "august", "paper"): fx += whoosh(SG[nm]["t0"], 0.45, 0.2)
hit(ev["collapse"], 0.55, 36)
loop("engine_heavy.wav", SG["rollin"]["t0"], SG["street"]["t1"], 0.22 * pk, 1.15, fin=0.6, fout=0.6)                       # Cromwells rolling in
birds(SG["flags"]["t0"], SG["cafe"]["t1"], 14, 0.025); fx += NW * 0.03 * win(SG["flags"]["t0"], SG["cafe"]["t1"], 0.4)
for g_ in E["segs"]:
    if g_.get("count"):
        t0_, k_ = g_["count"][0], g_["count"][1]
        for j in range(k_): fx += 0.06 * env(t0_ + 1.1 * (1 - (1 - (j + 1) / k_) ** (1 / 3)), 0.001, 0.015) * NH * 2
        hit(t0_ + 1.1, 0.35, 50)
for k in range(4): put(rec("clink.wav"), SG["cafe"]["t0"] + 0.6 + k * 0.9, 0.18 * pk)
w0, w1 = SG["watch"]["t0"], SG["watch"]["t1"]
for k in np.arange(w0 + 0.3, w1, 0.85): fx += 0.5 * env(k, 0.005, 0.12) * np.sin(2 * np.pi * 55 * t) + 0.35 * env(k + 0.22, 0.005, 0.1) * np.sin(2 * np.pi * 50 * t)   # heartbeat
fx += NW * 0.03 * win(SG["wittmann"]["t0"], SG["night"]["t1"], 0.4)
loop("engine_heavy.wav", SG["night"]["t0"], SG["night"]["t1"], 0.25 * pk, 0.8)
put(rec("bing.wav", 0.7), SG["armour"]["t0"] + 1.0, 0.35 * pk); hit(SG["gun"]["t0"] + 1.4, 0.4, 38)
loop("engine_heavy.wav", SG["decide"]["t0"], SG["oconnor"]["t1"], 0.35 * pk, 0.85, fin=1.0, ramp=(0.3, 1.0))
q0, q1 = SG["quote"]["t0"], SG["quote"]["t1"]                                                                                  # radio static under the call
fx += 0.10 * bpf(N0, 900, 3200) * win(q0, q1, 0.08) * (0.6 + 0.4 * (rng.random(n) > 0.997).astype(float).cumsum() % 2)
loop("engine_heavy.wav", q0, q1, 0.22 * pk, 0.85)
boom(SG["open"]["flash"][0], 1.2); put(rec("cannon_hit.ogg"), SG["hit"]["t0"] + 0.2, 0.7 * pk); put(rec("explosion.wav"), SG["hit"]["t0"] + 0.3, 0.6 * pk)
boom(at("firefly", 0.35), 1.1); loop("fire.ogg", at("firefly", 0.6), SG["blocked"]["t1"], 0.35 * pk)
for k in range(4): boom(at("rampage", 0.7 + 1.25 * k), 0.9)
loop("engine_heavy.wav", SG["rampage"]["t0"], SG["rampage"]["t1"], 0.3 * pk, 0.85)
loop("fire.ogg", SG["run"]["t0"], SG["wrecks"]["t1"], 0.3 * pk); put(rec("distant_expl.wav"), SG["run"]["t0"] + 1.0, 0.4 * pk)
for k in (1.1, 2.6): boom(at("reverse", k), 0.6)
boom(at("reverse", 3.95), 1.0); put(rec("explosion.wav"), at("reverse", 4.05), 0.8 * pk)
for k in (0.5, 2.5, 4.0): put(rec("distant_expl.wav"), SG["wrecks"]["t0"] + k, 0.35 * pk, dur=2)
loop("engine_heavy.wav", SG["past"]["t0"], SG["follow"]["t1"], 0.25 * pk, 0.9)
for k in (1.2, 2.3): boom(at("fire", k) if at("fire", k) < SG["fire"]["t1"] else SG["fire"]["t0"] + 0.3, 0.6)
put(rec("cannon_hit.ogg", 0.9), SG["nothing"]["t0"] + 0.25, 0.8 * pk); put(rec("bing.wav"), SG["nothing"]["t0"] + 0.3, 0.4 * pk)
boom(at("swing", 4.6), 1.2); loop("fire.ogg", SG["alive"]["t0"], SG["alive"]["t1"], 0.35 * pk)
mz0 = SG["mistake"]["t0"]; fx += 0.5 * env(mz0, 0.002, 0.5) * NB
boom(SG["atgun"]["t1"] - 0.05, 0.9); put(rec("cannon_hit.ogg"), SG["trackhit"]["flash"][0], 0.8 * pk); put(rec("bing.wav", 0.8), SG["trackhit"]["flash"][0] + 0.1, 0.5 * pk)
fx += NW * 0.04 * win(SG["escape"]["t0"], SG["escape"]["t1"], 0.3)
for k in np.arange(SG["escape"]["t0"] + 0.2, SG["escape"]["t1"], 0.32): fx += 0.05 * env(k, 0.002, 0.05) * NB * 3   # running feet
hit(SG["p213"]["t0"] + (SG["p213"]["t1"] - SG["p213"]["t0"]) * 0.55, 0.45, 38)
loop("engine_heavy.wav", SG["back"]["t0"], SG["back"]["t1"], 0.3 * pk, 0.8)
fx += whoosh(SG["piat"]["t0"], 0.4, 0.2); loop("engine_heavy.wav", SG["main"]["t0"], SG["main"]["t1"], 0.3 * pk, 0.8)
boom(SG["dead"]["flash"][0], 1.1); boom(SG["fpov"]["flash"][0], 1.0); put(rec("explosion.wav"), SG["finish"]["t0"] + 0.2, 0.8 * pk)
loop("fire.ogg", SG["finish"]["t0"], SG["won"]["t1"], 0.3 * pk)
for k in SG["tigers"]["flash"]: boom(k, 0.8)
hit(SG["over"]["xmark"], 0.5, 36)
for k in SG["fact"]["stamps"]: fx += 0.5 * env(k, 0.002, 0.2) * NB + 0.15 * env(k, 0.001, 0.05) * NH
loop("fire.ogg", SG["loss"]["t0"], SG["loss"]["t1"], 0.3 * pk)
b0_, b1_ = SG["bomb"]["t0"], SG["bomb"]["t1"]; ph_ = 2 * np.pi * np.cumsum(np.full(n, 62.0)) / SR
fx += 0.12 * bpf(np.sign(np.sin(ph_)) + np.sign(np.sin(ph_ * 1.03)), 40, 600) * win(b0_, b1_ + 0.3, 0.6)                      # bomber engines
for k in np.arange(SG["bomb"]["bomb"], b1_ + 0.3, 0.6): put(rec("distant_expl.wav"), k, 0.5 * pk, dur=1.5)
hit(SG["august"]["cross"], 0.5, 38)
ec = SG["endcard"]["t0"]; fx += whoosh(ec, 0.6, 0.3) + 0.9 * env(ec, 0.002, 1.8) * (np.sin(2 * np.pi * 34 * t) + 0.5 * NB); put(rec("cannon_fire.ogg", 1.25), ec, 0.6 * pk)
fx /= np.abs(fx).max() * 1.05
# ---- music: quiet tension under the cold open, silence on the freeze, a drive under the maps
M = os.path.join(HERE, "music")
def mload(f, start, dur):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", f"{M}/{f}", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
mus = np.zeros((n, 2))
def place(x, t0, gain, fin=0.3, fout=0.8):
    i0 = int(t0 * SR); L = min(len(x), n - i0); x = x[:L].copy(); k = np.arange(L) / SR
    x *= (np.minimum(1, k / fin) * np.minimum(1, (L / SR - k) / fout))[:, None] * gain; mus[i0:i0 + L] += x
place(mload("forge.mp3", 0.0, fz), 0.0, 0.7, 1.5, 0.05)
e0 = SEG["europe"][0]; o0 = SEG["open"][0]; dy = SEG["mistake"][0]; pp = SEG["paper"][0]
place(mload("tread.ogg", 2.0, o0 - e0 + 0.3), e0 - 0.3, 0.9, 0.3, 0.4)
place(mload("epic.mp3", 0.0, dy - o0 + 0.5), o0 - 0.1, 0.9, 0.05, 1.2)
place(mload("tread.ogg", 2.0 + (o0 - e0), pp - dy + 0.5), dy, 0.85, 1.0, 1.2)
place(mload("forge.mp3", 30.0, D - pp), pp - 0.2, 0.75, 1.0, 2.0)
mus /= np.abs(mus).max() * 1.1
bed = np.stack([fx * 0.9 + mus[:, 0] * 0.5, fx * 0.9 + mus[:, 1] * 0.5], 1); bed /= np.abs(bed).max() * 1.05
with wave.open(f"{OUT}/bed.wav", "wb") as o: o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((bed * 32767).astype("<i2").tobytes())
v = np.zeros(n)
for l in E["lines"]:
    x, sr = sf.read(f"{VP}/ch{l['c']}/l{l['i']}.wav"); i0 = int(l["t"] * SR); L = min(len(x), n - i0); v[i0:i0 + L] += x[:L]
sf.write(f"{OUT}/voice.wav", v / np.abs(v).max() * 0.9, SR)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{OUT}/bed.wav", "-i", f"{OUT}/voice.wav", "-filter_complex",
                "[1:a]pan=stereo|c0=c0|c1=c0,volume=1.5,asplit=2[v][sc];[0:a][sc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=300[bd];"
                "[bd][v]amix=inputs=2:duration=first:normalize=0,acompressor=threshold=-16dB:ratio=2.5,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", f"{OUT}/mix.wav"], check=True)
print("ok", D)
