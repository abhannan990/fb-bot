import json, sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
K = Kokoro('/root/kok/kokoro.onnx', '/root/kok/voices.bin')
VOICE = sys.argv[1] if len(sys.argv) > 1 else 'bm_george'; SPEED = float(sys.argv[2]) if len(sys.argv) > 2 else 0.95
SUB = {'KV-1': 'K V one', 'T-34': 'T thirty-four', 'KwK': 'K W K', 'V12': 'V twelve', 'Tigerfibel': 'Tiger feebel', 'Reichsmarks': 'Reichs marks', 'one-three-one': 'one three one'}
L = json.load(open('script.json')); out = []; t = 0.8; SR = 24000; buf = [np.zeros(int(0.8 * SR), np.float32)]
for i, (ch, text) in enumerate(L):
    s = text
    for a, b in SUB.items(): s = s.replace(a, b)
    a, sr = K.create(s, voice=VOICE, speed=SPEED, lang='en-gb' if VOICE.startswith('b') else 'en-us')
    a = a.astype(np.float32); d = len(a) / sr
    out.append({'i': i, 'ch': ch, 'text': text, 't0': round(t, 3), 't1': round(t + d, 3)})
    gap = 1.0 if i + 1 < len(L) and L[i + 1][0] != ch else 0.45
    buf += [a, np.zeros(int(gap * sr), np.float32)]; t += d + gap
    print(i, round(d, 2), file=sys.stderr)
v = np.concatenate(buf); sf.write('voice.wav', v, SR)
json.dump(out, open('lines.json', 'w'), indent=0); print('total', round(t, 1))
