"""Whole film: python3 edit2.py OPENING_FRAMES NEW_FRAMES WORK OUT.mp4 [t0 t1] (WORK/mix.wav from mix2.py). [t0 t1] = a piece without sound"""
import os, sys, film2
H = os.path.dirname(os.path.abspath(__file__)); F1, F2, W_, O_ = sys.argv[1:5]; PC = [float(x) for x in sys.argv[5:7]]
ESRC = open(f'{H}/edit.py').read(); I1, I2 = ESRC.index("p = subprocess.Popen"), ESRC.index("def words(t):"); sys.argv = ['x', F1, W_, O_]; exec(ESRC[:I2]); exec(ESRC[I2:I1].replace('def words', 'def words0'))
TL, LN, _, END = film2.build(False); at = {s: t for t, s in TL}; en = {s: q for (t, s), (q, _) in zip(TL, TL[1:] + [(END, '')])}; T = [x for x in T if x[0] < 36.3][:-0 or None] + TL + [(END, '')]; OP = {s for _, s in T if s not in at}
typ = lambda s, t, t0: s[:max(0, int((t - t0) / .045))]
def brk(x, y, w, h, c='#ff5a46'): return ''.join(f'<path d="M{px} {py + sy * 60} V{py} H{px + sx * 60}" fill="none" stroke="{c}" stroke-width="7"/>' for px, py, sx, sy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1)))
TITLES = [('B1', .2, 2.6, '7:00 AM'), ('D1', .1, 2.2, 'DAY ONE'), ('G1', .3, 3.2, '2:00 AM'), ('G6', .15, 3.0, '17 YEARS AGO'), ('H1', .3, 3.2, '3:00 AM'), ('F1', 1.9, 4.1, 'DAY THREE')]
def words(t):
    if t < 36.2: return words0(t)
    for s, a, b, x in TITLES:
        if at[s] + a <= t < min(at[s] + b, en[s]): return tx(96, 980, 72, typ(x, t, at[s] + a))
    for s, n in (('B3', 1), ('B4', 2)):
        if at[s] <= t < en[s]: k = max(0, 1 - (t - at[s]) / .18); m = 90 * k; return brk(560 - m, 130 - m, 800 + 2 * m, 800 + 2 * m) + tx(600, 890, 46, typ(f'TARGET {n}', t, at[s] + .1), '#ff5a46')
    if at['D7'] <= t < en['D7']: u = (t - at['D7']) / (en['D7'] - at['D7']); q = 23 * 60 + 10 + 240 * u * u * (3 - 2 * u); return tx(96, 980, 78, f'{int(q // 60) % 24:02d}:{int(q % 60):02d}')
    if at['E1'] + .2 <= t < en['E4']: u = (t - at['E1'] - .2) / (en['E4'] - at['E1'] - .2); q = 2400 * (1 - u) + 190 * u; c = tx(96, 980, 78, f'{int(q // 60):02d}:{int(q % 60):02d}', '#ff5a46' if q < 600 else '#f4efe4'); return c + (tx(96, 890, 46, typ('DAY TWO', t, at['E1'] + .2)) if t < at['E1'] + 2.4 else '')
    return ''
body = ESRC[I1:]
body = body.replace("q = f'{FR}/{s}_{f - f0:04d}.jpg'", "q = f'{F1 if s in OP else F2}/{s}_{f - f0:04d}.jpg'").replace(".55)) if t > END - .7", "1.1)) if t > END - 1.2").replace("    for f in range(f0, f1):\n", "    for f in range(f0, f1):\n        if PC and not PC[0] <= f / FPS < PC[1]: continue\n")
if PC: body = body.replace("'-i', f'{W}/mix.wav', ", "").replace("'-c:a', 'aac', '-b:a', '256k', ", "").replace("'-t', str(END), ", "").replace("'-crf', '20', '-preset', 'medium'", "'-crf', '18', '-preset', 'veryfast'")
exec(body)
