"""Voice: pick the cleaner take per line (whisper check vs script), trim, ffmpeg atempo (never librosa stretch), lay out the timeline.
Spy video. Takes in /tmp/spy/v/v_spy<part><x|y>/l<i>.wav. Out: /tmp/spy/narr.wav + /tmp/spy/timeline.json"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf, librosa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spy_script import P, ORDER
if os.environ.get("ORDER"): ORDER = os.environ["ORDER"].split(",")
HEAD, SKIP = {}, set()
SR = 48000; V = "/tmp/spy/v"; TEMPO = float(os.environ.get("TEMPO", "1.0"))
GAP, PARTGAP, HEADLEN = 0.42, 1.6, 2.4
from faster_whisper import WhisperModel
wm = WhisperModel("base.en", device="cpu", compute_type="int8")
def norm(s): return re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("-", " ")).split()
def score(wav, text):
    a, sr = sf.read(wav); a = a if a.ndim == 1 else a.mean(1)
    a16 = librosa.resample(a.astype(np.float32), orig_sr=sr, target_sr=16000)
    segs, _ = wm.transcribe(a16, language="en", beam_size=1); hyp = norm(" ".join(s.text for s in segs)); ref = norm(text)
    import difflib; r = difflib.SequenceMatcher(None, ref, hyp).ratio()
    dur = len(a) / sr; wps = len(ref) / max(0.1, dur)
    pen = 0.15 if (wps < 1.6 or wps > 4.2) else 0   # stretched or rushed takes
    return r - pen, " ".join(hyp)
def trim(a, sr):
    e = librosa.feature.rms(y=a, frame_length=1024, hop_length=256)[0]; th = max(e.max() * 0.04, 1e-4)
    idx = np.where(e > th)[0]
    if not len(idx): return a
    s = max(0, idx[0] * 256 - int(0.04 * sr)); t = min(len(a), idx[-1] * 256 + 1024 + int(0.08 * sr)); return a[s:t]
os.makedirs("/tmp/spy/lines", exist_ok=True)
TL = []; t = 0.0; out = []; log = []
for part in ORDER:
    lines = P[part]
    t += PARTGAP if TL else 0.0
    for i, text in enumerate(lines):
        if (part, i) in SKIP: continue
        if (part, i) in HEAD: TL.append(dict(kind="head", part=part, i=i, t0=t, t1=t + HEADLEN)); t += HEADLEN
        best = None
        for v in ("x", "y"):
            p = f"{V}/v_spy{part}{v}/l{i}.wav"
            if not os.path.exists(p): continue
            sc, hyp = score(p, text)
            if best is None or sc > best[0] + (0.03 if v == "y" else 0): best = (sc, p, hyp, v)
        sc, p, hyp, v = best; log.append(f"{part}:{i} take {v} score {sc:.2f} | {hyp}")
        a, sr = sf.read(p); a = a if a.ndim == 1 else a.mean(1); a = trim(a.astype(np.float32), sr)
        tmp = f"/tmp/spy/lines/{part}_{i}_raw.wav"; o = f"/tmp/spy/lines/{part}_{i}.wav"; sf.write(tmp, a, sr)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", tmp, "-af", f"atempo={TEMPO},aresample={SR}", "-ac", "1", o], check=True)
        b, _ = sf.read(o); d = len(b) / SR
        TL.append(dict(kind="line", part=part, i=i, text=text, t0=t, t1=t + d, wav=o, score=round(sc, 2))); out.append((t, b)); t += d + GAP + (0.35 if text.rstrip().endswith(("...", "?")) or len(text.split()) <= 3 else 0)
T = t + 2.5; narr = np.zeros(int(T * SR), np.float32)
for t0, b in out: i = int(t0 * SR); narr[i:i + len(b)] += b
sf.write("/tmp/spy/narr.wav", narr, SR); json.dump(TL, open("/tmp/spy/timeline.json", "w"), indent=0)
open("/tmp/spy/takes.log", "w").write("\n".join(log)); print("total", round(T, 1), "s =", round(T / 60, 2), "min"); print("\n".join(l for l in log if float(l.split("score ")[1][:4]) < 0.85))
