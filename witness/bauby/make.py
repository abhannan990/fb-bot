"""What If reel: "He Wrote a Whole Book With One Eyelid". Facts: Wikipedia (Jean-Dominique Bauby, The Diving Bell and the Butterfly),
TIME 1997 "A Triumph of the Spirit", Publishers Weekly 1997: editor-in-chief of French Elle; massive stroke 8 Dec 1995 aged 43 (brainstem),
woke ~20 days later with locked-in syndrome, could only blink his left eyelid; an assistant recited a frequency-ordered alphabet
(E S A R I N T U L O M D P C F B V H G J Q Z Y X K W) and he blinked at the right letter; about 200,000 blinks; book published March 1997,
bestseller; he died of pneumonia on 9 March 1997, days after it came out. Ending calls back to the opening eyelid (no loop line).
python3 witness/bauby/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.0, [(0.05, N, 'This man wrote a whole book using only one eyelid.', E(0.9, 0.3, 3))]),
    (1, 2.6, [(0.0, N, 'Jean-Dominique Bauby edited a famous magazine in Paris.', E(0.8))]),
    (2, 2.4, [(0.0, N, 'At forty-three, a stroke hit his brainstem.', E(0.85, 0.3, 9))]),
    (3, 3.4, [(0.0, N, 'He woke up unable to move or speak. Only his left eye could blink.', E(0.9, 0.3, 11))]),
    (4, 3.6, [(0.0, N, 'So a helper read the alphabet out loud. At the right letter, he blinked.', E(0.85, 0.3, 13))]),
    (5, 2.8, [(0.0, N, 'Letter by letter. About two hundred thousand blinks.', E(0.9))]),
    (6, 2.6, [(0.0, N, 'In 1997 the book came out, and became a bestseller.', E(0.9, 0.3, 7))]),
    (7, 4.6, [(0.0, N, 'He died just days later. But every page was written with one eye.', E(0.95, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'bauby', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)   # hold the last shot ~2 s while the music fades (rule 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'bauby', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Wrote a Whole Book With One Eyelid', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_daniel', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
