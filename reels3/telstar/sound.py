"""Music + sound for the AH FOOTBALL "black and white ball" reel -> reels3/telstar/audio/mix.wav
python3 reels3/telstar/sound.py
Synth music/foley = witness/sfx.py (ours). Crowd = CC0 Wikimedia recordings in assets/crowd (unfa, eguobyte, sandermotions)."""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/telstar/shots.json')))
TL = json.load(open(os.path.join(REPO, 'previews/witness/telstar/timeline.json')))
B = [b['start'] for b in shots['beats']]; END = B[-1] + shots['beats'][-1]['dur']
WD = {}
for l in TL['lines']:
    for x in l.get('words', []): WD.setdefault((l['id'], re.sub(r"[^\w']", '', x['w'].lower())), x['s'])
W = lambda line, word, fb: WD.get((line, word), fb)
# in-shot cuts, same as src/shots.js INCUTS
incuts = [B[0] + 1.5, B[0] + 3.4]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
foley += [
    [0.1, 'click', 0.4], [0.15, 'beep', 0.05, 0.2],                                   # TV switched on
    [B[1] + 0.6, 'kick', 0.4],
    [B[2] + 0.3, 'stretch', 0.15, 0.5],
    *[[B[3] + 0.15 + i * 0.045, 'pop', 0.1] for i in range(32)],                        # 32 panels snap on
    [W('l4', 'thirtytwo', B[3] + 1.6), 'ding', 0.4],
    *[[W('l5', 'twelve', B[4] + 0.1) + i * 0.05, 'click', 0.18] for i in range(12)],
    *[[W('l5', 'twenty', B[4] + 1.4) + i * 0.03, 'pop', 0.12] for i in range(20)],
    [B[5] + 0.3, 'kick', 0.35],
    [B[6] + 0.15, 'whoosh', 0.3, 0.4],
    *[[B[7] + 0.2 + i * 0.5, 'beep', 0.06, 0.15] for i in range(5)],                   # satellite pings
    *[[B[8] + 0.2 + i * 0.18, 'pop', 0.25] for i in range(8)],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[3], 96, 0.03, 220, 'minor', 1],           # 1970 living room: groovy, a bit puzzled
    [B[3], B[5], 116, 0.036, 262, 'major', 2],        # new ball built
    [B[5], B[7], 120, 0.038, 294, 'major', 2],        # you can see it!
    [B[7], END, 104, 0.04, 262, 'major', 2],          # satellite -> icon
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'riser': [[B[3] - 0.5, B[3] + 0.1, 0.1], [B[8] - 0.8, B[8], 0.12]],
    'braams': [[B[8], 0.18]], 'hit': B[8], 'hit_amp': 0.1,
    'heart': [],
    'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
A = os.path.join(ROOT, 'audio'); os.makedirs(A, exist_ok=True)
cp = os.path.join(A, 'sound.json'); json.dump(cfg, open(cp, 'w'))
dry = os.path.join(A, 'music_voice.wav')
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/telstar/voice.flac'), dry], cwd=REPO, check=True)
# crowd only from the 1970 TV set: thin and tinny (band-passed) in the room/TV shots; small cheer when the family finds the ball
C = os.path.join(REPO, 'assets/crowd')
stad = [(0, B[3]), (B[5], B[7])]
vol = '+'.join(f'between(t,{a:.2f},{b:.2f})' for a, b in stad)
E = B[6] + 0.2
fc = (f"[1:a]aresample=48000,highpass=f=500,lowpass=f=3200,volume='0.22*({vol})':eval=frame[amb];"
      f"[2:a]aresample=48000,atrim=0,asetpts=PTS-STARTPTS,highpass=f=500,lowpass=f=3200,adelay={int(E * 1000)}|{int(E * 1000)},volume=0.35,afade=t=out:st={E + 1.2:.2f}:d=0.6[roar];"
      f"[3:a]aresample=48000,atrim=2,asetpts=PTS-STARTPTS,adelay={int((B[8] + 1.5) * 1000)}|{int((B[8] + 1.5) * 1000)},volume=0.3[cl];"
      f"[0:a][amb][roar][cl]amix=inputs=4:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11[o]")
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', dry,
                '-stream_loop', '-1', '-i', os.path.join(C, '360703-eguobyte-large-crowd-medium-distance-stereo.ogg'),
                '-i', os.path.join(C, '211146-unfa-another-crowd.ogg'),
                '-i', os.path.join(C, '277021-sandermotions-applause-2.ogg'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END:.2f}', os.path.join(A, 'mix.wav')], check=True)
print('mix', round(END, 2), 's')
