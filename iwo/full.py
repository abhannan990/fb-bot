"""Whole "Tank With No Cannon" video in the v2 style (24 Dec 2026, abdul: "Ok done make full" after the chapter-2 sample v2).
Real 1945 footage (iwo/edit.py) + our 3D shots and graphics (reels3/iwolong, LONG mode) + sound design (iwo/full_sound.py).
  python3 iwo/full.py timing  WORK     -> reels3/iwolong/src/timing.js (every shot of the engine, absolute times) + WORK/plan_t.json
  python3 iwo/full.py render  WORK     -> WORK/r3d/seg_<i>.mp4 (3D shots) + WORK/gfx/<i>/f_<frame>.png (graphics over footage), 4 browsers
  python3 iwo/full.py join    WORK     -> WORK/picture.mp4 (footage with graphics + 3D shots), then WORK/final.mp4 with WORK/mix.wav
WORK needs master.json + voice.wav (iwo/master.py, VDIR=v31) and video.mp4 + rows.json (iwo/edit.py, SHD=1 NOLABELS=1).
Hit names: 'iwo03.l10' = line start, 'iwo03.l10@hundred' = that word (first match), used by the engine as hit('...')."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ENG = os.path.join(REPO, 'reels3/iwolong'); FPS = 30
W = sys.argv[2]; M = json.load(open(os.path.join(W, 'master.json'))); LINES = {l['id']: l for l in M['lines']}; END = M['end']
norm = lambda w: re.sub(r"[^a-z0-9']", '', w.lower())
def T(a):
    """'iwo03.l10' line start, 'iwo03.l10$' line end, 'iwo03.l10@word' word start, '+0.3' / '-0.2' offsets, or a number."""
    if isinstance(a, (int, float)): return float(a)
    m = re.match(r'^(.*?)((?:[+-]\d+(?:\.\d+)?)*)$', a); base, off = m.group(1), sum(float(x) for x in re.findall(r'[+-]\d+(?:\.\d+)?', m.group(2)))
    if base == 'END': return END + off
    if '@' in base:
        lid, w = base.split('@'); ws = [x for x in LINES[lid]['words'] if norm(x['w']) == norm(w)]
        if not ws: raise KeyError(f'word {w} not in {lid}: ' + ' '.join(x['w'] for x in LINES[lid]['words']))
        return ws[0]['s'] + off
    if base.endswith('$'): return LINES[base[:-1]]['end'] + off
    return LINES[base]['start'] + off

# ---------- our 3D shots (they replace the footage in their time range) ----------
CH2 = ['map', ('film', 'airfield'), 'photo', ('film', 'beach'), 'shore', 'men', ('film', 'dig'), 'tunnels', 'tunnel', 'suribachi', ('film', 'arcs'), 'vow']
S3D = [('iwo01.l6-0.25', 'iwo01.l7-0.25', 'row8', None),
       ('iwo01.l10@under-1.1', 'iwo02.l1-0.85', 'dive', None)]
S3D += [(f'iwo02.l{i + 1}-0.25' if i else 'iwo02.l1-0.85', f'iwo02.l{i + 2}-0.25' if i < 11 else 'iwo03.l1-0.25', *(k if isinstance(k, tuple) else (k, None))) for i, k in enumerate(CH2)]
S3D += [('iwo03.l1@Then-0.2', 'iwo03.l3-0.2', 'shelling', None), ('iwo03.l3-0.2', 'iwo03.l4-0.12', 'untouched', None),
        ('iwo03.l8-0.2', 'iwo03.l9@Mortars-0.1', 'openfire', None),
        ('iwo04.l2-0.12', 'iwo04.l4-0.12', 'cavecut', 'shell'), ('iwo04.l6-0.12', 'iwo04.l9-0.12', 'cavecut', 'man'), ('iwo04.l10-0.12', 'iwo05.l1-0.12', 'cavecut', 'need'),
        ('iwo05.l8-0.12', 'iwo05.l9-0.12', 'range', None), ('iwo05.l9-0.12', 'iwo05.l10-0.12', 'cavecut', 'flame'),
        ('iwo06.l1-0.12', 'iwo06.l2-0.12', 'eight', None), ('iwo06.l4-0.12', 'iwo06.l8-0.12', 'team', None),
        ('iwo07.l2-0.12', 'iwo07.l5-0.12', 'threats', None), ('iwo07.l6-0.12', 'iwo07.l9-0.12', 'armour', None),
        ('iwo08.l2-0.12', 'iwo08.l4-0.12', 'grinder', None), ('iwo08.l4-0.12', 'iwo08.l6-0.12', 'force', None), ('iwo08.l9-0.12', 'iwo08.l10-0.12', 'fuel', None),
        ('iwo09.l5-0.12', 'iwo09.l6-0.12', 'dots', None)]
# chapter-2 sample hit names (engine uses the short names there)
CH2HITS = dict(miles=('l1', 'miles'), airfields=('l2', 'airfields'), sent=('l3', 'sent'), beaches=('l4', 'beaches'), shore=('l5', 'shore'), night=('l5', 'night'),
               thousand=('l6', 'thousand'), underground=('l6', 'underground'), sulphur=('l7', 'sulphur'), eleven=('l8', 'eleven'), eight=('l9', 'eight'),
               fourteen=('l9', 'fourteen'), exits=('l9', 'exits'), seven=('l10', 'seven'), hidden=('l11', 'hidden'), fire=('l11', 'fire'), vow=('l12', 'vow'),
               kill=('l12', 'kill'), ten=('l12', 'ten'), enemy=('l12', 'enemy'))
# ---------- graphics over footage (time anchors; the footage row holding 'at' carries them) ----------
L_ = lambda at, txt, sub, until=None, col=None: dict(type='lower', at=at, until=until or f'{at}+4.2', txt=txt, sub=sub, **({'col': col} if col else {}))
GFX = [L_('iwo01.l1+0.4', 'IWO JIMA · FEBRUARY 1945', 'THE PACIFIC'),
       L_('iwo01.l5@nozzle-0.2', 'A NOZZLE, NOT A CANNON', 'INSIDE THE BARREL', 'iwo01.l5@fired-0.2', '#ff8a2a'),
       dict(type='title', at='iwo01.l9+0.2', until='iwo01.l10-0.3', txt='THE TANK WITH NO CANNON', sub='THE FLAME TANKS OF IWO JIMA'),
       L_('iwo03.l4@morning-0.2', '19 FEBRUARY 1945', 'D-DAY'),
       L_('iwo03.l6@soft-0.2', 'SOFT VOLCANIC SAND', 'BOOTS SANK IN', 'iwo03.l7-0.3'),
       L_('iwo03.l7@dug-0.2', 'STUCK IN THE SAND', 'TANKS', 'iwo03.l8-0.3', '#ff8a2a'),
       dict(type='count', at='iwo03.l10@first-0.2', hit='iwo03.l10@hundred', until='iwo03.l11-0.3', to=2400, step=10, fmt='{n}+', sub='MARINES HIT IN 24 HOURS', col='#ff4b3a'),
       L_('iwo03.l11+0.2', 'NOT ONE ENEMY IN SIGHT', 'THE MEN FIRING', 'iwo04.l1-0.2', '#ff4b3a'),
       L_('iwo04.l4', 'ARTILLERY: THE SAME', 'SHELLS DID NOTHING', 'iwo04.l5-0.2'),
       L_('iwo04.l5', 'THE JOB FELL TO MEN ON FOOT', 'NO OTHER WAY', 'iwo04.l6-0.2'),
       dict(type='count', at='iwo04.l9@ninety-0.6', hit='iwo04.l9@percent', until='iwo04.l10-0.3', to=92, fmt='{n}%', sub="OF ONE BATTALION'S FLAMETHROWER MEN LOST", col='#ff4b3a'),
       L_('iwo05.l1@Seabees-0.3', 'THE NAVY SEABEES', 'HAWAII · 1944', 'iwo05.l2-0.2'),
       L_('iwo05.l2', 'BUILDERS · MECHANICS · WELDERS', 'THE SEABEES', 'iwo05.l3-0.2'),
       L_('iwo05.l3@Unmacht-0.3', 'COL. GEORGE UNMACHT', 'US ARMY', 'iwo05.l3@pulled-0.2'),
       L_('iwo05.l3@pulled-0.1', 'MAIN GUN OUT', 'STEP 1', 'iwo05.l4-0.2', '#ff8a2a'),
       L_('iwo05.l4', 'MARK 1 FLAMETHROWER IN', 'STEP 2', 'iwo05.l5-0.2', '#ff8a2a'),
       L_('iwo05.l5', 'STILL LOOKED LIKE A NORMAL BARREL', 'FROM FAR AWAY', 'iwo05.l6-0.2'),
       L_('iwo05.l6', 'FUEL TANKS + COMPRESSED AIR', 'INSIDE THE HULL', 'iwo05.l7-0.2'),
       dict(type='count', at='iwo05.l7+0.3', hit='iwo05.l7@fifty', until='iwo05.l7@eleven-0.4', to=150, fmt='{n} LB', sub='OF WELDING ROD PER TANK'),
       dict(type='count', at='iwo05.l7@eleven-0.3', hit='iwo05.l7@connections', until='iwo05.l8-0.2', to=1100, step=10, fmt='{n}', sub='ELECTRICAL CONNECTIONS'),
       L_('iwo05.l10@flame-0.3', 'THE FLAME TANK', 'WHAT THE MARINES CALLED IT', 'iwo06.l1-0.3', '#ff8a2a'),
       L_('iwo06.l2', 'HELD BACK AT FIRST', 'NOBODY KNEW HOW TO USE THEM', 'iwo06.l3-0.2'),
       L_('iwo06.l3@third-0.3', 'DAY 3', 'INTO ACTION', 'iwo06.l4-0.2', '#ff8a2a'),
       L_('iwo06.l8@deep-0.3', 'WHERE NO SHELL COULD REACH', 'DEEP INSIDE THE CAVE', 'iwo06.l9-0.2', '#ff8a2a'),
       dict(type='big', at='iwo06.l9@minutes-1.0', until='iwo06.l10-0.2', txt='FROM 1 DAY TO MINUTES', sub='POSITIONS THAT HAD STOPPED A WHOLE COMPANY'),
       L_('iwo06.l10', 'WORD SPREAD FAST', 'ALONG THE LINE', 'iwo07.l1-0.4'),
       dict(type='big', at='iwo07.l1', until='iwo07.l2-0.15', txt='THE JAPANESE ANSWERED', sub='', col='#ff4b3a'),
       L_('iwo07.l5', 'THE CREWS FOUGHT BACK', 'WITH WHATEVER THEY HAD', 'iwo07.l6-0.2'),
       dict(type='count', at='iwo07.l9@Forty-0.6', hit='iwo07.l9@American', until='iwo07.l10-0.3', to=44, fmt='{n} TANKS DESTROYED', sub='ON IWO JIMA', col='#ff4b3a'),
       L_('iwo07.l10@dragging-0.2', 'DRAG BACK · FIX · SEND FORWARD', 'THE CREWS KEPT GOING', 'iwo08.l1-0.4'),
       L_('iwo08.l1@late-0.2', 'LATE FEBRUARY 1945', 'THE WORST GROUND ON THE ISLAND', 'iwo08.l2-0.3'),
       L_('iwo08.l6', 'IF A FLAME TANK WAS COMING, THEY WAITED', 'THE RIFLEMEN LEARNED', 'iwo08.l7-0.2', '#ff8a2a'),
       L_('iwo08.l7', 'NO ATTACK UNTIL ONE SHOWED UP', 'SOME UNITS', 'iwo08.l8-0.2', '#ff8a2a'),
       L_('iwo08.l8', 'ONE CAVE AFTER ANOTHER', 'BURNED THROUGH', 'iwo08.l9-0.2', '#ff8a2a'),
       L_('iwo08.l10', 'EVERY GALLON CAME OVER THE BEACH', 'THE SAME BLACK SAND', 'iwo09.l1-0.5'),
       L_('iwo09.l1', '16 MARCH 1945', 'DECLARED SECURE', 'iwo09.l1@But-0.1'),
       L_('iwo09.l2', 'NIGHT OF 25 MARCH', 'ABOUT 300 MEN · ONE LAST ATTACK', 'iwo09.l3-0.2', '#ff4b3a'),
       dict(type='count', at='iwo09.l3@officially-0.4', hit='iwo09.l3@six', until='iwo09.l4-0.2', to=36, fmt='DAY {n}', sub='26 MARCH 1945 · THE BATTLE IS OVER'),
       dict(type='count', at='iwo09.l4-0.1', hit='iwo09.l4@thousand', until='iwo09.l5-0.2', to=6821, step=1, fmt='{n}', sub='AMERICANS KILLED', col='#ffffff'),
       L_('iwo09.l6', "GEN. KURIBAYASHI'S BODY", 'NEVER FOUND', 'iwo09.l7-0.2'),
       L_('iwo09.l7@Frank-0.4', 'CAPT. FRANK CALDWELL', '26TH MARINES · COMPANY COMMANDER', 'iwo09.l8-0.2'),
       dict(type='quote', at='iwo09.l10-0.1', until='iwo09.l11-0.3', lines=['In my view, it was the flame tank,', 'more than any other supporting arm,', 'that won this battle.'],
            lt=['iwo09.l10', 'iwo09.l10@more', 'iwo09.l10@that'], by='CAPT. FRANK CALDWELL · 26TH MARINES'),
       L_('iwo09.l11', 'EIGHT TANKS', 'BUILT BY MECHANICS', 'iwo09.l12-0.2', '#ff8a2a'),
       dict(type='title', at='iwo09.l12$+0.2', until='END+5', txt='THE TANK WITH NO CANNON', sub='IWO JIMA · 1945')]

def plan():
    shots = sorted([(round(T(a) * FPS) / FPS, round(T(b) * FPS) / FPS, k, w) for a, b, k, w in S3D])
    for i in range(len(shots) - 1): assert shots[i][1] <= shots[i + 1][0] + 1e-6, ('overlap', shots[i], shots[i + 1])
    rows = json.load(open(os.path.join(W, 'rows.json')))
    # footage intervals = rows minus 3D ranges
    out = [dict(start=a, end=b, kind=k, which=w, p={}) for a, b, k, w in shots]
    items = []
    for g in GFX:
        g = dict(g);
        for f in ('at', 'until', 'hit'):
            if f in g: g[f] = round(T(g[f]), 3)
        if 'lt' in g: g['lt'] = [round(T(x), 3) for x in g['lt']]
        items.append(g)
    cuts = sorted({0.0, END} | {r['t0'] for r in rows} | {s['start'] for s in out} | {s['end'] for s in out})
    film = []
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 1e-6 or any(s['start'] <= a + 1e-6 and b <= s['end'] + 1e-6 for s in out): continue
        its = [g for g in items if g['at'] < b and g.get('until', 1e9) > a]
        film.append(dict(start=a, end=b, kind='film', which='items' if its else 'none', p=dict(items=its) if its else {}))
    used = {id(g) for f in film for g in f['p'].get('items', [])}
    for g in items:
        if id(g) not in used: print('GFX NOT ON FOOTAGE (inside a 3D shot?):', g.get('txt') or g.get('fmt'), g['at'])
    allp = sorted(out + film, key=lambda s: s['start'])
    return allp

def hits():
    names = set(re.findall(r"hit\('([^']+)'", open(os.path.join(ENG, 'src/longshots.js')).read()))
    H = {}
    for n in sorted(names):
        if n in CH2HITS: lid, w = CH2HITS[n]; H[n] = round(T(f'iwo02.{lid}@{w}'), 3)
        elif n.startswith('iwo'):
            try: H[n] = round(T(n), 3)
            except Exception as e: print('HIT?', n, e)
    return H

def win(s):   # part of a footage shot where its graphics are on screen (frames outside it need no graphics layer)
    a, b = s['start'], s['end']; its = s['p']['items']
    wa = max(a, min(it['at'] for it in its) - 0.2); wb = min(b, max(it.get('until', b) for it in its) + 0.6)
    return round(wa * FPS) / FPS, round(wb * FPS) / FPS
cmd = sys.argv[1]
if cmd == 'timing':
    P = plan(); json.dump(P, open(os.path.join(W, 'plan_t.json'), 'w'), indent=0)
    PT = [[round(s['start'], 4), round(s['end'], 4), s['kind'], s['which'], s['p']] for s in P]
    open(os.path.join(ENG, 'src/timing.js'), 'w').write(f'export const PLAN_T = {json.dumps(PT)};\nexport const DUR = {END};\nexport const HITS = {json.dumps(hits())};\n')
    n3 = [s for s in P if s['kind'] != 'film']; ng = [s for s in P if s['which'] == 'items']
    print(len(P), 'shots;', len(n3), '3D =', round(sum(s['end'] - s['start'] for s in n3), 1), 's;', len(ng), 'footage+graphics =', round(sum(s['end'] - s['start'] for s in ng), 1), 's; end', END)
elif cmd == 'render':
    P = json.load(open(os.path.join(W, 'plan_t.json'))); NP = int(os.environ.get('NP', '4'))
    env = dict(os.environ, WIDE='1', LONG='1', DPR=os.environ.get('DPR', '1.5'), GL='swiftshader')
    jobs3 = [(i, s) for i, s in enumerate(P) if s['kind'] != 'film']; jobsg = [(i, s) for i, s in enumerate(P) if s['which'] == 'items']
    only = os.environ.get('ONLY');
    if only: keep = {int(x) for x in only.split(',')}; jobs3 = [j for j in jobs3 if j[0] in keep]; jobsg = [j for j in jobsg if j[0] in keep]
    # balance by length: NP 3D workers, then NP graphics workers
    def split(jobs):
        b = [[] for _ in range(NP)]; tot = [0.0] * NP
        for j in sorted(jobs, key=lambda j: -(j[1]['end'] - j[1]['start'])): k = tot.index(min(tot)); b[k].append(j); tot[k] += j[1]['end'] - j[1]['start']
        return [x for x in b if x]
    def run3(batch):
        spec = ','.join(f"{round(s['start'] * 1000)}:{s['start']}:{s['end']}" for i, s in batch)   # file id = start in ms (stable when footage rows change)
        return subprocess.run(['node', 'render.mjs', 'vranges', os.path.join(W, 'r3d'), str(FPS), spec], cwd=ENG, env=env, capture_output=True, text=True).stdout[-600:]
    def rung(batch):
        o = ''
        for i, s in batch:
            d = os.path.join(W, 'gfx', str(round(s['start'] * 1000)))
            if os.path.exists(os.path.join(d, 'done')): continue
            wa, wb = win(s)
            r = subprocess.run(['node', 'render.mjs', 'frames', d, str(FPS), str(wa), str(wb)], cwd=ENG, env=dict(env, LAYER='text'), capture_output=True, text=True); o += r.stdout[-200:] + r.stderr[-200:]
            open(os.path.join(d, 'done'), 'w').write('1')
        return o
    if os.environ.get('PART', '3d') == '3d':
        with ThreadPoolExecutor(NP) as ex:
            for r in ex.map(run3, split(jobs3)): print(r)
    else:
        with ThreadPoolExecutor(NP) as ex:
            for r in ex.map(rung, split(jobsg)): print(r[-300:])
elif cmd == 'join':
    P = json.load(open(os.path.join(W, 'plan_t.json'))); V = os.path.join(W, 'video.mp4'); os.makedirs(os.path.join(W, 'parts'), exist_ok=True)
    def part(ix):
        i, s = ix; a, b = s['start'], s['end']; n = round(b * FPS) - round(a * FPS); out = os.path.join(W, 'parts', f'{i:04d}.mp4')
        if os.path.exists(out) and os.path.getsize(out) > 1000: return out
        if s['kind'] != 'film':
            sp = [os.path.join(W, d, f"seg_{round(s['start'] * 1000):03d}.mp4") for d in ('r3d', 'r3d_b')]; sp = [x for x in sp if os.path.exists(x)]
            if not sp: print('MISSING 3D', i, s['kind']); return None
            src = ['-i', sp[0]]; vf = 'null'
        elif s['which'] == 'items':
            wa, wb = win(s); f0, f1 = round(wa * FPS) - round(a * FPS), round(wb * FPS) - round(a * FPS)
            src = ['-ss', f'{a:.3f}', '-i', V, '-framerate', str(FPS), '-start_number', str(round(wa * FPS)), '-i', os.path.join(W, 'gfx', str(round(a * 1000)), 'f_%05d.png')]
            pre, post = f0 > 0, f1 < n; ks = (['p'] if pre else []) + ['m'] + (['q'] if post else [])
            g = f"[0:v]scale=1920:1080,setsar=1,format=yuv420p,split={len(ks)}" + ''.join(f'[{k}]' for k in ks) + ';' if len(ks) > 1 else "[0:v]scale=1920:1080,setsar=1,format=yuv420p[m];"
            if pre: g += f"[p]trim=end_frame={f0},setpts=PTS-STARTPTS[p1];"
            g += f"[m]trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS[m1];"
            if post: g += f"[q]trim=start_frame={f1},setpts=PTS-STARTPTS[q1];"
            g += "[1:v]scale=1920:1080[g];[m1][g]overlay=0:0:format=auto:eof_action=pass,format=yuv420p[m2];"
            ps = (['[p1]'] if pre else []) + ['[m2]'] + (['[q1]'] if post else [])
            g += ''.join(ps) + f"concat=n={len(ps)}:v=1:a=0[v]" if len(ps) > 1 else ''.join(ps) + "null[v]"
            vf = None
        else: src = ['-ss', f'{a:.3f}', '-i', V]; vf = 'null'
        fc = ['-filter_complex', g, '-map', '[v]'] if vf is None else ['-vf', 'scale=1920:1080,setsar=1,format=yuv420p']
        subprocess.run(['ffmpeg', '-v', 'error', '-y', *src, *fc, '-frames:v', str(n), '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-r', str(FPS), out], check=True)
        return out
    with ThreadPoolExecutor(4) as ex: parts = list(ex.map(part, enumerate(P)))
    if None in parts: sys.exit('3D shots missing, parts so far are cached')
    open(os.path.join(W, 'parts.txt'), 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(W, 'parts.txt'), '-c', 'copy', os.path.join(W, 'picture.mp4')], check=True)
    mix = os.path.join(W, 'mix.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(W, 'picture.mp4'), '-i', mix, '-vf', f'fade=t=in:st=0:d=0.4,fade=t=out:st={END - 1.6}:d=1.6',
                    '-map', '0:v', '-map', '1:a', '-t', f'{END:.3f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '16M', '-bufsize', '32M', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', os.path.join(W, 'final.mp4')], check=True)
    print('final', os.path.join(W, 'final.mp4'))
