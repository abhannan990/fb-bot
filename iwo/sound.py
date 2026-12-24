"""Sound for "The Tank With No Cannon" (Iwo Jima flame tanks long video) -> WORK/mix.wav
python3 iwo/sound.py WORK   (WORK/master.json + WORK/voice.wav from iwo/master.py; shot cues from the 'fx' option of iwo/plan.py rows)
Recordings: vb/sfx_rec + reels3/sfx_oga (credits in their CREDITS.txt). Music: "The Tread of War" Jonathan Shaw CC BY 3.0,
"Solemn March" yubatake CC BY 4.0, "Battle in the winter" Johan Brodd/cynicmusic CC BY 3.0, "Emotional piano loop" extenz CC0."""
import json, os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from plan import PLAN
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = sys.argv[1]
M = json.load(open(os.path.join(W, 'master.json'))); LINES = {l['id']: l for l in M['lines']}; END = M['end']; SR = 48000
REC, OGA = os.path.join(REPO, 'vb/sfx_rec'), os.path.join(REPO, 'reels3/sfx_oga')
def at(a):
    off = 0.0
    if isinstance(a, (int, float)): return float(a)
    if '+' in a: a, o = a.split('+'); off = float(o)
    if a in ('', '0'): return off
    lid, _, w = a.partition(':'); l = LINES[lid]
    return (l['words'][int(w)]['s'] if w else l['start'] - 0.12) + off
