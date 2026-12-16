"""Lab sample 4: size dive. "How many of YOU stacked up to reach the Moon?" One continuous log zoom-out, flat vector look.
python lab/sims/sizedive.py OUT.mp4 | OUT_DIR stills t1,t2"""
import sys, math, os, subprocess, wave
import numpy as np
import cairo
from scipy.ndimage import gaussian_filter

W, H, FPS = 1080, 1920, 30
YOU = 1.7
# name, height m, count label, x side
MS = [
    ('YOU', 1.7, '1'),
    ('BLUE WHALE', 30, '18'),
    ('EIFFEL TOWER', 330, '194'),
    ('BURJ KHALIFA', 828, '487'),
    ('MOUNT EVEREST', 8849, '5,205'),
    ('PLANES CRUISE', 11000, '6,471'),
    ('SPACE STATION', 408e3, '240,000'),
    ('THE MOON', 384.4e6, '226 MILLION'),
]
XPOS = {'YOU': 0, 'BLUE WHALE': 6, 'EIFFEL TOWER': 80, 'BURJ KHALIFA': 55, 'MOUNT EVEREST': 5200, 'PLANES CRUISE': 2500, 'SPACE STATION': 60000, 'THE MOON': 0}
HOLD, MOVE, T0 = 1.55, 0.95, 1.6
STEP = HOLD + MOVE
T_LAST = T0 + STEP * (len(MS) - 1)
DUR = T_LAST + 3.4
EARTH_R = 6.371e6


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def cam(t):
    """returns (span metres, centre x, centre y, index float)"""
    if t < T0: i = 0.0
    else:
        k = (t - T0) / STEP; n = int(k); f = (k - n) * STEP
        i = n + ease((f - HOLD) / MOVE) if f > HOLD else n
        i = min(i, len(MS) - 1)
    a, b = int(math.floor(i)), min(len(MS) - 1, int(math.floor(i)) + 1); f = i - a
    def sp(j): return MS[j][1] * 1.55
    span = math.exp(math.log(sp(a)) * (1 - f) + math.log(sp(b)) * f)
    def cx(j): return XPOS[MS[j][0]] * 0.5
    def cy(j): return MS[j][1] * 0.5
    x = cx(a) * (1 - f) + cx(b) * f; y = math.exp(math.log(cy(a)) * (1 - f) + math.log(cy(b)) * f)
    # intro: slow push on the person
    if t < T0: span *= 1 + 2.2 * (1 - t / T0) ** 2   # fast push-in on the person (hook)
    return span, x, y, i


def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()


def text(c, s, x, y, size, col=(1, 1, 1), stroke=8, alpha=1.0, font='Archivo Black'):
    c.select_font_face(font); c.set_font_size(size); te = c.text_extents(s)
    c.move_to(x - te.width / 2 - te.x_bearing, y); c.text_path(s)
    if stroke: c.set_source_rgba(0, 0, 0, alpha * 0.9); c.set_line_width(stroke); c.stroke_preserve()
    c.set_source_rgba(*col, alpha); c.fill()
    return te.width


def pill(c, s, x, y, col, size=34, alpha=1.0):
    c.select_font_face('Archivo Black'); c.set_font_size(size); te = c.text_extents(s)
    w = te.width + 44; h = size + 26
    c.set_source_rgba(*col, alpha); rrect(c, x - w / 2, y - h / 2, w, h, h / 2); c.fill()
    c.move_to(x - te.width / 2 - te.x_bearing, y + size * 0.36); c.set_source_rgba(1, 1, 1, alpha); c.show_text(s)


# ---- silhouettes, drawn in metres in a context where y up = negative ----
def person(c):
    c.set_source_rgb(1.0, 0.55, 0.2)
    c.arc(0, -1.55, 0.14, 0, 2 * math.pi); c.fill()
    rrect(c, -0.2, -1.38, 0.4, 0.62, 0.14); c.fill()
    c.set_source_rgb(0.2, 0.3, 0.6); rrect(c, -0.19, -0.82, 0.17, 0.82, 0.07); c.fill(); rrect(c, 0.02, -0.82, 0.17, 0.82, 0.07); c.fill()
    c.set_source_rgb(1.0, 0.55, 0.2); rrect(c, -0.32, -1.36, 0.11, 0.6, 0.05); c.fill(); rrect(c, 0.21, -1.36, 0.11, 0.6, 0.05); c.fill()
    c.set_source_rgb(0.16, 0.1, 0.08); c.arc(0, -1.6, 0.15, math.pi, 2 * math.pi); c.fill()


