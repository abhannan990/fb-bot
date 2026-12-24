"""Tighten the voice 22 take: pauses inside a line are cut to 0.2 s and the read is 4% faster (the first cut was 37.8 s). Run once on the raw take from CI:
python3 witness/goodyear/tighten.py  -> previews/witness/goodyear/voice_t.flac + timeline_t.json"""
import json, os, subprocess
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'previews', 'witness', 'goodyear'); SR = 24000; KEEP, TEMPO = 0.2, 1.04
rd = lambda *a, i=None: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *a, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], input=i, capture_output=True, check=True).stdout, np.float32)
v = rd('-i', os.path.join(D, 'voice.flac')); T = json.load(open(os.path.join(D, 'timeline.json'))); POST = {3: 0.45, 5: 0.35}
hop = SR // 100; out, t, L = [np.zeros(int(0.1 * SR), np.float32)], 0.1, []
for i, l in enumerate(T['lines']):
    a = v[int(l['start'] * SR):int(l['end'] * SR)]; q = np.array([np.sqrt((a[k:k + hop] ** 2).mean()) < 0.006 for k in range(0, len(a) - hop, hop)])
    keep, run = [], 0
    for k, s in enumerate(q):
        run = run + 1 if s else 0
        if run <= KEEP * 100: keep.append(a[k * hop:(k + 1) * hop])
    if l['id'] == 'l2':   # "...with rubber. In summer heat": the take runs the two sentences together, so add a breath at the quietest spot
        z = min(range(218, 246), key=lambda k: float((a[k * hop:(k + 1) * hop] ** 2).mean())); f = np.linspace(1, 0, hop * 2, dtype=np.float32)
        print('breath at', round(l['start'] + z / 100, 2)); keep = [np.concatenate([a[:z * hop - len(f)], a[z * hop - len(f):z * hop] * f, np.zeros(int(0.3 * SR), np.float32), a[z * hop:z * hop + len(f)] * f[::-1], a[z * hop + len(f):]])]
    b = np.concatenate(keep); b = rd('-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={TEMPO}', i=b.astype(np.float32).tobytes())
    d = len(b) / SR; print(l['id'], round(len(a) / SR, 2), '->', round(d, 2)); L.append({'id': l['id'], 'who': l['who'], 'text': l['text'], 'start': round(t, 3), 'end': round(t + d, 3)})
    p = POST.get(i, 0.08); out += [b, np.zeros(int(p * SR), np.float32)]; t += d + p
x = np.concatenate(out); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', os.path.join(D, 'voice_t.flac')], input=x.tobytes(), check=True)
json.dump({'duration': len(x) / SR, 'lines': L}, open(os.path.join(D, 'timeline_t.json'), 'w'), indent=1)
