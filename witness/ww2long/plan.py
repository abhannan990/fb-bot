"""Long-video shot plan -> reels3/{strap,jeep,scarf,crack}/src/long_plan.js + witness/ww2long/segments.json
Each line (beat) is played by one or more engines; a split starts at a given word of that line.
python3 witness/ww2long/plan.py   (after make.py has re-timed shots.json from the real voice)"""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(H))
S = json.load(open(os.path.join(H, 'shots.json'))); BE = S['beats']
TL = json.load(open(os.path.join(REPO, 'previews/witness/ww2long/timeline.json')))['lines']
WORDS = {l['id']: l.get('words', []) for l in TL}
C1 = {'card': ['#1', 'THE HELMET STRAP']}; C2 = {'card': ['#2', 'THE STEEL POLE']}; C3 = {'card': ['#3', 'THE SILK SCARF']}; C4 = {'card': ['#4', 'CRACK AND THUMP']}
# line -> [(engine, builder, opts, start_word or None)]
P = {
 1: [('strap', 's_open', {}, None), ('jeep', 's_hook', {}, 'A steel'), ('scarf', 's_silk', {}, 'A silk')],
 2: [('crack', 's_count', {}, None)], 3: [('jeep', 's_road', {'off': 1.0}, None)],
 4: [('crack', 's_end', {'title': ['4 STRANGE WAR TRICKS', 'that kept soldiers alive']}, None)],
 5: [('strap', 's_hook', C1, None)], 6: [('strap', 's_tight', {'num': ['20,000,000+', 'M1 HELMETS MADE']}, None)],
 7: [('strap', 's_night', {}, None)], 8: [('strap', 's_tight', {'off': 1.2}, None)],
 9: [('strap', 's_open', {'photo': 1}, None)], 10: [('strap', 's_open', {'off': 1.0}, None)],
 11: [('strap', 's_night', {'off': 0.8}, None)], 12: [('strap', 's_blast', {'fit': 2.0}, None)], 13: [('strap', 's_sail', {}, None)],
 14: [('strap', 's_neck', {}, None)], 15: [('strap', 's_hook', {'off': 0.6}, None)], 16: [('strap', 's_open', {'off': 0.4}, None)],
 17: [('strap', 's_t1', {'num': ['1944', 'T-1 PRESSURE BUCKLE']}, None)], 18: [('strap', 's_t1', {'off': 1.0}, None)],
 19: [('strap', 's_tight', {'num': ['PARATROOPERS', 'KEPT IT BUCKLED']}, None)], 20: [('strap', 's_end', {}, None)],
 21: [('jeep', 's_hook', C2, None)], 22: [('jeep', 's_road', {'num': ['~640,000', 'JEEPS BUILT']}, None)],
 23: [('jeep', 's_glass', {'off': 0.0}, None)], 24: [('jeep', 's_road', {'off': 1.5}, None)], 25: [('jeep', 's_glass', {'off': 1.0}, None)],
 26: [('jeep', 's_glass', {'off': 2.0}, None)], 27: [('jeep', 's_end', {}, None)], 28: [('jeep', 's_trap', {}, None)],
 29: [('jeep', 's_trap', {'off': 1.0}, None)], 30: [('jeep', 's_neck', {}, None)], 31: [('jeep', 's_trap', {'off': 2.0}, None)],
 32: [('jeep', 's_pov', {'fit': 3.0}, None)], 33: [('jeep', 's_weld', {}, None)], 34: [('jeep', 's_weld', {'off': 1.5}, None)],
 35: [('jeep', 's_hook', {'off': 0.8}, None)], 36: [('jeep', 's_snap', {}, None)], 37: [('jeep', 's_snap', {'off': 2.6}, None)],
 38: [('jeep', 's_road', {'off': 2.5, 'cutter': 1}, None)],
 39: [('scarf', 's_hook', C3, None)], 40: [('scarf', 's_enemy', {'num': ['1916', 'OVER FRANCE']}, None)], 41: [('scarf', 's_hook', {'off': 1.2}, None)],
 42: [('scarf', 's_enemy', {'off': 1.0}, None)], 43: [('scarf', 's_six', {}, None)], 44: [('scarf', 's_scan', {}, None)],
 45: [('scarf', 's_raw', {}, None)], 46: [('scarf', 's_raw', {'off': 1.0}, None)], 47: [('scarf', 's_silk', {}, None)],
 48: [('scarf', 's_oil', {}, None)], 49: [('scarf', 's_oil', {'off': 1.0, 'num': ['CASTOR OIL', 'THROWN BACK AT THE PILOT']}, None)], 50: [('scarf', 's_oil', {'off': 2.0}, None)],
 51: [('scarf', 's_wipe', {}, None)], 52: [('scarf', 's_six', {'off': 1.0}, None)], 53: [('scarf', 's_end', {}, None)],
 54: [('crack', 's_hook', C4, None)], 55: [('crack', 's_end', {}, None)], 56: [('crack', 's_sound', {}, None)], 57: [('crack', 's_race', {}, None)],
 58: [('crack', 's_outrun', {}, None)], 59: [('crack', 's_cone', {}, None)], 60: [('crack', 's_crack', {}, None)], 61: [('crack', 's_thump', {}, None)],
 62: [('crack', 's_lie', {}, None)], 63: [('crack', 's_lie', {'off': 1.5}, None)], 64: [('crack', 's_count', {}, None)], 65: [('crack', 's_dist', {}, None)],
 66: [('crack', 's_dist', {'sec': 0.5, 'frac': 0.5, 'label': 'MIDDLE DISTANCE'}, None)], 67: [('crack', 's_close', {}, None)], 68: [('crack', 's_lie', {'off': 2.0}, None)],
 69: [('strap', 's_open', {}, None), ('jeep', 's_hook', {}, 'A steel'), ('scarf', 's_silk', {}, 'A silk'), ('crack', 's_count', {}, 'A count')],
 70: [('strap', 's_end', {}, None)], 71: [('crack', 's_end', {'poll': 1}, None)], 72: [('jeep', 's_road', {'off': 3.0, 'sub': 1}, None)],
}
def word_start(lid, phrase):
    ws = WORDS[lid]; toks = phrase.lower().split()
    for i in range(len(ws)):
        if all(i + k < len(ws) and re.sub(r'[^a-z0-9]', '', ws[i + k]['w'].lower()) == toks[k].lower() for k in range(len(toks))): return ws[i]['s'] - 0.08
    raise SystemExit(f'phrase {phrase!r} not found in {lid}: {[w["w"] for w in ws]}')
