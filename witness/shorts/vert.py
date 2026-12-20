"""Vertical 1080x1920 Short from a 16:9 WITNESS cut: python3 witness/shorts/vert.py SRC.mp4 CONFIG.json OUT.mp4\nCONFIG: lines (timeline words), pic box, head, tag, foot, alt [[t, ft]...], relight, alt_labels, end_from, hold, end."""
import json, subprocess, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
SRC, TL, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
FA = '/home/user/fb-bot/assets/fonts/Anton-Regular.ttf'; FB = '/home/user/fb-bot/assets/fonts/BebasNeue-Regular.ttf'
W, H, FPS = 1080, 1920, 24
TJ = json.load(open(TL)); lines = TJ['lines']; END = TJ.get('end_from', 1e9); HOLD = int(TJ.get('hold', 3.6) * FPS) if 'end_from' in TJ else 0
dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',SRC]))
n = int(dur * FPS)
SW, SH = map(int, subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',SRC]).decode().strip().split(','))
dec = subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-vf',f'fps={FPS}','-f','rawvideo','-pix_fmt','rgb24','-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',SRC,
    '-map','0:v','-map','1:a','-af','apad','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT], stdin=subprocess.PIPE)
fa = lambda s: ImageFont.truetype(FA, s)
def stroke_text(d, xy, s, f, fill, sw=8, anchor='mm'):
    d.text(xy, s, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0) + ((fill[3],) if len(fill) == 4 else ()), anchor=anchor)
# static header/footer layer (config keys: head [white line, red line], tag, foot [title, sub])
HD = TJ.get('head', ['ALL 4 ENGINES', 'FAILED']); TAG = TJ.get('tag', '37,000 FEET  ·  263 PEOPLE  ·  TRUE STORY')
FT = TJ.get('foot', ['W I T N E S S', 'British Airways Flight 9  ·  24 June 1982'])
top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(top)
def fit(s, size, maxw=W - 90):
    while size > 30 and d.textlength(s, font=fa(size)) > maxw: size -= 4
    return fa(size)
if not TJ.get('plain'):     # plain = explainer look: no header/tag, the picture is the whole screen
    stroke_text(d, (W/2, 270), HD[0], fit(HD[0], 118), (255, 255, 255), 9)
    stroke_text(d, (W/2, 420), HD[1], fit(HD[1], 170), (255, 45, 35), 11)
    f = fit(TAG, 44, W - 140); b = d.textbbox((W/2, 545), TAG, font=f, anchor='mm')
    d.rectangle((b[0]-18, b[1]-10, b[2]+18, b[3]+12), fill=(255, 214, 0)); d.text((W/2, 545), TAG, font=f, fill=(0, 0, 0), anchor='mm')
if FT:
    stroke_text(d, (W/2, 1700), FT[0], ImageFont.truetype(FB, 64), (255, 255, 255), 4)
    stroke_text(d, (W/2, 1765), FT[1], ImageFont.truetype(FB, 40), (200, 200, 200), 3)
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0))
if TJ.get('shade'):
    sa = np.zeros((H, W, 4), np.uint8); yy = np.arange(H)[:, None]
    top_a = np.clip((640 - yy) / 640.0, 0, 1) * (0 if TJ.get('plain') else 170); bot_a = np.clip((yy - 1250) / 400.0, 0, 1) * 150
    sa[..., 3] = np.maximum(top_a, bot_a).astype(np.uint8).repeat(W, 1); SHADE = Image.fromarray(sa, 'RGBA')
