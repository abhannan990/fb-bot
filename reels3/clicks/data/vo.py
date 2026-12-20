import json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro('/root/kok/kokoro.onnx', '/root/kok/voices.bin')
L = json.load(open('lines.json'))
out = []
for i, (who, text, sp) in enumerate(L):
    v = {'SGT': 'am_onyx', 'PVT': 'am_liam', 'GER': 'am_puck', 'MAN': 'am_michael'}[who]
    a, sr = k.create(text, voice=v, speed=sp, lang='en-us'); a = np.asarray(a, np.float32)
    nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 200): nz[-1] + 1200]
    sf.write(f'vo/{i:02d}.wav', a, sr); out.append(round(len(a) / sr, 2))
print(out, sum(out))
