"""Lab sample: "Bowling ball vs feather: which lands first?" (complete arc: question -> air drop -> suck the
air out -> same time -> why (air pushes back) -> Apollo 15 on the Moon, 1971 -> loop to the question).
Facts: in a vacuum all objects fall at the same rate (NASA Space Power Facility vacuum drop, BBC 2014);
David Scott dropped a hammer and a falcon feather on the Moon, Apollo 15, 2 Aug 1971; both landed together.
python lab/sims/feather.py OUT.mp4"""
import sys, math, os, subprocess, wave
import numpy as np
import cairo

W, H, FPS = 1080, 1920, 30
TOP, FLOOR = 530.0, 1190.0
LX, RX = 300.0, 745.0          # tube centres (right tube edge < 87 % width)
TW = 380.0
T_FALL = 1.6                    # vacuum / ball fall time
A_ = 2 * (FLOOR - TOP - 80) / T_FALL ** 2
VT = 128.0                      # feather terminal speed in air (px/s)
ACTS = dict(air=(0.0, 6.2), pump=(6.2, 10.0), vac=(10.0, 13.2), why=(13.2, 17.6), moon=(17.6, 22.0), end=(22.0, 22.9))
DUR = 22.9
YEL = (1, 0.86, 0.1)


def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)


def text(c, s, y, size, rgb=(1, 1, 1), stroke=10, x=None, alpha=1.0):
    c.select_font_face('Archivo Black'); c.set_font_size(size)
    te = c.text_extents(s)
    if te.width > W * 0.9:
        size *= W * 0.9 / te.width; c.set_font_size(size); te = c.text_extents(s)
    cx = W / 2 if x is None else x
    c.move_to(cx - te.width / 2 - te.x_bearing, y); c.text_path(s)
    c.set_source_rgba(0, 0, 0, alpha); c.set_line_width(stroke); c.stroke_preserve(); c.set_source_rgba(*rgb, alpha); c.fill()


