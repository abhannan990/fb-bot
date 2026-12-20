"""What If reel, screen-story mystery format (15 Dec reference): "His Phone Took a Photo Every Night at 3:07" (~65 s, fiction).
One real MakeHuman teen, one night bedroom, phone/laptop screens, swipe cuts every ~2.5 s, twist every few seconds, looping ending.
python3 witness/night/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (23, 3.2, [(0.1, N, 'I asked Claude: what if your phone took a photo of you every night... by itself?', E(0.6, 0.35, 3))]),   # guy at his PC typing to Claude
    (0, 2.2, [(0.0, N, 'Every night at three oh seven...', E(0.7, 0.3, 21))]),          # phone on nightstand lights 3:07, flash
    (1, 1.8, [(0.0, N, 'his phone took a photo. By itself.', E(0.8))]),                  # boy asleep, flash pops
    (2, 2.2, [(0.0, N, 'He found them every morning.', E(0.7))]),                        # boy sits up on bed edge, phone glow
    (3, 2.2, [(0.0, N, 'Dozens of photos. All the same.', E(0.75))]),                     # POV phone gallery grid
    (4, 2.0, [(0.0, N, 'Him. Sleeping.', E(0.8, 0.3, 5))]),                               # photo full screen + 3:07 AM stamp
    (5, 2.4, [(0.0, N, 'Taken from the corner of his room.', E(0.8))]),                   # boy turns his head to the corner
    (6, 2.4, [(0.0, N, "But there's nothing in that corner.", E(0.85))]),               # slow push into dark corner
    (7, 1.8, [(0.0, N, 'Just an old chair.', E(0.7))]),                                   # chair close-up, dust in moonlight
    (8, 2.4, [(0.0, N, 'So he covered his camera with tape.', E(0.75))]),                 # phone back, tape over the lens
    (9, 2.0, [(0.0, N, 'Three oh seven.', E(0.9, 0.3, 9))]),                              # dark room, phone flashes anyway
    (10, 2.0, [(0.0, N, 'A new photo.', E(0.85))]),                                       # lock screen notification
    (11, 2.0, [(0.0, N, 'This time... closer.', E(0.95, 0.3, 11))]),                      # photo: bed from one metre away
    (12, 2.6, [(0.0, N, 'The next night, he set his laptop to record.', E(0.75))]),       # laptop on desk, red REC dot
    (13, 2.2, [(0.0, N, 'In the morning, he pressed play.', E(0.75))]),                   # boy at laptop, face lit by screen
    (14, 2.0, [(0.0, N, 'Three oh six. Nothing.', E(0.8))]),                              # playback 03:06, sleeping, chair
    (15, 1.8, [(0.0, N, 'Three oh seven.', E(0.95, 0.3, 13))]),                           # playback 03:07, flash
    (16, 2.2, [(0.0, N, 'The chair was facing his bed.', E(0.95))]),                     # playback: chair turned to the bed
    (17, 2.2, [(0.0, N, 'He opened his photos one last time.', E(0.75))]),                # POV gallery scroll
    (18, 2.2, [(0.0, N, "One photo he'd never seen.", E(0.85))]),                       # one thumbnail glows
    (19, 2.2, [(0.0, N, 'Dated tonight. Three oh seven.', E(0.9))]),                      # info card: today 3:07 AM
    (20, 2.0, [(0.0, N, "It's three oh five now.", E(0.95, 0.3, 17))]),                  # phone clock 3:05 in his hand
    (21, 2.4, [(0.0, N, 'And in the photo... his bed is empty.', E(1.0, 0.3, 19))]),      # photo: empty bed, chair beside it
    (22, 3.0, [(0.0, N, 'Where is he at three oh seven? Tell me in the comments.', E(0.9, 0.3, 23))]),  # boy stares at corner, lamp dies, phone lights 3:07
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'night', 'timeline.json')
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
sfx = {}   # sound is built by reels3/night/sound.py
S = {'story': 'night', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'His Phone Took a Photo Every Night', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
