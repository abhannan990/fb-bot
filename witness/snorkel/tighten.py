"""Tighten the voice 22 take: pauses inside a line cut to KEEP s, read TEMPO faster; word times are carried along.
python3 witness/snorkel/tighten.py -> previews/witness/snorkel/voice_t.flac + timeline_t.json"""
import json, os, subprocess
import numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'previews', 'witness', 'snorkel'); SR = 24000; KEEP, TEMPO = 0.16, 1.05
rd = lambda *a, i=None: np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', *a, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], input=i, capture_output=True, check=True).stdout, np.float32)
v = rd('-i', os.path.join(D, 'voice.flac')); T = json.load(open(os.path.join(D, 'timeline.json'))); POST = {4: 0.12, 5: 0.3}
hop = SR // 100; out, t, L = [np.zeros(int(0.1 * SR), np.float32)], 0.1, []
# line 6 was recorded again ("thirteen feet" sounded like "thirty feet"): it lives in previews/witness/snorkelb
D2 = D + 'b'; v2 = rd('-i', os.path.join(D2, 'voice.flac')); L6 = json.load(open(os.path.join(D2, 'timeline.json')))['lines'][0]
for i, l in enumerate(T['lines']):
    src = v
    if i == 5: l, src = {**L6, 'id': 'l6'}, v2
    a = src[int(l['start'] * SR):int(l['end'] * SR)]; n = len(a) // hop; keep, kept, run = [], [0], 0
    for k in range(n):
        b = a[k * hop:(k + 1) * hop]; run = run + 1 if np.sqrt((b ** 2).mean()) < 0.006 else 0
        ok = run <= KEEP * 100; kept.append(kept[-1] + ok)
        if ok: keep.append(b)
    m = lambda x: round(t + kept[int(np.clip((x - l['start']) * 100, 0, n))] / 100 / TEMPO, 3)
    b = rd('-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={TEMPO}', i=np.concatenate(keep).astype(np.float32).tobytes()); d = len(b) / SR
    print(l['id'], round(len(a) / SR, 2), '->', round(d, 2)); L.append({'id': l['id'], 'who': l['who'], 'text': l['text'], 'start': round(t, 3), 'end': round(t + d, 3), 'words': [{**w, 's': m(w['s']), 'e': m(w['e'])} for w in l['words']]})
    p = POST.get(i, 0.08); out += [b, np.zeros(int(p * SR), np.float32)]; t += d + p
x = np.concatenate(out); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', os.path.join(D, 'voice_t.flac')], input=x.tobytes(), check=True)
json.dump({'duration': len(x) / SR, 'lines': L}, open(os.path.join(D, 'timeline_t.json'), 'w'), indent=1)
