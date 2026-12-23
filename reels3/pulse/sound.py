"""Score + sound design for the pulse (Craig Lewis, no heartbeat) reel -> reels3/pulse/audio/mix.wav
Music feel: quiet eerie minor 72 bpm with a flat-line tone in the hospital, a weak slow heartbeat thud for the failing heart, ticking countdown,
a mechanical motor hum when the pumps spin, warm major lift for the ending while the hum stays, soft fade over the held last shot.
python3 reels3/pulse/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/pulse/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.10, 0.22] for c in B[1:]]
foley += [[B[0] + 0.05, 'flat', 0.08, DU[0] - 0.2]]
foley += [[B[2] + 0.3 + i * 1.1, 'thump', 0.10] for i in range(int(DU[2] // 1.1))]
foley += [[B[2] + 0.2 + i * 0.5, 'tick', 0.05] for i in range(int(DU[2] // 0.5))]
foley += [[B[3] + 0.5, 'stretch', 0.08], [B[3] + 1.4, 'whoosh', 0.08, 0.4]]
foley += [[B[4] + 0.3, 'click', 0.10], [B[4] + 0.6, 'motor', 0.06, DU[4] - 0.7]]
foley += [[B[5] + 0.0, 'motor', 0.06, DU[5]], [B[5] + 0.2, 'pour', 0.05, DU[5] - 0.4]]
foley += [[B[6] + 0.05, 'flat', 0.09, DU[6] - 0.2]]
foley += [[B[7] + 0.0, 'motor', 0.04, DU[7] - 0.5]]
G = [[0.0, B[4], 72, 0.022, 175, 'minor', 2], [B[4], B[6], 72, 0.026, 196, 'minor', 2], [B[6], B[7], 72, 0.02, 175, 'minor', 2], [B[7], END, 72, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[3] + 0.5, 0.08]], 'riser': [[B[3], B[4] - 0.05, 0.04]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/pulse/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
