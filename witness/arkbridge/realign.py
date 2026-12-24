"""Real word times for the tightened voice: listen to voice_t.flac with faster-whisper and put its times on our own words (numbers are matched in order).
python3 witness/arkbridge/realign.py -> rewrites previews/witness/arkbridge/timeline_t.json"""
import difflib, json, os, re, subprocess
import numpy as np
from faster_whisper import WhisperModel
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'previews', 'witness', 'arkbridge')
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(D, 'voice_t.flac'), '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout, np.float32)
seg, _ = WhisperModel('small.en', device='cpu', compute_type='int8').transcribe(a, word_timestamps=True, condition_on_previous_text=False)
H = [(w.word.strip(), float(w.start), float(w.end)) for s in seg for w in s.words]; print(' '.join(f'{w}@{s:.2f}' for w, s, _ in H))
c = lambda s: re.sub(r'[^a-z0-9]', '', s.lower()); T = json.load(open(os.path.join(D, 'timeline_t.json'))); W = [w for l in T['lines'] for w in l['words']]
sm = difflib.SequenceMatcher(None, [c(w['w']) for w in W], [c(h[0]) for h in H], autojunk=False)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if i1 == i2: continue
    if tag == 'equal':
        for k in range(i2 - i1): W[i1 + k]['s'], W[i1 + k]['e'] = round(H[j1 + k][1], 3), round(H[j1 + k][2], 3)
    else:   # spoken numbers written as digits: share the measured span by letters
        s = H[j1][1] if j2 > j1 else H[j1 - 1][2]; e = H[j2 - 1][2] if j2 > j1 else (H[j1][1] if j1 < len(H) else s + 0.3); n = [len(w['w']) for w in W[i1:i2]]; q = s
        for w, k in zip(W[i1:i2], n): d = (e - s) * k / sum(n); w['s'], w['e'] = round(q, 3), round(q + d, 3); q += d
for l in T['lines']:
    for w in l['words']: w['s'] = round(min(max(w['s'], l['start']), l['end'] - 0.1), 3); w['e'] = round(min(max(w['e'], w['s'] + 0.05), l['end'] + 0.05), 3)
json.dump(T, open(os.path.join(D, 'timeline_t.json'), 'w'), indent=1)