segs = []
for i, b in enumerate(BE):
    n = i + 1; t0, t1 = b['start'], round(b['start'] + b['dur'], 4); parts = P[n]
    starts = [t0] + [round(round(word_start(f'l{n}', p[3]) * 24) / 24, 4) for p in parts[1:]]
    for k, (eng, bld, opt, _) in enumerate(parts):
        segs.append([starts[k], starts[k + 1] if k + 1 < len(parts) else t1, eng, bld, opt, n])
json.dump(segs, open(os.path.join(H, 'segments.json'), 'w'), indent=0)
# captions (same rules as gen_timing: short chunks)
SMALL = {'a', 'an', 'the', 'at', 'to', 'of', 'in', 'on', 'and', 'or', 'for', 'with', 'by', 'it', 'is', 'so', 'your', 'you', 'can'}
caps = []
for l in TL:
    ws = l.get('words', []); cur = []
    for i, w in enumerate(ws):
        cur.append(w); text = ' '.join(x['w'] for x in cur)
        if re.search(r'[.,?!;:]$', w['w']) or ((len(cur) >= 4 or len(text) >= 26) and not (w['w'].lower() in SMALL and i + 1 < len(ws))):
            caps.append([round(cur[0]['s'], 3), text, round(cur[-1]['e'], 3)]); cur = []
    if cur: caps.append([round(cur[0]['s'], 3), ' '.join(x['w'] for x in cur), round(cur[-1]['e'], 3)])
NUM = {'twenty million': '20 million', 'nineteen forty-four.': '1944.', 'nineteen forty-four,': '1944,', 'six hundred and forty thousand': '640,000',
       'nineteen sixteen.': '1916.', 'three hundred and forty': '340', 'six hundred metres': '600 metres', 'T one.': 'T-1.'}
for c in caps:
    for a, b2 in NUM.items(): c[1] = c[1].replace(a, b2)
for i in range(len(caps) - 1): caps[i][2] = max(caps[i][2], min(caps[i + 1][0], caps[i][2] + 0.25))
DUR = round(BE[-1]['start'] + BE[-1]['dur'], 4)
for eng in ('strap', 'jeep', 'scarf', 'crack'):
    own = [s for s in segs if s[2] == eng]
    open(os.path.join(REPO, f'reels3/{eng}/src/long_plan.js'), 'w').write('// generated by witness/ww2long/plan.py\n'
        f'export const PLAN = {json.dumps(own)};\nexport const LCAPS = {json.dumps(caps)};\nexport const LDUR = {DUR};\n')
    print(eng, len(own), 'segments', round(sum(s[1] - s[0] for s in own), 1), 's')
print('total', DUR, 's', len(segs), 'segments')
