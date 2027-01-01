"""Cut-out people for thumbnails: python3 thumb2.py NAME OUT.png [scale]  (drawn person on nothing, strong two-colour light)"""
import sys; K_, O_, SC_ = sys.argv[1], sys.argv[2], int((sys.argv + ['100'])[3]); sys.argv = ['x']
from shots2 import *; import comp, cv2, numpy as np
w.LIB.clear(); CB.clear(); w.S = start(FPS); hs.S = w.S; dark(.35, (.9, .9, 1)); w.S.render.film_transparent = True
P = dict(   # who, yaw, head turn, face, lights (side, energy, colour), lens, camera height, ex, options
  teen=('teen', 7, (4, 2, -6), dict(brow=1.5, wide=3.2, ir=.58, look=(9, 0), mouth='shock'), [(-1, 60, (.62, .80, 1)), (1.5, 150, (1, .55, .15))], 62, 1.25, dict(hood=True, top='#24408a')),
  mom=('mom', 0, (3, 0, 0), dict(brow=.15, look=(0, 0), mouth='grin'), [(-1, 80, (1, .95, .88)), (1, 50, (1, .95, .9))], 62, 1.2, dict(top='#19b47e')),
  spy=('mom', 0, (3, 0, 0), dict(brow=-1.3, lid=.12, look=(0, 0), mouth='line'), [(1, 70, (.45, .68, 1)), (-1, 14, (.5, .7, 1))], 62, 1.0, dict(top='#14161f')),
  mom_s=('mom', -16, (4, -6, 6), dict(brow=-1.2, lid=.25, look=(-9, 1), mouth='small'), [(-1, 80, (1, .95, .88)), (1, 40, (1, .9, .8))], 62, 1.2, dict(top='#19b47e')),
  dad_s=('dad', -16, (4, -6, -6), dict(brow=-1.2, lid=.15, look=(-8, 1), mouth='line'), [(-1, 80, (1, .95, .88)), (1, 40, (1, .9, .8))], 62, 1.25, dict(top='#ffb400')),
  teen_s=('teen', -4, (6, -4, 7), dict(brow=1.5, wide=3.2, ir=.58, look=(10, -1), mouth='shock'), [(-1, 90, (1, .95, .9)), (1, 50, (1, .9, .8))], 62, 1.25, dict(hood=True, top='#2450c8')),
  pair_m=('mom', -10, (5, 0, 0), dict(brow=-1), [(-1, 50, (1, 1, 1))], 34, 1, {}), pair_d=('dad', -6, (5, 0, 0), dict(brow=-1), [(-1, 50, (1, 1, 1))], 34, 1, {}))
n, yaw, head, fc, li, lens, ex, op = P[K_]
E = who(60, n, (0, .9, 0), yaw, 'q_Idle_Loop', 30, face=fc, head=head, **op); f = 30; w.S.frame_set(f); [q(f) for q in CB]; bpy.context.view_layer.update()
G = bpy.data.objects[E['head']]; h = sum((c.matrix_world.translation for c in G.children), V()) / max(1, len(G.children)); h = V((h.x, h.y, h.z + .03))
for s, e, c in li: area(h + V((s * 1.1, -.9 if abs(s) < 1.2 else .35, .5)), h, e, .6, c)
dz = 0 if lens > 50 else -.42; cam((h.x, h.y - 1.45 if lens > 50 else h.y - 3.0, h.z + dz + .02), (h.x, h.y, h.z + dz), lens, 16); passes(); render('/tmp/th_%s.exr' % K_, SC_, 20, (4, 60), threads=2)
O = comp.rd('/tmp/th_%s.exr' % K_); x = comp.film(comp.toonize(O, ex * 1.15, lw=.9)); m = np.clip(O.get('toon.X', O.get('toon.V', O.get('toon'))), 0, 1); r = max(1, int(4 * m.shape[1] / 1920)); a = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)), (0, 0), .8)
g = x @ np.array([.3, .59, .11]); x = g[..., None] + (x - g[..., None]) * 1.3; cv2.imwrite(O_, (np.dstack([x[..., ::-1], a]).clip(0, 1) * 255).astype(np.uint8))
