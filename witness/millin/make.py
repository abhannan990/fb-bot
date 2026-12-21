"""Facebook veteran reel 1 (21 Dec 2026): Bill Millin, the D-Day piper of Sword Beach.
Facts (en.wikipedia Bill Millin; Economist obituary 2010): 6 June 1944, Sword Beach; Lord Lovat ordered him to play although pipes
were restricted to rear areas ("Ah, but that's the English War Office. You and I are both Scottish, and that doesn't apply.");
armed only with his pipes and a sgian-dubh; the only man in a kilt; played "Highland Laddie" and "The Road to the Isles";
Millin said captured German snipers told him they didn't shoot because they thought he had gone mad; born 14 July 1922 (aged 21);
life-size bronze statue unveiled 8 June 2013 at Colleville-Montgomery near Sword Beach.
python3 witness/millin/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [   # danger hook -> the rule -> the order -> the act -> the question -> twist answer -> legacy
    (0, 2.6, [(0.1, N, 'D-Day, 1944. One soldier stormed the beach with no rifle. Only bagpipes.', E(1.0, 0.35, 31))]),
    (1, 2.4, [(0.0, N, 'Army rules banned pipes in battle.', E(0.8))]),
    (2, 3.0, [(0.0, N, 'His commander, Lord Lovat, said:', E(0.8)), (1.4, 'lovat', "That's the English War Office. You and I are Scottish.", E(0.7, 0.3, 11))]),
    (3, 3.0, [(0.0, N, 'So Bill Millin, aged twenty-one, marched up and down Sword Beach playing, as men fell around him.', E(1.0))]),
    (4, 2.4, [(0.0, N, 'Later, captured German snipers told him why they never shot him.', E(0.8))]),
    (5, 2.0, [(0.0, N, 'They thought he had gone mad.', E(0.9))]),
    (6, 2.6, [(0.0, N, 'Today, a bronze Bill Millin still plays his pipes beside that beach.', E(0.75))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'millin', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'millin', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "The D-Day Piper Nobody Shot", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12], 'lovat': ['b', 'bm_lewis', 0.95]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
