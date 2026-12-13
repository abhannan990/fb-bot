"""WITNESS film look + compose.  python -m witness.post compose SHOTS.json FRAMES_DIR TIMELINE.json AUDIO.wav OUT.mp4
Each rendered frame (2.39:1, e.g. 1920x804) -> bloom, gentle grade, vignette, grain -> centred on a 1920x1080 black canvas
(cinema bars) with subtitles in the lower bar and documentary titles. End card at the end."""
import json, os, sys, math, subprocess, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, 'assets', 'fonts')
W, H = 1920, 1080
_fc = {}


def font(name, size):
    k = (name, size)
    if k not in _fc: _fc[k] = ImageFont.truetype(os.path.join(FONTS, name), size)
    return _fc[k]


def grade(im, seed=0):
    a = np.asarray(im.convert('RGB')).astype(np.float32) / 255.0
    lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    # bloom: bright parts glow (lights, fire, engine cores)
    hi = np.clip((lum - 0.62) / 0.38, 0, 1)[..., None] * a
    hb = Image.fromarray((hi * 255).astype(np.uint8))
    b1 = np.asarray(hb.filter(ImageFilter.GaussianBlur(im.width / 160))).astype(np.float32) / 255
    b2 = np.asarray(hb.filter(ImageFilter.GaussianBlur(im.width / 45))).astype(np.float32) / 255
    a = a + 0.45 * b1 + 0.35 * b2
    # grade: lift shadows slightly toward teal, warm highlights
    a = a + (1 - a) * np.array([0.0, 0.006, 0.012], np.float32) * (1 - lum[..., None])
    # vignette
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    r = np.sqrt(((xx - a.shape[1] / 2) / (a.shape[1] / 2)) ** 2 + ((yy - a.shape[0] / 2) / (a.shape[0] / 2)) ** 2)
    a = a * (1 - 0.28 * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]
    # fine grain
    g = np.random.default_rng(seed).normal(0, 0.012, a.shape[:2]).astype(np.float32)[..., None]
    a = a + g
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def chunks(line, maxw=9):
    """split a timeline line into subtitle chunks of <= maxw words at sentence ends; never leave a 1-2 word orphan"""
    out, cur = [], []
    for w in line['words']:
        if w['w'] in '.,!?;:' and cur:
            cur[-1] = dict(cur[-1], w=cur[-1]['w'] + w['w'], e=w['e'])
            if w['w'] in '.!?' or len(cur) >= 4: out.append(cur); cur = []
            continue
        cur.append(dict(w))
        if len(cur) >= maxw: out.append(cur); cur = []
    if cur: out.append(cur)
    merged = []
    for c in out:
        if merged and (len(c) <= 2 or len(merged[-1]) <= 1) and len(merged[-1]) + len(c) <= 12: merged[-1] = merged[-1] + c
        else: merged.append(c)
    out = merged
    who = line.get('who', 'narrator')
    return [(c[0]['s'], c[-1]['e'] + 0.25, ' '.join(x['w'] for x in c), who) for c in out]


def subs_at(subs, t):
    for s, e, txt, who in subs:
        if s - 0.05 <= t < e: return txt, who
    return None


def text_c(d, xy, txt, f, fill, anchor='mm', spacing=0):
    if spacing:
        tw = sum(f.getlength(c) for c in txt) + spacing * (len(txt) - 1)
        x = xy[0] - tw / 2 if anchor[0] == 'm' else xy[0]
        for c in txt:
            d.text((x, xy[1]), c, font=f, fill=fill, anchor='l' + anchor[1]); x += f.getlength(c) + spacing
    else:
        d.text(xy, txt, font=f, fill=fill, anchor=anchor)


def fade(t, t0, t1, k=0.4):
    return max(0.0, min(1.0, (t - t0) / k, (t1 - t) / k))


