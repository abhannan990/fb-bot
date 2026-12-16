"""Music + sound for the long cut -> previews/witness/ww2long/mix.wav (python3 witness/ww2long/sound.py)
Per chapter the reel's own music feel: intro/crack = mystery drone (pressure), strap = heartbeat + rain + shells,
jeep = sunny groove that drops out for the trap, scarf = string ostinato + rotary engine. Foley follows each reused shot."""
import json, os, re, subprocess
H = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(H))
shots = json.load(open(os.path.join(H, 'shots.json'))); BE = shots['beats']; END = BE[-1]['start'] + BE[-1]['dur']
SEG = json.load(open(os.path.join(H, 'segments.json')))
def reel(eng):
    s = open(os.path.join(REPO, f'reels3/{eng}/src/timing.js')).read()
    return json.loads(re.search(r'BEATS = (\[.*?\]);', s).group(1)), json.loads(re.search(r'WORD = (\{.*?\});', s).group(1))
def loc(eng, word, beat, fb):
    b, wd = reel(eng); return wd.get(word, b[beat][0] + fb) - b[beat][0]
JS_TH = loc('jeep', 'snaps@l8', 7, 2.4) - 0.05
ST_TP = loc('strap', 'pops@l8', 7, 2.0)
CR_TC = loc('crack', 'crack@l6', 5, 2.4)
EV = {  # builder-local events: (t, kind, gain, len)
 ('strap', 's_hook'): [(0.45, 'whoosh', 0.18, 0.7), (1.15, 'boom', 0.5, 2.5)],
 ('strap', 's_night'): [(0.3, 'boom', 0.3, 2.5), (1.3, 'boom', 0.4, 2.5), (2.2, 'boom', 0.5, 2.5), (3.4, 'boom', 0.6, 2.5)],
 ('strap', 's_blast'): [(-0.35, 'whoosh', 0.45, 0.9), (0.55, 'boom', 1.0, 3.0), (0.55, 'crack', 0.5, 1), (0.6, 'whoomp', 0.6, 1)] + [(0.95 + i * 0.13, 'thud', 0.12 - i * 0.008, 1) for i in range(10)],
 ('strap', 's_sail'): [(0.4, 'whoosh', 0.3, 2.5), (1.0, 'roar', 0.18, 2.4)],
 ('strap', 's_neck'): [(0.6, 'scrape', 0.2, 0.4), (0.75, 'crack', 0.18, 1)],
 ('strap', 's_open'): [(0.3, 'rustle', 0.15, 0.4), (2.2, 'boom', 0.35, 2.5)],
 ('strap', 's_t1'): [(0.3 + i * 0.4, 'stretch', 0.1, 0.35) for i in range(int((ST_TP - 0.3) / 0.4))] + [(ST_TP, 'pop', 0.4, 1), (ST_TP, 'clank', 0.3, 1)],
 ('strap', 's_tight'): [(0.4, 'click', 0.2, 1)],
 ('jeep', 's_glass'): [(1.4, 'ding', 0.06, 1)], ('jeep', 's_trap'): [(0.3, 'stretch', 0.12, 0.8)], ('jeep', 's_neck'): [(1.0, 'stretch', 0.15, 0.6)],
 ('jeep', 's_pov'): [(0.0, 'roar', 0.12, 3.0)],
 ('jeep', 's_weld'): [(0.2, 'clank', 0.2, 1), (0.5, 'clank', 0.15, 1), (1.6, 'sizzle', 0.12, 2.0)] + [(1.6 + i * 0.12, 'zap', 0.05, 0.1) for i in range(16)],
 ('jeep', 's_snap'): [(JS_TH - 0.5, 'whoosh', 0.3, 0.5), (JS_TH, 'crack', 0.5, 1), (JS_TH, 'clank', 0.35, 1), (JS_TH + 0.05, 'whoosh', 0.35, 0.6), (JS_TH + 0.1, 'stretch', 0.2, 0.5)],
 ('scarf', 's_enemy'): [(1.0, 'whistle', 0.12, 1.2)], ('scarf', 's_scan'): [(0.4 + i * 0.7, 'rustle', 0.18, 0.3) for i in range(5)],
 ('scarf', 's_raw'): [(0.3 + i * 0.3, 'scrape', 0.12, 0.25) for i in range(9)], ('scarf', 's_silk'): [(0.3 + i * 0.45, 'rustle', 0.1, 0.4) for i in range(6)],
 ('scarf', 's_oil'): [(0.2 + i * 0.25, 'sizzle', 0.06, 0.3) for i in range(10)] + [(1.2 + i * 0.09, 'plop', 0.1, 1) for i in range(5)],
 ('scarf', 's_wipe'): [(0.5, 'rustle', 0.3, 0.5), (1.4, 'ding', 0.12, 1)], ('scarf', 's_six'): [(0.6, 'gun', 0.4, 1.4), (1.4, 'whoosh', 0.35, 0.9)],
 ('crack', 's_hook'): [(3.05, 'whoosh', 0.35, 0.4), (3.4, 'ncrack', 0.9, 1), (4.4, 'thump', 0.35, 1.6)],
 ('crack', 's_sound'): [(0.25, 'thump', 0.6, 1.8)], ('crack', 's_race'): [(0.15, 'whoosh', 0.3, 0.5)], ('crack', 's_outrun'): [(0.05, 'whoomp', 0.25, 1)],
 ('crack', 's_cone'): [(0.2, 'whoosh', 0.2, 1.2)], ('crack', 's_crack'): [(CR_TC - 0.3, 'whoosh', 0.3, 0.32), (CR_TC, 'ncrack', 1.0, 1)],
 ('crack', 's_count'): [(0.4, 'ncrack', 0.85, 1), (0.45, 'tick', 0.12, 0.95), (1.4, 'thump', 0.45, 1.6)],
 ('crack', 's_dist'): [(0.3, 'tick', 0.08, 1.0)], ('crack', 's_close'): [(0.35, 'ncrack', 0.9, 1), (0.36, 'thump', 0.7, 1.4)],
}
foley, rain, roar, radial = [], [], [], []
for i, (t0, t1, eng, bld, o, line) in enumerate(SEG):
    off = o.get('off', 0)
    if i: foley.append([t0 - 0.12, 'whoosh', 0.14, 0.3])
    for (lt, kind, g, ln) in EV.get((eng, bld), []):
        T = t0 + (lt - off) * ((t1 - t0) / o['fit'] if o.get('fit') else 1)
        if t0 - 0.4 <= T < t1: foley.append([round(T, 3), kind, g, ln])
    if eng == 'strap': rain.append([t0, t1])
    if eng == 'jeep' and bld in ('s_hook', 's_road', 's_glass', 's_end', 's_snap', 's_trap'): roar.append([t0, t1])
    if eng == 'scarf': radial.append([t0, t1, 0.14])
