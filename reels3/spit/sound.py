"""Music + sound for the AH FOOTBALL "why footballers spit" reel -> reels3/spit/audio/mix.wav
python3 reels3/spit/sound.py
Synth music/foley = witness/sfx.py (ours). Crowd = CC0 Wikimedia recordings in assets/crowd (unfa, eguobyte, sandermotions)."""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/spit/shots.json')))
TL = json.load(open(os.path.join(REPO, 'previews/witness/spit/timeline.json')))
B = [b['start'] for b in shots['beats']]; END = B[-1] + shots['beats'][-1]['dur']
WD = {}
for l in TL['lines']:
    for x in l.get('words', []): WD.setdefault((l['id'], re.sub(r"[^\w']", '', x['w'].lower())), x['s'])
W = lambda line, word, fb: WD.get((line, word), fb)
# in-shot cuts, same as src/shots.js INCUTS
incuts = [B[0] + 1.15, B[8] + 1.15]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
SPIT = B[8] + 0.05
foley += [
    [0.15, 'whistle', 0.12, 0.5], [B[0] + 0.45, 'stretch', 0.18, 0.3], [B[0] + 0.55, 'squelch', 0.45], [B[0] + 0.58, 'whoosh', 0.25, 0.3],
    [B[0] + 1.6, 'plop', 0.2],                                                        # spit lands
    [W('l2', 'fight', B[1] + 1.4), 'thud', 0.5], [W('l2', 'flight', B[1] + 1.9), 'thud', 0.5],
    [B[2] + 0.1, 'squelch', 0.3], [W('l3', 'less', B[2] + 0.6), 'plop', 0.2], [W('l3', 'thick', B[2] + 1.6), 'stretch', 0.4, 0.9],
    [W('l3', 'sticky', B[2] + 2.0), 'squelch', 0.35],
    [W('l4', 'hundred', B[3] + 1.6), 'ding', 0.3], *[[B[3] + 0.3 + i * 0.35, 'whoosh', 0.12, 0.25] for i in range(7)],   # gulps of air
    [B[4] + 0.2, 'whoosh', 0.3, 0.8], *[[B[4] + 0.6 + i * 0.4, 'plop', 0.15] for i in range(5)], [W('l5', 'mucus', B[4] + 2.2), 'squelch', 0.4],
    [B[5] + 0.8, 'gulp', 0.5], [B[6] + 0.05, 'thud', 0.45], [B[6] + 0.1, 'pop', 0.3],
    [B[7] + 0.3, 'stretch', 0.25, 1.5],                                               # gathering it up (slow-mo)
    [SPIT, 'squelch', 0.8], [SPIT + 0.03, 'whoosh', 0.55, 0.7], [B[9] - 0.2, 'plop', 0.4],
    [B[9] + 0.45, 'squelch', 0.3], [B[9] + 0.9, 'whoosh', 0.3, 0.4], [W('l10', 'catches', B[9] + 2.0), 'ding', 0.35],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 104, 0.032, 262, 'major', 1],         # gross hook: cheeky
    [B[1], B[2], 120, 0.036, 220, 'minor', 2],        # fight-or-flight: urgent
    [B[2], B[5], 112, 0.034, 262, 'major', 2],        # inside: curious
    [B[5], B[7], 96, 0.036, 220, 'minor', 1],         # can't swallow: struggle
    [B[9], END, 118, 0.04, 294, 'major', 2],          # caught on TV: fun payoff
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'riser': [[B[7], SPIT, 0.14]],
    'braams': [[SPIT, 0.22]], 'hit': SPIT, 'hit_amp': 0.12,
    'heart': [[B[1], B[2], 160]],
    'silence': [[SPIT - 0.15, SPIT - 0.02]],
})
cfg = dict(shots); cfg['sfx'] = sfx
A = os.path.join(ROOT, 'audio'); os.makedirs(A, exist_ok=True)
cp = os.path.join(A, 'sound.json'); json.dump(cfg, open(cp, 'w'))
dry = os.path.join(A, 'music_voice.wav')
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/spit/voice.flac'), dry], cwd=REPO, check=True)
# stadium crowd under every pitch shot, nothing inside the body; light applause/laugh as he is caught on TV
C = os.path.join(REPO, 'assets/crowd')
stad = [(0, B[2]), (B[3], B[4]), (B[5], END)]
vol = '+'.join(f'between(t,{a:.2f},{b:.2f})' for a, b in stad)
E = B[9] + 1.6
fc = (f"[1:a]aresample=48000,volume='0.15*({vol})':eval=frame[amb];"
      f"[2:a]aresample=48000,atrim=0,asetpts=PTS-STARTPTS,adelay={int(SPIT * 1000)}|{int(SPIT * 1000)},volume=0.35,afade=t=out:st={SPIT + 1.0:.2f}:d=0.6[roar];"
      f"[3:a]aresample=48000,atrim=2,asetpts=PTS-STARTPTS,adelay={int(E * 1000)}|{int(E * 1000)},volume=0.4[cl];"
      f"[0:a][amb][roar][cl]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[o]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', dry,
                '-stream_loop', '-1', '-i', os.path.join(C, '360703-eguobyte-large-crowd-medium-distance-stereo.ogg'),
                '-i', os.path.join(C, '211146-unfa-another-crowd.ogg'),
                '-i', os.path.join(C, '277021-sandermotions-applause-2.ogg'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END:.2f}', os.path.join(A, 'mix.wav')], check=True)
print('mix', round(END, 2), 's')
