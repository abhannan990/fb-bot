"""Narration in ONE take with the time of every word (captions and scenes follow the voice).
Microsoft's free neural voices through edge-tts (word timings included); Kokoro (open source) as the backup."""
import asyncio
import os
import re
import subprocess

import numpy as np

from bot.util import log

SR = 48000
VOICE = os.environ.get("MONEY_VOICE", "en-US-AndrewMultilingualNeural")
RATE = os.environ.get("MONEY_RATE", "+10%")
AF = "loudnorm=I=-14:TP=-1.5:LRA=9"


def _decode(args, data=None):
    out = subprocess.run(["ffmpeg", "-loglevel", "error", *args, "-af", AF, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         input=data, capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.float32).reshape(-1, 2).copy()


async def _edge(text):
    import edge_tts
    c = edge_tts.Communicate(text, VOICE, rate=RATE, boundary="WordBoundary")
    audio, marks = bytearray(), []
    async for ch in c.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            s = ch["offset"] / 1e7
            marks.append((s, s + ch["duration"] / 1e7, ch["text"]))
    return bytes(audio), marks


def _align(text, marks):
    """edge word marks -> [(start, end)] for each space-separated word of text."""
    toks = text.split()
    starts, pos = [], 0
    for t in toks:
        i = text.find(t, pos)
        starts.append(i)
        pos = i + len(t)
    times = [None] * len(toks)
    cur = 0
    for s, e, w in marks:
        i = text.lower().find(w.lower(), cur)
        if i < 0:
            continue
        cur = i + len(w)
        k = max(j for j, st in enumerate(starts) if st <= i)
        if times[k] is None:
            times[k] = [s, e]
        else:
            times[k][1] = e
    for k in range(len(times)):
        if times[k] is None:
            prev = next((times[j][1] for j in range(k - 1, -1, -1) if times[j]), 0.0)
            nxt = next((times[j][0] for j in range(k + 1, len(times)) if times[j]), prev + 0.3)
            times[k] = [prev, max(prev + 0.05, nxt)]
    return [tuple(t) for t in times]


def estimate(text, dur):
    toks = text.split()
    w = []
    for t in toks:
        w.append(len(re.sub(r"\W", "", t)) + 2.5 + len(re.findall(r"\d", t)) * 1.5)
        if t[-1:] in ".!?":
            w.append(-7)
        elif t[-1:] in ",;:":
            w.append(-3)
    total = sum(abs(x) for x in w)
    t, out = 0.0, []
    for x in w:
        dd = abs(x) / total * dur
        if x > 0:
            out.append((t, t + dd))
        t += dd
    return out


def narrate(text, engine=None):
    """-> (float32 stereo PCM at 48 kHz, [(start, end)] per word of text)."""
    engine = engine or os.environ.get("MONEY_TTS", "edge")
    if engine == "silent":                       # offline tests: silence with estimated word times
        dur = len(text.split()) * 0.36
        return np.zeros((int(dur * SR), 2), np.float32), estimate(text, dur)
    if engine == "edge":
        import time
        for k in range(4):                       # the free service drops connections now and then: retry
            try:
                mp3, marks = asyncio.run(_edge(text))
                pcm = _decode(["-f", "mp3", "-i", "-"], mp3)
                if marks:
                    log(f"Voice: {VOICE} {RATE}, {len(pcm) / SR:.1f} s")
                    return pcm, _align(text, marks)
            except Exception as e:
                log(f"Microsoft voice try {k + 1} failed ({str(e)[:90]})")
            time.sleep(4 * (k + 1))
        log("Microsoft voice unavailable, using Kokoro")
    import urllib.request
    from kokoro_onnx import Kokoro
    d = os.path.expanduser("~/.cache/kokoro")
    os.makedirs(d, exist_ok=True)
    base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
    for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        if not os.path.exists(os.path.join(d, f)):
            urllib.request.urlretrieve(base + f, os.path.join(d, f))
    k = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
    audio, sr = k.create(text, voice="am_michael", speed=1.12, lang="en-us")
    pcm = _decode(["-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-"], np.asarray(audio, dtype=np.float32).tobytes())
    log(f"Voice: Kokoro, {len(pcm) / SR:.1f} s (word times estimated)")
    return pcm, estimate(text, len(pcm) / SR)
