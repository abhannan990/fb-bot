"""Build witness/ba9f/script.json + shots.json (the 5-minute film) from one beat list, so voices and pictures stay in sync.
Beats 0-9 = the ba9x panic minute (same shots, same timing). python3 witness/ba9f/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(H)
X = json.load(open(os.path.join(W, 'ba9x', 'shots.json'))); XS = json.load(open(os.path.join(W, 'ba9x', 'script.json')))

# (shot index in ba9f.SHOTS, dur, [(offset, who, text, extra)], title or None)
NEW = [
    (10, 6.0, [(0.5, 'engineer', 'Fuel on. Ignition on. Starting number four...', {'emo': 0.7})], None),
    (11, 6.0, [(0.6, 'engineer', 'Nothing. No light.', {'emo': 0.9}), (3.4, 'captain', 'Again. Try it again.', {'emo': 0.6, 'seed': 5})], None),
    (12, 6.0, [(0.8, 'fo', 'Jakarta, Speedbird Nine, descending through two-six-zero.', {'fx': 'radio', 'emo': 0.7})], ('26,000 FEET', 0.3, 5.6, 'tag')),
    (13, 7.0, [(1.2, 'atc', 'Speedbird Nine... say again...', {'fx': 'far'})], None),
    (14, 8.0, [(1.4, 'passenger', "I'm just writing to my kids. Just in case.", {'emo': 0.8, 'seed': 7})], None),
    (15, 6.0, [(0.3, 'passenger2', "Put it away. We're going to be fine.", {'emo': 0.6}), (3.6, 'passenger2', "Aren't we?", {'emo': 0.8})], None),
    (16, 8.0, [(0.5, 'fo', "My mask... it's not working. I can't get any air!", {'emo': 1.2}), (4.4, 'captain', "Hold on, Roger. I'm taking us down. Fast.", {'emo': 0.8})], None),
    (17, 9.0, [], ('DIVING FOR THICKER AIR', 0.8, 5.0, 'tag')),
    (18, 9.0, [(2.2, 'captain', 'If nothing starts by twelve thousand, we turn south. Out to sea.', {'emo': 0.6})], ('MOUNTAINS AHEAD  ·  THEY MUST STAY ABOVE 11,500 FT', 0.3, 4.6, 'tag')),
    (19, 7.0, [(0.3, 'engineer', 'Into the sea? At night? In this swell?', {'emo': 1.0, 'seed': 7}), (4.2, 'captain', 'I know, Barry.', {'emo': 0.5})], None),
    (20, 7.0, [(0.6, 'attendant', "Life jackets on. Don't inflate them inside the aircraft.", {'emo': 0.7})], None),
    (21, 8.0, [], ('NO POWER  ·  STILL FALLING', 1.0, 6.0, 'tag')),
    (22, 7.0, [(0.5, 'engineer', 'Starting number four... come on... come on...', {'emo': 1.0})], None),
    (23, 9.0, [(2.4, 'engineer', "It's turning! Number four is running!", {'emo': 1.3})], ('13,500 FEET', 0.4, 4.0, 'tag')),
    (24, 4.0, [(0.3, 'captain', 'Yes! Come on!', {'emo': 1.2, 'seed': 9})], None),
    (25, 8.0, [(1.0, 'engineer', "Three's lit!", {'emo': 1.2}), (3.4, 'engineer', 'One!', {'emo': 1.2}), (5.0, 'engineer', 'Number two! All four engines!', {'emo': 1.3, 'seed': 9})], None),
    (26, 9.0, [], None),
    (27, 6.0, [], None),
    (28, 9.0, [(1.0, 'captain', "Ladies and gentlemen, we've managed to get the engines going again.", {'fx': 'pa'})], None),
    (29, 5.0, [(0.8, 'fo', 'Climbing through fifteen thousand.', {})], None),
    (30, 6.0, [(2.5, 'captain', "Look. It's back.", {'emo': 0.7})], None),
    (31, 6.0, [(0.8, 'engineer', "Number two's surging!", {'emo': 1.2})], None),
    (32, 6.0, [(0.5, 'captain', 'Shut it down. We go back down and we stay down.', {'emo': 0.7})], None),
    (33, 10.0, [], ('THREE ENGINES  ·  BELOW THE ASH', 1.0, 6.0, 'tag')),
    (34, 9.0, [(1.0, 'captain', "I can't see a thing. It's like frosted glass.", {'emo': 0.7, 'seed': 3})], None),
    (35, 9.0, [(0.5, 'fo', "No glide slope. I'll call it out. Four miles. Thirteen hundred feet.", {'emo': 0.5, 'seed': 5})], None),
    (36, 7.0, [(0.5, 'fo', 'Three miles. One thousand.', {'emo': 0.5}), (3.0, 'captain', 'I can see the lights. Through the edge. Just.', {'emo': 0.6})], None),
    (37, 6.0, [(0.3, 'fo', 'Two miles. Seven hundred. One mile.', {'emo': 0.6})], None),
    (38, 11.0, [], None),
    (39, 6.0, [], None),
    (40, 5.0, [(0.8, 'captain', 'Ladies and gentlemen... welcome to Jakarta.', {'fx': 'pa', 'emo': 0.5})], None),
    (41, 14.0, [], None),
]
CARDS = [('ALL 263 PEOPLE SURVIVED', 0.5, 4.5), ('THE CAUSE: ASH FROM MOUNT GALUNGGUNG, INVISIBLE TO RADAR', 4.6, 9.2),
         ('THEIR GLIDE IS STILL IN THE GUINNESS BOOK OF RECORDS', 9.3, 13.8)]

beats = [dict(b) for b in X['beats']]; t = beats[-1]['start'] + beats[-1]['dur']
lines = [dict(l) for l in XS['lines']]; titles = list(X['titles']); n = 0
for shot, dur, ls, title in NEW:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'n{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.2, **ex})
    if title: titles.append({'t': round(t + title[1], 2), 'end': round(t + title[2], 2), 'text': title[0], 'style': title[3]})
    if shot == 41:
        for txt, a, b in CARDS: titles.append({'t': round(t + a, 2), 'end': round(t + b, 2), 'text': txt, 'style': 'tag'})
    t += dur
S = dict(X); S['story'] = 'ba9f'; S['beats'] = beats; S['titles'] = titles
S['end_title'] = ['WITNESS', 'Would you have stayed calm?']; S['end_card'] = 4.0
c = dict(X['sfx']); st = {b['shot']: b['start'] for b in beats}
c['braams'] = c['braams'] + [[st[16] + 0.5, 0.5], [st[17], 0.6], [st[23] + 1.6, 0.8], [st[30] + 1.15, 0.6], [st[38] + 5.0, 0.7], [t, 0.8]]
c['heart'] = c['heart'] + [[st[22], st[23] + 1.6, 110], [st[35], st[38] + 5.0, 92]]
c['riser'] = c['riser'] + [[st[22], st[23] + 1.6, 0.16], [st[37], st[38] + 5.0, 0.16]]
c['silence'] = c['silence'] + [[st[38] + 6.2, st[38] + 7.4]]
c['relight'] = [[st[23] + 1.6, 4], [st[25] + 1.0, 3], [st[25] + 3.4, 1], [st[25] + 5.0, 2]]
c['touchdown'] = st[38] + 5.0
c['dies_eng'] = [4, 2, 1, 3]
c['shutdown'] = [[st[32] + 1.0, 2], [st[41] + 5.0, 1], [st[41] + 5.6, 3], [st[41] + 6.2, 4]]
c['surge'] = [st[31] + 1.0]
c['crank'] = [[st[10] + 0.8, 4.0], [st[22] + 0.8, 5.0]]
c['cheer'] = [[st[27] + 0.2, st[27] + 6.0, 0.5]]
c['applause'] = [[st[39] + 0.2, st[40] + 3.0, 0.55]]
c['sad'] = [[0, 0], [51.7, 0], [52.7, 0.05], [150, 0.06], [st[23] + 1.6, 0], [st[31], 0], [st[31] + 2, 0.05], [st[38] + 5.0, 0.06], [st[38] + 5.3, 0]]
c['sad_end'] = 0
c['hope'] = [[0, 0], [st[23] + 1.6, 0], [st[23] + 4, 0.06], [st[31], 0.06], [st[31] + 0.5, 0], [st[38] + 7.4, 0], [st[38] + 9, 0.09], [t + 4, 0.09]]
S['sfx'] = c
SC = dict(XS); SC['title'] = 'All Four Engines (WITNESS, full film)'; SC['lines'] = lines; SC['duration'] = round(t, 2)
SC['voices'] = dict(XS['voices']); SC['voices']['passenger2'] = ['b', 'bm_george', 1.0]
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1); json.dump(SC, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('film', round(t, 1), 's +', S['end_card'], 'end card;', len(beats), 'beats;', len(lines), 'lines')
