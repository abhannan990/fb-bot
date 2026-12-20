"""Compose an EDITED story4 reel (timeline from story4/edit.py) from rendered frames: the editor's layer.
  captions   2-3 words at a time, held until the next phrase; the beat's "keys" words in yellow; pop on each new phrase
  stamps     one big word/number at the top, popping in on its word (e.g. "50 KM/H" on "fifty")
  fx.scope   gun-sight mask: black outside a circle, red reticle (we are looking through his sight)
  fx.track   corner brackets + label on the tracked enemy (screen position saved by reel.py next to each frame)
  fx.line    dashed line from our tank to the enemy with a label ("2 KM")
  fx.flash   white flash frames; fx.shake [[t, amp]] camera shake that decays; every "hit" beat gets a punch-in
python -m story4.compose TL.json FRAMES OUT.mp4
"""
import json
import math
import multiprocessing as mp
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

from story import common as C

W, H, FPS, RFPS = 1080, 1920, 30, 24
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts', 'Anton-Regular.ttf')
YEL, WHITE, RED, GREEN = (255, 214, 10), (255, 255, 255), (255, 70, 50), (90, 255, 120)
BLUE = (80, 190, 255)
COL = {'red': RED, 'green': GREEN, 'yellow': YEL, 'blue': BLUE, None: YEL}
CAP_Y = 1390
_F = {}


def font(sz):
    if sz not in _F: _F[sz] = ImageFont.truetype(FONT, sz)
    return _F[sz]


def ease_out(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3


def text_layer(txt, size, fill, stroke=None):
    f = font(size); sw = stroke or max(4, int(size * 0.08))
    w = int(f.getlength(txt)) + 4 * sw; h = int(size * 1.4) + 4 * sw
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((2 * sw + sw * 0.5, sw + sw), txt, font=f, fill=(0, 0, 0, 170), stroke_width=sw, stroke_fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(sw * 0.7))
    ImageDraw.Draw(lay).text((2 * sw, sw), txt, font=f, fill=(*fill, 255), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
    return Image.alpha_composite(sh, lay)


def put(img, lay, cx, cy, scale=1.0, alpha=1.0):
    if scale != 1.0: lay = lay.resize((max(1, int(lay.width * scale)), max(1, int(lay.height * scale))), Image.LANCZOS)
    if alpha < 1.0: lay = lay.copy(); lay.putalpha(lay.getchannel('A').point(lambda v: int(v * alpha)))
    img.alpha_composite(lay, (int(cx - lay.width / 2), int(cy - lay.height / 2)))


def scope_mask():
    m = Image.new('RGBA', (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(m)
    cx, cy, r = W / 2, H * 0.46, W * 0.47
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0, 0, 0, 0))
    v = Image.new('L', (W, H), 0); dv = ImageDraw.Draw(v)                   # soft dark rim inside the glass
    for k in range(30): rr = r - k * 3; dv.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=int(200 * (1 - k / 30) ** 2), width=3)
    rim = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rim.putalpha(v.filter(ImageFilter.GaussianBlur(6)))
    m = Image.alpha_composite(rim, m); d = ImageDraw.Draw(m)
    red = (255, 60, 40, 230)
    d.line((cx - r, cy, cx - 70, cy), fill=red, width=5); d.line((cx + 70, cy, cx + r, cy), fill=red, width=5)
    d.line((cx, cy + 70, cx, cy + r), fill=red, width=5); d.line((cx, cy - r, cx, cy - 70), fill=red, width=3)
    for k in range(1, 6): d.line((cx - 18, cy + 70 + k * 45, cx + 18, cy + 70 + k * 45), fill=red, width=3)
    d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=red)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(20, 20, 20, 255), width=14)
    return m


def brackets(img, x, y, col, label, size=95, pulse=0.0):
    d = ImageDraw.Draw(img); s = size * (1 + 0.15 * pulse); L = s * 0.38; w = 7
    for sx in (-1, 1):
        for sy in (-1, 1):
            X, Y = x + sx * s, y + sy * s * 0.75
            d.line((X, Y, X - sx * L, Y), fill=(*col, 255), width=w); d.line((X, Y, X, Y - sy * L), fill=(*col, 255), width=w)
    if label: put(img, text_layer(label, 64, col), x, y - s * 0.75 - 55)


def dashed(img, p0, p1, col, label):
    d = ImageDraw.Draw(img); n = 18
    for k in range(n):
        if k % 2: continue
        a, b = k / n, (k + 1) / n
        d.line((p0[0] + (p1[0] - p0[0]) * a, p0[1] + (p1[1] - p0[1]) * a, p0[0] + (p1[0] - p0[0]) * b, p0[1] + (p1[1] - p0[1]) * b), fill=(*col, 255), width=8)
    put(img, text_layer(label, 120, YEL), (p0[0] + p1[0]) / 2 + 150, (p0[1] + p1[1]) / 2)


def phrases(b):
    """2-3 words per caption; a phrase ends at punctuation; shown until the next phrase starts (or 0.35 s after its last word)"""
    out, cur = [], []
    for w in b['words']:
        cur.append(w)
        if len(cur) >= 3 or w[0][-1:] in '.,!?;:': out.append(cur); cur = []
    if cur: out.append(cur)
    return out