for a, b in rain: foley.append([a, 'rain', 0.26, b - a])
for a, b in roar: foley.append([a, 'roar', 0.06, b - a])
foley.append([0.0, 'whoosh', 0.2, 0.8])
LEND = BE[-1]['start'] + BE[-1]['dur']; foley = [f for f in foley if 0 <= f[0] < LEND - 0.6]
def ch(n): return [b for b in BE if b['chapter'] == n]
def span(n): c = ch(n); return c[0]['start'], c[-1]['start'] + c[-1]['dur']
I0, I1 = span(0); S0, S1 = span(1); J0, J1 = span(2); C0, C1 = span(3); K0, K1 = span(4); O0, O1 = span(9)
L = {f"l{i + 1}": b['start'] for i, b in enumerate(BE)}
P = [[I0, I1, 72, 0.035, 55, 1], [K0, L['l60'], 72, 0.04, 55, 1], [L['l60'], L['l61'], 72, 0.045, 55, 2], [L['l61'], K1, 72, 0.04, 49, 1], [O0, END, 72, 0.035, 55, 0]]
G = [[J0, L['l28'] - 0.05, 112, 0.045, 110, 'major', 1], [L['l28'], L['l36'], 112, 0.035, 98, 'minor', 0], [L['l36'] + JS_TH + 0.3, J1, 112, 0.045, 110, 'major', 1]]
O = [[C0, L['l42'], 132, 0.045, 147, 0], [L['l42'], L['l47'], 132, 0.05, 147, 1], [L['l47'], L['l51'], 140, 0.055, 156, 1], [L['l51'], C1, 150, 0.06, 165, 2]]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'ostinato': O, 'pressure': P, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'radial': radial, 'air': [(0, 0.35), (END, 0.35)],
    'heart': [[S0, L['l12'], 84], [L['l12'] + 0.6, L['l17'], 112], [L['l17'], S1 - 0.5, 88]],
    'riser': [[L['l12'] - 1.0, L['l12'] + 0.5, 0.08], [L['l60'] + CR_TC - 1.2, L['l60'] + CR_TC, 0.08]],
    'braams': [[I1 - 0.6, 0.2], [S0 + 0.1, 0.18], [L['l12'] + 0.55, 0.22], [J0 + 0.1, 0.16], [L['l28'] + 0.2, 0.2], [C0 + 0.1, 0.16], [K0 + 0.1, 0.16], [L['l62'] + 0.2, 0.15]],
    'hit': L['l36'] + JS_TH, 'hit_amp': 0.1,
})
cfg = dict(shots); cfg['sfx'] = sfx
out = os.path.join(REPO, 'previews/witness/ww2long'); cp = os.path.join(out, 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(out, 'voice.flac'), os.path.join(out, 'mix.wav')], cwd=REPO, check=True)
print('mix', END, len(foley), 'foley')
