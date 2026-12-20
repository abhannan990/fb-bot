"""War Daddy voice: whisper-check each paragraph take, OpenVoice to the person's timbre (private, /tmp only), trim long pauses,
atempo 1.12 + loudnorm (ffmpeg, never librosa stretch), then word times -> sentence start times. Out /tmp/wd/narr.wav + /tmp/wd/timeline.json
python3 wd/proc.py check | build"""
import json, os, re, subprocess, sys, difflib
import numpy as np, soundfile as sf, librosa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import P
V, C, L = "/tmp/wd/v", "/tmp/wd/c", "/tmp/wd/l"; SR = 48000; TEMPO = float(os.environ.get("TEMPO", "1.12"))
GAP, SECGAP = 0.55, 1.25
from faster_whisper import WhisperModel
wm = WhisperModel("base.en", device="cpu", compute_type="int8")
def norm(s): return re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("-", " ")).split()
def load16(p): a, sr = sf.read(p); a = a if a.ndim == 1 else a.mean(1); return librosa.resample(a.astype(np.float32), orig_sr=sr, target_sr=16000)
def score(p, text):
    segs, _ = wm.transcribe(load16(p), language="en", beam_size=1); hyp = norm(" ".join(s.text for s in segs))
    return difflib.SequenceMatcher(None, norm(text), hyp).ratio(), " ".join(hyp)
def sentences(text): return [x for x in re.split(r'(?<=[.?!])"?\s+(?=[A-Z"])', text) if x]
cmd = sys.argv[1]
if cmd == "check":
    for pid, text in P:
        p = f"{V}/{pid}.wav"
        if not os.path.exists(p): print(pid, "missing"); continue
        sc, hyp = score(p, text); d = sf.info(p).duration; print(f"{pid} {sc:.2f} {d:5.1f}s {len(text.split()) / d:.2f}w/s | {hyp[:110]}", flush=True)
elif cmd == "build":
    os.makedirs(C, exist_ok=True); os.makedirs(L, exist_ok=True); todo = []
    for pid, _ in P:
        if not os.path.exists(f"{C}/{pid}.wav"):
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{V}/{pid}.wav", "-ar", "22050", "-ac", "1", f"{C}/{pid}_src.wav"], check=True); todo += [f"{C}/{pid}_src.wav", f"{C}/{pid}.wav"]
    if todo: subprocess.run(["/tmp/qv/bin/python", "/tmp/me/ovc.py", *todo], check=True)
    TL, out, t, prev = [], [], 0.0, None
    for pid, text in P:
        o = f"{L}/{pid}.wav"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", f"{C}/{pid}.wav", "-af",
                        f"highpass=f=70,silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.45:stop_threshold=-42dB,atempo={TEMPO},loudnorm=I=-16:TP=-1.5,aresample={SR}",
                        "-ac", "1", o], check=True)
        b, _ = sf.read(o); d = len(b) / SR
        if prev is not None: t += SECGAP if prev[0] != pid[0] else GAP
        # sentence starts from word timestamps
        segs, _ = wm.transcribe(load16(o), language="en", beam_size=1, word_timestamps=True)
        words = [(w.start, norm(w.word)) for s in segs for w in s.words]; flat = [(st, x) for st, ws in words for x in ws]
        sents = sentences(text); starts = []; hyp = [x for _, x in flat]; ref = norm(text); sm = difflib.SequenceMatcher(None, ref, hyp, autojunk=False)
        mp = {}
        for a, b_, n in sm.get_matching_blocks():
            for k in range(n): mp[a + k] = flat[b_ + k][0]
        wi = 0
        for s in sents:
            ks = [mp[j] for j in range(wi, wi + len(norm(s))) if j in mp]; starts.append(round(t + (ks[0] if ks else (starts[-1] - t + 1.0 if starts else 0)), 3)); wi += len(norm(s))
        starts[0] = round(t, 3)
        TL.append(dict(pid=pid, text=text, t0=round(t, 3), t1=round(t + d, 3), sents=[dict(t0=st, text=s) for st, s in zip(starts, sents)], wav=o))
        out.append((t, b)); t += d; prev = pid
    T = t + 3.0; narr = np.zeros(int(T * SR), np.float32)
    for t0, b in out: i = int(t0 * SR); narr[i:i + len(b)] += b
    sf.write("/tmp/wd/narr.wav", narr, SR); json.dump(TL, open("/tmp/wd/timeline.json", "w"), indent=0)
    print("total", round(T, 1), "s =", round(T / 60, 2), "min")
