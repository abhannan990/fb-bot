"""WITNESS 1-minute reel: China Airlines 006, 19 Feb 1985 - the 747 that fell six miles. One complete story.
Builds witness/ca6/shots.json + script.json. Facts: Wikipedia "China Airlines Flight 006", NTSB AAR-86/03.
python3 witness/ca6/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
# (shot, dur, [(offset, who, text, extra)], [(title, t0, t1, style)])
BEATS = [
    (0, 5.0, [], [('19 FEB 1985  ·  41,000 FT  ·  274 ON BOARD', 0.4, 4.7, 'tag')]),
    (1, 6.0, [(0.4, 'engineer', 'Number four is losing power!', {'emo': 1.6, 'cfg': 0.2, 'seed': 7}),
              (3.3, 'captain', "Autopilot is holding her. It's fine.", {'emo': 0.4})], []),
    (2, 5.0, [], [('THE AUTOPILOT WAS HIDING A ROLL', 0.5, 4.8, 'tag')]),
    (3, 5.0, [(0.3, 'fo', "Captain, we're rolling right!", {'emo': 1.6, 'cfg': 0.2}),
              (2.7, 'captain', 'Autopilot off. I have control.', {'emo': 1.0, 'cfg': 0.25})], []),
    (4, 6.0, [], [('IT ROLLED OVER AND DROPPED', 0.6, 5.6, 'tag')]),
    (5, 5.0, [(0.5, 'passenger', "What's happening to us?!", {'emo': 1.7, 'cfg': 0.2, 'seed': 5})], []),
    (6, 6.0, [(0.3, 'fo', "I can't tell which way is up!", {'emo': 1.8, 'cfg': 0.2}),
              (3.3, 'captain', 'Pull up! Pull up now!', {'emo': 1.8, 'cfg': 0.2, 'seed': 9})], []),
    (7, 6.0, [], [('41,000 FT  →  9,500 FT  IN TWO AND A HALF MINUTES', 1.0, 5.8, 'tag')]),
    (8, 7.0, [(0.5, 'captain', 'San Francisco, condition normal now.', {'fx': 'radio', 'emo': 0.3}),
              (3.4, 'engineer', "Captain... the landing gear is down. We've lost a hydraulic system.", {'emo': 1.2, 'cfg': 0.25})], []),
    (9, 7.0, [], [('WINGS BENT  ·  PARTS OF THE TAIL TORN OFF', 0.4, 3.6, 'tag'), ('ALL 274 PEOPLE SURVIVED', 3.8, 6.9, 'tag2')]),
]
beats, lines, titles, t, n = [], [], [], 0.0, 0
for shot, dur, ls, tt in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.2, **ex})
    for txt, a, b, st in tt: titles.append({'t': round(t + a, 2), 'end': round(t + b, 2), 'text': txt, 'style': st})
    t += dur
st = {b['shot']: b['start'] for b in beats}
sfx = {
    'dies': [st[1] + 0.2], 'dies_eng': [4],                       # only number four flames out; 1-3 keep running
    'air': [(0, 0.8), (st[4], 0.9), (st[4] + 2, 1.8), (st[7] + 1, 2.0), (st[7] + 4, 1.0), (st[9], 0.5)],
    'crackle': [(0, 0)], 'chimes': [st[3] + 0.1, st[3] + 0.9, st[3] + 1.7], 'pa': 999,
    'score': [(0, 0.06), (st[2], 0.1), (st[4], 0.16), (st[8], 0.04)],
    'braams': [[st[1] + 0.3, 0.4], [st[4] + 0.6, 0.8], [st[6] + 3.2, 0.7], [st[9] + 3.8, 0.6]],
    'heart': [[st[2], st[4], 90], [st[5], st[7] + 2, 120]],
    'riser': [[st[3], st[4] + 0.6, 0.18], [st[6], st[7] + 1.0, 0.2]],
    'silence': [[st[8] + 2.6, st[8] + 3.3]],
    'hit': st[7] + 1.0, 'hit_amp': 0.2,
    'sad': [(0, 0), (st[9], 0), (st[9] + 1, 0.05)], 'sad_end': 0.0,
    'hope': [(0, 0), (st[9] + 3.5, 0), (st[9] + 5, 0.09), (t + 3, 0.09)],
    'fade_in': 0.3,
}
S = {'story': 'ca6', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 3.0, 'end_title': ['WITNESS', 'Would you have trusted the autopilot?'],
     'beats': beats, 'titles': titles, 'sfx': sfx}
SC = {'title': 'The 747 That Fell Six Miles (WITNESS)', 'duration': round(t, 2), 'lines': lines,
      'voices': {'captain': ['a', 'am_onyx', 0.95], 'fo': ['a', 'am_liam', 1.0], 'engineer': ['a', 'am_eric', 1.05],
                 'passenger': ['a', 'af_nicole', 1.0]},
      'fx': json.load(open(os.path.join(os.path.dirname(H), 'ba9f', 'script.json')))['fx']}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1); json.dump(SC, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', t, 's +', S['end_card'], 'end card;', len(beats), 'beats;', len(lines), 'lines')
