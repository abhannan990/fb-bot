"""Shark Short: leaves room for the action between the spoken lines (the shark comes, turns, bites). v31/ -> v31p/ (same voice, longer gaps, shifted word times)."""
import json, os, subprocess
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'previews', 'witness', 'shark'); SR = 48000; GAP = 0.62
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R}/v31/voice.flac', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32); T = json.load(open(f'{R}/v31/timeline.json')); L = T['lines']; out, pos, sh = [], 0, 0.0
for i, l in enumerate(L):
    end = (l['end'] + L[i + 1]['start']) / 2 if i + 1 < len(L) else len(a) / SR; e = int(end * SR); out.append(a[pos:e]); pos = e
    l['start'] = round(l['start'] + sh, 3); l['end'] = round(l['end'] + sh, 3)
    for w in l['words']:
        for k in ('s', 'e'): w[k] = round(w[k] + sh, 3)
    if i + 1 < len(L): out.append(np.zeros(int(GAP * SR), np.float32)); sh += GAP
os.makedirs(f'{R}/v31p', exist_ok=True); json.dump(T, open(f'{R}/v31p/timeline.json', 'w'), indent=1)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', f'{R}/v31p/voice.flac'], input=np.concatenate(out).tobytes(), check=True); print('voice', round(sum(map(len, out)) / SR, 2))