PX0, PY0, PX1, PY1 = TJ.get('pic', [120, 138, 1800, 942])          # picture area of the 1920x1080 trailer (2.39:1 inside bars)
pw = W; ph = int((PY1 - PY0) * W / (PX1 - PX0)); py = TJ.get('py', 640)
cf = fa(TJ.get('cap_size', 78)); CW = TJ.get('cap_words')
last = None
for i in range(n + HOLD):
    raw = dec.stdout.read(SW * SH * 3) if i < n else b''
    if len(raw) == SW * SH * 3: last = raw
    elif last is None or i < n - 2 and HOLD == 0: break
    fr = Image.frombytes('RGB', (SW, SH), last); t = i / FPS
    pic = fr.crop((PX0, PY0, PX1, PY1))
    bg = pic.resize((int(H * pic.width / pic.height), H)).crop((0, 0, W, H)) if False else pic.resize((int(H*(PX1-PX0)/(PY1-PY0)), H))
    x0 = (bg.width - W) // 2; bg = bg.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(28)); bg = ImageEnhance.Brightness(bg).enhance(0.38)
    bg.paste(pic.resize((pw, ph), Image.LANCZOS), (0, py))
    d = ImageDraw.Draw(bg); d.line((0, py - 2, W, py - 2), fill=(255, 214, 0), width=4); d.line((0, py + ph + 1, W, py + ph + 1), fill=(255, 214, 0), width=4)
    if TJ.get('shade'): bg.paste(SHADE, (0, 0), SHADE)     # full-frame Shorts: darken behind the header and captions
    bg.paste(top, (0, 0), top)
    ln = None if t >= END else next((l for l in reversed(lines) if l['start'] - 0.1 <= t <= l['end'] + 0.35), None)
    if ln:   # big captions, 1-2 lines, the spoken word in yellow
        words = [w for w in ln['words'] if w['w'].strip(' .,!?')]; rows = [[]]
        if CW:   # short punchy captions: CW words at a time on ONE row
            rows = [words[k:k + CW] for k in range(0, len(words), CW)]
            if len(rows) > 1 and len(rows[-1]) == 1: last_ = rows.pop(); rows[-1] = rows[-1] + last_
            words = []
        for w in words:
            test = ' '.join(x['w'] for x in rows[-1] + [w]).upper()
            if d.textlength(test, font=cf) > W - 120 and rows[-1]: rows.append([w])
            else: rows[-1].append(w)
        pages = [rows[k:k + 2] for k in range(0, len(rows), 2)] if not CW else [[r] for r in rows]
        pg = pages[0]
        for p_ in pages:
            if p_[0][0]['s'] - 0.05 <= t: pg = p_
        for r, row in enumerate(pg):
            txt = [x['w'].upper() for x in row]; full = ' '.join(txt); x = (W - d.textlength(full, font=cf)) / 2; y = TJ.get('cap_y', py + ph + TJ.get('cap_gap', 70)) + r * 100
            for x_w, s in zip(row, txt):
                col = (255, 214, 0) if x_w['s'] - 0.05 <= t <= x_w['e'] + 0.1 else (255, 255, 255)
                d.text((x, y), s, font=cf, fill=col, stroke_width=7, stroke_fill=(0, 0, 0)); x += d.textlength(s + ' ', font=cf)
    ALT = TJ.get('alt')
    if ALT and t < END:   # falling altitude counter: the clock of the story
        if t <= ALT[1][0]: alt = None
        else:
            alt = ALT[-1][1]
            for (t0, a0), (t1, a1) in zip(ALT, ALT[1:]):
                if t0 <= t < t1: alt = a0 + (a1 - a0) * (t - t0) / max(t1 - t0, 1e-6)
        if alt is not None:
            ok = t >= TJ['relight']; LB = TJ.get('alt_labels', ['ENGINES BACK  ·  ', 'FALLING  ·  ']); col = (60, 230, 90) if ok else ((255, 45, 35) if int(t * 2) % 2 == 0 else (255, 120, 100))
            stroke_text(d, (W/2, TJ.get('alt_y', 1560)), (LB[0] if ok else LB[1]) + f'{int(alt) // 10 * 10:,} FT', fa(62), col, 6)
    for tx in TJ.get('texts', []):   # timed overlays on the picture: [t0, t1, text, size, [r,g,b], y offset from the picture centre]
        if tx[0] <= t <= tx[1]:
            a = min(1.0, (t - tx[0]) / 0.12, (tx[1] - t) / 0.12)
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            stroke_text(od, (W/2, py + ph / 2 + (tx[5] if len(tx) > 5 else 0)), tx[2], fa(tx[3]), tuple(tx[4]) + (int(255 * a),), 9)
            bg.paste(ov, (0, 0), ov)
    if t >= END:   # ending card over the picture (config 'end': [[text, size, colour, delay], ...]); a COMPLETE ending, never a cliffhanger
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        EY = TJ.get('end_y', py + ph + 30); od.rectangle((0, EY, W, EY + 490), fill=(0, 0, 0, int(210 * min(1.0, (t - END) / 0.4))))
        EL = TJ.get('end', [['BUT THE ASH HAD', 92, [255, 255, 255], 0], ['BLINDED THE WINDSCREEN', 80, [255, 255, 255], 0],
                            ['HE LANDED IT ALMOST BLIND', 76, [255, 214, 0], 1.6], ['ALL 263 PEOPLE SURVIVED', 76, [60, 230, 90], 3.0]])
        for k_, (txt, sz, col, dl) in enumerate(EL):
            a = min(1.0, max(0.0, (t - END - dl) / 0.4))
            stroke_text(od, (W/2, EY + 85 + k_ * 105), txt, fa(sz), tuple(col) + (int(255 * a),), 8)
        bg.paste(ov, (0, 0), ov)
    enc.stdin.write(bg.tobytes())
enc.stdin.close(); enc.wait(); print('ok', n)