class Reel:
    def __init__(self, tl, frames):
        self.tl, self.frames = tl, frames; self.beats = tl['beats']; self.mask = scope_mask()
        self.caps = []
        for b in self.beats:
            keys = {k.upper() for k in b.get('keys') or []}
            ph = phrases(b)
            for j, p in enumerate(ph):
                end = ph[j + 1][0][1] - 0.02 if j + 1 < len(ph) else p[-1][2] + 0.35
                end = min(end, p[-1][2] + 0.6)
                self.caps.append((p[0][1] - 0.04, end, [(w.upper().strip('"'), w.upper().strip('.,!?;:"') in keys) for w, _, _ in p]))

    def beat_at(self, t):
        cur = self.beats[0]
        for b in self.beats:
            if b['start'] <= t: cur = b
        return cur

    def load(self, b, lt):
        k = min(int(lt * RFPS), max(0, int(math.ceil(b['dur'] * RFPS)) - 1))
        for kk in range(k, -1, -1):
            p = os.path.join(self.frames, f"b{b['i']:02d}_{kk:04d}.jpg")
            if os.path.exists(p):
                tr = p[:-4] + '.json'
                return Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS), (json.load(open(tr)) if os.path.exists(tr) else None)
        return Image.new('RGB', (W, H), (10, 12, 20)), None

    def frame(self, i):
        t = i / FPS; b = self.beat_at(t); lt = t - b['start']; fx = b.get('fx') or {}
        im, trk = self.load(b, lt)
        # camera moves of the editor: shake, punch-in on hits
        amp = sum(a * 40 * math.exp(-(lt - t0) / 0.28) for t0, a in fx.get('shake', []) if lt >= t0)
        z = 1.0
        if b.get('hit') is not None and lt >= b['hit']: z += 0.07 * math.exp(-(lt - b['hit']) / 0.35)
        if amp > 0.5 or z > 1.001:
            rnd = random.Random(i); dx, dy = rnd.uniform(-amp, amp), rnd.uniform(-amp, amp); zz = z + amp / 500
            cw, ch = W / zz, H / zz; x0 = (W - cw) / 2 + dx; y0 = (H - ch) / 2 + dy
            im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
            trk = [[(p[0] * W - x0) / cw, (p[1] * H - y0) / ch, p[2]] for p in trk] if trk else trk
        img = im.convert('RGBA')
        if fx.get('scope'): img.alpha_composite(self.mask)
        if trk and fx.get('track') and trk[0][2] > 0:
            x, y = trk[0][0] * W, trk[0][1] * H
            if -100 < x < W + 100 and -100 < y < H + 100:
                col = COL.get(fx.get('track_col'), RED) if fx.get('track_col') else RED
                if fx.get('line') and len(trk) > 1 and trk[1][2] > 0:
                    dashed(img, (trk[1][0] * W, trk[1][1] * H - 40), (x, y + 40), YEL, fx['line'])
                brackets(img, x, y, col, fx['track'], 70 if fx.get('line') else 95, pulse=max(0.0, 1 - lt / 0.3))
        # stamps (top): pop in on their word, stay to the next stamp / end of beat
        st = b.get('stamps') or []
        for j, s in enumerate(st):
            t_in = s[1]; t_out = s[2] if len(s) > 2 and s[2] is not None else (st[j + 1][1] if j + 1 < len(st) else 1e9)
            if t_in <= lt < t_out:
                k = (lt - t_in) / 0.18; sc = 1 + 0.35 * (1 - ease_out(k))
                sz = 150
                while font(sz).getlength(s[0]) > 960 and sz > 60: sz -= 6          # long stamps shrink to fit the width
                put(img, text_layer(s[0], sz, COL.get(s[3] if len(s) > 3 else None, YEL)), W / 2, H * 0.15, sc, min(1.0, k * 2 + 0.2))
        # captions
        for t0, t1, ws in self.caps:
            if t0 <= t < t1:
                size = 100; f = font(size); total = sum(f.getlength(w) for w, _ in ws) + 26 * (len(ws) - 1)
                if total > 980: size = int(size * 980 / total)
                lays = [text_layer(w, size, YEL if key else WHITE) for w, key in ws]
                gap = int(26 * size / 100) - 4 * max(4, int(size * 0.08))
                tw = sum(l.width for l in lays) + gap * (len(lays) - 1)
                row = Image.new('RGBA', (tw, max(l.height for l in lays)), (0, 0, 0, 0)); x = 0
                for l in lays: row.alpha_composite(l, (x, 0)); x += l.width + gap
                k = (t - t0) / 0.12; put(img, row, W / 2, CAP_Y, 1 + 0.18 * (1 - ease_out(k)))
                break
        for tf in fx.get('flash', []):
            if 0 <= lt - tf < 0.2:
                a = 1 - (lt - tf) / 0.2; img = Image.blend(img, Image.new('RGBA', (W, H), (255, 245, 225, 255)), a * 0.9)
        return np.asarray(img.convert('RGB')).tobytes()


_R = None


def _frame(i): return _R.frame(i)


def main():
    global _R
    tl_path, frames, out = sys.argv[1:4]
    tl = json.load(open(tl_path)); audio = np.fromfile(tl_path.replace('.json', '.f32'), dtype='<f4').reshape(-1, 2)
    _R = Reel(tl, frames); n = int(tl['total'] * FPS)
    only = os.environ.get('ONLY')                               # test: ONLY=a-b renders just those seconds
    rng = range(n)
    if only:
        a, b = (float(x) for x in only.split('-')); rng = range(int(a * FPS), min(n, int(b * FPS)))
        audio = audio[int(a * C.SR):int(b * C.SR)]
    with mp.get_context('fork').Pool(max(1, os.cpu_count() or 1)) as pool:
        C.encode(pool.imap(_frame, rng, chunksize=8), audio, len(rng) / FPS, out)
    print('composed', out, len(rng), 'frames')


if __name__ == '__main__':
    main()
