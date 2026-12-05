"""Voice sample: Kokoro, a free open voice that runs on the GitHub machine itself (no limits, no key).

python -m live.voice_kokoro -> previews/voice/kokoro-*.mp3 (voice only) and kokoro-george-crowd.mp3 (over crowd)
"""
import os
import subprocess
import urllib.request

import numpy as np

OUT = "previews/voice"
DIR = os.path.expanduser("~/.cache/kokoro")
FILES = {"kokoro-v1.0.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.onnx",
         "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.0.bin"}

# (expert?, text, pause after in seconds). Written the way real commentators talk: short calls, quiet gaps.
SCRIPT = [
    (False, "Holder runs in... full, outside off, and Miller leaves it alone.", 2.5),
    (False, "Short of a length, worked away into the leg side. They'll take one.", 3.0),
    (False, "Holder again... and he's bowled him! Miller's off stump is cartwheeling out of the ground!", 1.2),
    (True, "That's a beauty. Full, straight, just a touch of late swing. Miller was playing for the one going away.", 3.5),
    (False, "Livingstone, first ball... driven, and that's raced away through the covers. Four.", 1.0),
    (True, "Lovely shot. He didn't need to hit it hard. Just the full face of the bat.", 2.5),
    (False, "Fourteen needed from twelve.", 1.0),
]
PAIRS = [("bm_george", "bm_lewis"), ("am_michael", "bm_george"), ("bm_lewis", "am_adam")]


def model():
    os.makedirs(DIR, exist_ok=True)
    for name, url in FILES.items():
        p = os.path.join(DIR, name)
        if not os.path.exists(p):
            urllib.request.urlretrieve(url, p)
    from kokoro_onnx import Kokoro
    return Kokoro(os.path.join(DIR, "kokoro-v1.0.onnx"), os.path.join(DIR, "voices-v1.0.bin"))


def render(k, caller, expert):
    parts, sr = [], 24000
    for is_exp, text, pause in SCRIPT:
        v = expert if is_exp else caller
        audio, sr = k.create(text, voice=v, speed=1.0 if is_exp else 1.08, lang="en-gb" if v.startswith("b") else "en-us")
        parts += [np.asarray(audio, dtype=np.float32), np.zeros(int(sr * pause), dtype=np.float32)]
    return np.concatenate(parts), sr


def save(audio, sr, path, crowd=False):
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes()
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-"]
    if crowd:  # a simple stadium murmur under the voice, like the stream's crowd bed
        cmd += ["-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.05:duration={len(audio) / sr + 1}",
                "-filter_complex", "[1]lowpass=f=1200,highpass=f=150,volume=0.6[c];[0][c]amix=inputs=2:duration=first:normalize=0"]
    subprocess.run(cmd + ["-b:a", "128k", path], input=pcm, check=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    k = model()
    for caller, expert in PAIRS:
        audio, sr = render(k, caller, expert)
        save(audio, sr, f"{OUT}/kokoro-{caller.split('_')[1]}-{expert.split('_')[1]}.mp3")
        print(f"saved {caller} + {expert}")
    audio, sr = render(k, *PAIRS[0])
    save(audio, sr, f"{OUT}/kokoro-george-crowd.mp3", crowd=True)


if __name__ == "__main__":
    main()