def finish(im, t, shots, subs):
    """im: graded 2.39:1 frame (any size) -> 1920x1080 with bars, subtitles, titles"""
    fh = int(round(W * im.height / im.width)); x0 = 0
    if fh > H:       # square / tall frames (Shorts-first stories): fit the height, pillarbox
        fw = int(round(H * im.width / im.height)); im = im.resize((fw, H), Image.LANCZOS); x0 = (W - fw) // 2; fh = H
    elif im.size != (W, fh): im = im.resize((W, fh), Image.LANCZOS)
    can = Image.new('RGB', (W, H), (0, 0, 0)); y0 = (H - fh) // 2; can.paste(im, (x0, y0))
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for T in shots.get('titles', []):
        a = fade(t, T['t'], T['end'])
        if a <= 0: continue
        if T['style'] in ('tag', 'tag2'):
            yy = y0 + fh - (110 if T['style'] == 'tag' else 62)
            d.text((x0 + (56 if x0 else 96), yy), T['text'], font=font('BebasNeue-Regular.ttf', 44), fill=(235, 232, 222, int(235 * a)), anchor='ls')
            if T['style'] == 'tag': d.rectangle((x0 + (56 if x0 else 96), yy + 12, x0 + (56 if x0 else 96) + 90, yy + 15), fill=(214, 168, 72, int(235 * a)))
        elif T['style'] == 'big':
            text_c(d, (W / 2, H / 2), T['text'], font('BebasNeue-Regular.ttf', 150), (240, 236, 226, int(245 * a)), spacing=18)
    st = None if shots.get('no_subs') else subs_at(subs, t)     # no_subs: the vertical Short draws its own captions
    if st:
        txt, who = st; f = font('Inter-Medium.otf', 38); yc = y0 + fh + (H - y0 - fh) / 2
        if who == 'narrator':     # the aircraft's own voice: soft blue, slanted, so it never reads as a crew member
            nl = Image.new('RGBA', (W, 120), (0, 0, 0, 0))
            ImageDraw.Draw(nl).text((W / 2, 60), txt, font=f, fill=(172, 204, 238, 255), anchor='mm')
            sh = 0.2; nl = nl.transform(nl.size, Image.AFFINE, (1, sh, -sh * 60, 0, 1, 0), Image.BICUBIC)
            lay.alpha_composite(nl, (0, int(yc - 60)))
        else:
            d.text((W / 2, yc), txt, font=f, fill=(238, 238, 238, 255), anchor='mm')
    can.paste(lay, (0, 0), lay)
    return can


def end_card(t, shots, dur):
    can = Image.new('RGB', (W, H), (0, 0, 0)); d = ImageDraw.Draw(can)
    a = min(1.0, t / 0.6) * min(1.0, (dur - t) / 0.5 + 0.0001)
    a = max(0, min(1, a)); c1 = tuple(int(v * a) for v in (240, 236, 226)); c2 = tuple(int(v * a) for v in (170, 166, 158))
    t1, t2 = shots['end_title']
    text_c(d, (W / 2, H / 2 - 30), t1, font('BebasNeue-Regular.ttf', 170), c1, spacing=34)
    d.rectangle((W / 2 - 60, H / 2 + 62, W / 2 + 60, H / 2 + 65), fill=tuple(int(v * a) for v in (214, 168, 72)))
    d.text((W / 2, H / 2 + 115), t2, font=font('Inter-Medium.otf', 40), fill=c2, anchor='mm')
    return can


def compose(shots_p, frames, tl_p, audio, out, tmp='/tmp/witness_frames'):
    shots = json.load(open(shots_p)); tl = json.load(open(tl_p)); fps = shots.get('fps', 24)
    global W, H
    if shots.get('canvas'): W, H = shots['canvas']      # e.g. [1080, 1920] for a full-frame vertical Short
    subs = [c for ln in tl['lines'] for c in chunks(ln)]
    os.makedirs(tmp, exist_ok=True); k = 0; last = None
    for b in shots['beats']:
        i = b['shot']; n = max(1, int(round(b['dur'] * fps)))
        for j in range(n):
            p = os.path.join(frames, f'b{i:02d}_{j:04d}.jpg')
            if os.path.exists(p): last = p
            src = p if os.path.exists(p) else last
            im = grade(Image.open(src), seed=k) if src else Image.new('RGB', (1920, 804))
            t = b['start'] + j / fps
            finish(im, t, shots, subs).save(os.path.join(tmp, f'f{k:05d}.jpg'), quality=94); k += 1
    ec = shots.get('end_card', 0)
    for j in range(int(ec * fps)):
        end_card(j / fps, shots, ec).save(os.path.join(tmp, f'f{k:05d}.jpg'), quality=94); k += 1
    print('frames', k, 'missing-filled' if last else '')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', os.path.join(tmp, 'f%05d.jpg'), '-i', audio,
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
           '-shortest', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True); print('wrote', out)


def still(src, t, shots_p, tl_p, out):
    shots = json.load(open(shots_p)); tl = json.load(open(tl_p)); subs = [c for ln in tl['lines'] for c in chunks(ln)]
    finish(grade(Image.open(src)), t, shots, subs).save(out, quality=92)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'compose': compose(*a[1:6])
    elif a[0] == 'still': still(a[1], float(a[2]), a[3], a[4], a[5])
