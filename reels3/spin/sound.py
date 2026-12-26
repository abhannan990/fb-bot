"""Score + sound design for the spin (why the room spins after you spin) reel -> reels3/spin/audio/mix.wav
Music feel: playful bouncy major groove; whooshes for every turn of the chair, a squeaky chair, sloshy fluid squelches, little signal blips
on the nerve, a wobbly riser while the fluid keeps swirling, clumsy thumps for the stagger, a warm major settle at the end.
python3 reels3/spin/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/spin/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.05, 0.2] for c in B[1:]]
st = DU[0] * 0.55
foley += [[B[0] + i * 0.42, 'whoosh', 0.07, 0.3] for i in range(int(st / 0.42))] + [[B[0] + 0.1, 'scrape', 0.03, st], [B[0] + st, 'thud', 0.05]]
foley += [[B[1] + 0.3, 'ding', 0.03]]
foley += [[B[2] + 0.2, 'squelch', 0.05], [B[2] + 0.9, 'squelch', 0.04]] + [[B[2] + DU[2] * 0.55 + i * 0.25, 'beep', 0.02] for i in range(5)]
foley += [[B[3] + i * 0.6, 'whoosh', 0.05, 0.4] for i in range(int(DU[3] / 0.6))]
foley += [[B[4] + 0.3, 'flat', 0.02, 1.2]]
foley += [[B[5] + 0.15, 'thud', 0.06], [B[5] + 0.5, 'squelch', 0.05]] + [[B[5] + DU[5] * 0.4 + i * 0.25, 'beep', 0.02] for i in range(5)]
foley += [[B[6] + 0.3 + i * 0.6, 'thump', 0.04] for i in range(int(DU[6] / 0.6))]
foley += [[B[7] + 0.4, 'plop', 0.04], [B[7] + 1.0, 'ding', 0.03]]
G = [[0.0, B[2], 108, 0.024, 262, 'major', 2], [B[2], B[5], 108, 0.022, 262, 'major', 2], [B[5], B[7], 100, 0.02, 220, 'minor', 2], [B[7], END, 92, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.0], [END, 0.0]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [], 'riser': [[B[5] + 0.1, B[6] + 0.5, 0.035]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/spin/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
