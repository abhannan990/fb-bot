"""Music + sound for the AH FOOTBALL "last 15 minutes" reel -> reels3/lategoals/audio/mix.wav
python3 reels3/lategoals/sound.py
Synth music/foley = witness/sfx.py (ours). Crowd = CC0 Wikimedia recordings in assets/crowd (unfa, eguobyte, sandermotions)."""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/lategoals/shots.json')))
TL = json.load(open(os.path.join(REPO, 'previews/witness/lategoals/timeline.json')))
B = [b['start'] for b in shots['beats']]; END = B[-1] + shots['beats'][-1]['dur']
WD = {}
for l in TL['lines']:
    for x in l.get('words', []): WD.setdefault((l['id'], re.sub(r"[^\w']", '', x['w'].lower())), x['s'])
W = lambda line, word, fb: WD.get((line, word), fb)
# in-shot cuts, same as src/shots.js INCUTS
incuts = [B[0] + 1.25, B[2] + 0.75, W('l4', 'fuel', B[3] + 1.0), W('l11', 'fresh', B[10] + 1.4) - 0.35, B[11] + 1.45]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
GOAL = B[11] + 0.55
foley += [
    [0.2, 'whistle', 0.0], [B[0] + 0.55, 'kick', 0.2],                            # distant play
    *[[B[1] + 0.15 + i * 0.12, 'pop', 0.22] for i in range(6)],                    # bars pop up
    [W('l2', 'more', B[1] + 0.9), 'ding', 0.35],                                    # the last bar glows
    [B[2] + 0.75, 'whoosh', 0.5, 0.6], [B[2] + 0.8, 'squelch', 0.25],              # into the thigh
    [W('l4', 'glycogen', B[3] + 1.6), 'ding', 0.3],
    *[[B[4] + 0.1 + i * 0.16, 'pop', 0.18] for i in range(6)], [B[4] + 1.1, 'ding', 0.35],   # tank fills
    [W('l6', 'eleven', B[5] + 1.0), 'ding', 0.3],
    [B[6] + 0.3, 'squelch', 0.12], [B[6] + 0.9, 'plop', 0.25], [B[6] + 1.4, 'plop', 0.2],     # sweat drips, bottle drains
    [W('l8', 'half', B[7] + 0.6), 'stretch', 0.35, 0.8], [W('l8', 'empty', B[7] + 1.6), 'pop', 0.3],
    [B[9] + 0.2, 'kick', 0.45], [B[9] + 0.7, 'kick', 0.35], [W('l10', 'late', B[9] + 1.6), 'thud', 0.6],
    [B[10] + 0.2, 'whistle', 0.18, 0.5], [B[10] + 0.3, 'ding', 0.3],
    [GOAL - 0.55, 'kick', 0.9], [GOAL, 'thud', 0.9], [GOAL + 0.02, 'whoosh', 0.5, 0.5],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[2], 100, 0.03, 220, 'minor', 1],          # 85th minute: tense, tired
    [B[2], B[5], 112, 0.034, 262, 'major', 2],        # inside the legs: curious, bright fuel
    [B[5], B[7], 118, 0.036, 247, 'major', 2],        # 11 km, sweat
    [B[7], B[10], 92, 0.04, 220, 'minor', 2],         # half empty, fog, too late: danger
    [B[10], GOAL - 0.3, 126, 0.04, 294, 'major', 2],  # fresh legs: lift
    [GOAL + 0.1, END, 132, 0.045, 294, 'major', 2],   # chaos
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'riser': [[B[2] - 0.6, B[2] + 0.1, 0.1], [GOAL - 1.6, GOAL, 0.16]],
    'braams': [[GOAL, 0.3]], 'hit': GOAL, 'hit_amp': 0.2,
    'heart': [[B[0], B[1], 150], [B[7], B[9] + 1.0, 132]],
    'silence': [[GOAL - 0.2, GOAL - 0.02]],
})
cfg = dict(shots); cfg['sfx'] = sfx
A = os.path.join(ROOT, 'audio'); os.makedirs(A, exist_ok=True)
cp = os.path.join(A, 'sound.json'); json.dump(cfg, open(cp, 'w'))
dry = os.path.join(A, 'music_voice.wav')
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/lategoals/voice.flac'), dry], cwd=REPO, check=True)
# stadium crowd: murmur under the pitch shots, nothing inside the body, a roar on the goal
C = os.path.join(REPO, 'assets/crowd')
stad = [(0, B[2]), (B[5], B[7]), (B[8], GOAL)]
vol = '+'.join(f'between(t,{a:.2f},{b:.2f})' for a, b in stad)
fc = (f"[1:a]aresample=48000,volume='0.16*({vol})':eval=frame[amb];"
      f"[2:a]aresample=48000,atrim=0,asetpts=PTS-STARTPTS,adelay={int(GOAL * 1000)}|{int(GOAL * 1000)},volume=0.9[roar];"
      f"[3:a]aresample=48000,atrim=2,asetpts=PTS-STARTPTS,adelay={int((GOAL + 0.2) * 1000)}|{int((GOAL + 0.2) * 1000)},volume=0.5[cl];"
      f"[0:a][amb][roar][cl]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[o]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', dry,
                '-stream_loop', '-1', '-i', os.path.join(C, '360703-eguobyte-large-crowd-medium-distance-stereo.ogg'),
                '-i', os.path.join(C, '211146-unfa-another-crowd.ogg'),
                '-i', os.path.join(C, '277021-sandermotions-applause-2.ogg'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END:.2f}', os.path.join(A, 'mix.wav')], check=True)
print('mix', round(END, 2), 's')
