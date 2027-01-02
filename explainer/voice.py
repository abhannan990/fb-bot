"""Narration read as ONE continuous take (natural flow between sentences), with the time of every word so captions
and scenes follow the voice exactly.

Free voices only: Microsoft's natural "Multilingual" neural voices through edge-tts (they give word timings), and
Kokoro (open source, runs on the machine) as the backup, with word times estimated from the text.
"""
import asyncio
import os
import re
import time
import subprocess

import numpy as np

from bot.util import log

SR = 48000
EDGE_VOICE = os.environ.get("EXPLAINER_VOICE") or "en-US-AndrewMultilingualNeural"
EDGE_RATE = os.environ.get("EXPLAINER_RATE", "+8%")
KOKORO_VOICE = os.environ.get("EXPLAINER_KOKORO_VOICE", "am_puck")
KOKORO_SPEED = float(os.environ.get("EXPLAINER_KOKORO_SPEED", "1.12"))
AF = "loudnorm=I=-14:TP=-1.5:LRA=9"
_K = None


def _decode(args, data=None):
    out = subprocess.run(["ffmpeg", "-loglevel", "error", *args, "-af", AF, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         input=data, capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.float32).reshape(-1, 2).copy()


async def _edge(text, voice, rate):
    import edge_tts
    c = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    audio, words = bytearray(), []
    async for ch in c.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            s = ch["offset"] / 1e7
            words.append((s, s + ch["duration"] / 1e7, ch["text"]))
    return bytes(audio), words


def _align(text, marks):
    """Map edge word marks onto the words of `text` (split on spaces): [(start, end)] per text word."""
    toks = text.split()
    pos, starts = 0, []
    for t in toks:
        i = text.find(t, pos)
        starts.append(i)
        pos = i + len(t)
    times = [None] * len(toks)
    cur = 0
    for (s, e, w) in marks:
        i = text.lower().find(w.lower(), cur)
        if i < 0:
            continue
        cur = i + len(w)
        # the text word containing char i
        k = max(j for j, st in enumerate(starts) if st <= i)
        if times[k] is None:
            times[k] = [s, e]
        else:
            times[k][1] = e
    # fill words the service did not mark (punctuation-only tokens etc.) from their neighbours
    for k in range(len(times)):
        if times[k] is None:
            prev = next((times[j][1] for j in range(k - 1, -1, -1) if times[j]), 0.0)
            nxt = next((times[j][0] for j in range(k + 1, len(times)) if times[j]), prev + 0.3)
            times[k] = [prev, max(prev + 0.05, nxt)]
    return [tuple(t) for t in times]


def _estimate(text, dur):
    """Word times from the text alone: longer words and pauses after punctuation take longer."""
    toks = text.split()
    w = []
    for t in toks:
        x = len(re.sub(r"\W", "", t)) + 2.5 + sum(len(m) for m in re.findall(r"\d", t)) * 1.5
        w.append(x)
        if t[-1:] in ".!?":
            w.append(-7)          # pause marker
        elif t[-1:] in ",;:":
            w.append(-3)
    total = sum(abs(x) for x in w)
    t, out = 0.0, []
    for x in w:
        d = abs(x) / total * dur
        if x > 0:
            out.append((t, t + d))
        t += d
    return out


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
                urllib.request.urlretrieve(base + f, os.path.join(d, f))
        _K = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
    return _K


def narrate(text, engine=None, speed=1.0):
    """The whole narration in one take -> (float32 stereo PCM at 48 kHz, [(start, end)] for each word of text)."""
    engine = engine or os.environ.get("EXPLAINER_TTS", "edge")
    if engine == "edge":
        rate = EDGE_RATE
        if speed != 1.0:
            base = int(re.sub(r"[^\d-]", "", EDGE_RATE) or 0)
            rate = f"{round((1 + base / 100) * speed * 100 - 100):+d}%"
        for attempt in range(3):          # the service sometimes drops a connection: try again before giving up
            try:
                mp3, marks = asyncio.run(_edge(text, EDGE_VOICE, rate))
                pcm = _decode(["-f", "mp3", "-i", "-"], mp3)
                if marks:
                    log(f"Voice: {EDGE_VOICE} ({rate}), {len(pcm) / SR:.1f} s, {len(marks)} word marks")
                    return pcm, _align(text, marks)
            except Exception as e:
                log(f"Microsoft voice failed ({str(e)[:90]})" + (", trying again" if attempt < 2 else ", using Kokoro"))
                time.sleep(4 * (attempt + 1))
    k = _kokoro()
    audio, sr = k.create(text, voice=KOKORO_VOICE, speed=KOKORO_SPEED * speed,
                         lang="en-gb" if KOKORO_VOICE.startswith("b") else "en-us")
    pcm = _decode(["-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-"], np.asarray(audio, dtype=np.float32).tobytes())
    log(f"Voice: Kokoro {KOKORO_VOICE}, {len(pcm) / SR:.1f} s (word times estimated)")
    return pcm, _estimate(text, len(pcm) / SR)
