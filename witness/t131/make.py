"""Military Short (22 Dec 2026): Tiger 131, the Tiger captured by one lucky shot, Tunisia April 1943 (feeling: surprise / awe).
Facts: en.wikipedia Tiger 131 (captured April 1943 in Tunisia during Operation Vulcan; Churchill tanks with 6-pounder guns (48th RTR); a solid shot hit the
gun barrel and ricocheted into the turret ring, jamming the traverse; the crew bailed out and left it "knocked-out but still driveable"; King George VI and
Winston Churchill inspected it in Tunis; shipped to England Oct 1943; Tank Museum Bovington; working engine Dec 2003; "the only operable Tiger tank in the world").
python3 witness/t131/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one feeling: surprise -> the tank you see at the start still drives today
    (0, 3.6, [(0.1, N, 'This Tiger tank was beaten by one lucky shot. And it still drives today.', E(0.95, 0.35, 31))]),
    (1, 3.6, [(0.0, N, 'Tunisia, April nineteen forty-three. British Churchill tanks fired at a Tiger on a hill.', E(0.85))]),
    (2, 3.4, [(0.0, N, "One small shell hit the Tiger's gun barrel, and bounced into the turret ring.", E(0.9))]),
    (3, 2.8, [(0.0, N, 'The turret jammed. The Tiger could not aim its gun.', E(0.9))]),
    (4, 3.0, [(0.0, N, 'The crew bailed out, and left the tank behind. It could still drive.', E(0.85))]),
    (5, 3.2, [(0.0, N, 'The British shipped it home. Even the King and Churchill came to see it.', E(0.85))]),
    (6, 3.4, [(0.0, N, 'Today it is Tiger one three one. The only Tiger in the world that still runs.', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 't131', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 't131', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "The Lucky Shot That Captured a Tiger Tank", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
