# 10 s two-women talking test (Animated-Stories setup): voices (Kokoro) + loudness envelopes + scene JSON.
import json, numpy as np, soundfile as sf, subprocess, os
from kokoro_onnx import Kokoro
os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
k = Kokoro('/root/kok/kokoro.onnx', '/root/kok/voices.bin')
LINES = [('b', 'af_bella', 0.4, "Did you hear? Ravi got the job in the city!", 1.0),
         ('a', 'af_heart', 5.7, "Really? Then why does mother look so worried?", 1.0)]
SR = 24000; mix = np.zeros(int(SR * 10.5)); lines = []
for who, v, t0, text, sp in LINES:
    a, sr = k.create(text, voice=v, speed=sp, lang='en-us'); i = int(t0 * SR); mix[i:i + len(a)] += a[:len(mix) - i]
    hop = sr // 30; env = [float(np.sqrt(np.mean(a[j:j + hop] ** 2))) for j in range(0, len(a), hop)]; m = max(env) or 1
    lines.append(dict(who=who, t=t0, dur=len(a) / sr, text=text, fps=30, env=[round(e / m, 3) for e in env]))
os.makedirs('out', exist_ok=True); sf.write('out/talk.wav', mix * 0.9 / max(1e-6, np.abs(mix).max()), SR)
dA, dB = lines[1], lines[0]
S = dict(w=1920, h=1080, dur=10.5, subtitles=False,
  layers=[dict(img='scenes/room.png', z=0, depth=1)],
  actors=[
    dict(id='a', char='woman', x=[[0, 700]], y=[[0, 1300]], scale=0.92, seed=1, z=10,
         pose={'armR': [[0, 0], [6.4, 0], [6.9, -0.22], [8.8, -0.22], [9.4, 0]], 'foreArmR': [[6.4, 0], [6.9, -1.05], [8.8, -1.05], [9.4, 0]],
               'handR': [[6.4, 0], [6.9, 0.15], [8.8, 0.15], [9.4, 0]], 'head': [[0, 0], [5.5, 0.04], [7.5, -0.03]]}, swap={'handR': [[6.5, 'handRopen.svg'], [9.2, None]]}),
    dict(id='b', char='woman2', x=[[0, 1240], [5.4, 1240], [5.401, 2900]], y=[[0, 1300]], scale=0.93, seed=2.3, flip=[[0, 1]], z=11,
         pose={'armR': [[0.9, 0], [1.4, -0.22], [3.4, -0.22], [4.0, 0]], 'foreArmR': [[0.9, 0], [1.4, -1.05], [3.4, -1.05], [4.0, 0]],
               'handR': [[0.9, 0], [1.4, 0.15], [3.4, 0.15], [4.0, 0]], 'head': [[0, 0], [1.2, -0.04], [4, 0.02]]}, swap={'handR': [[1.0, 'handRopen.svg'], [3.8, None]]})],
  lines=lines,
  # shot 1: two-shot (slow push); shot 2 (cut at 5.4 s): close-up on woman a, the way they cut to a single
  camera=dict(x=[[0, 0], [5.4, 20], [5.401, -175], [10.5, -170]], y=[[0, 0], [5.4, -10], [5.401, -215], [10.5, -218]], zoom=[[0, 1.0], [5.4, 1.04], [5.401, 2.25], [10.5, 2.32]]))
json.dump(S, open('scenes/talk.json', 'w'))
print([(l['who'], round(l['dur'], 2)) for l in lines])
