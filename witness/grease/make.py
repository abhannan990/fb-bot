"""AH CRICKET (cooking) reel: "Why You Never Throw Water On A Grease Fire" (~38 s, kitchen-science, gum-reel pipeline).
Facts: water is denser than oil and sinks below it; burning oil is far above 100 C (well over 300 C when it ignites), so the water
flash-boils and expands ~1,700x as steam, throwing burning oil up as a fireball (US Fire Administration, NFPA, American Red Cross).
Safe way: turn off the heat, slide a lid (or baking sheet) over the pan, leave it covered until cool, never move the pan.
Narrator = Chatterbox emo on a Kokoro reference voice.  python3 witness/grease/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/grease/src/shots.js
BEATS = [
    (0, 2.2, [(0.1, N, 'Your pan of oil just caught fire.', E(0.9, 0.35, 21))]),                  # flames burst, dad jumps back
    (1, 2.6, [(0.0, N, 'And your first thought is to throw water on it.', E(0.75))]),          # dad fills a glass at the sink, turns
    (2, 2.4, [(0.0, N, "Here's why that's the worst thing you can do.", E(0.85))]),            # slow-mo arc of water, freeze
    (3, 3.0, [(0.0, N, 'Water is heavier than oil, so it sinks right to the bottom,', E(0.7))]),  # x-ray pan: drops sink
    (4, 2.2, [(0.0, N, 'where the oil is over three hundred degrees.', E(0.75))]),             # temperature gauge
    (5, 2.2, [(0.0, N, 'In a split second, it boils into steam,', E(0.8))]),                   # drops flash-boil
    (6, 2.8, [(0.0, N, 'and steam takes up seventeen hundred times more space.', E(0.85))]),   # drop -> giant cloud
    (7, 2.8, [(0.0, N, 'It blasts upward and throws the burning oil with it.', E(0.9))]),      # oil thrown up, ignites
    (8, 2.8, [(0.0, N, 'One cup can make a fireball that hits the ceiling.', E(0.9, 0.35, 23))]),  # wide fireball, dad recoils
    (9, 1.6, [(0.0, N, 'So what should you do?', E(0.75))]),                                    # rewind to the burning pan
    (10, 1.4, [(0.0, N, 'Turn off the heat,', E(0.7))]),                                        # knob click
    (11, 1.6, [(0.0, N, 'slide a lid over the pan,', E(0.7))]),                                 # daughter slides lid
    (12, 2.0, [(0.0, N, 'and the fire runs out of air.', E(0.75))]),                            # x-ray under lid: flames die
    (13, 2.2, [(0.0, N, 'Leave it covered until it cools down.', E(0.7))]),                     # timer, smoke wisps
    (14, 3.0, [(0.0, N, 'And never carry a burning pan to the sink.', E(0.85))]),               # daughter stops dad, head shake
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'grease', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {3: 0.4, 4: 0.4, 5: 0.4, 6: 0.4, 12: 0.4}   # x-ray shots without people render faster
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
sfx = {   # base keys for witness.sfx; the real cues (groove, foley) are added by reels3/grease/sound.py
    'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
    'pluck': [], 'score': [(0, 0.0), (t, 0.0)], 'riser': [], 'braams': [], 'hit': 999, 'hit_amp': 0.0,
    'heart': [], 'silence': [], 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'foley': [],
}
S = {'story': 'grease', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why You Never Throw Water On A Grease Fire', 'channel': 'AH CRICKET', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
