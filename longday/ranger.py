"""Long video 2: US Army Ranger School. Shots, graphics and music on the words of voice 31 (witness/rs01..rs07). About half of it is our own 2D and 3D."""
SHOTS, GFX, MUSIC = [], [], []
def S(a, s, t=0, /, **k): SHOTS.append(dict(a=a, s=s, t=t, **k))
def G(c, a, b, /, **p): GFX.append((c, a, b, p))
def B(a, c, b, **p): S(a, 'black', 0, g='none', **{k: p.pop(k) for k in ('tr',) if k in p}); G(c, a, b, **p)   # a full-screen graphic
# ---- 1. the body
MUSIC += [('0', 'rs01.l4', 'pulse', .32), ('rs01.l4', 'rs01.l6', 'pulse', .24), ('rs01.l6', 'rs01.l7', 'piano.mp3', .42), ('rs01.l7', 'rs02.l1', 'epic.mp3', .45)]
S('0', 'body3d', 0, sp=1.2, z=(1, 1.03), g='none', snd='fire=.9 heart=1.3')
G('slam', 'rs01.l1:4', 'rs01.l2', w='EATING|ITSELF', s=250, y=740, hits=['rs01.l1:4', 'rs01.l1:5'])
S('rs01.l2', '957010', 99.15, sp=.6, z=(1.1, 1.2), c=(.5, .35), tr='whip', snd='wind=.6')
B('rs01.l2:1', 'sleep', 'rs01.l2:10', hit='rs01.l2:3', tr='flash')
B('rs01.l2:10', 'meals', 'rs01.l2:18', show=['rs01.l2:12', 'rs01.l2:13'], less='rs01.l2:16', tr='whipl')
S('rs01.l2:18', '957010', 28.9, z=(1.0, 1.1), c=(.7, .4), tr='whip', snd='steps=1.2 wind=.5')
S('rs01.l2:24', '957010', 116.95, z=(1.02, 1.1), c=(.6, .5), tr='punch', snd='steps')
G('num', 'rs01.l2:25', 'rs01.l3', to=90, suf=' LB', y=610, s=330, roll=.55, w='')
B('rs01.l3', 'days', 'rs01.l4', hit='rs01.l3:4', run=1.0, tr='flash')
S('rs01.l4', '957010', 129.5, z=(1.0, 1.1), c=(.4, .5), g='cold', tr='whip', snd='wind=.8')
S('rs01.l4:5', '957010', 135.2, z=(1.05, 1.16), c=(.5, .55), g='cold', tr='punch', snd='wind=.8 heart')
S('rs01.l4:10', '957010', 1.6, z=(1.0, 1.1), c=(.5, .5), tr='flash', snd='wind=.6')
G('slam', 'rs01.l4:12', 'rs01.l5', w='A|SCHOOL', s=330, y=560, hits=['rs01.l4:12', 'rs01.l4:13'])
S('rs01.l5', '990279', 61.6, z=(1.0, 1.1), c=(.4, .35), tr='whip', snd='wind=.6')
G('slam', 'rs01.l5:3', 'rs01.l5:5', w='RANGER|SCHOOL', s=230, y=730, hits=['rs01.l5:3', 'rs01.l5:4'])
B('rs01.l5:5', 'drop', 'rs01.l6', hit='rs01.l5:9', run=1.5, stay=42, w='STILL HERE', tr='flash')
S('rs01.l6', '957010', 87.1, z=(1.0, 1.1), c=(.5, .5), tr='whip', snd='wind=.6')
S('rs01.l6:8', 'tab3d', .1, sp=1.0, z=(1, 1.0), g='none', tr='flash')
S('rs01.l7', '957010', 33.9, z=(1.0, 1.1), c=(.6, .4), tr='whip', snd='wind'); S('rs01.l7:3', '957010', 84.8, z=(1.02, 1.1), c=(.6, .4), tr='whipl', snd='steps')
S('rs01.l7:5', '957010', 144.4, z=(1.02, 1.12), c=(.4, .5), g='cold', tr='punch', snd='heart')
