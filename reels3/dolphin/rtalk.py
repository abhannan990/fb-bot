"""lines on the timeline -> /tmp/rvoice.wav, rjaw.json, rlines.json.   python rtalk.py MA_SEED KID_SEED"""
import json, sys, re, subprocess, numpy as np
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d
R, FPS = 48000, 24; SEED = dict(ma=sys.argv[1], kid=sys.argv[2]); OUT = '/home/user/qv/out/'
L = eval('dict('+re.search(r"LEN = dict\((.*)\)", open('/home/user/dol/reel.py').read()).group(1)+')'); C = {}; t0 = 0
for k, v in L.items(): C[k] = t0; t0 += round(v*24)/24
#        who, words, shot, start in shot, level, caption
LINES = [('ma', 'wake up', 'R04', .50, 1.1, 'WAKE UP!'), ('ma', "swim don't look back", 'C1', .18, 1.1, "SWIM! DON'T LOOK BACK!"), ('kid', "mama it's right behind us", 'C2', .10, 1, "MAMA, IT'S RIGHT BEHIND US!"), ('ma', 'stay under me', 'C3', .30, 1, 'STAY UNDER ME!'), ('kid', "i can't i can't", 'C4', .05, 1, "I CAN'T! I CAN'T!"),
 ('ma', 'listen to me when i say now go left', 'C5', .10, 1, 'LISTEN TO ME.|WHEN I SAY NOW, GO LEFT.'), ('ma', 'now', 'C6', .80, 1.25, 'NOW!'), ('kid', 'mama', 'C7', .35, 1.1, 'MAMA!'), ('kid', 'mama get up', 'R13', .70, .8, 'MAMA... GET UP.'), ('ma', 'no', 'R14', 1.18, 1, 'NO.'), ('kid', 'is it gone', 'R18', .55, .75, 'IS IT GONE?'), ('ma', 'for tonight', 'R18', 2.15, .75, 'FOR TONIGHT.')]
rd = lambda k: np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', OUT+f'{k}_{SEED[k]}.wav', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float)
W = {k: json.load(open(OUT+f'{k}_{SEED[k]}.json')) for k in SEED}; A = {k: rd(k) for k in SEED}; cl = lambda w: re.sub(r"[^a-z']", '', w.lower().replace('’', "'")); P = dict(ma=0, kid=0)
def edges(k, i, j):
    a = A[k]; e = np.sqrt(np.convolve(a**2, np.ones(480)/480, 'same')); q = e < .008; w = W[k]; lo = w[i-1][2] if i else 0; hi = w[j+1][1] if j+1 < len(w) else len(a)/R; s = int(max(0, w[i][1]-.03)*R); t = int(min(hi, w[j][2]+.02)*R); lim = int((lo+(w[i][1]-lo)*.4)*R) if i else 0
    while s > lim and not q[max(0, s-1200):s+1].all(): s -= 240
    while s < t and q[s:s+960].all(): s += 240
    lim = int((w[j][2]+max(0, hi-w[j][2])*.75)*R)
    while t < min(lim, len(a)-1) and not q[t:t+1200].all(): t += 240
    return s, t
out = np.zeros(int(t0*R)); J = {}; info = []
for k, txt, sh, st, lv, cap in LINES:
    ws = txt.split(); i = P[k]
    while i+len(ws) <= len(W[k]) and [cl(x[0]) for x in W[k][i:i+len(ws)]] != ws: i += 1
    if i+len(ws) > len(W[k]): print('MISSING', k, txt, '| heard:', ' '.join(x[0] for x in W[k][P[k]:])); continue
    j = i+len(ws)-1; P[k] = j+1; s, t = edges(k, i, j); x = A[k][s:t].copy(); f = int(.010*R); room = L[sh]-st+(.25 if sh != 'C5' else 0); d = len(x)/R; r = 1
    if d > room: r = min(1.28, d/room); wavfile.write('/tmp/_l.wav', R, (np.clip(x, -1, 1)*32767).astype(np.int16)); x = np.frombuffer(subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', '/tmp/_l.wav', '-af', f'atempo={r}', '-f', 'f32le', '-ac', '1', '-ar', str(R), '-'], capture_output=True).stdout, np.float32).astype(float)
    x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); x *= .12*lv/np.sqrt(np.mean(x[np.abs(x) > .01]**2)); p = int((C[sh]+st)*R); n = min(len(x), len(out)-p); out[p:p+n] += x[:n]; info.append(dict(who=k, t=round(C[sh]+st, 2), e=round(C[sh]+st+len(x)/R, 2), cap=cap)); print(k, cap, sh, st, '->', round(st+len(x)/R, 2), 'of', L[sh], 'tempo', round(r, 2))
    a = J.setdefault(sh, {}).setdefault(k, [0]*(round(L[sh]*24)+3))
    for fr in range(len(a)):
        c = int((fr/FPS-st)*R)
        if 0 <= c < len(x): a[fr] = max(a[fr], float(np.sqrt(np.mean(x[max(0, c-900):c+900]**2))))
for sh in J:
    for k in J[sh]: q = gaussian_filter1d(np.clip(np.array(J[sh][k])/.17, 0, 1)**.75*11, .8); J[sh][k] = [round(float(v), 2) if v > .15 else 0 for v in q]
json.dump(J, open('/home/user/dol/rjaw.json', 'w')); json.dump(info, open('/home/user/dol/rlines.json', 'w')); wavfile.write('/tmp/rvoice.wav', R, (np.clip(out, -1, 1)*32767).astype(np.int16))
