"""What If 3D: humans in the jungle, animals in the cities. Serious opening (35 s), all pictures our own 3D (wj/dark.py). CH=jungle02"""
import os
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'wj/snd/'); SHOTS, GFX, MUSIC, SFX = [], [], [], []
END = 35.4; V = .35
def S(a, s, t=0, /, **k): SHOTS.append(dict(a=f'jungle02.l1+{a + .1 - V:.3f}' if a else '0', s=s, t=t, g='none', z=(1, 1), **k))
def G(c, a, b, /, **p): GFX.append((c, a, b, p))
S(0, 'N1', 0, snd='wind=1.5'); S(3.47, 'N2', 0, snd='wind=1.2'); S(5.02, 'N5', .1, snd='wind')
S(6.72, 'N3', 0, tr='flash', snd='wind=1.2'); S(8.52, 'N4', 0, snd='wind=1.2')
S(11.62, 'J1', 0, tr='dip', snd='wind forest=.7'); S(15.05, 'J2', 0, snd='forest=.9 steps=.5'); S(17.4, 'J3', 0, snd='forest=.8'); S(19.2, 'J5', 0, snd='forest=.8')
S(22.0, 'J4', 0, snd='forest=.6 water=.5'); S(24.1, 'M1', 0, tr='dip'); S(26.1, 'M2', 0); S(27.9, 'M3', 0)
S(29.05, 'N6', 0, tr='dip', snd='wind=1.3'); S(30.72, 'M4', 0, tr='dip', fadeout=1.0)
G('low', .7, 3.3, w='NEW YORK', sub='5:02 AM', bar=300)
G('slam', 16.5, 18.95, w='NO WALLS|NO MEDICINE|NO FIRE', hits=[16.62, 17.42, 18.32], s=120, y=840, gap=34)
MUSIC += [(0, 29.0, D + 'unforgiving.ogg', .55, 8), (29.0, 'end', D + 'unforgiving.ogg', .7, 40)]
SFX += [(5.15, D + 'tiger.ogg', 1.3), (24.0, D + 'crickets.ogg', .2, 0, 5.2), (30.6, D + 'crickets.ogg', .22, 0, 4.9), (26.0, D + 'jaguar.ogg', .8), (27.9, D + 'heart.ogg', .8), (31.0, D + 'heart.ogg', .8), (32.3, D + 'heart.ogg', .9), (33.5, D + 'heart.ogg', 1.), (32.9, D + 'jaguar.ogg', .45)]
SFX += [(t, D + 'step.ogg', g) for t, g in ((6.9, .8), (7.55, .8), (8.2, .7), (8.95, .5), (9.7, .45), (10.5, .4), (29.3, .5), (30.0, .5))]
