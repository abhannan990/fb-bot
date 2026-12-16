"""Lab sample: "The ball grows every bounce. How many bounces to fill the circle?"
python lab/sims/grow.py search            -> seeds with a good length
python lab/sims/grow.py render SEED OUT [stills]"""
import sys, math, os, random, subprocess, wave, colorsys
import numpy as np
import cairo

W, H, FPS = 1080, 1920, 30
CX, CY, RR = 540.0, 860.0, 400.0     # arena
R0, GROW = 70.0, 1.055
G = 1500.0
DT = 1 / 600
T_INTRO = 0.0
HOLD = 2.6
PENTA = [0, 2, 4, 7, 9]


def simulate(seed, tmax=80):
    rnd = random.Random(seed)
    p = np.array([CX + rnd.uniform(-60, 60), CY + 120.0]); v = np.array([rnd.uniform(-420, 420), 500.0])
    r = R0; t = 0.0; frames = []; ev = []; nf = 0.0
    while t < tmax:
        if t >= nf:
            frames.append((t, p.copy(), r, len(ev))); nf += 1 / FPS
        if r >= RR - 2.5: break
        v[1] += G * DT; p += v * DT; t += DT
        d = p - (CX, CY); dist = math.hypot(*d)
        if dist + r >= RR:
            n = d / dist
            vn = v @ n
            if vn > 0:
                v -= 2 * vn * n
                a = rnd.uniform(-0.07, 0.07); c, s = math.cos(a), math.sin(a)
                v = np.array([c * v[0] - s * v[1], s * v[0] + c * v[1]])
                sp = math.hypot(*v)
                if sp < 700: v *= 700 / sp
                r = min(RR - 2.0, r * GROW)
                ev.append((t, r))
            p = np.array([CX, CY]) + n * (RR - r - 0.01)
    t_full = t
    frames.append((t, p.copy(), r, len(ev)))
    return frames, ev, t_full


def search(n=300):
    res = []
    for seed in range(n):
        fr, ev, tf = simulate(seed)
        res.append((abs(tf - 30), seed, round(tf, 1), len(ev)))
    for x in sorted(res)[:10]: print(x)


def font(cr, size, name='Anton'):
    cr.select_font_face(name, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(size)


def text_c(cr, s, x, y, size, fill=(1, 1, 1), stroke=10, alpha=1.0, name='Anton'):
    font(cr, size, name); e = cr.text_extents(s)
    cr.move_to(x - e.x_advance / 2, y); cr.text_path(s)
    if stroke:
        cr.set_source_rgba(0, 0, 0, 0.9 * alpha); cr.set_line_width(stroke); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*fill, alpha); cr.fill()


def hue(i):
    return colorsys.hsv_to_rgb((i * 0.061) % 1, 0.75, 1.0)


