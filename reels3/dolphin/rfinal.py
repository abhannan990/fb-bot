"""join the reel: python rfinal.py framesdir mix.wav out.mp4 [scale]   shots in story order, trimmed, words and spoken captions on top"""
import json, re, subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, MIX, OUT = sys.argv[1:4]; A = '/root/.fonts/Anton-Regular.ttf'; W_, Y_ = (246, 250, 250), (255, 222, 40)
L = eval('dict('+re.search(r"LEN = dict\((.*)\)", open('/home/user/dol/reel.py').read()).group(1)+')'); C, F, t0 = {}, [], 0
for k, v in L.items(): n = round(v*24); C[k] = t0; F += [f'{D}/{k}_{i:04d}.jpg' for i in range(n)]; t0 += n/24
def card(lines, size, y, col):
    im = Image.new('RGBA', (1080, 1920)); d = ImageDraw.Draw(im); f = ImageFont.truetype(A, size); sh = Image.new('L', im.size, 0); ds = ImageDraw.Draw(sh)
    for i, l in enumerate(lines):
        w = d.textlength(l, font=f); assert w < 940, (l, w); p = (540-w/2, y+i*size*1.24); ds.text(p, l, font=f, fill=255, stroke_width=10, stroke_fill=255); d.text(p, l, font=f, fill=col, stroke_width=5, stroke_fill=(0, 0, 0))
    b = Image.new('RGBA', im.size, (0, 0, 0, 0)); b.putalpha(sh.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v*.7))); return Image.alpha_composite(b, im)
T = [(0, 2.1, card(['THEY ARE ASLEEP.'], 132, 300, Y_)), (2.1, 4.2, card(['IT IS NOT.'], 160, 285, Y_)), (C['R02']+.2, C['R02']+2.6, card(['HALF HER BRAIN SLEEPS.', 'HALF KEEPS WATCH.'], 92, 270, W_)), (C['R12']+.25, C['R13']-.08, card(['1 IN 3 DOLPHINS IN', 'SARASOTA BAY CARRIES', 'A SHARK BITE.'], 80, 118, W_)), (C['R19']+1.4, C['R19']+5.4, card(['TONIGHT,', 'ONE EYE STAYS OPEN.'], 100, 250, W_))]
for x in json.load(open('/home/user/dol/rlines.json')):
    P = x['cap'].split('|'); n = sum(map(len, P)); a = x['t']
    for i, p in enumerate(P):
        e = a+(x['e']-x['t'])*len(p)/n; q = p.split(); lines = [p] if len(p) < 21 else [' '.join(q[:(len(q)+1)//2]), ' '.join(q[(len(q)+1)//2:])]; T.append((a, e+(.25 if i == len(P)-1 else 0), card(lines, 82, 1272, Y_ if x['who'] == 'ma' else W_))); a = e
T.sort(key=lambda x: x[0]); T = [(a, min([b]+[c for c, _, _ in T if c > a]), im) for a, b, im in T]
import numpy as np
Y, X = np.mgrid[0:1920, 0:1080]; q_ = np.clip(1-np.sqrt(((X-540)/900)**2+((Y-820)/1250)**2), 0, 1)[..., None]; HAZE = q_*np.array([.045, .215, .25])+np.array([.008, .04, .055])   # deep water glows a little instead of going black
def one(i):
    t = i/24; o = f'/tmp/rj/{i:05d}.jpg'; im = Image.open(F[i]).convert('RGB').resize((1080, 1920)) if os.path.exists(F[i]) else Image.new('RGB', (1080, 1920), (60, 0, 60))
    if '/R15_' in F[i]: v = np.asarray(im, float)/255; im = Image.fromarray(((1-(1-v)*(1-HAZE*(1+.35*np.random.default_rng(i).normal(0, .12, (1920, 1080, 1)))))*255).clip(0, 255).astype(np.uint8))
    for a, b, c in T:
        if a <= t < b:
            k = min(1, (t-a)/.10+.35 if a else 1, (b-t)/.12); c2 = c if k >= 1 else Image.merge('RGBA', (*c.split()[:3], c.split()[3].point(lambda v: int(v*k)))); im.paste(c2, (0, 0), c2)
    f = min(1, (t0-t)/.6); im = im if f >= 1 else im.point(lambda v: int(v*f)); im.save(o, quality=95)
subprocess.run('rm -rf /tmp/rj; mkdir -p /tmp/rj', shell=True); miss = [f for f in F if not os.path.exists(f)]; print(len(F), 'frames', round(t0, 2), 's, missing', len(miss), miss[:3])
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(4) as p: p.map(one, range(len(F)), 16)
    ff = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', '/tmp/rj/%05d.jpg', '-i', MIX, '-t', str(t0)]; e = ['-c:v', 'libx264', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart']
    a = [subprocess.Popen(ff+e+['-crf', '22', '-maxrate', '12M', '-bufsize', '24M', OUT]), subprocess.Popen(ff+['-vf', 'scale=720:-2']+e+['-crf', '26', OUT[:-4]+'-720p.mp4'])]; [x.wait() for x in a]
