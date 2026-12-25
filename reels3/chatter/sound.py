"""Score + sound design for the chatter (why your teeth chatter when you're cold) reel -> reels3/chatter/audio/mix.wav
Music feel: cold, light minor plucks while she shivers; warm major at the end when the chattering turns out to be the body's heater.
Foley: fast tooth clicks whenever the jaw chatters, wind in the snowy park, a soft beep when the brain thermostat lights up,
pops as the signals fire to the jaw muscles, a hiss of heat, a warm ding at the end.
python3 reels3/chatter/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/chatter/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.06, 0.2] for c in B[1:]]
def clatter(a, b, vol=0.022, step=1 / 11):
    t = a; out = []
    while t < b: out.append([t, 'tick', vol]); t += step
    return out
foley += clatter(B[0] + 0.02, B[0] + DU[0])                       # 0 hook: x-ray jaw rattles
foley += [[B[1] + DU[1] * 0.1, 'beep', 0.03], [B[1] + DU[1] * 0.45, 'ding', 0.03]]   # 1 thermostat lights up, TOO COLD
foley += [[B[2] + 0.15 + i * 0.32, 'pop', 0.02] for i in range(int(DU[2] / 0.32) - 1)] + clatter(B[2] + DU[2] * 0.5, B[2] + DU[2], 0.015)
foley += clatter(B[3], B[3] + DU[3], 0.024)                       # 3 many times a second
foley += clatter(B[4], B[4] + DU[4], 0.03)                        # 4 her teeth bang together in the snow
foley += clatter(B[5], B[5] + DU[5], 0.016) + [[B[5] + 0.3, 'hiss', 0.03, DU[5] - 0.4]]
foley += clatter(B[6], B[6] + DU[6], 0.024)
foley += clatter(B[7], B[7] + DU[7] * 0.45, 0.014, 1 / 8) + [[B[7] + DU[7] * 0.5, 'ding', 0.04]]
G = [[0.0, B[4], 96, 0.022, 220, 'minor', 2], [B[4], B[7], 96, 0.024, 220, 'minor', 2], [B[7], END, 84, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [B[4], 0.06], [END, 0.05]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[0] + 0.05, 0.06]], 'riser': [[B[5] + 0.1, B[6] + 0.1, 0.03]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/chatter/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
