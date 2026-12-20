"""What If reel: "Why Your Recorded Voice Sounds Weird". Facts: Scientific American ("Why does my voice sound so different when it is recorded"),
Popular Science: when you speak you hear your voice by air conduction AND bone conduction through the skull; bone conduction boosts low frequencies, so
you sound deeper/richer to yourself; a recording carries only the air-conducted sound, which is how everyone else hears you. Loop line runs into line 1.
python3 witness/voice/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.05, N, 'Why does your voice sound so weird on a recording?', E(0.9, 0.3, 3))]),
    (1, 2.4, [(0.0, N, 'When you talk, the sound reaches your ears two ways.', E(0.8))]),
    (2, 2.2, [(0.0, N, 'Through the air, like everyone else hears it.', E(0.85, 0.3, 9))]),
    (3, 2.0, [(0.0, N, 'And through the bones of your skull.', E(0.9, 0.3, 11))]),
    (4, 3.0, [(0.0, N, 'Your skull boosts the deep, low tones, so you sound richer to yourself.', E(0.85, 0.3, 13))]),
    (5, 2.0, [(0.0, N, 'A recording only catches the air.', E(0.9))]),
    (6, 2.6, [(0.0, N, 'That thin voice on the recording? That is the real you.', E(0.9, 0.3, 7))]),
    (7, 1.8, [(0.0, N, 'So next time you wonder...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'voice', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'voice', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Your Recorded Voice Sounds Weird', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'af_sky', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