def ball(c, x, y, r=80):
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r)
    g.add_color_stop_rgb(0, 0.55, 0.35, 1.0); g.add_color_stop_rgb(0.5, 0.25, 0.1, 0.6); g.add_color_stop_rgb(1, 0.06, 0.02, 0.15)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0, 0, 0, 0.85)
    for dx, dy, rr in ((-18, -28, 12), (16, -31, 12), (-1, 3, 13)):
        c.arc(x + dx, y + dy, rr, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(1, 1, 1, 0.35); c.arc(x - r * 0.4, y - r * 0.45, r * 0.16, 0, 2 * math.pi); c.fill()


def feather(c, x, y, ang=0.0, s=1.4):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    L = 150
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(26):                       # barbs
        u = k / 25; yy = -L / 2 + u * L * 0.92
        wv = 38 * math.sin(math.pi * min(1, u * 1.15)) + 4
        for sgn in (-1, 1):
            c.move_to(0, yy); c.curve_to(sgn * wv * 0.4, yy - 6, sgn * wv * 0.8, yy - 14, sgn * wv, yy - 22)
        c.set_source_rgba(0.96, 0.95, 1.0, 0.92); c.set_line_width(3.2); c.stroke()
    c.move_to(0, -L / 2 - 4); c.curve_to(2, 0, -2, L / 3, 0, L / 2 + 26)   # quill
    c.set_source_rgb(0.85, 0.78, 0.6); c.set_line_width(4.5); c.stroke()
    c.restore()


def hammer(c, x, y, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.set_source_rgb(0.55, 0.35, 0.18); c.rectangle(-7, -20, 14, 120); c.fill()
    g = cairo.LinearGradient(0, -48, 0, -20); g.add_color_stop_rgb(0, 0.85, 0.86, 0.9); g.add_color_stop_rgb(1, 0.45, 0.47, 0.52)
    c.set_source(g); c.rectangle(-46, -48, 92, 30); c.fill()
    c.restore()


def tube(c, x, air):
    c.set_source_rgba(0.6, 0.85, 1.0, 0.07 + 0.08 * air); c.rectangle(x - TW / 2, TOP - 90, TW, FLOOR - TOP + 120); c.fill()
    c.set_source_rgba(0.75, 0.92, 1.0, 0.55); c.set_line_width(5)
    c.rectangle(x - TW / 2, TOP - 90, TW, FLOOR - TOP + 120); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.12); c.rectangle(x - TW / 2 + 16, TOP - 80, 14, FLOOR - TOP + 100); c.fill()


def air_drop(t):
    """t from release -> (ball y, feather x, y, angle, ball landed, feather landed)"""
    yb = min(FLOOR - 80, TOP + 0.5 * A_ * t * t)
    v0 = TOP; tf = 0.35
    yf = TOP + (0.5 * (VT / tf) * t * t if t < tf else 0.5 * VT * tf + VT * (t - tf))
    yf = min(FLOOR - 105, yf)
    sway = 0 if yf >= FLOOR - 105 else 1
    return yb, LX + RX - RX + 46 * math.sin(2.3 * t) * sway, yf, 0.45 * math.cos(2.3 * t) * sway


T_FEATHER_AIR = (FLOOR - 105 - TOP - 0.5 * VT * 0.35) / VT + 0.35
T_BALL = math.sqrt(2 * (FLOOR - 80 - TOP) / A_)


def frame(t, rng, dust):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    a0, a1 = ACTS['moon']
    moon = a0 <= t < a1
    if moon:
        c.set_source_rgb(0.02, 0.02, 0.05); c.paint()
        for i in range(140):
            x, y = (i * 7919) % W, (i * 104729) % 1100
            c.set_source_rgba(1, 1, 1, 0.3 + 0.5 * ((i * 31) % 7) / 7); c.arc(x, y, 1.6, 0, 2 * math.pi); c.fill()
        g = cairo.RadialGradient(900, 500, 10, 900, 500, 90); g.add_color_stop_rgb(0, 0.35, 0.65, 1.0); g.add_color_stop_rgb(1, 0.1, 0.3, 0.7)
        c.set_source(g); c.arc(900, 500, 60, 0, 2 * math.pi); c.fill()      # Earth
        c.set_source_rgb(0.2, 0.55, 0.25); c.arc(884, 490, 22, 0, 2 * math.pi); c.fill()
        g = cairo.LinearGradient(0, 1250, 0, H); g.add_color_stop_rgb(0, 0.62, 0.62, 0.6); g.add_color_stop_rgb(1, 0.3, 0.3, 0.3)
        c.set_source(g); c.move_to(0, 1170); c.curve_to(300, 1140, 700, 1200, W, 1160); c.line_to(W, H); c.line_to(0, H); c.close_path(); c.fill()
        for cx_, cy_, r_ in ((180, 1420, 60), (820, 1520, 90), (520, 1700, 50)):
            c.set_source_rgba(0, 0, 0, 0.18); c.save(); c.translate(cx_, cy_); c.scale(1, 0.3); c.arc(0, 0, r_, 0, 2 * math.pi); c.restore(); c.fill()
        u = t - a0
        zoom = 1.25 - 0.25 * ease(u / 1.2) + 0.06 * max(0.0, u - 2.8)
        c.save(); c.translate(W / 2, 900); c.scale(zoom, zoom); c.translate(-W / 2, -900)
        # astronaut arm hint: white glove pair at release height
        rel = 1.0
        tf = max(0.0, u - rel)
        am = 2 * (1140 - 640) / 1.8 ** 2
        y = min(1140, 640 + 0.5 * am * tf * tf)
        landed = y >= 1140
        c.save(); c.translate(360, y - 40 if not landed else 1130); c.scale(1.7, 1.7); hammer(c, 0, 0, 0.08 if not landed else 1.45); c.restore()
        feather(c, 720, y - 60 if not landed else 1135, 0.0 if not landed else 1.5, 1.5)
        if landed:
            k = u - rel - 2.0
            for i in range(40):
                for gx in (360, 720):
                    a = (i / 40) * math.pi; sp = 90 + (i * 37) % 70
                    c.set_source_rgba(0.75, 0.75, 0.72, max(0, 0.8 - k));
                    c.arc(gx + math.cos(a) * sp * k * 1.6 * (1 if i % 2 else -1), 1150 - math.sin(a) * sp * k + 120 * k * k, 4, 0, 2 * math.pi); c.fill()
        c.restore()
        text(c, 'ON THE MOON, 1971', 250, 84, YEL, 12)
        text(c, 'NO AIR AT ALL', 345, 56, (1, 1, 1), 9)
        if landed: text(c, 'SAME TIME AGAIN!', 1010, 80, (0.4, 1, 0.55), 12)
        text(c, 'HAMMER', 1300, 48, (1, 1, 1), 8, x=360); text(c, 'FEATHER', 1300, 48, (1, 1, 1), 8, x=720)
        return surf

    # lab background (opening push-out: whole lab zooms out over the first 1.2 s)
    zz = 1 + 0.22 * max(0.0, 1 - t / 1.2) ** 2
    c.save(); c.translate(W / 2, 860); c.scale(zz, zz); c.translate(-W / 2, -860)
    air_lvl = 1.0
    p0, p1 = ACTS['pump']
    if t >= p0: air_lvl = min(1.0, max(0.0, 1 - (t - p0 - 0.6) / 2.6))
    if t >= ACTS['why'][0] and t < ACTS['why'][1]: air_lvl = 1.0
    if t >= ACTS['end'][0]: air_lvl = 1.0
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.12 + 0.1 * air_lvl, 0.2 + 0.12 * air_lvl, 0.36 + 0.1 * air_lvl); g.add_color_stop_rgb(1, 0.05, 0.07, 0.15)
    c.set_source(g); c.paint()
    # floor
    c.set_source_rgb(0.2, 0.22, 0.3); c.rectangle(0, FLOOR + 30, W, 30); c.fill()
    for x in (LX, RX): tube(c, x, air_lvl)
    # pump on top during pump act
    if p0 <= t < ACTS['vac'][1]:
        k = ease((t - p0) / 0.5)
        c.set_source_rgba(0.75, 0.78, 0.85, k); c.rectangle(LX - TW / 2, TOP - 150, RX - LX + TW, 56); c.fill()
        text(c, 'VACUUM PUMP', TOP - 108, 34, (0.15, 0.15, 0.2), 1, alpha=k)
    # air dust
    for i, (dx, dy, ph) in enumerate(dust):
        x = (LX if i % 2 else RX) + dx; y = TOP - 60 + dy
        if p0 <= t < p1:
            u = ease((t - p0 - 0.6 - (i % 20) * 0.05) / 1.6)
            x = x + (W / 2 - x) * u; y = y + (TOP - 125 - y) * u
            al = 0.55 * (1 - u)
        elif t >= p1 and not (ACTS['why'][0] <= t < ACTS['why'][1]) and t < ACTS['end'][0]:
            continue
        else:
            x += 6 * math.sin(t * 1.7 + ph); y += 6 * math.cos(t * 1.3 + ph); al = 0.45
        c.set_source_rgba(0.8, 0.9, 1.0, al); c.arc(x, y, 3, 0, 2 * math.pi); c.fill()

    hud_top, hud_sub = 'WHICH LANDS FIRST?', None
    tl, tr = None, None
    if t < ACTS['air'][1] or t >= ACTS['end'][0]:
        u = t + 0.45 if t < ACTS['air'][1] else (t - ACTS['end'][0])
        yb, fx, yf, fa = air_drop(u)
        ball(c, LX, yb); feather(c, RX + (fx - LX), yf, fa)
        if t < ACTS['air'][1]:
            tl = min(u, T_BALL); tr = min(u, T_FEATHER_AIR)
            if u > T_BALL + 0.2: hud_sub = 'THE BALL WINS... EASY?'
            if u > T_FEATHER_AIR + 0.1: hud_sub = 'BUT WATCH THIS'
        else:
            hud_sub = 'GUESS AGAIN'
    elif t < p1:
        u = ease((t - p0) / 1.0)
        yb0, _, yf0, _ = air_drop(6.0)
        ball(c, LX, yb0 + (TOP - yb0) * u); feather(c, RX, yf0 + (TOP - yf0) * u, 0)
        hud_top = 'SUCK OUT ALL THE AIR'
        hud_sub = f'AIR LEFT: {int(round(air_lvl * 100))}%'
    elif t < ACTS['vac'][1]:
        u = max(0.0, t - p1 - 0.3)
        y = min(FLOOR - 80, TOP + 0.5 * A_ * u * u)
        landed = u >= T_BALL
        ball(c, LX, y); feather(c, RX, min(FLOOR - 105, y), 0 if not landed else 0.0)
        tl = tr = min(u, T_BALL)
        hud_top = 'NOW DROP THEM AGAIN'
        if landed:
            hud_top = 'SAME TIME!'
            fl = max(0, 1 - (u - T_BALL) / 0.3)
            if fl: c.set_source_rgba(1, 1, 1, 0.5 * fl); c.paint()
    else:   # why
        u = t - ACTS['why'][0]
        yb, fx, yf, fa = air_drop(1.4 + (u % 3.6) * 0.8)
        ball(c, LX, FLOOR - 80)
        feather(c, RX + (fx - LX), yf, fa)
        for k in range(5):                          # air pushing up arrows
            ax = RX - 90 + k * 45; ay = yf + 130 + 20 * math.sin(t * 6 + k)
            c.set_source_rgba(0.45, 0.8, 1.0, 0.9); c.set_line_width(7)
            c.move_to(ax, ay + 60); c.line_to(ax, ay); c.stroke()
            c.move_to(ax - 14, ay + 14); c.line_to(ax, ay); c.line_to(ax + 14, ay + 14); c.stroke()
        hud_top = 'GRAVITY PULLS BOTH THE SAME'
        hud_sub = 'AIR PUSHES BACK ON THE FEATHER' if u > 1.4 else None

    c.restore()
    text(c, hud_top, 250, 80 if len(hud_top) < 22 else 66, YEL, 12)
    if hud_sub: text(c, hud_sub, 345, 54, (1, 1, 1), 9)
    for x, v, lab in ((LX, tl, 'BOWLING BALL'), (RX, tr, 'FEATHER')):
        text(c, lab, 1290, 44, (0.85, 0.9, 1), 8, x=x)
        if v is not None: text(c, f'{v:.1f} s', 1370, 66, (1, 1, 1), 10, x=x)
    return surf


