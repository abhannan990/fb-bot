"""Lab sample: "Which glass fills first?" pipe puzzle (satisfying + guess format).
python lab/sims/pipes.py times             -> print fill time of every glass
python lab/sims/pipes.py render OUT [stills]
Water splits evenly at every junction; a capped pipe fills, then its share goes to the other branches."""
import sys, math, subprocess, os
import numpy as np
import cairo

W, H, FPS = 1080, 1920, 30
SPEED = 760.0          # px/s of water front at full flow
Q = 1.0
T_Q = 0.5              # tap opens almost at once (hook: motion in the first second)

# ---- layout -------------------------------------------------------------------------
TAP = (540, 422)
GL = {  # glass: x centre, top y, bottom y, top width
    'A': (160, 1200, 1380, 112),
    'B': (330, 1260, 1380, 96),
    'C': (500, 1150, 1380, 150),
    'D': (680, 1240, 1380, 104),
    'E': (850, 1210, 1380, 118),
}
EDGES = []   # (points, target)  target = ('n', id) | ('g', letter) | ('cap',)
NODES = {}


def edge(pts, target):
    EDGES.append((pts, target)); return len(EDGES) - 1


def node(nid, *outs):
    NODES[nid] = list(outs)


R0 = edge([(540, 450), (540, 520)], ('n', 1))
node(1,
     edge([(540, 520), (300, 520), (300, 640)], ('n', 2)),
     edge([(540, 520), (780, 520), (780, 640)], ('n', 3)))
node(2,
     edge([(300, 640), (160, 640), (160, 1170)], ('g', 'A')),
     edge([(300, 640), (400, 640), (400, 770)], ('n', 4)))
node(4,
     edge([(400, 770), (330, 770), (330, 1230)], ('g', 'B')),
     edge([(400, 770), (452, 770), (452, 930), (420, 930), (420, 1010)], ('cap',)))
node(3,
     edge([(780, 640), (620, 640), (620, 910)], ('n', 5)),
     edge([(780, 640), (850, 640), (850, 1142)], ('cap',)))      # E looks direct but is plugged
node(5,
     edge([(620, 910), (500, 910), (500, 1120)], ('g', 'C')),
     edge([(620, 910), (680, 910), (680, 1210)], ('g', 'D')))


def plen(p):
    return sum(math.dist(p[i], p[i + 1]) for i in range(len(p) - 1))


LEN = [plen(p) for p, _ in EDGES]


def gcap(k):
    x, y0, y1, w = GL[k]
    return (y1 - y0) * (w * 0.9) / 16000.0       # volume units


class Sim:
    def __init__(s):
        s.f = [0.0] * len(EDGES); s.v = {k: 0.0 for k in GL}; s.rate = [0.0] * len(EDGES)
        s.grate = {k: 0.0 for k in GL}; s.t = 0.0; s.full = {}; s.ev = []

    def sat(s, e):
        if s.f[e] < LEN[e] - 1e-6: return False
        tg = EDGES[e][1]
        if tg[0] == 'cap': return True
        if tg[0] == 'g': return s.v[tg[1]] >= gcap(tg[1])
        return all(s.sat(o) for o in NODES[tg[1]])

    def flow(s, e, r, dt):
        s.rate[e] += r
        if s.f[e] < LEN[e]:
            was = s.f[e]; s.f[e] = min(LEN[e], s.f[e] + r * SPEED * dt)
            if was < LEN[e] and s.f[e] >= LEN[e]:
                tg = EDGES[e][1]
                s.ev.append((s.t, 'cap' if tg[0] == 'cap' else 'arrive', e))
            return
        tg = EDGES[e][1]
        if tg[0] == 'g':
            k = tg[1]
            if s.v[k] < gcap(k):
                s.v[k] = min(gcap(k), s.v[k] + r * dt); s.grate[k] += r
                if s.v[k] >= gcap(k) and k not in s.full:
                    s.full[k] = s.t; s.ev.append((s.t, 'full', k))
            return
        if tg[0] == 'n':
            op = [o for o in NODES[tg[1]] if not s.sat(o)]
            for o in op: s.flow(o, r / len(op), dt)

    def step(s, dt):
        s.rate = [0.0] * len(EDGES); s.grate = {k: 0.0 for k in GL}
        s.flow(R0, Q, dt); s.t += dt


def times():
    s = Sim()
    while s.t < 60 and len(s.full) < 4:
        s.step(1 / 240)
    return s.full


# ---- drawing ------------------------------------------------------------------------
def font(cr, name, size):
    cr.select_font_face(name, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); cr.set_font_size(size)


