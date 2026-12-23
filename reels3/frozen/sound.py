"""Score + sound design for the frozen (Anna Bagenholm) reel -> reels3/frozen/audio/mix.wav
Music feel: tense cold minor 70 bpm, flat-line tone at the start, wind + ski swish on the slope, ice crack and splash for the fall,
muffled underwater bubbles, slow ticks for the 40 minutes, a low boom when her heart stops, machine motor for the heart-lung machine,
then an EKG beep and warm major lift when her heart beats again; soft fade over the held last shot.
python3 reels3/frozen/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/frozen/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.10, 0.22] for c in B[1:]]
foley += [[B[0] + 0.05, 'flat', 0.09, DU[0] - 0.2]]
foley += [[B[1] + 0.05, 'scrape', 0.07, DU[1] - 0.2], [B[1] + 0.1, 'whoosh', 0.06, DU[1] - 0.3]]
foley += [[B[2] + 0.15, 'crack', 0.14], [B[2] + 0.45, 'plop', 0.12], [B[2] + 0.6, 'pour', 0.07, 1.4]]
foley += [[B[3] + 0.2 + i * 0.6, 'tick', 0.05] for i in range(int(DU[3] * 0.55 / 0.6))] + [[B[3] + 0.3, 'pour', 0.04, DU[3] - 0.5], [B[3] + DU[3] * 0.6, 'boom', 0.12]]
foley += [[B[4] + 0.2, 'crack', 0.08], [B[4] + 0.5, 'hiss', 0.05, 1.5]]
foley += [[B[5] + 0.3, 'tick', 0.04], [B[5] + 1.5, 'tick', 0.04]]
foley += [[B[6] + 0.1, 'motor', 0.06, DU[6] - 0.2], [B[6] + 0.3, 'click', 0.06]]
foley += [[B[7] + 0.15 + i * 0.95, 'beep', 0.07] for i in range(int((DU[7] - 1.5) / 0.95))]
G = [[0.0, B[1], 70, 0.018, 175, 'minor', 2], [B[1], B[3], 70, 0.024, 196, 'minor', 2], [B[3], B[7], 70, 0.022, 175, 'minor', 2], [B[7], END, 70, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.04], [END, 0.04]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[2] + 0.15, 0.09], [B[3] + DU[3] * 0.6, 0.08]], 'riser': [[B[6], B[7] - 0.05, 0.05]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/frozen/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
