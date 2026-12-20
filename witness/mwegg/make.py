"""AH CRICKET (cooking) reel 2: "What Happens If You Microwave A Boiled Egg" (~36 s, kitchen-science, gum-reel pipeline).
Facts (Acoustical Society of America meeting, Dec 2017, Anthony Nash & Lauren von Blohn; Science News, Live Science): peeled
hard-boiled eggs microwaved in water: pockets of water in the yolk become superheated (above boiling without bubbling); a fork,
thermometer or tooth sets them off, they boil instantly and burst through the white. Of nearly 100 eggs, 28 exploded when poked
outside the microwave; pops measured 86-133 dB at 30 cm (median 108 dB ~ rock concert). Bigger risk = heat: yolks stayed ~12 C
hotter than the surrounding water. python3 witness/mwegg/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.85, cfg=0.3, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/mwegg/src/shots.js
BEATS = [
    (0, 2.4, [(0.1, N, 'You just reheated a boiled egg in the microwave.', E(1.0, 0.3, 21))]),   # egg spins in a bowl of water, ding
    (1, 1.6, [(0.0, N, 'It looks totally normal.', E(0.8))]),                                   # he lifts it out, looks at it
    (2, 1.8, [(0.0, N, 'But the moment you poke it,', E(0.95))]),                              # fork comes in slow
    (3, 2.2, [(0.0, N, 'it can go off like a firecracker!', E(1.0, 0.3, 23))]),              # BANG: yolk spray, both jump
    (4, 1.8, [(0.0, N, "Here's what was happening inside.", E(0.95))]),                         # dive into the egg (x-ray)
    (5, 3.2, [(0.0, N, 'Tiny pockets of water in the yolk get hotter than boiling,', E(0.95))]),  # glowing pockets, gauge 100+
    (6, 2.6, [(0.0, N, "but they can't bubble, because nothing sets them off.", E(0.9))]),       # pockets tremble, no bubbles
    (7, 1.6, [(0.0, N, 'Your fork is the trigger.', E(0.8, 0.4, 11))]),                                 # tine enters the yolk
    (8, 2.2, [(0.0, N, 'Every pocket flashes into steam at once,', E(1.0))]),                 # chain reaction of steam
    (9, 1.8, [(0.0, N, 'and rips through the egg white.', E(1.0))]),                           # white splits open
    (10, 2.4, [(0.0, N, 'Scientists microwaved almost a hundred eggs,', E(0.8, 0.4, 11))]),              # lab rows of eggs
    (11, 2.6, [(0.0, N, 'and the loudest ones popped louder than a rock concert.', E(0.85, 0.4, 11))]),       # dB meter to 133
    (12, 3.4, [(0.0, N, "But the real danger is the heat: the yolk can stay scalding hot.", E(0.75, 0.4, 11))]),  # x-ray yolk red hot, tongue
    (13, 3.0, [(0.0, N, 'So chop it up before you heat it, or just eat it cold.', E(0.95, 0.3, 23))]),  # friend chops, both grin
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'mwegg', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {4: 0.4, 5: 0.4, 6: 0.4, 7: 0.4, 8: 0.4, 9: 0.4}   # x-ray shots without people render faster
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
sfx = {   # base keys for witness.sfx; the real cues (groove, foley) are added by reels3/mwegg/sound.py
    'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
    'pluck': [], 'score': [(0, 0.0), (t, 0.0)], 'riser': [], 'braams': [], 'hit': 999, 'hit_amp': 0.0,
    'heart': [], 'silence': [], 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'foley': [],
}
S = {'story': 'mwegg', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'What Happens If You Microwave A Boiled Egg', 'channel': 'AH CRICKET', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