def text_c(cr, s, x, y, size, fill=(1, 1, 1), stroke=8, fname='Anton', alpha=1.0):
    font(cr, fname, size); e = cr.text_extents(s)
    cr.move_to(x - e.x_advance / 2, y); cr.text_path(s)
    cr.set_source_rgba(0, 0, 0, 0.9 * alpha); cr.set_line_width(stroke); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgba(*fill, alpha); cr.fill()


def partial(p, d):
    out = [p[0]]; acc = 0.0
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]; L = math.dist(a, b)
        if acc + L >= d:
            u = (d - acc) / L if L else 0
            out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)); return out
        out.append(b); acc += L
    return out


def poly(cr, p):
    cr.move_to(*p[0])
    for q in p[1:]: cr.line_to(*q)


def glass_shape(cr, k, inset=0.0, frac=1.0):
    x, y0, y1, w = GL[k]; wb = w * 0.8
    yt = y1 - (y1 - y0) * frac
    wt = wb + (w - wb) * frac
    cr.move_to(x - wt / 2 + inset, yt); cr.line_to(x + wt / 2 - inset, yt)
    cr.line_to(x + wb / 2 - inset, y1 - inset); cr.line_to(x - wb / 2 + inset, y1 - inset); cr.close_path()


def background(cr):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.08, 0.11, 0.2); g.add_color_stop_rgb(1, 0.03, 0.04, 0.09)
    cr.set_source(g); cr.paint()
    rg = cairo.RadialGradient(540, 820, 50, 540, 820, 900)
    rg.add_color_stop_rgba(0, 0.25, 0.45, 0.8, 0.22); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.set_source(rg); cr.paint()


WATER = (0.18, 0.66, 1.0)
CAM = {'x': 540.0, 'y': 572.0}


