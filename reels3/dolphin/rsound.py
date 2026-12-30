"""the reel mix. recorded sounds + free music.  python rsound.py out.wav"""
import re
s = open('/home/user/dol/sound.py').read(); i = s.index('N = len(mix)'); L = eval('dict('+re.search(r"LEN = dict\((.*)\)", open('/home/user/dol/reel.py').read()).group(1)+')'); t0 = 0; C = {}
for k, v in L.items(): C[k] = t0; t0 += round(v*24)/24
exec(s[:i].replace('LEN = 20.0', f'LEN = {t0}')); N = len(mix); T = np.arange(N)/R
low = lambda x, f, n=3: flt(x, 'lowpass', f, n)
env = lambda *p: np.interp(T, [a for a, _ in p], [b for _, b in p])[:, None]
def drive(x, k): return np.tanh(x/np.abs(x).max()*k)
def boom(t, k, db, f=900, d=2.6, pan=0, src='thr/explosion.wav'): x = low(speed(rd(src), k), f)[:int(d*R)]; add(verb(fade(norm(drive(x, 2.2), db), .003, min(d*.5, len(x)/R*.4)), 1.8, .35), t, pan)
def rise(a, b, db): n = int((b-a)*R); x = loop(rd('wat/swim.wav'), n, .3); q = np.linspace(0, 1, n); y = low(x, 500)*(1-q)+low(x, 3200)*q; add(norm(y, db)*q**3*1.8, a)
def bub(t, db, k=.6, f='wat/bubbles.wav', pan=0): add(verb(fade(norm(low(speed(rd(f), k), 3500), db), .01, .4), .8, .3), t, pan)
hb1, hb2 = low(rd('thr/hbs.wav'), 220), low(rd('thr/hbf.wav'), 260)
def heart(a, b, db, fast=False, k=1): add(fade(norm(loop(speed(hb2 if fast else hb1, k), int((b-a)*R), .05), db), .2, .3), a)
def music(f, src, a, b, db, fi=.05, fo=.4, k=1): x = rd('fear/'+f, src, (b-a)*k+.2); x = speed(x, k) if k != 1 else x; x = x[:int((b-a)*R)]; add(fade(norm(x, db), fi, fo), a)
x = rd('thr/wood_hits.mp3', 0, 6); q = int(np.argmax(np.abs(x))); crack = x[max(0, q-600):q+int(.35*R)]
def snap(t, db, k=.55): add(verb(norm(drive(low(speed(crack, k), 3400), 3), db), 1.0, .4), t)
w = rd('sigA.wav')
def call(t, k, db, a=.3, b=2.05, pan=0): add(verb(fade(norm(speed(w[int(a*R):int(b*R)], k), db), .03, .2), 3.0, .9), t, pan)
V0 = np.frombuffer(open('/tmp/rvoice.wav', 'rb').read()[44:], np.int16).astype(float)/32768 if __import__('os').path.exists('/tmp/rvoice.wav') else np.zeros(N); V0 = np.resize(V0, N) if len(V0) >= N else np.pad(V0, (0, N-len(V0)))
OPEN, HIT1, NOW, BITE, RAM, LAND = C['R04']+.5, C['R06']+.55, C['C6']+.95, C['R11']+.75, C['R16']+.95, C['R17']+.8
bed = flt(loop(rd('thr/waste.ogg', 4, 60), N, 3), 'lowpass', 1600); mix += norm(bed, -25)[:, None]*env((0, .8), (C['R04'], 1.2), (C['R04']+.4, .2), (OPEN, 1), (C['R12'], .6), (C['R14'], .9), (C['R17'], .6), (C['R18'], .3), (C['R19']+3, .5), (t0, .9))
cr = flt(loop(rd('w3_fk03_66.flac', 13, 20), N), 'highpass', 2500); cr = np.tanh(cr/np.percentile(np.abs(cr), 99.7)*.7); mix += (np.sign(cr)*np.maximum(0, np.abs(cr)-.1)*.10)[:, None]*env((0, .9), (C['R04'], .9), (C['R04']+.3, .1), (C['R12'], .15), (C['R12']+1, .8), (C['R14'], .3), (C['R18'], .2), (C['R19']+1, .9))
# 1 they sleep: thin strings, slow heart, a weight in the water
music('hcin.mp3', 0, 0, C['R04']+.35, -21, .02, .12); boom(.02, .30, -17, 260, 3.5); heart(0, C['R04']+.1, -23); call(1.1, .42, -31); boom(C['R02']+1.0, .28, -20, 220, 3); boom(C['R03']+.9, .24, -15, 200, 3.2); rise(C['R03']+.1, C['R03']+1.6, -22)
# 2 the eye, the charge, the strike
boom(OPEN, .5, -15, 700, 1.4); heart(OPEN, C['R06'], -21, True); rise(C['R05']-.3, HIT1-.06, -13)
# 3 the chase: driving strings and drums from the strike to the bite, a hole just before each hit
CH = C['C1']; music('perp.mp3', 32.35, HIT1, BITE-.10, -15, .01, .06); boom(HIT1, .5, -9, 1000, 3); snap(HIT1, -14, .5); bub(HIT1+.03, -18)
for i in range(int((BITE-CH-.4)/.86)): boom(CH+i*.86, .42, -21, 300, .8)
call(C['R06']+1.0, .8, -27, 7.4, 8.3, -.3)
for k in ('C1', 'C2', 'C3', 'C4', 'C5', 'C7'): rise(C[k]-.22, C[k]+.16, -20); boom(C[k], .5, -22, 420, .7)
boom(C['C4']+.05, .26, -15, 240, 1.6); rise(C['C6'], NOW, -18); boom(NOW, .5, -13, 700, 1.4); bub(NOW, -22, .5); rise(C['C7']+.6, C['R11']+.1, -17)
rise(C['R11'], BITE-.05, -14); snap(BITE, -11, .45); boom(BITE, .55, -9, 1000, 3.2); boom(BITE+.01, .32, -11, 260, 4, src='thr/cannon_hit.ogg'); bub(BITE+.04, -18); call(BITE+.25, .62, -24, 7.4, 8.95)
# 4 silence. her heart gets slower
heart(C['R12']+.2, C['R13']+.4, -19, k=.9); music('over.mp3', 13, C['R12']+.6, C['R15']+.1, -25, 1.2, .3); boom(C['R12']+1.4, .24, -20, 200, 3); boom(C['R13']+.1, .26, -16, 240, 3.4); heart(C['R14'], C['R15']+1.2, -19, True, .95)
# 5 she turns back
rise(C['R14']+1.4, C['R15']+.7, -18); music('perp.mp3', 43.2, C['R15'], RAM-.14, -14.5, .02, .04); rise(C['R15']+.6, RAM-.10, -12)
boom(RAM, .5, -7, 1100, 3.4); boom(RAM+.01, .30, -9, 260, 4.2, src='thr/cannon_hit.ogg'); snap(RAM, -10, .42); bub(RAM+.04, -16); bub(RAM+.6, -23, .5, 'wat/bubbles-loop1-amp.wav')
boom(LAND, .42, -12, 420, 2.6, .2); rise(LAND+.3, LAND+1.5, -21)
# 6 the air, and the dark again
p = rd('mus/pad.wav'); add(fade(norm(loop(p, int((t0-C['R17']-1.4)*R), 2.5), -23), 1.2, 1.0), C['R17']+1.4); call(C['R18']+3.0, .84, -29); bub(C['R18']+1.4, -30, .8, 'wat/bubbles-loop1-amp.wav')
heart(C['R19']+.4, t0-.6, -23, k=.9); music('hcin.mp3', 0, C['R19']+2.4, t0-.1, -23, 1.2, 1.4); boom(C['R19']+3.4, .24, -14, 200, 4)
# the voices: close, a little water round them, everything else steps back
e = np.sqrt(flt(V0**2, 'lowpass', 6, 1).clip(0)); mix *= (1-.62*np.clip(e/.05, 0, 1))[:, None]; vv = np.tanh(flt(V0, 'highpass', 90)*3.2)*.42; vv = vv+.35*flt(vv, 'bandpass', [1800, 4200], 1) if False else vv; add(verb(vv, .9, .16), 0)
mix[-int(2.0*R):] *= np.linspace(1, 0, int(2.0*R))[:, None]**1.2; mix = np.tanh(mix*1.3)/1.1; wavfile.write('/tmp/rm0.wav', R, (np.clip(mix, -1, 1)*32767).astype(np.int16))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/rm0.wav', '-af', 'highpass=f=35,bass=g=-4:f=80,equalizer=f=1400:t=o:w=2.4:g=4,loudnorm=I=-14:TP=-1.2:LRA=13,aresample=48000', sys.argv[1]])
print(round(t0, 2), {k: round(v, 2) for k, v in C.items()})