def render(seed, out, stills=None):
    frames, ev, tf = simulate(seed)
    nb = len(ev)
    print('seed', seed, 'fills at', round(tf, 2), 's after', nb, 'bounces')
    os.makedirs('/tmp/grow', exist_ok=True)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    n_intro = int(T_INTRO * FPS); n_hold = int(HOLD * FPS)
    seq = [frames[0]] * n_intro + frames + [frames[-1]] * n_hold
    T_END = len(seq) / FPS
    ff = None
    if not stills:
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '12', '-preset', 'slow', '-tune', 'animation', '/tmp/grow/v.mp4'], stdin=subprocess.PIPE)
    trail = []
    full_i = n_intro + len(frames) - 1
    for i, (ts, p, r, k) in enumerate(seq):
        t = i / FPS
        trail.append((p.copy(), r, k)); trail = trail[-10:]
        # background
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.13, 0.07, 0.26); g.add_color_stop_rgb(1, 0.04, 0.02, 0.10)
        cr.set_source(g); cr.paint()
        col = hue(k)
        # opening: camera starts tight on the ball and pulls out to the whole circle (hook)
        oz = 1.0 + 1.6 * (1 - min(1.0, t / 1.3)) ** 2
        cr.save(); cr.translate(p[0], p[1]); cr.scale(oz, oz); cr.translate(-p[0] + (CX - p[0]) * 0 , -p[1])
        if oz > 1.0:
            k_ = (oz - 1.0) / 1.6; cr.translate((CX - p[0]) * (1 - k_) * 0, 0)
        # arena glow + ring
        rg = cairo.RadialGradient(CX, CY, RR * 0.6, CX, CY, RR * 1.25)
        rg.add_color_stop_rgba(0, *col, 0.0); rg.add_color_stop_rgba(0.8, *col, 0.10); rg.add_color_stop_rgba(1, *col, 0.0)
        cr.set_source(rg); cr.paint()
        flash = 0.0
        if k > 0:
            lt = ts - ev[k - 1][0]; flash = max(0, 1 - lt * 6) if i >= n_intro else 0
        cr.arc(CX, CY, RR + 9, 0, 2 * math.pi); cr.set_source_rgba(*col, 0.35 + 0.4 * flash); cr.set_line_width(26); cr.stroke()
        cr.arc(CX, CY, RR + 9, 0, 2 * math.pi); cr.set_source_rgb(1, 1, 1); cr.set_line_width(7); cr.stroke()
        # trail
        if i < full_i:
            for j, (tp, tr, tk) in enumerate(trail[:-1]):
                a = (0.05 + 0.25 * j / len(trail)) * (1 - 0.8 * tr / RR)
                cr.arc(tp[0], tp[1], tr, 0, 2 * math.pi); cr.set_source_rgba(*hue(tk), a); cr.fill()
        # ball
        bg = cairo.RadialGradient(p[0] - r * 0.35, p[1] - r * 0.4, r * 0.1, p[0], p[1], r)
        bg.add_color_stop_rgb(0, min(1, col[0] + .45), min(1, col[1] + .45), min(1, col[2] + .45)); bg.add_color_stop_rgb(1, col[0] * .75, col[1] * .75, col[2] * .75)
        cr.arc(p[0], p[1], r, 0, 2 * math.pi); cr.set_source(bg); cr.fill()
        cr.arc(p[0], p[1], r, 0, 2 * math.pi); cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(max(3, r * 0.04)); cr.stroke()
        cr.restore()
        # HUD
        text_c(cr, 'IT GROWS EVERY BOUNCE', 540, 165, 84, fill=(1, 1, 1), stroke=11)
        text_c(cr, 'HOW MANY TO FILL IT?', 540, 265, 84, fill=(1, 0.82, 0.2), stroke=11)
        pct = int(min(100, (r * r) / (RR * RR) * 100))
        if i >= full_i: pct = 100
        sc = 1 + 0.18 * flash
        cr.save(); cr.translate(540, 1400); cr.scale(sc, sc)
        text_c(cr, f'{k}', 0, 0, 120, fill=(1, 1, 1), stroke=12); cr.restore()
        text_c(cr, 'BOUNCES', 540, 1450, 44, fill=(0.8, 0.85, 1), stroke=7)
        # fill bar under the title
        bx, by, bw, bh = 290, 312, 500, 22
        cr.rectangle(bx, by, bw, bh); cr.set_source_rgba(1, 1, 1, 0.15); cr.fill()
        cr.rectangle(bx, by, bw * pct / 100, bh); cr.set_source_rgb(*col); cr.fill()
        text_c(cr, f'{pct}% FULL', 540, 380, 40, fill=(1, 1, 1), stroke=6)
        if i >= full_i:
            a = min(1, (i - full_i) / 8)
            cr.set_source_rgba(1, 1, 1, max(0, 0.6 - (i - full_i) / 12)); cr.paint()
            text_c(cr, 'FULL!', CX, CY + 40, 170, fill=(1, 1, 1), stroke=16, alpha=a)
            text_c(cr, 'DID YOU GUESS RIGHT?', CX, CY + 130, 56, fill=(1, 0.85, 0.25), stroke=9, alpha=a)
        if stills:
            if i in stills: surf.write_to_png(f'/tmp/grow/s{i:04d}.png')
        else:
            ff.stdin.write(surf.get_data())
    if stills: return
    ff.stdin.close(); ff.wait()
    audio([(T_INTRO + e[0], e[1]) for e in ev], T_END, T_INTRO + tf, '/tmp/grow/a.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/tmp/grow/v.mp4', '-i', '/tmp/grow/a.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)


def audio(ev, dur, t_full, out, sr=44100):
    n = int(dur * sr) + sr; a = np.zeros(n)

    def add(sig, t0):
        i = int(t0 * sr); m = min(len(sig), n - i)
        if m > 0: a[i:i + m] += sig[:m]
    last = -1
    for j, (t0, r) in enumerate(ev):
        if t0 - last < 0.045: continue     # cap note rate in the final frenzy
        last = t0
        deg = j % 15; semi = PENTA[deg % 5] + 12 * (deg // 5)
        f = 261.63 * 2 ** (semi / 12)
        L = 0.5; x = np.arange(int(L * sr)) / sr
        env = np.exp(-x * (7 + 10 * r / RR))
        sig = (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(2 * np.pi * 2 * f * x) + 0.15 * np.sin(2 * np.pi * 3 * f * x)) * env
        thump = np.sin(2 * np.pi * (70 + 30 * r / RR) * x) * np.exp(-x * 25) * (0.4 + r / RR)
        add(0.32 * sig + 0.35 * thump, t0)
    x = np.arange(int(2.2 * sr)) / sr
    for jj, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
        add(0.3 * np.sin(2 * np.pi * f * x) * np.exp(-x * 2.2), t_full + jj * 0.06)
    nz = np.random.default_rng(1).standard_normal(len(x)); add(0.3 * nz * np.exp(-x * 8), t_full)
    a = a / max(1e-6, np.abs(a).max()) * 0.85
    with wave.open(out, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((a * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    if sys.argv[1] == 'search': search()
    else:
        st = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
        render(int(sys.argv[2]), sys.argv[3], st)