def draw(cr, s, t, win, t_win):
    background(cr)
    # slow push-in on the whole rig (keeps every frame moving); scaled so all of it sits above the Shorts title zone
    # camera: z 1.3 keeps the whole width of the rig on screen; it follows the leading water front up/down,
    # never lets the tap climb under the title, and ends framed on the glasses so the % labels read on a phone
    fy = TAP[1] + 200
    fronts = [partial(p, s.f[i])[-1] for i, (p, tg) in enumerate(EDGES) if 0 < s.f[i] < LEN[i]]
    if fronts: fy = max(q[1] for q in fronts)
    elif any(v > 0 for v in s.v.values()): fy = 1300
    if t >= t_win - 1.0: fy = 1300
    CAM['y'] += (fy - CAM['y']) * 0.06
    z = 1.12
    sy = 900; cx = 506 + 5 * math.sin(t * 0.9); cy = CAM['y']
    top = sy + (TAP[1] - 100 - cy) * z            # screen y of the tap's top
    if top < 330: cy -= (330 - top) / z
    # finish: title makes way, camera pushes in on the glasses
    fin = min(1.0, max(0.0, (t - (t_win - 1.0)) / 0.8)); fin = fin * fin * (3 - 2 * fin)
    z = z + (1.25 - z) * fin; cy = cy + (1290 - cy) * fin; sy = sy + (1000 - sy) * fin
    sx = 540; cy += 6 * math.sin(t * 1.3)
    cr.save(); cr.translate(sx, sy); cr.rotate(0.006 * math.sin(t * 0.7)); cr.scale(z, z); cr.translate(-cx, -cy)
    # blueprint grid behind the rig (world space, moves with the camera)
    cr.set_line_width(1.2); cr.set_source_rgba(0.45, 0.65, 1.0, 0.10)
    for gx in range(-200, 1300, 36): cr.move_to(gx, -200); cr.line_to(gx, 1900)
    for gy in range(-200, 1900, 36): cr.move_to(-200, gy); cr.line_to(1300, gy)
    cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_ROUND); cr.set_line_join(cairo.LINE_JOIN_ROUND)
    # pipes: outline, glass tube
    for p, tg in EDGES:
        poly(cr, p); cr.set_source_rgb(0.55, 0.62, 0.75); cr.set_line_width(34); cr.stroke()
    for p, tg in EDGES:
        poly(cr, p); cr.set_source_rgb(0.1, 0.13, 0.22); cr.set_line_width(24); cr.stroke()
    # water
    for i, (p, tg) in enumerate(EDGES):
        if s.f[i] <= 0: continue
        q = partial(p, s.f[i])
        poly(cr, q); cr.set_source_rgba(*WATER, 0.35); cr.set_line_width(30); cr.stroke()
        poly(cr, q); cr.set_source_rgb(*WATER); cr.set_line_width(20); cr.stroke()
        poly(cr, q); cr.set_source_rgba(0.75, 0.92, 1, 0.8); cr.set_line_width(5)
        cr.save(); cr.translate(-5, -4); poly(cr, q); cr.restore(); cr.stroke()
    # plugs (red caps) at capped ends
    for i, (p, tg) in enumerate(EDGES):
        if tg[0] != 'cap': continue
        (ax, ay), (bx, by) = p[-2], p[-1]; L = math.dist(p[-2], p[-1])
        ux, uy = (bx - ax) / L, (by - ay) / L
        cr.save(); cr.translate(bx + ux * 6, by + uy * 6); cr.rotate(math.atan2(uy, ux))
        cr.rectangle(-10, -24, 22, 48); cr.set_source_rgb(0.92, 0.2, 0.22); cr.fill_preserve()
        cr.set_source_rgb(0.4, 0.05, 0.08); cr.set_line_width(4); cr.stroke(); cr.restore()
    # tap
    tx, ty = TAP
    cr.rectangle(tx - 120, ty - 70, 240, 44); cr.set_source_rgb(0.62, 0.68, 0.78); cr.fill()
    cr.rectangle(tx - 26, ty - 34, 52, 64); cr.fill()
    on = t >= T_Q
    ang = -0.9 if on else 0.0
    cr.save(); cr.translate(tx, ty - 80); cr.rotate(ang)
    cr.rectangle(-70, -14, 140, 28); cr.set_source_rgb(0.95, 0.3, 0.3); cr.fill(); cr.restore()
    cr.arc(tx, ty - 80, 18, 0, 2 * math.pi); cr.set_source_rgb(0.85, 0.85, 0.9); cr.fill()
    # glasses
    for k in GL:
        x, y0, y1, w = GL[k]
        fr = s.v[k] / gcap(k)
        glass_shape(cr, k); cr.set_source_rgba(0.7, 0.85, 1, 0.1); cr.fill()
        if fr > 0:
            glass_shape(cr, k, 5, fr); cr.set_source_rgb(*WATER); cr.fill()
            if s.grate[k] > 0:   # stream + ripple on the surface
                wb = w * 0.8; yt = y1 - (y1 - y0) * fr
                cr.set_source_rgba(0.8, 0.95, 1, 0.9); cr.set_line_width(4)
                for j in range(3):
                    ph = (t * 3 + j / 3) % 1
                    cr.move_to(x - (wb / 2) * (0.3 + 0.6 * ph), yt + 3); cr.line_to(x + (wb / 2) * (0.3 + 0.6 * ph), yt + 3)
                cr.stroke()
        # falling stream from pipe mouth
        if s.grate[k] > 0:
            yt = y1 - (y1 - y0) * fr
            cr.move_to(x, y0 - 30); cr.line_to(x, yt); cr.set_source_rgb(*WATER); cr.set_line_width(12); cr.stroke()
        gold = (k == win and t >= t_win)
        glass_shape(cr, k)
        if gold:
            cr.set_source_rgba(1, 0.82, 0.2, 0.5); cr.set_line_width(22); cr.stroke_preserve()
        cr.set_source_rgb(0.92, 0.96, 1); cr.set_line_width(7); cr.stroke()
        if t >= t_win and k != 'E':
            a = min(1, (t - t_win - 0.3) * 4)
            if a > 0: text_c(cr, f'{int(fr * 100)}%', x, (y0 + y1) / 2 + 16, 40, fill=(1, 0.85, 0.25) if gold else (1, 1, 1), stroke=7, alpha=a)
        # letter badge
        cr.arc(x, y1 + 52, 33, 0, 2 * math.pi)
        cr.set_source_rgb(*((1, 0.8, 0.15) if gold else (0.95, 0.97, 1))); cr.fill()
        text_c(cr, k, x, y1 + 70, 48, fill=(0.08, 0.1, 0.2), stroke=0)
    cr.restore()
    # text
    ta = 1 - min(1.0, max(0.0, (t - (t_win - 1.0)) / 0.4))
    if ta > 0:
        text_c(cr, 'WHICH GLASS', 540, 150, 104, fill=(1, 1, 1), stroke=12, alpha=ta)
        text_c(cr, 'FILLS FIRST?', 540, 262, 104, fill=(1, 0.82, 0.2), stroke=12, alpha=ta)
    if t < 2.6:
        al = min(1, (2.6 - t) * 3)
        cr.save(); cr.set_source_rgba(0.02, 0.03, 0.08, 0.85 * al)
        x0, y0, w0, h0, r0 = 300, 1362, 480, 92, 30
        cr.new_sub_path(); cr.arc(x0 + w0 - r0, y0 + r0, r0, -math.pi / 2, 0); cr.arc(x0 + w0 - r0, y0 + h0 - r0, r0, 0, math.pi / 2)
        cr.arc(x0 + r0, y0 + h0 - r0, r0, math.pi / 2, math.pi); cr.arc(x0 + r0, y0 + r0, r0, math.pi, 3 * math.pi / 2); cr.close_path(); cr.fill(); cr.restore()
        text_c(cr, 'GUESS NOW!', 540, 1436, 74, fill=(1, 1, 1), stroke=9, alpha=al)
    if t >= t_win:
        a = min(1, (t - t_win) * 4)
        text_c(cr, f'{win} WINS!', 540, 300, 150, fill=(1, 0.82, 0.2), stroke=10, alpha=a)


