"""Long video 2: US Army Ranger School. Shots, graphics and music on the words of voice 31 (witness/rs01..rs07). About half of it is our own 2D and 3D."""
SHOTS, GFX, MUSIC = [], [], []
def S(a, s, t=0, /, **k): SHOTS.append(dict(a=a, s=s, t=t, **k))
def G(c, a, b, /, **p): GFX.append((c, a, b, p))
def B(a, c, b, **p): S(a, 'black', 0, g='none', **{k: p.pop(k) for k in ('tr',) if k in p}); G(c, a, b, **p)   # a full-screen graphic
# ---- 1. the body
MUSIC += [('0', 'rs01.l4', 'pulse', .32), ('rs01.l4', 'rs01.l6', 'pulse', .24), ('rs01.l6', 'rs01.l7', 'piano.mp3', .42), ('rs01.l7', 'rs02.l1', 'epic.mp3', .45)]
S('0', 'body3d', 0, sp=1.2, z=(1, 1.03), g='none', snd='fire=.9 heart=1.3')
G('slam', 'rs01.l1:4', 'rs01.l2', w='EATING|ITSELF', s=250, y=740, hits=['rs01.l1:4', 'rs01.l1:5'])
S('rs01.l2', '957010', 144.3, sp=.8, z=(1.15, 1.3), c=(.3, .45), g='cold', tr='whip', snd='wind=.6')
B('rs01.l2:2', 'sleep', 'rs01.l2:10', hit='rs01.l2:3', tr='flash')
B('rs01.l2:10', 'meals', 'rs01.l2:18', show=['rs01.l2:12', 'rs01.l2:13'], less='rs01.l2:16', tr='whipl')
S('rs01.l2:18', '957010', 28.9, z=(1.0, 1.1), c=(.7, .4), tr='whip', snd='steps=1.2 wind=.5')
S('rs01.l2:24', '957010', 115.9, z=(1.02, 1.1), c=(.6, .5), tr='punch', snd='steps')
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
S('rs01.l7', '957010', 33.9, z=(1.0, 1.1), c=(.6, .4), tr='whip', snd='wind'); S('rs01.l7:2', '957010', 84.8, z=(1.02, 1.1), c=(.6, .4), tr='whipl', snd='steps')
S('rs01.l7:5', '957010', 99.1, z=(1.05, 1.18), c=(.45, .5), tr='punch', snd='heart')
# ---- 2. the first days
MUSIC += [('rs02.l1', 'rs02.l4', 'pulse', .30), ('rs02.l4', 'rs02.l6', 'pulse', .24), ('rs02.l6', 'rs03.l1', 'epic.mp3', .42)]
S('rs02.l1', 'forest3d', 0, z=(1, 1), g='none', tr='flash', snd='forest=.8 wind=.5')
G('slam', 'rs02.l1', 'rs02.l1:5', w='DAY|ONE', s=300, y=560, hits=['rs02.l1+.1', 'rs02.l1:1'])
S('rs02.l1:7', '961422', 863, z=(1.02, 1.12), c=(.5, .4), g='cold', tr='whip', snd='steps=1.5')
S('rs02.l2', '957010', 53.4, sp=.75, z=(1, 1.1), c=(.5, .4), tr='whipl', snd='wind'); S('rs02.l2:9', '957010', 40.0, z=(1, 1.1), c=(.4, .4), tr='whip', snd='wind'); S('rs02.l2:12', '961422', 434, z=(1.05, 1.15), c=(.5, .5), tr='whip', snd='water')
S('rs02.l2:16', '961422', 549.9, sp=.8, z=(1, 1.12), c=(.6, .4), tr='punch', snd='forest'); G('slam', 'rs02.l2:18', 'rs02.l3', w='THEY FAIL|HERE', s=230, y=790, hits=['rs02.l2:18', 'rs02.l2:20'])
S('rs02.l3', '961422', 623, z=(1.02, 1.14), c=(.5, .5), tr='whip', snd='forest')
B('rs02.l3:6', 'drop', 'rs02.l4', n=10, cols=10, stay=4, hit='rs02.l3:9', run=.9, w='STILL IN', big=1.75, up=180, tr='flash')
S('rs02.l4', '957010', 57.1, z=(1.02, 1.12), c=(.55, .5), g='cold', tr='whip', snd='steps wind=.5')
B('rs02.l4:7', 'landnav', 'rs02.l4:15', go='rs02.l4:10', run=2, tr='whip')
S('rs02.l4:15', 'forest3d', 2.5, z=(1, 1), g='none', tr='flash', snd='forest heart')
B('rs02.l4:25', 'note', 'rs02.l5', w=['Lost a point', 'Used a flashlight'], show=['rs02.l4:25', 'rs02.l4:27'], head='LAND NAVIGATION', stamp='OUT', hit='rs02.l4:31', tr='whipl')
S('rs02.l5', 'log3d', .2, z=(1, 1), g='none', tr='flash', snd='wind=1.3 heart'); G('height', 'rs02.l5:5', 'rs02.l5:12')
S('rs02.l5:12', '961422', 303.2, z=(1.1, 1.22), c=(.45, .35), tr='whip', snd='wind'); S('rs02.l5:18', '961422', 294, z=(1.1, 1.25), c=(.55, .5), tr='whip', snd='wind'); S('rs02.l5:21', '990279', 169.6, z=(1.15, 1.3), c=(.48, .45), tr='whipl', snd='wind heart'); S('rs02.l5:24', '961422', 215.7, z=(1, 1.1), tr='punch', snd='splash')
S('rs02.l6', '961422', 852, z=(1.02, 1.12), c=(.5, .5), tr='whip', snd='steps=1.5'); S('rs02.l6:4', '961422', 877, z=(1.02, 1.1), c=(.5, .4), tr='punch', snd='steps=1.5'); G('num', 'rs02.l6:4', 'rs02.l6:6', to=12, suf=' MILES', y=640, s=260, roll=.4, w='')
S('rs02.l6:6', '957010', 166.2, sp=.7, z=(1.02, 1.12), c=(.3, .4), tr='whip', snd='steps=1.5'); G('num', 'rs02.l6:7', 'rs02.l6:13', to=45, suf=' LB', y=640, s=280, roll=.4, w=''); S('rs02.l6:13', '957010', 70.2, z=(1.0, 1.1), c=(.55, .5), tr='whip', snd='steps heli')
B('rs02.l6:20', 'march', 'rs03.l1', go='rs02.l6:21', run=1.6, fail='rs02.l6:24', sub='12 MILES · 45 LB', tr='flash')
# ---- 3. the hunger
MUSIC += [('rs03.l1', 'rs03.l4', 'piano.mp3', .42), ('rs03.l4', 'rs04.l1', 'pulse', .26)]
S('rs03.l1', '957010', 96.2, z=(1.02, 1.12), c=(.45, .4), g='cold', tr='whip', snd='wind'); S('rs03.l1:5', '957010', 43, z=(1.02, 1.12), c=(.6, .5), g='cold', tr='whipl', snd='wind'); S('rs03.l1:9', '957010', 91, sp=.8, z=(1, 1.12), c=(.5, .5), tr='whip', snd='forest')
S('rs03.l2', 'body3db', 0, z=(1, 1), g='none', tr='flash', snd='heart=1.3'); G('slam', 'rs03.l2:2', 'rs03.l3', w='HUNGER', s=330, y=640, hits=['rs03.l2:2'])
B('rs03.l3', 'fuel', 'rs03.l3:21', hit='rs03.l3:1', out='rs03.l3:13', tr='whip')
S('rs03.l3:21', 'body3db', 1.5, z=(1, 1), g='none', tr='flash', snd='fire heart')
S('rs03.l4:5', '957010', 141.0, sp=.5, z=(1.02, 1.12), c=(.4, .4), tr='whip', snd='wind=.5'); B('rs03.l4:12', 'fat', 'rs03.l5', hit='rs03.l4:18', drop='rs03.l4:24', tr='whip')
S('rs03.l5', 'body3db', 5.4, z=(1, 1), g='none', tr='flash', snd='fire=1.2 heart=1.3')
S('rs03.l6', '957010', 51.75, sp=.7, z=(1.02, 1.14), c=(.6, .5), tr='whip', snd='wind'); S('rs03.l6:3', '957010', 107.6, sp=.8, z=(1.02, 1.12), c=(.4, .5), g='cold', tr='punch', snd='wind'); G('num', 'rs03.l6:5', 'rs03.l6:11', to=14, pre='−', suf='%', y=620, s=320, roll=.4, w=''); B('rs03.l6:11', 'scale', 'rs03.l7', hit='rs03.l6:15', drop='rs03.l6:22', tr='whip')
S('rs03.l7', '957010', 109.6, sp=.7, z=(1.02, 1.12), c=(.35, .4), tr='whip', snd='wind'); G('slam', 'rs03.l7:7', 'rs04.l1', w='THINK', s=300, y=700, hits=['rs03.l7:8'])
# ---- 4. the real test
MUSIC += [('rs04.l1', 'rs04.l3', 'epic.mp3', .42), ('rs04.l3', 'rs05.l1', 'pulse', .27)]
S('rs04.l1', '957010', 112.3, z=(1.02, 1.12), c=(.4, .4), tr='whip', snd='wind'); S('rs04.l1:5', '961422', 583, z=(1.02, 1.12), c=(.5, .5), tr='whip', snd='forest'); S('rs04.l1:11', '957010', 102.3, z=(1.02, 1.12), c=(.6, .4), tr='punch', snd='steps'); G('slam', 'rs04.l1:14', 'rs04.l2', w='LEADERS', s=300, y=720, hits=['rs04.l1:15'])
B('rs04.l2', 'pick', 'rs04.l3', hit='rs04.l2:9', w='YOU ARE IN CHARGE', tr='flash')
S('rs04.l3', '957010', 64.9, z=(1.02, 1.12), c=(.4, .4), g='cold', tr='whip', snd='wind'); S('rs04.l3:5', '961422', 627, z=(1.02, 1.14), c=(.5, .6), g='cold', tr='whipl', snd='forest'); S('rs04.l3:12', '957010', 50, z=(1.02, 1.12), c=(.4, .5), g='cold', tr='whip', snd='heart breath')
B('rs04.l3:18', 'landnav', 'rs04.l3:27', go='rs04.l3:21', run=1.6, pts=[[260, 300], [620, 480], [1000, 330], [1390, 560]], tr='flash')
S('rs04.l3:27', '957010', 131.2, z=(1.02, 1.14), c=(.5, .5), g='cold', tr='punch', snd='mg'); S('rs04.l3:31', '957010', 164.6, z=(1.02, 1.12), c=(.5, .4), tr='whip', snd='steps=1.5')
B('rs04.l4', 'note', 'rs04.l5', w=['Plan too slow', 'Lost one team', 'Men asleep'], show=['rs04.l4+.5', 'rs04.l4+1.2', 'rs04.l4:5'], head='SQUAD LEADER', stamp='NO GO', hit='rs04.l4:6+.5', tr='whip')
S('rs04.l5', '957010', 152.2, sp=.7, z=(1.02, 1.12), c=(.4, .4), tr='whip', snd='wind'); S('rs04.l5:9', '957010', 46.9, z=(1.02, 1.12), c=(.5, .4), tr='whipl', snd='wind')
B('rs04.l5:16', 'drop', 'rs05.l1', n=10, cols=10, stay=9, hit='rs04.l5:26', run=.3, w='IN YOUR SQUAD', big=1.75, up=180, tr='flash')
# ---- 5. the mountains
MUSIC += [('rs05.l1', 'rs06.l1', 'epic.mp3', .44)]
B('rs05.l1', 'where', 'rs05.l1:8', state='Georgia', fx=.45, fy=.12, w='', hit=0, tr='flash'); S('rs05.l1:8', '957010', 11, z=(1, 1.1), c=(.4, .3), tr='whip', snd='wind'); G('slam', 'rs05.l1:8', 'rs05.l2', w='THE|MOUNTAINS', s=230, y=760, hits=['rs05.l1:8', 'rs05.l1:9'])
S('rs05.l2', '957010', 21.3, sp=.75, z=(1.02, 1.14), c=(.45, .5), tr='whip', snd='wind'); S('rs05.l2:9', '957010', 75.7, z=(1.0, 1.1), c=(.3, .4), tr='whipl', snd='wind'); S('rs05.l2:12', '957010', 78.6, z=(1.05, 1.2), c=(.6, .4), tr='punch', snd='wind heart')
S('rs05.l3', 'forest3d', 1.3, z=(1.25, 1.3), c=(.7, .5), g='none', tr='flash', snd='forest steps'); B('rs05.l3:8', 'climb', 'rs05.l4', go='rs05.l3:9', run=4.0, to=200, tr='whip')
S('rs05.l4', '957010', 23.8, sp=.42, z=(1.02, 1.14), c=(.5, .4), tr='whip', snd='steps'); S('rs05.l4:9', 'forest3d', 4.0, z=(1.0, 1.05), g='none', tr='flash', snd='forest heart')
# ---- 6. the swamp
MUSIC += [('rs06.l1', 'rs06.l3', 'pulse', .24), ('rs06.l3', 'rs06.l6', 'piano.mp3', .46), ('rs06.l6', 'rs07.l1', 'pulse', .24)]
B('rs06.l1', 'where', 'rs06.l1:6', state='Florida', fx=.18, fy=.12, w='FLORIDA', hit='rs06.l1:4', tr='flash'); S('rs06.l1:6', '961422', 354, z=(1.05, 1.15), c=(.5, .5), g='hot', tr='whip', snd='water'); S('rs06.l1:9', '990279', 188.8, z=(1, 1.1), c=(.5, .5), tr='whip', snd='heli water'); G('slam', 'rs06.l1:13', 'rs06.l2', w='MOST|DANGEROUS', s=230, y=760, hits=['rs06.l1:13', 'rs06.l1:14'])
S('rs06.l2', '957010', 37.45, sp=.5, z=(1.15, 1.25), c=(.5, .4), tr='whip', snd='water'); S('rs06.l2:5', '961422', 64, z=(1.1, 1.25), c=(.3, .5), tr='whip', snd='water'); S('rs06.l2:11', '961422', 103, z=(1.02, 1.12), c=(.5, .5), tr='whipl', snd='water')
S('rs06.l3', '961422', 42, z=(1, 1.1), g='cold', tr='flash', snd='heli rain'); G('slam', 'rs06.l3:1', 'rs06.l3:9', w='FEBRUARY|1995', s=250, y=720, hits=['rs06.l3:1', 'rs06.l3:3']); S('rs06.l3:9', '961422', 236.8, z=(1.02, 1.14), c=(.5, .5), g='cold', tr='whip', snd='water rain')
B('rs06.l3:12', 'river', 'rs06.l3:22', hit='rs06.l3:15', show=[999, 999, 999], tr='whip'); S('rs06.l3:22', 'swamp3d', .2, sp=1.2, z=(1, 1), g='none', tr='flash', snd='water=1.3 rain heart')
S('rs06.l3:36', '961422', 77, z=(1.02, 1.14), c=(.5, .5), g='cold', tr='whip', snd='water rain'); G('num', 'rs06.l3:39', 'rs06.l4', to=6, suf=' HOURS', y=600, s=300, roll=.4, w='')
S('rs06.l4', 'swamp3d', 4.0, sp=.7, z=(1.15, 1.2), c=(.5, .4), g='none', tr='flash', snd='water heart=1.2'); S('rs06.l4:15', '990279', 76.5, z=(1, 1.1), c=(.5, .5), g='cold', tr='whip', snd='water wind')
B('rs06.l5', 'four', 'rs06.l6', hit='rs06.l5:2', tr='dip')
S('rs06.l6', '961422', 96, z=(1.02, 1.12), c=(.5, .5), tr='whip', snd='water'); B('rs06.l6:8', 'river', 'rs07.l1', hit='rs06.l6:9', show=['rs06.l6:13', 'rs06.l6:17', 'rs06.l6:21'], stop='rs06.l6:27', tr='whip')
# ---- 7. six letters
MUSIC += [('rs07.l1', 'rs07.l3', 'epic.mp3', .42), ('rs07.l3', 'end', 'piano.mp3', .5)]
S('rs07.l1', '990279', 244.8, z=(1.02, 1.12), c=(.45, .4), tr='flash', snd='water'); G('slam', 'rs07.l1', 'rs07.l1:4', w='DAY|61', s=320, y=640, hits=['rs07.l1+.1', 'rs07.l1:1']); S('rs07.l1:8', '961422', 264.9, z=(1, 1.1), c=(.5, .5), tr='whip', snd='water'); S('rs07.l1:11', 'log3d', 2.6, sp=.74, z=(1, 1.02), g='none', tr='whip', snd='wind')
B('rs07.l2:1', 'drop', 'rs07.l3', hit='rs07.l2:13', run=1.2, stay=42, w='STARTED', w2='MADE IT', tr='flash')
S('rs07.l3', '957010', 142.9, sp=.5, z=(1.02, 1.12), c=(.4, .4), tr='whip', snd='wind'); S('rs07.l3:6', '961422', 601, z=(1.3, 1.45), c=(.45, .6), tr='punch', snd='wind'); S('rs07.l3:10', '990279', 31.2, z=(1, 1.1), c=(.5, .5), tr='whip', snd='crowd'); S('rs07.l3:15', 'tab3d', .7, sp=.85, z=(1, 1), g='none', tr='flash')
S('rs07.l4', '961422', 231.3, z=(1, 1.1), c=(.5, .4), tr='whip', snd='wind'); S('rs07.l4:6', '990279', 21.5, z=(1, 1.1), c=(.5, .5), tr='whip', snd='wind')
S('rs07.l5', '961422', 462, z=(1.02, 1.12), c=(.5, .5), tr='whip', snd='wind'); S('rs07.l5:8', '957010', 147.3, sp=.8, z=(1.02, 1.12), c=(.6, .4), tr='whip', snd='wind'); S('rs07.l5:14', '957010', 126, z=(1, 1.1), c=(.5, .6), tr='whipl', snd='heli'); S('rs07.l5:20', '957010', 159.2, sp=.5, z=(1, 1.14), c=(.5, .5), tr='punch', snd='heli=.7')
