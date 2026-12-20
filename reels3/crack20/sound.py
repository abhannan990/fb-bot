"""Music + sound for the crack-thump mystery reel -> reels3/crack20/audio/mix.wav
python3 reels3/crack20/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: mystery drone + soft pulse (pressure cue), real supersonic cracks (N-wave) and distant thumps, ticking clock for the count."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/crack20/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/crack20/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
T_HOOK = 0.45                                 # s_hook (shifted): bullet snaps past the helmet in the first half second
T_CRACK = w('crack@l6', 5, 0.75)              # s_crack: cone reaches the helmet
T_CNT = B[7] + 0.4                            # s_count: crack, thump one second later
foley = [[c - 0.12, 'whoosh', 0.16, 0.3] for c in B[1:]]
foley += [[T_HOOK - 0.3, 'whoosh', 0.35, 0.35], [T_HOOK, 'ncrack', 0.9], [T_HOOK + 1.0, 'thump', 0.3, 1.4]]
foley += [[B[1] + 0.25, 'thump', 0.5, 1.6]]
foley += [[B[2] + 0.15, 'whoosh', 0.3, 0.5], [B[3] + 0.05, 'whoomp', 0.25]]
foley += [[B[4] + 0.2, 'whoosh', 0.2, 1.0]]
foley += [[T_CRACK - 0.3, 'whoosh', 0.3, 0.32], [T_CRACK, 'ncrack', 1.0]]
foley += [[B[6] + 0.9, 'thump', 0.4, 1.6]]
foley += [[T_CNT, 'ncrack', 0.85], [T_CNT + 0.05, 'tick', 0.12, 0.95], [T_CNT + 1.0, 'thump', 0.45, 1.6], [w('600@l8', 7, 0.7), 'ding', 0.1]]
foley += [[END - 0.35, 'whoosh', 0.3, 0.35]]   # loop: runs into the opening crack
P = [  # pressure score [t0, t1, bpm, amp, root, energy]
    [0.0, B[5], 72, 0.04, 55, 1],
    [B[5], T_CRACK - 0.05, 72, 0.045, 55, 2],
    [T_CRACK + 0.4, END, 72, 0.04, 49, 1],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'ostinato': [], 'groove': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'pressure': P,
    'air': [(0, 0.35), (END, 0.35)],
    'riser': [[T_CRACK - 1.2, T_CRACK, 0.08]],
    'braams': [[T_HOOK + 0.05, 0.22], [B[7] + 0.1, 0.16]], 'hit': T_CRACK, 'hit_amp': 0.1,
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
VO = os.path.join(ROOT, 'audio', 'voice_edit.flac')   
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(REPO, 'previews/witness/crack20/voice.flac'), '-c:a', 'flac', VO], check=True)
subprocess.run(['python3', '-m', 'witness.sfx', cp, VO, os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
