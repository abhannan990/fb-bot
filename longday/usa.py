"""Long video 1: how an ordinary person becomes a US soldier. Shots, graphics and music on the words of voice 31 (witness/usa01..usa10)."""
ST = ['RECRUITER', 'MEPS', 'RECEPTION', 'DAY ZERO', 'THE GAS', 'THE RIFLE', 'GRENADE', 'THE FORGE', 'SOLDIER']
SHOTS, GFX, MUSIC = [], [], []
def S(a, s, t=0, **k): SHOTS.append(dict(a=a, s=s, t=t, **k))
def G(c, a, b, **p): GFX.append((c, a, b, p))
MUSIC += [('0', 'usa01.l4:16', 'pulse', .30), ('usa01.l5', 'usa01.l7~0.2' if 0 else 'usa01.l7', 'piano.mp3', .34), ('usa01.l7', 'usa02.l1', 'epic.mp3', .42)]
