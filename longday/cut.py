"""Editor for the daily long videos (real footage + 2.5D graphics). python3 longday/cut.py WORK STORY [t0 t1]
STORY = longday/<story>.py with SHOTS and GFX. WORK holds master.json (iwo/master.py), clips/<id>.mp4, gfx pngs (g/b, g/f).
Shot keys: a anchor ('usa01.l3', ':word', '+sec'), s clip, t source second, sp speed (or list [(frac, speed)] = ramp), z (from,to), c (x,y) zoom centre,
tr way in: cut whip whipl whipu punch flash glitch dip; shake; hold = freeze from this output second; m=1 people matte (words go behind them); g grade name; rev = play backwards; bl blur, dk darken."""
import glob, json, os, subprocess, sys, importlib.util
import numpy as np, cv2
from concurrent.futures import ProcessPoolExecutor
cv2.setNumThreads(1); FPS, W, H = 30, 1920, 1080
WORK, STORY = sys.argv[1], sys.argv[2]; HERE = os.path.dirname(os.path.abspath(__file__))
sp = importlib.util.spec_from_file_location('story', os.path.join(HERE, STORY + '.py')); story = importlib.util.module_from_spec(sp); sp.loader.exec_module(story)
M = json.load(open(f'{WORK}/master.json')); LINES = {l['id']: l for l in M['lines']}; END = getattr(story, 'END', None) or M['end']
def at(a):
    if isinstance(a, (int, float)): return float(a)
    off = 0.0
    if '+' in a: a, o = a.split('+'); off = float(o)
    elif '~' in a: a, o = a.split('~'); off = -float(o)          # '~' = seconds before
    if a in ('', '0'): return off
    lid, _, w = a.partition(':'); l = LINES[lid]; e = w.endswith('e'); w = w.rstrip('e')
    return (l['words'][int(w)]['e' if e else 's'] if w else l['start'] - .1) + off
def rows():
    R = [(at(s['a']), s) for s in story.SHOTS if s['a'] in (0, '0') or str(s['a']).split('.')[0].split('+')[0] in {l['ch'] for l in M['lines']}]; R.sort(key=lambda r: r[0])
    return [dict(s, i=i, f0=round(t * FPS), f1=round((R[i + 1][0] if i + 1 < len(R) else END) * FPS)) for i, (t, s) in enumerate(R)]
smooth = lambda x: x * x * (3 - 2 * x)
def grade(f, g):
    x = f.astype(np.float32) / 255
    if g == 'none': return x
    l = x.mean(2, keepdims=True); x = l + (x - l) * dict(cold=.75, hot=1.2, gas=.8).get(g, 1.12)
    x = np.clip(x, 0, 1) ** dict(gas=.92).get(g, .9); x = x + (x - .5) * .16 * (1 - np.abs(2 * x - 1))
    t = np.array(dict(cold=[1.06, 1.0, .93], hot=[.9, 1.0, 1.07], gas=[.86, 1.05, 1.0]).get(g, [.97, 1.0, 1.03]), np.float32)
    return np.clip(x * t, 0, 1)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = (1 - .26 * np.clip(((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2 - .25, 0, 1))[..., None]
def mblur(x, n, ax):
    n = int(n) | 1
    return x if n < 3 else cv2.blur(x, (n, 1) if ax == 0 else (1, n))
def png(layer, f):
    p = f'{WORK}/g/{layer}/{f:05d}.webp'; 
    if not os.path.exists(p): return None
    x = cv2.imread(p, cv2.IMREAD_UNCHANGED); return x if x.shape[2] == 4 else cv2.cvtColor(x, cv2.COLOR_BGR2BGRA)      # a full picture is saved without alpha
def over(x, p):
    if p is None: return x
    a = p[..., 3:].astype(np.float32) / 255; return x * (1 - a) + p[..., :3].astype(np.float32) / 255 * a
def srcframes(s, n):
    """source seconds for every output frame"""
    v = s.get('sp', 1); out = []; t = 0.0
    for k in range(n):
        if s.get('hold') is not None and k / FPS >= s['hold']: out.append(t); continue
        out.append(t); u = k / max(1, n)
        t += (np.interp(u, [q[0] for q in v], [q[1] for q in v]) if isinstance(v, list) else v) / FPS
    return np.array(out)
def find(i, t, d):
    """clips/ID.mp4 or a kept piece clips/ID_START.mp4 that covers t..t+d; returns path and its start"""
    if os.path.exists(f'{WORK}/clips/{i}.mp4'): return f'{WORK}/clips/{i}.mp4', 0
    c = sorted((float(p[:-4].rsplit('_', 1)[1]), p) for p in glob.glob(f'{WORK}/clips/{i}_*.mp4')); c = [q for q in c if q[0] <= t + .001]
    return (c[-1][1], c[-1][0]) if c else (f'{WORK}/clips/{i}.mp4', 0)
PL = None
def plate():
    global PL
    if PL is None:
        r = np.sqrt(((xx - W / 2) / 1300) ** 2 + ((yy - H * .42) / 850) ** 2)[..., None]; c = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (4, 2, 0)], np.float32)
        PL = np.where(r < .6, c('6d7c50') + (c('38432b') - c('6d7c50')) * r / .6, c('38432b') + (c('1e2515') - c('38432b')) * np.clip((r - .6) / .4, 0, 1))
        PL[::60] += .02; PL[:, ::60] += .02
    return PL
