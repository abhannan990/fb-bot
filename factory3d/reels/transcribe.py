"""Speech to text with word timings (runs locally, free).

Audio is decoded with FFmpeg here (not PyAV), which avoids version clashes between
faster-whisper and the 'av' package.
"""
import subprocess

import numpy as np
from faster_whisper import WhisperModel


def load_audio(path, sr=16000):
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1",
                          "-ar", str(sr), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float32) / 32768.0


def transcribe(media_path, model_size="small", language="en"):
    model = WhisperModel(model_size, device="auto", compute_type="int8")
    segments, _ = model.transcribe(load_audio(media_path), language=language or None,
                                   word_timestamps=True, vad_filter=True)
    lines, words = [], []
    for seg in segments:
        lines.append({"start": seg.start, "end": seg.end, "text": seg.text.strip()})
        for w in seg.words or []:
            words.append({"start": w.start, "end": w.end, "word": w.word.strip()})
    return lines, words
