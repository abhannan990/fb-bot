"""Realism test reel (How It's Made style, narrator): "How A Cochlear Implant Lets Deaf People Hear" ~25 s, one complete
explainer. Builds witness/ci/shots.json + script.json. Facts: NIDCD "Cochlear Implants" (external microphone + speech
processor, transmitter held by a magnet over the implant's receiver under the skin, electrode array in the cochlea that
stimulates the auditory nerve at different places for different pitches).  python3 witness/ci/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
NARR = 'narrator'
# (shot, dur, [(offset, who, text, extra)], [])
BEATS = [
    (0, 2.6, [(0.15, NARR, "This man can't hear a single sound.", {})], []),
    (1, 2.4, [(0.05, NARR, 'But this little device', {})], []),
    (2, 2.2, [(0.0, NARR, 'snaps onto his head with a magnet.', {})], []),
    (3, 2.6, [(0.1, NARR, 'A microphone catches the sound,', {})], []),
    (4, 2.6, [(0.05, NARR, 'turns it into tiny electric pulses,', {})], []),
    (5, 2.6, [(0.05, NARR, 'and beams them through his skin.', {})], []),
    (6, 2.8, [(0.05, NARR, 'A thin wire runs deep into his inner ear,', {})], []),
    (7, 2.8, [(0.05, NARR, 'and zaps the nerve at different spots.', {})], []),
    (8, 2.2, [(0.05, NARR, 'His brain hears it as sound.', {})], []),
    (9, 3.6, [(0.4, 'woman', 'Can you hear me?', {'emo': 0.6}), (2.0, 'man', 'Yes... I can!', {'emo': 1.0, 'seed': 11})], []),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls, _ in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.1, **ex})
    t += dur
script_t = t
# the real voice runs longer than planned: once the timeline exists, every beat starts where its line starts (frame grid)
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'ci', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    first = {}; n = 0
    for i, (shot, dur, ls, _) in enumerate(BEATS):
        for _l in ls:
            n += 1; first.setdefault(i, f'l{n}')
    starts = [0.0] + [round(round((tl[first[i]]['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.65) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {5: 0.3, 7: 0.3}    # no actor in the skin slab and big cochlea shots (render s/frame relative to the face shots)
for b_ in beats: b_['cost'] = COST.get(b_['shot'], 1.0)
st = {b['shot']: b['start'] for b in beats}
sfx = {   # studio mix: no engines, no air; a soft pad, risers into the reveals, a hit on "hears it as sound"
    'dies': [], 'dies_eng': [],     # no jet engines in a studio reel (sfx.main falls back to 4 flame-outs without 'dies') 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
    'score': [(0, 0.05), (st[3], 0.08), (st[6], 0.12), (st[9], 0.03)],
    'riser': [[st[2], st[3] + 0.2, 0.12], [st[5], st[6] + 0.2, 0.14]],
    'braams': [[st[8] + 0.1, 0.35]], 'hit': st[8] + 0.1, 'hit_amp': 0.15,
    'heart': [], 'silence': [[st[9] + 1.6, st[9] + 2.0]],
    'sad': [(0, 0), (1, 0)], 'sad_end': 0.0,
    'hope': [(0, 0), (st[9], 0), (st[9] + 1.0, 0.1), (t + 2, 0.1)], 'fade_in': 0.2,
}
S = {'story': 'ci', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'How A Cochlear Implant Lets Deaf People Hear', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {NARR: ['a', 'am_michael', 1.08], 'woman': ['a', 'af_heart', 1.0], 'man': ['a', 'am_adam', 0.95]},
          'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
