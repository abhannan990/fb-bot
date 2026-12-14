"""How It's Made reel (Factory Inside 3D): "That Tiny Hole in Your Pen Cap Could Save Your Life" (~38 s).
Facts: many ballpoint pen caps (e.g. BIC Cristal) have a hole so that if a child accidentally inhales the cap and it lodges
in the airway, some air can still pass (ventilated caps, safety standard ISO 11540 / BS 7272 for writing-instrument caps).
The small hole in the pen BODY lets air in to equalise pressure as ink flows out. (BIC FAQ; ISO 11540.)
Narrator = Chatterbox emo on a Kokoro reference voice.  python3 witness/pencap/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': min(1.0, emo + 0.2), 'cfg': 0.3, 'seed': seed}   # rule 14 Dec: more emotional narrator
BEATS = [
    (0, 2.4, [(0.1, N, 'You chew on your pen cap in class. Everyone does it.', E(0.8, 0.35, 41))]),            # girl chews cap at desk
    (1, 2.4, [(0.0, N, 'But look closer. Why is there a tiny hole in the top?', E(0.85))]),                     # macro: cap, hole
    (2, 2.4, [(0.0, N, "It's not for decoration, and it's not to stop the ink drying out.", E(0.8))]),          # X over ink-dry idea
    (3, 2.2, [(0.0, N, 'Every year, some kids breathe in a pen cap by accident.', E(0.9))]),                    # gasp, cap slips back
    (4, 2.6, [(0.0, N, 'It can get stuck in the windpipe and block the air.', E(0.95))]),                       # x-ray windpipe blocked
    (5, 2.2, [(0.0, N, 'So pen makers punched a hole right through the cap.', E(0.85))]),                       # factory pin punches hole
    (6, 2.6, [(0.0, N, 'Even when it gets stuck, air can still squeeze through,', E(0.9))]),                    # x-ray air flows through hole
    (7, 2.2, [(0.0, N, 'buying precious minutes to get help.', E(0.95))]),                                      # teacher runs, clock
    (8, 2.4, [(0.0, N, "There's even an international safety rule for pen caps.", E(0.8))]),                    # rule book stamp
    (9, 2.2, [(0.0, N, 'And that little hole in the side of the pen?', E(0.85))]),                               # macro body hole
    (10, 2.8, [(0.0, N, 'It lets air in as the ink flows out, so the pen keeps writing.', E(0.85))]),           # x-ray ink + air
    (11, 2.4, [(0.0, N, "So maybe... stop chewing it.", E(1.0, 0.3, 43))]),                                     # girl takes cap out, sheepish
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'pencap', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'pencap', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [],
     'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
             'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'pluck': [], 'score': [(0, 0), (t, 0)]}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'That Tiny Hole in Your Pen Cap Could Save Your Life', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
