"""Samples of free open-source commentary voices over the real crowd, to compare by ear.

python -m live.voice_free chatterbox|pocket -> previews/voices-free/<engine>-<voice>.mp3 (+ speed.txt lines)
Each line is timed: "speed" = seconds of speech made per second of computing (above 1 is faster than real time).
"""
import os
import subprocess
import sys
import time

import numpy as np

SR = 48000
OUT = "previews/voices-free"
CROWD = "assets/crowd/"
# (text, mood, gap after in seconds): mood is calm | excited | expert
LINES = [
    ("Shaheen runs in... to Kohli.", "calm", 1.2),
    ("Driven! Beautifully timed... and that's four, through extra cover!", "excited", 1.5),
    ("What a shot. Kohli is looking dangerous now, fifty-eight off thirty-nine balls.", "expert", 1.6),
    ("Full and straight. Defended back to the bowler. No run.", "calm", 1.4),
    ("Oh, he's bowled him! Shaheen has done it! The off stump is cartwheeling!", "excited", 1.8),
    ("And listen to this crowd in Lahore. That is the wicket Pakistan needed.", "expert", 1.0),
]
VCTK = "https://huggingface.co/kyutai/tts-voices/resolve/main/vctk/{}_023_enhanced.wav"   # CC BY 4.0 voices


def crowd(name, db, n, start=0.0):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-i", CROWD + name, "-ar", str(SR), "-ac", "2",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2)
    a = np.concatenate([a] * (n // len(a) + 1))[:n]
    return a * (10 ** (db / 20)) / (np.sqrt(np.mean(a ** 2)) + 1e-9)


def to48(wav, sr):
    pcm = (np.clip(np.asarray(wav, np.float32).reshape(-1), -1, 1) * 32767).astype("<i2").tobytes()
    out = subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-",
                          "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
                          "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], input=pcm, capture_output=True, check=True).stdout
    a = np.frombuffer(out, np.float32).reshape(-1, 2)
    return a * (10 ** (-17 / 20)) / (np.sqrt(np.mean(a ** 2)) + 1e-9)


def mix(clips, path):
    total = sum(len(c) / SR + g for c, (_, _, g) in zip(clips, LINES)) + 2.0
    n = int(total * SR)
    bed = crowd("360703-eguobyte-large-crowd-medium-distance-stereo.ogg", -27, n) + \
          crowd("211146-unfa-another-crowd.ogg", -29, n, 5)
    out = bed.copy(); t = 1.0
    for c, (_, mood, g) in zip(clips, LINES):
        i = int(t * SR); j = min(n, i + len(c))
        if mood == "excited":   # the crowd erupts with the call
            r = crowd("arrowhead-stadium-crowd-noise.ogg", -17, int(5 * SR))
            r[:SR // 4] *= np.linspace(0, 1, SR // 4)[:, None]; r[-SR * 2:] *= np.linspace(1, 0, SR * 2)[:, None]
            k = min(n, i + len(r)); out[i:k] += r[:k - i] * 0.8
        out[max(0, i - 2400):j + 4800] *= 0.6       # duck under the voice
        out[i:j] += c[:j - i]
        t += len(c) / SR + g
    out = np.tanh(out * 1.1) / np.tanh(1.1) * 0.8
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-af", "loudnorm=I=-16:TP=-1.5", "-ar", str(SR), "-b:a", "192k", path], input=out.astype(np.float32).tobytes(), check=True)


def run(engine, voice, say):
    clips, made, spent = [], 0.0, 0.0
    for text, mood, _ in LINES:
        t0 = time.time(); wav, sr = say(text, mood); dt = time.time() - t0
        clips.append(to48(wav, sr)); made += len(np.asarray(wav).reshape(-1)) / sr; spent += dt
    path = f"{OUT}/{engine}-{voice}.mp3"
    mix(clips, path)
    line = f"{engine}-{voice}: {made:.1f}s of speech in {spent:.1f}s of computing, speed {made / spent:.2f}x real time"
    print(line, flush=True)
    open(f"{OUT}/speed-{engine}.txt", "a").write(line + "\n")


def ref(spk):
    import urllib.request
    p = f"/tmp/{spk}.wav"
    if not os.path.exists(p):
        urllib.request.urlretrieve(VCTK.format(spk), p)
    return p


def chatterbox():
    import torch
    torch.set_num_threads(os.cpu_count())
    from chatterbox.tts import ChatterboxTTS
    from chatterbox.tts_turbo import ChatterboxTurboTTS
    m = ChatterboxTTS.from_pretrained(device="cpu")
    for spk, name in [("p315", "george"), ("p254", "charles")]:
        r = ref(spk)
        def say(text, mood, m=m, r=r):
            ex = {"calm": 0.4, "expert": 0.5, "excited": 0.85}[mood]
            w = m.generate(text, audio_prompt_path=r, exaggeration=ex, cfg_weight=0.35 if mood == "excited" else 0.5)
            return w.squeeze(0).numpy(), m.sr
        run("chatterbox", name, say)
    tm = ChatterboxTurboTTS.from_pretrained(device="cpu")
    r = ref("p315")
    def say_t(text, mood):
        return tm.generate(text, audio_prompt_path=r).squeeze(0).numpy(), tm.sr
    run("chatterbox-turbo", "george", say_t)


def pocket():
    from pocket_tts import TTSModel
    m = TTSModel.load_model()
    for v in ["stuart_bell", "peter_yearsley", "bill_boerst", "george", "michael"]:
        try:
            st = m.get_state_for_audio_prompt(v)
        except Exception as e:
            print("skip", v, e); continue
        def say(text, mood, st=st):
            return m.generate_audio(st, text).numpy(), m.sample_rate
        run("pocket", v, say)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    {"chatterbox": chatterbox, "pocket": pocket}[sys.argv[1]]()