def whale(c):
    c.set_source_rgb(0.25, 0.45, 0.85)
    c.save(); c.translate(0, -15); c.scale(3.2, 14); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.move_to(0, -1.5); c.line_to(-4, 0); c.line_to(0, -0.8); c.line_to(4, 0); c.close_path(); c.fill()
    c.set_source_rgb(0.75, 0.85, 1.0)
    c.save(); c.translate(1.2, -17); c.scale(1.4, 10); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(0.05, 0.05, 0.1); c.arc(-1.2, -24, 0.45, 0, 2 * math.pi); c.fill()


def eiffel(c):
    c.set_source_rgb(0.62, 0.42, 0.28)
    c.move_to(-62, 0); c.line_to(-18, -180); c.line_to(-5, -276); c.line_to(-1.5, -330); c.line_to(1.5, -330); c.line_to(5, -276); c.line_to(18, -180); c.line_to(62, 0)
    c.line_to(36, 0); c.curve_to(30, -45, -30, -45, -36, 0); c.close_path(); c.fill()
    c.set_source_rgb(0.5, 0.33, 0.22); c.rectangle(-44, -60, 88, 7); c.fill(); c.rectangle(-22, -178, 44, 6); c.fill()


def burj(c):
    c.set_source_rgb(0.42, 0.52, 0.68)
    pts = [(-40, 0), (-40, -200), (-28, -200), (-28, -420), (-16, -420), (-16, -600), (-7, -600), (-7, -700), (-2, -700), (0, -828), (2, -700), (7, -700), (7, -600), (16, -600), (16, -420), (28, -420), (28, -200), (40, -200), (40, 0)]
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path(); c.fill()
    c.set_source_rgb(0.3, 0.38, 0.52); c.rectangle(-3, -600, 6, 600); c.fill()


def everest(c):
    c.set_source_rgb(0.42, 0.45, 0.6)
    c.move_to(-4600, 0); c.line_to(-2300, -6200); c.line_to(-1500, -5600); c.line_to(0, -8849); c.line_to(1900, -6300); c.line_to(2900, -6800); c.line_to(6500, 0); c.close_path(); c.fill()
    c.set_source_rgb(0.95, 0.97, 1.0)
    c.move_to(-1100, -7100); c.line_to(0, -8849); c.line_to(1300, -7200); c.line_to(700, -7350); c.line_to(250, -7000); c.line_to(-350, -7300); c.close_path(); c.fill()


def plane(c):
    c.set_source_rgb(1, 1, 1)
    c.save(); c.translate(0, -11000); c.scale(60, 60)
    rrect(c, -20, -2, 40, 4, 2); c.fill()
    c.move_to(-4, 0); c.line_to(4, 0); c.line_to(-4, 14); c.line_to(-8, 14); c.close_path(); c.fill()
    c.move_to(-4, 0); c.line_to(4, 0); c.line_to(-4, -14); c.line_to(-8, -14); c.close_path(); c.fill()
    c.move_to(-18, 0); c.line_to(-14, 0); c.line_to(-20, -6); c.close_path(); c.fill()
    c.restore()


def iss(c):
    c.save(); c.translate(0, -408e3); c.scale(2500, 2500)
    c.set_source_rgb(0.85, 0.85, 0.9); c.rectangle(-6, -1, 12, 2); c.fill()
    c.set_source_rgb(0.25, 0.4, 0.95)
    for x in (-5, -3, 3, 5): c.rectangle(x - 0.7, -5, 1.4, 10); c.fill()
    c.restore()


