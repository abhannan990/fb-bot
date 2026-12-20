"""How It's Made reel (Factory Inside 3D): "How Do They Get the Fizz INSIDE a Soda Can?" (~38 s).
Facts: soft drinks are carbonated by dissolving CO2 into chilled water/drink under pressure (cold liquid holds more gas,
Henry's law); fillers seal cans at up to ~2,000 cans per minute; a sealed soda can at room temperature holds roughly
2-3.5 bar (30-50 psi), similar to a car tyre (~32-35 psi), which is why it feels rigid; opening drops the pressure and the
dissolved CO2 comes out as bubbles; warm drinks hold less CO2, so they foam over (Coca-Cola / ACS Chemistry, Henry's law).
Narrator = Chatterbox emo on a Kokoro reference voice.  python3 witness/soda/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.2, [(0.1, N, 'You crack open a soda, and it fizzes like crazy.', E(0.85, 0.35, 21))]),          # man opens can, foam
    (1, 2.6, [(0.0, N, 'But the can was sealed. So where were the bubbles hiding?', E(0.85))]),          # x-ray: no bubbles inside
    (2, 2.2, [(0.0, N, 'At the factory, the drink starts flat and ice cold,', E(0.75))]),               # tank, frost
    (3, 1.8, [(0.0, N, 'because cold water can hold much more gas.', E(0.75))]),                          # molecules slow, gas fits
    (4, 2.4, [(0.0, N, 'Then carbon dioxide is pumped in under high pressure,', E(0.85))]),             # pipe, gauge needle up
    (5, 2.8, [(0.0, N, 'squeezing the gas right into the liquid, where it hides.', E(0.8))]),           # x-ray CO2 dissolving
    (6, 2.2, [(0.0, N, 'Cans race past at up to two thousand a minute.', E(0.85))]),                    # filler carousel
    (7, 2.4, [(0.0, N, 'The lid is sealed in a split second, trapping the pressure.', E(0.85))]),       # seamer clamps lid
    (8, 2.6, [(0.0, N, 'A sealed can holds about as much pressure as a car tyre.', E(0.8))]),          # can vs tyre gauge
    (9, 1.8, [(0.0, N, "That's why it feels rock hard.", E(0.8))]),                                     # hand squeezes, no dent
    (10, 2.6, [(0.0, N, 'When you open it, the pressure escapes,', E(0.85))]),                          # tab pops, hiss
    (11, 2.6, [(0.0, N, 'and the gas rushes out of the liquid as millions of bubbles.', E(0.9))]),       # x-ray bubbles erupt
    (12, 3.4, [(0.0, N, "And that's why a warm soda explodes. Warm drinks can't hold their gas.", E(0.9, 0.35, 23))]),  # warm can sprays man
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'soda', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'soda', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [],
     'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
             'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'pluck': [], 'score': [(0, 0), (t, 0)]}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'How Do They Get the Fizz Inside a Soda Can?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
