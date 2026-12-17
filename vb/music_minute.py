"""Music bed for the minute from three credited OpenGameArt tracks (see vb/music/CREDITS.txt):
march under the map + calm town, dark build from the pan to the first shot, epic battle theme for the attack.
python3 vb/music_minute.py edit.json out.wav"""
import sys, json, subprocess, numpy as np, wave, os
SR = 48000; E = json.load(open(sys.argv[1])); D = E["total"]; SEG = {s["name"]: (s["t0"], s["t1"]) for s in E["segs"]}
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")
def load(f, start, dur):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", f"{M}/{f}", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
n = int(D * SR); out = np.zeros((n, 2))
def place(x, t0, gain, fin=0.3, fout=0.8):
    i0 = int(t0 * SR); L = min(len(x), n - i0); x = x[:L].copy(); k = np.arange(L) / SR
    x *= (np.minimum(1, k / fin) * np.minimum(1, (L / SR - k) / fout))[:, None] * gain; out[i0:i0 + L] += x
a0, a1 = 0.0, SEG["pan"][0] + 0.8
place(load("tread.ogg", 4.0, a1 - a0), a0, 0.8, 0.05, 1.5)                 # march: map and the column rolling in
b0, b1 = SEG["pan"][0] - 0.4, SEG["fire"][0] + 0.75 - 0.25
place(load("forge.mp3", 22.0, b1 - b0), b0, 1.1, 1.2, 0.08)                  # dark build to the first shot, cut dead before the boom
c0 = SEG["fire"][0] + 0.75
place(load("epic.mp3", 0.0, D - c0), c0, 1.0, 0.02, 1.5)                     # battle theme slams in with the shot
w = wave.open(sys.argv[2], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(out / max(1e-6, np.abs(out).max()) * 0.9, -1, 1) * 32767).astype("<i2").tobytes()); w.close(); print("ok")
