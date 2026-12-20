"""usage: python3 transcribe.py MEDIA [model]  -> timestamped transcript (any language, auto-detected)"""
import subprocess, sys, numpy as np
from faster_whisper import WhisperModel
src = sys.argv[1]; size = sys.argv[2] if len(sys.argv) > 2 else 'small'
pcm = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', src, '-f', 's16le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
m = WhisperModel(size, device='cpu', compute_type='int8')
segs, info = m.transcribe(audio, vad_filter=True)
print(f'# language {info.language} ({info.language_probability:.2f}), {len(audio)/16000:.1f} s')
for s in segs: print(f'[{int(s.start//60)}:{s.start%60:04.1f}] {s.text.strip()}')