def render(out, stills=False):
    full = times(); win = min(full, key=full.get); t_win = T_Q + full[win]
    T_END = t_win + 2.4
    print('fill times', {k: round(v, 2) for k, v in sorted(full.items(), key=lambda x: x[1])}, 'end', round(T_END, 2))
    os.makedirs('/tmp/pipes', exist_ok=True)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cr = cairo.Context(surf)
    s = Sim(); sub = 8; t = 0.0
    ff = None
    if not stills:
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '12', '-preset', 'slow', '-tune', 'animation', '/tmp/pipes/v.mp4'], stdin=subprocess.PIPE)
    nf = int(T_END * FPS); flows = []
    for fi in range(nf):
        t = fi / FPS
        if T_Q <= t and s.t < full[win] - 1e-9:
            for _ in range(sub):
                if s.t < full[win] - 1e-9: s.step(1 / FPS / sub)
        elif t >= t_win:
            s.grate = {k: 0.0 for k in GL}; s.v[win] = gcap(win)
        flows.append(sum(s.grate.values()) if t >= T_Q else 0)
        draw(cr, s, t, win, t_win)
        if stills:
            if fi in (15, int((T_Q + 0.8) * FPS), int((T_Q + 3) * FPS), int((t_win - 1.5) * FPS), nf - 5):
                surf.write_to_png(f'/tmp/pipes/s{fi:04d}.png')
        else:
            ff.stdin.write(surf.get_data())
    if stills: return
    ff.stdin.close(); ff.wait()
    ev = [(T_Q + e[0], e[1], e[2]) for e in s.ev]
    audio(ev, T_END, t_win, '/tmp/pipes/a.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/tmp/pipes/v.mp4', '-i', '/tmp/pipes/a.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)


def audio(ev, dur, t_win, out, sr=44100):
    import wave
    n = int(dur * sr) + sr; a = np.zeros(n); rng = np.random.default_rng(3)

    def add(sig, t0):
        i = int(t0 * sr); m = min(len(sig), n - i)
        if m > 0: a[i:i + m] += sig[:m]
    tt = lambda d: np.arange(int(d * sr)) / sr
    for k in range(0):                         # (countdown removed)
        x = tt(0.08); add(0.5 * np.sin(2 * np.pi * 1500 * x) * np.exp(-x * 60), k)
    x = tt(0.35); add(0.35 * rng.standard_normal(len(x)) * np.exp(-x * 9), T_Q)   # tap squeak/whoosh
    # running water: band-limited noise with gurgle
    seg = np.arange(int(T_Q * sr), int(t_win * sr) + int(0.4 * sr))
    seg = seg[seg < n]
    nz = rng.standard_normal(len(seg)); k = np.ones(40) / 40; nz = np.convolve(nz, k, 'same') * 3
    gur = 0.6 + 0.4 * np.sin(2 * np.pi * 7 * seg / sr) * np.sin(2 * np.pi * 1.3 * seg / sr)
    a[seg] += 0.22 * nz * gur
    for t0, kind, e in ev:
        if kind == 'arrive':                  # plop into glass
            x = tt(0.18); f = 300 + 500 * x / 0.18; add(0.5 * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-x * 18), t0)
        if kind == 'cap':                     # dull clunk on the plug
            x = tt(0.25); add(0.6 * np.sin(2 * np.pi * 90 * x) * np.exp(-x * 20), t0)
    x = tt(1.6)                               # win chime
    for j, f in enumerate([784, 988, 1175, 1568]):
        add(0.25 * np.sin(2 * np.pi * f * x) * np.exp(-x * 2.5), t_win + j * 0.07)
    a = a / max(1e-6, np.abs(a).max()) * 0.85
    with wave.open(out, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((a * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    if sys.argv[1] == 'times':
        print({k: round(v, 2) for k, v in sorted(times().items(), key=lambda x: x[1])})
        print({k: round(gcap(k), 2) for k in GL}, [round(l) for l in LEN])
    else:
        render(sys.argv[2], len(sys.argv) > 3)