def moon(c):
    R = 1.737e6; y = -384.4e6
    c.set_source_rgb(0.78, 0.78, 0.8); c.arc(0, y, R, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.6, 0.6, 0.64)
    for dx, dy, r in ((-0.4, -0.3, 0.22), (0.3, 0.2, 0.3), (0.1, -0.55, 0.12), (-0.25, 0.45, 0.15)): c.arc(dx * R, y + dy * R, r * R, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0, 0, 0.1, 0.35); c.arc(0, y, R, -math.pi / 2, math.pi / 2); c.arc_negative(-R * 0.35, y, R * 1.06, math.pi / 2, -math.pi / 2); c.fill()


DRAW = {'YOU': person, 'BLUE WHALE': whale, 'EIFFEL TOWER': eiffel, 'BURJ KHALIFA': burj, 'MOUNT EVEREST': everest, 'PLANES CRUISE': plane, 'SPACE STATION': iss, 'THE MOON': moon}
COLS = [(1.0, 0.5, 0.15), (0.25, 0.5, 0.95), (0.85, 0.45, 0.25), (0.35, 0.6, 0.85), (0.45, 0.4, 0.8), (0.95, 0.3, 0.45), (0.2, 0.7, 0.5), (0.6, 0.35, 0.9)]


def cnt_now(idx):
    a, b = int(math.floor(idx)), min(len(MS) - 1, int(math.floor(idx)) + 1); f = idx - a
    return math.exp(math.log(MS[a][1] / YOU) * (1 - f) + math.log(MS[b][1] / YOU) * f)


