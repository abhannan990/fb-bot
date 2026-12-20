"""What If reel (realistic MakeHuman look): "Why Is Yawning Contagious?" (~40 s).
Facts: about half of adults (40-60%) yawn after seeing someone yawn (Provine; Smithsonian); reading/thinking about yawning
can trigger it; brain-cooling idea (Gallup & Gallup 2007: yawning cools the brain; cold pack on the forehead/nose-breathing
cut contagious yawning; 2019 Physiology & Behavior: cold neck pack reduced contagious yawns); empathy idea (more catching
from family than strangers, Norscia & Palagi 2011); children rarely catch yawns before ~4-5 (Helt et al. 2010);
dogs: 21 of 29 yawned after watching a human yawn (Joly-Mascheroni et al. 2008, Biology Letters).
python3 witness/yawn/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.3, [(0.1, N, "Don't yawn while you watch this.", E(0.9, 0.3, 21))]),                       # boy at lamp desk, huge yawn
    (1, 2.6, [(0.0, N, 'Because yawns spread, like a virus.', E(0.9))]),                               # wide room, lamp, dust
    (2, 3.0, [(0.0, N, 'See someone yawn, and about half of all adults yawn too.', E(0.8))]),         # 10 heads grid, 5 yawn
    (3, 2.6, [(0.0, N, 'Even reading the word yawn can do it.', E(0.85))]),                           # page with YAWN, boy reads, yawns
    (4, 2.8, [(0.0, N, 'One idea? A yawn is your brain\'s cooling fan.', E(0.85, 0.3, 9))]),          # x-ray head, hot brain glow
    (5, 3.0, [(0.0, N, 'The giant breath and jaw stretch push cooler blood up to your brain.', E(0.8))]),  # blue blood flows up neck
    (6, 3.0, [(0.0, N, 'In tests, people with a cold pack on their neck caught fewer yawns.', E(0.8))]),  # cold pack on neck, frost
    (7, 2.8, [(0.0, N, 'Another idea is empathy. We catch yawns most from family.', E(0.85))]),        # heart icons family vs strangers
    (8, 2.6, [(0.0, N, 'Little kids under four barely catch them at all.', E(0.8))]),                  # age bar 0-4 dim, 5+ lit
    (9, 3.0, [(0.0, N, 'And dogs? Twenty-one of twenty-nine dogs yawned after watching a human yawn!', E(0.95, 0.3, 5))]),  # paw counter
    (10, 2.8, [(0.0, N, 'So be honest. Did you yawn? Tell me in the comments.', E(0.9, 0.3, 23))]),   # boy looks at camera, yawns, smiles
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'yawn', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {}
for b_ in beats: b_['cost'] = COST.get(b_['shot'], 1.0)
st = {b['shot']: b['start'] for b in beats}
WT = {}
if os.path.exists(TL):
    for l in json.load(open(TL))['lines']:
        for w in l.get('words', []): WT.setdefault((l['id'], w['w'].strip('.,?!').lower()), w['s'])
def W(lid, word, beat=None, off=0.0):
    """absolute time of a word (voice timeline); falls back to the beat start"""
    v = WT.get((lid, word))
    return round((v if v is not None else st[beat if beat is not None else 0]) + off, 3)
sfx = {}   # sound is built by reels3/bolt/sound.py
S = {'story': 'yawn', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Is Yawning Contagious', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
