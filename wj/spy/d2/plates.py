"""Kitchen pictures without people for the drawn cast. python3 plates.py NAME OUTDIR [scale spp]  -> NAME.jpg (+ NAME_fg.png = things in front of the people)"""
import sys, os; K, OUT, SC, SP = sys.argv[1], sys.argv[2], int((sys.argv + ['100', '100', '100'])[3]) if len(sys.argv) > 3 else 100, int(sys.argv[4]) if len(sys.argv) > 4 else 32; sys.argv = ['x']; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from shots2 import *; import comp, cv2, numpy as np
CAMS = dict(wide=((-.05, -2.05, 1.50), (0, .9, 1.16), 30, 9), teen=((0, -.75, 1.34), (.05, .7, 1.36), 42, 2.6), mom=((.25, -.2, 1.52), (-.75, 2.2, 1.50), 40, 2.4), dad=((-.2, -.2, 1.56), (.95, 2.2, 1.52), 38, 2.4), two=((0, -1.2, 1.46), (0, 1.2, 1.44), 34, 5), table=((.0, -1.02, 1.22), (0, .05, .76), 42, 5))
w.LIB.clear(); CB.clear(); w.S = start(FPS); hs.S = w.S; a = snap(); kitchen(K == 'wide'); clock7(); brk(); area((0, -1.2, 2.3), (0, 2.6, 1.4), 90, 1.6, (1, .95, .88))
tb = [o for o in since(a) if o.name.startswith('dti')]; print('table', [o.name for o in tb], [o.name for o in since(a) if not o.name.startswith('Cube')][:40])
b = snap(); cups(-.50, .02); rest('bowl', ph('wooden_bowl_01'), .62, .04, 0, 1.0); (rest('cro', ph('croissant'), .05, -.20, 30) if K == 'wide' else None); pr = since(b); c = snap(); mv = []
if K == 'table': plate(.0, .12, .766); rest('cro', ph('croissant'), .0, .12, 25, 1.15); mv = since(c)
p, at, le, fs = CAMS[K]; cam(p, at, le, fs, focus=(at if K == 'table' else (0, 1.2, 1.3) if K in ('wide', 'two') else V(p) + (V(at) - V(p)).normalized() * 1.0)); [q(5) for q in CB]
def go_(o, n): passes() if n == 0 else None; render(f'/tmp/pl_{K}_{n}.exr', SC, SP, (5, 60), threads=2); return f'/tmp/pl_{K}_{n}.exr'
def grade(i): h = cv2.cvtColor(i.astype(np.float32) / 255, cv2.COLOR_BGR2HSV); h[..., 1] = (h[..., 1] * 1.18).clip(0, 1); return cv2.cvtColor(h, cv2.COLOR_HSV2BGR) * 255
fg = tb + pr if K == 'wide' else mv
for o in fg: o.hide_render = True
im = grade(comp.look(go_(0, 0), 'day', 1.25)); cv2.imwrite(f'{OUT}/{K}.jpg', im, [1, 95]); print(K, 'fg', [o.name for o in fg])
if fg:
    for o in fg: o.hide_render = False
    full = grade(comp.look(go_(0, 1), 'day', 1.25)); w.S.render.film_transparent = True
    for o in w.S.objects:
        if o.type in ('MESH', 'EMPTY') and o not in fg: o.hide_render = True
    render(f'/tmp/pl_{K}_2.exr', SC, 12, (5, 60), threads=2); O = comp.rd(f'/tmp/pl_{K}_2.exr'); al = next(v for q, v in O.items() if q.endswith('.A')).clip(0, 1); cv2.imwrite(f'{OUT}/{K}_fg.png', np.dstack([full, al * 255]).clip(0, 255).astype(np.uint8)); cv2.imwrite(f'{OUT}/{K}_full.jpg', full)
