"""Music + sound for the Goliath tracked-mine reel -> reels3/goliath/audio/mix.wav
python3 reels3/goliath/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: a small electric motor whining through a field, a joystick click, a huge blast under a Sherman, a shell on the beach snapping the wire, silence.
"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/goliath/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
foley += [[0.0, 'motor', 0.3, DU[0]], [0.05, 'scrape', 0.1, DU[0] - 0.2], [1.5, 'whoosh', 0.2, 0.3]]                       # electric motor + tracks
foley += [[B[1] + 0.25, 'ding', 0.25], [B[1] + 0.3, 'hiss', 0.12, 0.8], [B[1] + 1.6, 'thud', 0.3], [B[1], 'motor', 0.12, DU[1]]]   # x-ray reveal, top view
foley += [[B[2] + 0.2, 'tick', 0.3], [B[2] + 0.8, 'tick', 0.25], [B[2] + 1.5, 'whoosh', 0.3, 0.6], [B[2] + 1.5, 'motor', 0.1, DU[2] - 1.5]]  # joystick clicks, wire run
foley += [[B[3], 'motor', 0.25, 1.45], [B[3] + 1.45, 'boom', 0.75], [B[3] + 1.45, 'slam', 0.45], [B[3] + 1.5, 'crack', 0.3]]    # the blast under the Sherman
foley += [[B[4], 'motor', 0.2, DU[4]], [B[4] + 0.05, 'thump', 0.18], [B[4] + 0.4, 'thump', 0.18], [B[4] + 0.75, 'thump', 0.18], [B[4] + 1.1, 'thump', 0.18], [B[4] + 1.45, 'thump', 0.18]]  # footsteps
foley += [[B[5], 'motor', 0.2, 0.7], [B[5] + 0.45, 'whoosh', 0.25, 0.3], [B[5] + 0.7, 'boom', 0.6], [B[5] + 0.72, 'ncrack', 0.25]]   # shell cuts the wire, motor stops
foley += [[B[6] + 0.1, 'hiss', 0.1, 0.6], [B[6] + 0.3, 'ding', 0.2]]
foley += [[B[7], 'motor', 0.3, DU[7]], [B[7], 'scrape', 0.1, DU[7]]]
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [[0, B[1], 0.45], [B[2], B[5] + 0.7, 0.4], [B[6], END, 0.35]],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[0, B[6], 52, 0.06, 50, 0]],
    'pluck': [[B[3], B[6], 70, 0.04, 196.0]],
    'hope': [(B[7] - 0.2, 0), (B[7] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[6] - 0.6, B[6] + DU[6] * 0.5, 0.07]],
    'braams': [[0.05, 0.2], [B[3] + 1.45, 0.14], [B[5] + 0.7, 0.16]], 'hit': 1.0, 'hit_amp': 0.08,
    'heart': [], 'silence': [[B[5] + 1.1, B[6] - 0.1]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/goliath/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