def pips(s, n):
    """framed windows of video on the green board: pip=[(clip, second, x, y, w, h, delay, tilt), ...]"""
    L = []
    for c, t, x, y, w, h, d, tilt in s['pip']:
        d = at(d) - s['f0'] / FPS if isinstance(d, str) else d; m = max(1, n - round(d * FPS)); path, off = find(c, t, m / FPS); cr = 1.09 if c in LB else 1
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t - off:.3f}', '-t', f'{m / FPS + .2:.3f}', '-i', path, '-vf', f"fps=30,crop=iw/{cr}:ih/{cr},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}", '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        F = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
        if len(F) < m - 2: print('PIP ENDS EARLY', s['i'], c, t, len(F) / FPS, m / FPS)
        L.append((F, x, y, w, h, d, tilt))
    def pick(k):
        X = plate().copy(); u = k / FPS
        for j, (F, x, y, w, h, d, tilt) in enumerate(L):
            e = (u - d) / .32
            if e <= 0: continue
            q = 1 - (1 - min(1, e)) ** 4; f = F[min(len(F) - 1, int((u - d) * FPS))]; b = 12; card = np.full((h + 2 * b, w + 2 * b, 3), .96, np.float32); card[b:-b, b:-b] = grade(f, '')
            z = 1 + .025 * (u - d); A = cv2.getRotationMatrix2D(((w + 2 * b) / 2, (h + 2 * b) / 2), tilt * (1 + 2.5 * (1 - q)), z); A[0, 2] += x - b + (1 - q) * (900 if x > W / 2 - w / 2 else -900); A[1, 2] += y - b
            al = cv2.warpAffine(np.ones(card.shape[:2], np.float32), A, (W, H), flags=cv2.INTER_LINEAR)[..., None]; sh = cv2.GaussianBlur(cv2.resize(np.roll(al[..., 0], 26, 0), (480, 270)), (0, 0), 7); sh = cv2.resize(sh, (W, H))[..., None]
            X = X * (1 - .55 * sh); X = X * (1 - al) + cv2.warpAffine(card, A, (W, H), flags=cv2.INTER_CUBIC) * al
        return (np.clip(X, 0, 1) * 255).astype(np.uint8)
    return pick
