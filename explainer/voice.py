"""Free narration voice: Kokoro (open source, runs on the machine, no key, no daily limit), with the free Microsoft
voice as a backup. Returns float32 stereo at 48 kHz, one clip per sentence, so captions can follow the voice."""
import asyncio
import os
import subprocess
import tempfile

import numpy as np

from bot.util import log

SR = 48000
VOICE = os.environ.get("EXPLAINER_VOICE", "am_puck")          # lively US male (free Kokoro voice)
SPEED = float(os.environ.get("EXPLAINER_SPEED", "1.18"))
EDGE = os.environ.get("EXPLAINER_EDGE_VOICE", "en-GB-RyanNeural")
AF = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,"
      "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,loudnorm=I=-15:TP=-1.5:LRA=7")
_K = None


def _kokoro():
    global _K
    if _K is None:
        import urllib.request
        from kokoro_onnx import Kokoro
        d = os.path.expanduser("~/.cache/kokoro")
        os.makedirs(d, exist_ok=True)
        base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
        for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
            if not os.path.exists(os.path.join(d, f)):
                log(f"Downloading {f}")
                urllib.request.urlretrieve(base + f, os.path.join(d, f))
        _K = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
    return _K


def _decode(args, data=None):
    out = subprocess.run(["ffmpeg", "-loglevel", "error", *args, "-af", AF, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         input=data, capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.float32).reshape(-1, 2).copy()


def _say_edge(text):
    import edge_tts
    with tempfile.TemporaryDirectory() as d:
        mp3 = os.path.join(d, "v.mp3")
        asyncio.run(edge_tts.Communicate(text, EDGE, rate="+8%").save(mp3))
        return _decode(["-i", mp3])


def say(text, speed=None):
    try:
        k = _kokoro()
        audio, sr = k.create(text, voice=VOICE, speed=speed or SPEED, lang="en-gb" if VOICE.startswith("b") else "en-us")
        return _decode(["-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-"], np.asarray(audio, dtype=np.float32).tobytes())
    except Exception as e:
        log(f"Kokoro failed ({str(e)[:80]}), using the Microsoft voice")
    try:
        return _say_edge(text)
    except Exception as e:
        log(f"Voice failed: {str(e)[:80]}")
        return np.zeros((int(SR * max(1.0, len(text.split()) * 0.33)), 2), dtype=np.float32)