def audio(out, sr=44100):
    n = int(DUR * sr); mix = np.zeros(n); rng = np.random.default_rng(3)
    def add(sig, t0):
        i0 = int(t0 * sr); seg = mix[i0:i0 + len(sig)]; seg += sig[:len(seg)]
    def thud(t0, amp=0.7):
        tt = np.arange(int(0.5 * sr)) / sr; add(amp * np.sin(2 * np.pi * (70 + 60 * np.exp(-tt * 20)) * tt) * np.exp(-tt * 9), t0)
    def tick(t0, f=1800, amp=0.12):
        tt = np.arange(int(0.05 * sr)) / sr; add(amp * np.sin(2 * np.pi * f * tt) * np.exp(-tt * 80), t0)
    def ding(t0, f=880, amp=0.3):
        tt = np.arange(int(1.2 * sr)) / sr; add(amp * (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 1.5 * f * tt)) * np.exp(-tt * 3), t0)
    def whoosh(t0, d, amp=0.25):
        L = int(d * sr); nz = rng.normal(0, 1, L); k = np.convolve(nz, np.ones(30) / 30, 'same')
        env = np.sin(np.pi * np.arange(L) / L); add(amp * k * env * 4, t0)
    # act air
    thud(T_BALL - 0.45); thud(T_FEATHER_AIR - 0.45, 0.12)
    for k in range(int(T_FEATHER_AIR * 4)): tick(k * 0.25)
    ding(T_FEATHER_AIR - 0.15, 660, 0.2)
    p0, p1 = ACTS['pump']
    whoosh(p0 + 0.5, 3.2, 0.35)                     # pump
    for k in range(10): tick(p0 + 0.6 + k * 0.28, 600, 0.15)
    v = ACTS['vac'][0] + 0.3
    whoosh(v, T_BALL, 0.12); thud(v + T_BALL, 0.8); ding(v + T_BALL + 0.05, 988, 0.35); ding(v + T_BALL + 0.05, 1318, 0.2)
    whoosh(ACTS['why'][0] + 1.4, 2.5, 0.15)
    m = ACTS['moon'][0]
    whoosh(m, 0.6, 0.3); thud(m + 2.8, 0.45); ding(m + 2.85, 784, 0.3); ding(m + 2.85, 1175, 0.2)
    whoosh(ACTS['end'][0] - 0.2, 0.5, 0.3)
    tt = np.arange(n) / sr
    pad = 0.05 * (np.sin(2 * np.pi * 110 * tt) + 0.6 * np.sin(2 * np.pi * 164.8 * tt) + 0.4 * np.sin(2 * np.pi * 220 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * tt))
    mix += pad * np.minimum(1, tt / 0.3)
    mix = np.tanh(mix * 1.1) * 0.85
    with wave.open(out, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((mix * 32767).astype(np.int16).tobytes())


def main(out, stills=None):
    rng = np.random.default_rng(5)
    dust = [(rng.uniform(-TW / 2 + 15, TW / 2 - 15), rng.uniform(0, FLOOR - TOP + 100), rng.uniform(0, 6)) for _ in range(90)]
    if stills:
        for t in stills:
            frame(t, rng, dust).write_to_png(f'/tmp/feather_{t:05.2f}.png')
        return
    os.makedirs('/tmp/feather', exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', '12', '-pix_fmt', 'yuv420p', '/tmp/feather/v.mp4'], stdin=subprocess.PIPE)
    for fi in range(int(DUR * FPS)):
        s = frame(fi / FPS, rng, dust)
        ff.stdin.write(bytes(s.get_data()))
    ff.stdin.close(); ff.wait()
    audio('/tmp/feather/a.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/tmp/feather/v.mp4', '-i', '/tmp/feather/a.wav', '-c:v', 'copy',
                    '-af', 'volume=4dB,loudnorm=I=-14:TP=-1.5:LRA=7', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', out], check=True)
    print('done', out, 'ball', round(T_BALL, 2), 'feather', round(T_FEATHER_AIR, 2))


if __name__ == '__main__':
    if sys.argv[1] == 'stills': main(None, [float(x) for x in sys.argv[2].split(',')])
    else: main(sys.argv[1])
