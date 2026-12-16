"""Music + sound for the D-Day cricket clicker reel -> reels3/clicker/audio/mix.wav
python3 reels3/clicker/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: night field (insects = real crickets, distant flak, a C-47 drone over the sky shot), low suspense drone that
opens into quiet plucks and a warm 'hope' pad on the payoff. Each clicker snap is a sharp brass click on screen time."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/clicker/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
foley += [[B[0] + 0.05, 'rustle', 0.12, 0.4], [B[0] + 1.4, 'clank', 0.05]]                        # rifle shifts
for t0, g in [(B[0] + 0.9, 0.18), (B[1] + 1.2, 0.22), (B[2] + 0.6, 0.3), (B[2] + 2.0, 0.25), (B[3] + 0.3, 0.35), (B[7] + 1.5, 0.15)]:
    foley += [[t0, 'boom', g, 2.5]]                                                                 # distant flak
foley += [[B[2], 'roar', 0.16, DU[2] * 0.6]]                                                         # C-47 engines over the drop
foley += [[B[2] + DU[2] * 0.55, 'rustle', 0.2, 0.8]]                                                # canopy flutter
foley += [[B[3] + 0.25, 'rustle', 0.18, 0.3]]                                                       # sharp head turn
foley += [[B[5] + 0.45, 'click', 0.55], [B[5] + 0.47, 'tick', 0.06, 0.05]]                         # ONE click
foley += [[B[6] + 0.2, 'click', 0.5], [B[6] + 0.5, 'click', 0.5]]                                  # two clicks back
foley += [[B[4] + 0.3, 'click', 0.25]]                                                              # the toy, tapped in macro
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [],
    'air': [(0, 0.3), (END, 0.3)],
    'jungle': [[0, END, 0.22]],
    'pressure': [[0, B[4], 55, 0.05, 50, 0]],
    'pluck': [[B[4], B[8], 72, 0.05, 220.0]],
    'hope': [(B[8] - 0.3, 0), (B[8] + 0.6, 0.06), (END - 0.4, 0.05), (END, 0.0)],
    'riser': [[B[5] - 1.0, B[5] + 0.4, 0.05]],
    'braams': [[B[0] + 0.02, 0.18]], 'hit': B[6] + 0.5, 'hit_amp': 0.06,
    'heart': [], 'silence': [[B[5] + 0.38, B[5] + 0.44]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/clicker/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
