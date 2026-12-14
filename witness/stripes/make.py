"""Military reel (three.js pipeline): "Why Did Thousands of Planes Get Zebra Stripes in One Night?" (D-Day invasion stripes). 14 Dec 2026.
Facts: Sicily July 1943 friendly fire - 144 transports, 23 shot down by own ships/guns (HistoryNet 'Warplanes of a Different Stripe');
D-Day 11,590 Allied aircraft (The Aviationist); 5 stripes, 3 white + 2 black, orders 3-4 June, crews painted around the clock, some took off
with wet paint (Wikipedia 'Invasion stripes', HistoryNet, Smithsonian NASM); upper-surface stripes ordered off one month after D-Day. Narrator only.
python3 witness/stripes/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/stripes/src/shots.js
BEATS = [
    (0, 3.0, [(0.1, N, 'Why did thousands of planes get zebra stripes in one single night?', E(0.9, 0.35, 21))]),
    (1, 2.6, [(0.0, N, 'July nineteen forty-three. Paratroop planes fly over Sicily.', E(0.75))]),
    (2, 2.8, [(0.0, N, 'Their own ships think they are the enemy, and open fire.', E(0.9))]),
    (3, 2.4, [(0.0, N, 'Twenty-three planes are shot down by their own side.', E(0.9))]),
    (4, 2.8, [(0.0, N, 'A year later, D-Day needs over eleven thousand planes in the sky.', E(0.8))]),
    (5, 2.4, [(0.0, N, 'How do you tell a friend from an enemy in one second?', E(0.85))]),
    (6, 2.8, [(0.0, N, 'Stripes. Three white, two black, around the wings and the body.', E(0.8))]),
    (7, 2.6, [(0.0, N, 'But the order stayed secret until three days before.', E(0.85))]),
    (8, 3.0, [(0.0, N, 'So ground crews painted all night, by hand, with any brush they could find.', E(0.85))]),
    (9, 2.2, [(0.0, N, 'Some planes took off with the paint still wet.', E(0.9))]),
    (10, 2.8, [(0.0, N, 'This time, the gunners below could see who was a friend.', E(0.85))]),
    (11, 2.6, [(0.0, N, 'One month later, the order came: paint them off.', E(0.8))]),
    (12, 3.0, [(0.0, N, 'The marking that saved them was the opposite of camouflage.', E(0.8, 0.35, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'stripes', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'stripes', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Did Thousands of Planes Get Zebra Stripes in One Night?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