LB = ('888414', '888417', '888419', '888643', '888418', '888620', '588829', '887923', '887929', '889376')
def shot(s):
    n = s['f1'] - s['f0']; out = f"{WORK}/seg/{s['f0']:05d}.mp4"; key = repr((sorted((k, str(v)) for k, v in s.items() if k != 'i'), os.environ.get('GV', '')))
    stamp = [os.path.getmtime(p) for l in 'bf' for p in [f"{WORK}/g/{l}/{f:05d}.webp" for f in range(s['f0'], s['f1'], 5)] if os.path.exists(p)]; key += repr(stamp)
    if os.path.exists(out + '.key') and open(out + '.key').read() == key: return out
    T = srcframes(s, n); img = s['s'].endswith(('.jpg', '.png')); span = T[-1] + .2
    path, off = (f"{WORK}/clips/{s['s']}", 0) if img or s.get('pip') else find(s['s'], s['t'], span)
    if s.get('pip'): pick = pips(s, n); s.setdefault('g', 'none'); s.setdefault('z', (1, 1))
    elif s['s'] == 'black': src = [np.zeros((H, W, 3), np.uint8)]; pick = lambda k: src[0]
    elif img: im = cv2.imread(path); src = [im]; pick = lambda k: src[0]
    else:
        fr = 60 if T[-1] / max(1, n - 1) * FPS < .8 else 30
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{s['t'] - off:.3f}", '-t', f'{span:.3f}', '-i', path, '-vf', f"fps={fr},crop='min(iw,ih*16/9)':'min(ih,iw*9/16)',scale={W}:{H}:flags=lanczos", '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        src = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
        if len(src) == 0: print('NO FRAMES', s['i'], s['s'], s['t']); src = np.zeros((1, H, W, 3), np.uint8)
        if len(src) < T[-1] * fr - 2: print('CLIP ENDS EARLY', s['i'], s['s'], s['t'], len(src) / fr, T[-1])
        pick = lambda k: src[min(len(src) - 1, int(round((T[-1] - T[k] if s.get('rev') else T[k]) * fr)))]
    sess = None
    if s.get('m'):
        import onnxruntime as o
        so = o.SessionOptions(); so.intra_op_num_threads = 1; sess = o.InferenceSession('/tmp/seg/rvm.onnx', so); rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-threads', '1', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    z0, z1 = s.get('z', (1.0, 1.05)); cr = s.get('cr', 1.09 if s['s'] in LB and not s.get('pip') else 1.0); z0, z1 = z0 * cr, z1 * cr; cx, cy = s.get('c', (.5, .45)); tr = s.get('tr', 'cut'); rng = np.random.default_rng(s['i']); pha = None
    for k in range(n):
        u = k / max(1, n - 1); f = pick(k); z = z0 + (z1 - z0) * (smooth(u) if s.get('ez') else u); dx = dy = 0.0; bx = by = 0
        if tr == 'punch': z *= 1 + .22 * np.exp(-k / 2.2)
        q = np.exp(-k / 2.0)
        if tr == 'whip': dx += -520 * q; bx = 170 * q
        if tr == 'whipl': dx += 520 * q; bx = 170 * q
        if tr == 'whipu': dy += 380 * q; by = 150 * q
        if s.get('out') and n - k <= 5:                      # way out, matched to a whip in the next shot
            r = np.exp(-(n - k - 1) / 1.6); dx += {'whip': 420, 'whipl': -420}.get(s['out'], 0) * r; bx = 150 * r
        if s.get('shake'): a = s['shake'] * (np.exp(-k / 9) if s.get('hit') else 1); dx += a * (np.sin(k * 1.9) + rng.normal() * .5); dy += a * (np.cos(k * 2.3) + rng.normal() * .5); z *= 1 + a / 700
        z = max(z, 1 + 2 * max(abs(dx) / W if tr not in ('whip', 'whipl') and not s.get('out') else 0, abs(dy) / H if tr != 'whipu' else 0)); h0, w0 = f.shape[:2]; b = max(W / w0, H / h0) * z
        px = (W - w0 * b) * cx if abs(w0 * b - W) > .5 else 0; py = (H - h0 * b) * cy if abs(h0 * b - H) > .5 else 0
        A = np.float32([[b, 0, px + dx], [0, b, py + dy]]); f = cv2.warpAffine(f, A, (W, H), flags=cv2.INTER_CUBIC if b > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
        bk = png('b', s['f0'] + k); 
        if sess is not None:
            if s.get('hold') is None or k / FPS <= s['hold'] + .04 or pha is None:
                r = sess.run(None, dict(src=(f[..., ::-1].transpose(2, 0, 1)[None] / 255).astype(np.float32), r1i=rec[0], r2i=rec[1], r3i=rec[2], r4i=rec[3], downsample_ratio=np.array([.3], np.float32))); pha = r[1][0, 0][..., None]; rec = r[2:]
        x = grade(f, s.get('g', ''))
        if s.get('bl'): x = cv2.GaussianBlur(cv2.resize(x, (480, 270)), (0, 0), s['bl'] / 4); x = cv2.resize(x, (W, H))
        if s.get('dk'): x = x * (1 - s['dk'])
        x = x * VIG
        if bk is not None:
            x = x * (over(x, bk) * 0 + 1) if False else (over(x, bk) if pha is None else x * pha + over(x * (1 - .25 * min(1, k / 8)), bk) * (1 - pha))
        x = mblur(mblur(x, bx, 0), by, 1)
        if tr == 'glitch' and k < 7:
            for _ in range(9): y0 = rng.integers(0, H - 90); hh = rng.integers(14, 90); x[y0:y0 + hh] = np.roll(x[y0:y0 + hh], int(rng.normal() * 130 * (1 - k / 7)), 1)
            d = int(16 * (1 - k / 7)); x[..., 2] = np.roll(x[..., 2], d, 1); x[..., 0] = np.roll(x[..., 0], -d, 1)
        x = over(x, png('f', s['f0'] + k))
        if tr == 'flash': x = x + (1 - x) * .9 * np.exp(-k / 2.6)
        if tr == 'dip': x = x * min(1, k / 7)
        if s.get('fadeout') and n - k < s['fadeout'] * FPS: x = x * ((n - k - 1) / (s['fadeout'] * FPS))
        x = x + rng.normal(0, .008, (H // 2, W // 2, 1)).astype(np.float32).repeat(2, 0).repeat(2, 1)
        ff.stdin.write((np.clip(x, 0, 1) * 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait(); open(out + '.key', 'w').write(key); return out
if __name__ == '__main__':
    os.makedirs(f'{WORK}/seg', exist_ok=True); R = rows()
    json.dump(dict(end=END, shots=[dict(i=r['i'], t0=r['f0'] / FPS, t1=r['f1'] / FPS, tr=r.get('tr', 'cut'), snd=r.get('snd', ''), s=r['s'], pips=[at(q[6]) if isinstance(q[6], str) else r['f0'] / FPS + q[6] for q in r.get('pip', [])]) for r in R], gfx=[dict(c=g[0], t0=at(g[1]), t1=at(g[2]), p={k: ([at(q) for q in v] if k in ('hits', 'show') else at(v) if k in ('hit', 'less', 'go', 'fail', 'out', 'drop', 'stop', 'strike', 'pass', 'env', 'pickAt') else v) for k, v in g[3].items()}) for g in story.GFX if str(g[1]).split('.')[0].split('+')[0] in {l['ch'] for l in M['lines']} | {'0'}]), open(f'{WORK}/spec.json', 'w'))
    if 'spec' in sys.argv: print(len(R), 'shots', END); sys.exit()
    if len(sys.argv) > 4: a, b = float(sys.argv[3]), float(sys.argv[4]); R2 = [r for r in R if r['f1'] / FPS > a and r['f0'] / FPS < b]
    else: R2 = R
    if os.environ.get('SKIP'): R2 = [r for r in R2 if '3d' not in r['s'] or os.path.exists(f"{WORK}/clips/{r['s']}.mp4")]
    with ProcessPoolExecutor(4) as ex: done = list(ex.map(shot, R2))
    open(f'{WORK}/segs.txt', 'w').write(''.join(f"file '{p}'\n" for p in done))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{WORK}/segs.txt', '-c', 'copy', f'{WORK}/video.mp4'], check=True); print('video', len(done))
