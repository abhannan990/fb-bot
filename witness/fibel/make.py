"""Military Short (22 Dec 2026): the Tigerfibel - a tank manual written as a comic with rhymes (feeling: laugh, dark punchline).
Facts: en.wikipedia Tigerfibel (crew manuals for Tiger and Panther; unlike the tedious style of German tank manuals of the period, illustrated
in comic style, much of the text humorous poetry; approved by Heinz Guderian, Inspector-General of Panzer troops; for the Panther manual he
wrote his approval in rhyme: "Die Pantherfibel ist genehmigt; wer sie nicht kennt, der wird erledigt" ~ "The Panther primer is approved;
who knows it not will be removed"). Our own drawn pages (no original artwork reproduced). python3 witness/fibel/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one feeling: laugh -> a dark punchline in the same rhyming voice
    (0, 3.2, [(0.1, N, 'This German tank manual from World War Two looks like a comic book.', E(1.0, 0.35, 31))]),
    (1, 3.0, [(0.0, N, 'Most German tank manuals were long and dull.', E(0.9))]),
    (2, 3.4, [(0.0, N, 'But the one for the Tiger used cartoons and funny rhyming poems.', E(0.95))]),
    (3, 3.4, [(0.0, N, 'It taught the crew to drive, aim and care for the tank, one rhyme at a time.', E(0.9))]),
    (4, 3.0, [(0.0, N, 'The Panther tank got a comic manual too.', E(0.9))]),
    (5, 3.4, [(0.0, N, 'And General Guderian approved it with a rhyme of his own.', E(0.85))]),
    (6, 3.6, [(0.0, N, 'The Panther primer is approved. Who knows it not will be removed.', E(0.75))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'fibel', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'fibel', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "Why Was the Tiger's Manual a Comic Book?", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