def frame(t, stars):
    span, cxw, cyw, idx = cam(t)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    sc = (H * 0.78) / span                       # px per metre
    space = ease((math.log10(span) - 4.3) / 1.2)  # 0 sky .. 1 space
    top = np.array([0.35, 0.65, 0.95]) * (1 - space) + np.array([0.04, 0.03, 0.12]) * space
    bot = np.array([0.75, 0.88, 1.0]) * (1 - space) + np.array([0.08, 0.05, 0.2]) * space
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); c.set_source(g); c.paint()
    if space > 0:
        for x, y, r, ph in stars:
            c.set_source_rgba(1, 1, 1, space * (0.5 + 0.5 * math.sin(t * 2 + ph))); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    # world transform: screen centre <- (cxw, cyw)
    c.save(); c.translate(W / 2 - cxw * sc, H * 0.56 + cyw * sc); c.scale(sc, sc)
    # Earth: flat ground when small, curved planet when big
    if span < 2e5:
        c.set_source_rgb(0.35, 0.62, 0.35); c.rectangle(-1e9 / max(sc, 1e-12) if False else -span * 50 - abs(cxw) * 2, 0, span * 100 + abs(cxw) * 4, span * 10); c.fill()
    else:
        c.set_source_rgba(0.5, 0.75, 1.0, 0.35); c.arc(0, EARTH_R, EARTH_R * 1.016, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.2, 0.45, 0.85); c.arc(0, EARTH_R, EARTH_R, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(0.3, 0.62, 0.35)
        for dx, dy, r in ((-0.3, 0.25, 0.35), (0.45, 0.4, 0.3), (0.05, 0.75, 0.25)): c.arc(dx * EARTH_R, EARTH_R + dy * EARTH_R, r * EARTH_R, 0, 2 * math.pi); c.fill()
    vis = math.ceil(idx - 1e-6)
    for j in range(len(MS) - 1, 0, -1):
        name, h, _ = MS[j]
        hpx = h * sc
        if j > vis or hpx < 1.2 or hpx > 60000 or name in ('THE MOON', 'SPACE STATION', 'PLANES CRUISE'): continue
        c.save(); c.translate(XPOS[name], 0)
        a = min(1, max(0, idx - (j - 1)) * 1.5) if j == vis else 1
        c.push_group(); DRAW[name](c); c.pop_group_to_source(); c.paint_with_alpha(a)
        c.restore()
    c.restore()
    gx = W / 2 - cxw * sc; gy = H * 0.56 + cyw * sc
    def P(xm, ym): return gx + xm * sc, gy - ym * sc
    # icons with a minimum on-screen size
    def icon(name, j, xm, ym, minpx, drawf):
        if j > vis: return
        a = min(1, max(0, idx - (j - 1)) * 1.5) if j == vis else 1
        x, y = P(xm, ym)
        if -200 < x < W + 200 and -200 < y < H + 200:
            c.save(); c.translate(x, y); c.push_group(); drawf(minpx); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
    def plane_ic(px):
        c.set_source_rgb(1, 1, 1); c.scale(px / 40, px / 40)
        rrect(c, -20, -2, 40, 4, 2); c.fill()
        c.move_to(-4, 0); c.line_to(4, 0); c.line_to(-4, 14); c.line_to(-8, 14); c.close_path(); c.fill()
        c.move_to(-4, 0); c.line_to(4, 0); c.line_to(-4, -14); c.line_to(-8, -14); c.close_path(); c.fill()
        c.move_to(-18, 0); c.line_to(-14, 0); c.line_to(-20, -7); c.close_path(); c.fill()
    def iss_ic(px):
        c.scale(px / 12, px / 12); c.set_source_rgb(0.9, 0.9, 0.95); c.rectangle(-6, -0.8, 12, 1.6); c.fill()
        c.set_source_rgb(0.25, 0.45, 1.0)
        for x in (-5, -3, 3, 5): c.rectangle(x - 0.7, -4, 1.4, 8); c.fill()
    icon('PLANES CRUISE', 5, XPOS['PLANES CRUISE'], 11000, max(46, 60 * sc), plane_ic)
    icon('SPACE STATION', 6, XPOS['SPACE STATION'], 408e3, max(70, 100 * sc), iss_ic)
    if span > 3e6:
        er = max(30, EARTH_R * sc); ex, ey = P(0, -EARTH_R)
        if er < 3000:
            c.set_source_rgb(0.2, 0.45, 0.9); c.arc(ex, ey, er, 0, 2 * math.pi); c.fill()
            c.set_source_rgb(0.3, 0.65, 0.35); c.arc(ex - er * 0.3, ey - er * 0.2, er * 0.4, 0, 2 * math.pi); c.fill()
        if vis >= 7:
            mr = max(40, 1.737e6 * sc); mx, my = P(0, 384.4e6)
            a = min(1, max(0, idx - 6) * 1.5)
            c.set_source_rgba(0.82, 0.82, 0.85, a); c.arc(mx, my, mr, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(0.62, 0.62, 0.66, a); c.arc(mx - mr * 0.3, my - mr * 0.2, mr * 0.28, 0, 2 * math.pi); c.fill(); c.arc(mx + mr * 0.3, my + mr * 0.25, mr * 0.2, 0, 2 * math.pi); c.fill()
    # THE STACK OF YOU: from the ground up to the current count
    n_now = cnt_now(idx)
    top_m = n_now * YOU
    ppx = YOU * sc
    x0, y0 = P(0, 0)
    if ppx >= 7:
        k0 = max(0, int((y0 - H) / ppx)); k1 = min(int(n_now), int(y0 / ppx) + 2)
        for k in range(k0, k1):
            c.save(); c.translate(x0, y0 - k * ppx); c.scale(sc, sc); person(c); c.restore()
    else:
        x1, y1 = P(0, top_m)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(1, 0.55, 0.15, 0.35); c.set_line_width(22); c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
        c.set_source_rgb(1, 0.62, 0.2); c.set_line_width(9); c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
        c.set_source_rgb(1, 0.85, 0.4); c.arc(x1, y1, 10, 0, 2 * math.pi); c.fill()
    tgt = MS[min(len(MS) - 1, int(round(idx)))]
    # label: the current target only, beside its top
    j = int(round(idx)); name, h, _ = MS[j]
    if j > 0 and abs(idx - j) < 0.25:
        a = 1 - abs(idx - j) / 0.25
        tx, ty = P(XPOS[name], h)
        if name == 'THE MOON': ty -= max(40, 1.737e6 * sc) + 24
        elif name in ('PLANES CRUISE', 'SPACE STATION'): ty -= 50
        pill(c, name, min(max(tx, 200), W - 200), max(ty - 40, 470), COLS[j], 36, a)
    # stacked-people ruler on the left edge: count scrolls
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
    s2 = cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s2)
    if t < T0:
        text(c, 'HOW MANY OF YOU', W / 2, 220, 78, stroke=11)
        text(c, 'STACKED UP', W / 2, 315, 78, stroke=11)
        text(c, 'TO REACH THE MOON?', W / 2, 410, 70, col=(1, 0.85, 0.2), stroke=11)
    else:
        i = int(round(idx)); name, h, cnt = MS[i]
        settle = abs(idx - round(idx)) < 0.02
        # rolling count during moves (log interpolation)
        if not settle:
            n = h / YOU
            a, b = int(math.floor(idx)), min(len(MS) - 1, int(math.floor(idx)) + 1); f = idx - a
            n = math.exp(math.log(MS[a][1] / YOU) * (1 - f) + math.log(MS[b][1] / YOU) * f)
            cnt = f'{int(n):,}' if n < 1e6 else f'{n / 1e6:,.0f} MILLION'
        text(c, f'{cnt}', W / 2, 260, 120 if len(cnt) < 9 else 96, col=(1, 0.88, 0.25), stroke=13)
        text(c, 'OF YOU' if cnt != '1' else 'OF YOU', W / 2, 345, 60, stroke=10)
    if t > T_LAST + 1.0:
        a = ease((t - T_LAST - 1.0) / 0.35)
        text(c, 'HOW MANY TO THE SUN?', W / 2, 1180, 70, col=(1, 1, 1), stroke=11, alpha=a)
        text(c, 'GUESS IN THE COMMENTS', W / 2, 1270, 50, col=(1, 0.85, 0.2), stroke=9, alpha=a)
    return arr


def audio(out, sr=44100):
    n = int((DUR + 0.5) * sr); L = np.zeros(n); rng = np.random.default_rng(2)
    def add(t0, y, amp):
        i = int(t0 * sr); seg = L[i:i + len(y)]; seg += amp * y[:len(seg)]
    def tone(f, d, dec):
        x = np.arange(int(d * sr)) / sr; return np.sin(2 * np.pi * f * x) * np.exp(-x * dec) * np.minimum(1, x / 0.004)
    tt = np.arange(n) / sr
    # pad that rises an octave over the whole dive
    base = 65.4 * 2 ** (np.clip((tt - T0) / (T_LAST - T0), 0, 1))
    ph = np.cumsum(2 * np.pi * base / sr)
    L += 0.05 * (np.sin(ph) + 0.5 * np.sin(1.5 * ph) + 0.3 * np.sin(2 * ph)) * np.minimum(1, tt / 1.0)
    for k in range(len(MS) - 1):
        t0 = T0 + k * STEP + HOLD
        d = MOVE + 0.2; x = np.arange(int(d * sr)) / sr
        nz = rng.normal(0, 1, len(x)); env = np.sin(np.pi * x / d) ** 2
        from scipy.signal import butter, sosfilt
        sw = sosfilt(butter(2, [300, 2500], 'band', fs=sr, output='sos'), nz) * env
        add(t0 - 0.1, sw, 0.5)
        for j, f in enumerate((523, 659, 784)): add(t0 + MOVE + 0.02 * j, tone(f * 2 ** (k / 12), 0.5, 7), 0.12)
    add(T_LAST, tone(65, 2.5, 1.5) + 0.0, 0.5)
    for j, f in enumerate((261, 329, 392, 523)): add(T_LAST + 0.05 * j, tone(f, 2.2, 1.8), 0.12)
    L *= np.minimum(1, (DUR + 0.5 - tt) / 0.7).clip(0)
    L = np.tanh(L * 1.3) * 0.8
    with wave.open(out, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((L * 32767).astype(np.int16).tobytes())


def main():
    rng = np.random.default_rng(5); stars = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(1, 3), rng.uniform(0, 6)) for _ in range(260)]
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        os.makedirs(out, exist_ok=True)
        for t in map(float, sys.argv[3].split(',')):
            arr = frame(t, stars); cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, W, H).write_to_png(f'{out}/t_{t:05.2f}.png')
        return
    tmp = out + '.v.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', '12', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): ff.stdin.write(frame(i / FPS, stars).tobytes())
    ff.stdin.close(); ff.wait()
    audio(out + '.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', out + '.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    print('done', out, DUR)


if __name__ == '__main__':
    main()