def ch_start(c): return min(l['start'] for l in M['lines'] if l['ch'] == c) - 0.12
def load(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(start), '-i', p] + (['-t', str(dur)] if dur else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    pk = np.abs(a).max() or 1.0; return a / pk
N = int((END + 0.5) * SR); fx = np.zeros((N, 2), np.float32); mus = np.zeros((N, 2), np.float32)
def put(buf, a, t, gain=1.0, length=None, fin=0.01, fout=0.05):
    i = int(t * SR); a = a if length is None else a[:int(length * SR)]
    if i >= N or len(a) == 0: return
    if i < 0: a = a[-i:]; i = 0
    a = a[:N - i].copy(); fi = max(1, min(len(a) // 2, int(fin * SR))); fo = max(1, min(len(a) // 2, int(fout * SR)))
    a[:fi] *= np.linspace(0, 1, fi)[:, None]; a[-fo:] *= np.linspace(1, 0, fo)[:, None]; buf[i:i + len(a)] += a * gain
def loop(buf, a, t0, t1, gain, fade=0.4):
    n = int((t1 - t0) * SR)
    if n <= 0: return
    put(buf, np.tile(a, (n // len(a) + 2, 1))[:n], t0, gain, fin=fade, fout=fade)
rng = np.random.default_rng(3)
def lowpass(x, k):
    y = np.zeros_like(x); a = 0.0
    from scipy.signal import lfilter
    return lfilter([1 - k], [1, -k], x).astype(np.float32)
def roar(dur, gain):
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32); y = lowpass(x, 0.985); y /= np.abs(y).max() or 1
    hi = np.convolve(x, [1, -0.9], 'same').astype(np.float32); hi /= np.abs(hi).max() or 1; t = np.arange(n) / SR
    env = np.minimum(1, t / 0.15) * np.minimum(1, (dur - t) / 0.4); z = (y * 0.85 + hi * 0.1 * (0.5 + 0.5 * np.sin(t * 37))) * env * gain
    return np.stack([z, z * 0.96], 1)
def surf(dur, gain):
    n = int(dur * SR); x = lowpass(rng.standard_normal(n).astype(np.float32), 0.93); x /= np.abs(x).max() or 1; t = np.arange(n) / SR
    env = 0.35 + 0.65 * np.sin(np.pi * ((t / 4.5) % 1)) ** 2; z = x * env * gain; return np.stack([z, np.roll(z, 900)], 1)
def planes(dur, gain):
    n = int(dur * SR); t = np.arange(n) / SR; x = lowpass(rng.standard_normal(n).astype(np.float32), 0.97); x /= np.abs(x).max() or 1
    drone = (np.sin(2 * np.pi * 92 * t + 3 * np.sin(2 * np.pi * 0.3 * t)) * 0.4 + np.sin(2 * np.pi * 184 * t) * 0.15)
    env = np.sin(np.pi * t / dur) ** 1.5; z = (x * 0.7 + drone * 0.5) * env * gain; return np.stack([z * 0.9, z], 1)
eng, can, hit, expl, dexp = (load(os.path.join(REC, f)) for f in ['engine_heavy.wav', 'cannon_fire.ogg', 'cannon_hit.ogg', 'explosion.wav', 'distant_expl.wav'])
fire = load(os.path.join(REC, 'fire.ogg')); mg = load(os.path.join(OGA, 'lmg_fire01.mp3')); wind = load(os.path.join(OGA, 'wind_0.ogg'))
clink = load(os.path.join(REC, 'clink.wav')); mh = [load(os.path.join(OGA, f'metal_hit_0{i}.ogg')) for i in (1, 2, 3)]; slam = load(os.path.join(OGA, 'metal_slam_01.ogg'))
# ---- shot cues
SKIP = [x for x in json.load(open(os.environ['PLANT'])) if x['kind'] != 'film'] if os.environ.get('PLANT') else []
rows = sorted([(at(a), s, o) for a, s, t, o in PLAN if not isinstance(a, str) or a.split(':')[0].split('+')[0] in LINES or a in ('0',)], key=lambda r: r[0])
for i, (t0, s, o) in enumerate(rows):
    t1 = rows[i + 1][0] if i + 1 < len(rows) else END; d = t1 - t0
    if any(x['start'] - 0.05 <= t0 < x['end'] for x in SKIP): continue   # v2: our 3D shot replaces this footage (its sound comes from EXTRA)
    for k in o.get('fx', '').split():
        if k == 'flame': put(fx, roar(min(d, 4.0) + 0.3, 0.8), t0 + 0.05, fout=0.4); put(fx, fire, t0 + 0.3, 0.3, length=min(d, 3.5), fout=0.4)
        elif k == 'fire': loop(fx, fire, t0, t1, 0.28, 0.3)
        elif k == 'boom': put(fx, expl, t0 + 0.1, 0.75); put(fx, dexp, t0 + 0.4, 0.45)
        elif k == 'far': put(fx, dexp, t0 + 0.2, 0.4); put(fx, dexp, t0 + d * 0.6, 0.3)
        elif k == 'guns': put(fx, can, t0 + 0.05, 0.6); put(fx, can, t0 + min(d - 0.5, 1.4), 0.45)
        elif k == 'mg': [put(fx, mg, t0 + 0.2 + j * 1.3, 0.35) for j in range(int(d // 1.3))]
        elif k == 'engine': loop(fx, eng, t0, t1, 0.32, 0.3)
        elif k == 'surf': put(fx, surf(d + 0.6, 0.35), t0, fin=0.3, fout=0.5)
        elif k == 'planes': put(fx, planes(d + 0.4, 0.4), t0, fin=0.2, fout=0.4)
        elif k == 'wind': loop(fx, wind, t0, t1, 0.14, 0.5)
        elif k == 'swap': put(fx, slam, t0 + d * 0.45, 0.5); put(fx, mh[0], t0 + d * 0.2, 0.4); put(fx, mh[2], t0 + d * 0.8, 0.55); put(fx, clink, t0 + d * 0.85, 0.4)
        elif k == 'clank': put(fx, mh[1], t0 + 0.3, 0.4); put(fx, clink, t0 + 0.9, 0.3)
loop(fx, wind, 0, END, 0.06, 1.0)    # air under everything
if os.environ.get('EXTRA'):   # v2 sound design for 3D shots + graphics (iwo/full_sound.py), already balanced
    ex = load(os.environ['EXTRA']) * float(os.environ.get('EXTRAV', '1.0')); put(fx, ex, 0.0, 1.0, fin=0.001, fout=0.5)
# ---- music: (from, to, file, offset in file, gain); 2 s crossfades
T = lambda c, a='': ch_start(c) if not a else at(a)
MUS = [(0.0, T('iwo02'), 'tread_of_war.mp3', 0.0, 0.32),
       (T('iwo02'), T('iwo03', 'iwo03.l9'), 'solemnmarch.ogg', 0.0, 0.34),
       (T('iwo03', 'iwo03.l9'), T('iwo05'), 'winter.ogg', 20.0, 0.26),
       (T('iwo05'), T('iwo06'), 'tread_of_war.mp3', 60.0, 0.3),
       (T('iwo06'), T('iwo08'), 'winter.ogg', 90.0, 0.26),
       (T('iwo08'), T('iwo09'), 'tread_of_war.mp3', 120.0, 0.3),
       (T('iwo09'), END, 'piano.mp3', 0.0, 0.42)]
for a, b, f, off, g in MUS:
    src = load(os.path.join(OGA, f), off)
    if f == 'piano.mp3': src = np.tile(src, (int((b - a) * SR) // len(src) + 2, 1))
    put(mus, src, a - 1.0, g, length=b - a + 2.0, fin=2.0, fout=2.0 if b < END - 0.1 else 2.5)
fx[-int(2.0 * SR):] *= np.linspace(1, 0, int(2.0 * SR))[:, None]
import wave
def wav(p, a):
    a = np.clip(a, -1, 1); w = wave.open(p, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype('<i2').tobytes()); w.close()
wav(os.path.join(W, 'mus.wav'), mus * 0.9); wav(os.path.join(W, 'fx.wav'), fx * 0.7)
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=9'
fc = (f'[0:a]aformat=channel_layouts=stereo,apad=pad_dur=4,asplit=3[v][vk][vk2];[1:a]volume={os.environ.get("MUSV", "1.8")},equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.01:ratio=6:attack=5:release=500:makeup=1[md];'
      f'[2:a]volume={os.environ.get("FXV", "1.1")},equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=4:attack=5:release=300[fd];'
      '[v]highpass=f=80,acompressor=threshold=0.06:ratio=3:attack=4:release=120:makeup=2.4,equalizer=f=3000:t=q:w=1.5:g=1.5[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(W, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', os.path.join(W, 'voice.wav'), '-i', os.path.join(W, 'mus.wav'), '-i', os.path.join(W, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END:.3f}', OUT], check=True)
print('mix', OUT, round(END, 2))
