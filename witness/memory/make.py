"""What If reel: "The Man Who Forgot Everyone He Met". Facts: Wikipedia 'Henry Molaison'; MIT News 2013 (Corkin, Permanent Present Tense);
NBC/LiveScience 2014 (brain cut into 2,401 slices); Scientific American. 1953, age 27, surgeon William Scoville removed most of both hippocampi
(medial temporal lobes) to treat severe epilepsy. Seizures were reduced, but he could no longer form new long-term memories (anterograde amnesia).
Brenda Milner and later Suzanne Corkin studied him for decades; he never recognised them. Mirror-tracing a star: improved over 3 days without any memory
of practising (motor learning does not need the hippocampus). Died 2008. Loop line runs into line 1.
python3 witness/memory/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.05, N, 'This man forgot you seconds after you left the room.', E(0.9, 0.3, 3))]),
    (1, 3.0, [(0.0, N, 'In 1953, surgeons removed part of his brain to stop his seizures.', E(0.8))]),
    (2, 2.6, [(0.0, N, 'It worked. But Henry could never make a new memory.', E(0.9, 0.3, 9))]),
    (3, 3.2, [(0.0, N, 'One scientist visited him for decades. Every time, he met her for the first time.', E(0.85, 0.3, 11))]),
    (4, 2.4, [(0.0, N, 'So she had him trace a star in a mirror.', E(0.85, 0.3, 13))]),
    (5, 2.8, [(0.0, N, 'Each day he got better, and swore he had never done it before.', E(0.9))]),
    (6, 2.2, [(0.0, N, 'His hands remembered what his mind forgot.', E(0.9, 0.3, 7))]),
    (7, 1.8, [(0.0, N, 'If you ever met Henry...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'memory', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'memory', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Man Who Forgot Everyone He Met', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bf_emma', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
