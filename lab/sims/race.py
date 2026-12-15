"""Lab sample 6: country ball race down an obstacle course (pymunk 2D physics), camera follows the leader.
python lab/sims/race.py FLAGDIR search N
python lab/sims/race.py FLAGDIR render SEED OUT.mp4 [stills t1,t2]"""
import sys, math, os, io, random, subprocess, wave
import numpy as np
import cairo, pymunk

W, H, FPS = 1080, 1920, 30
SUB = 4
G = 1100
R = 28
NAMES = {'us': 'USA', 'gb': 'UK', 'br': 'BRAZIL', 'in': 'INDIA', 'pk': 'PAKISTAN', 'jp': 'JAPAN', 'de': 'GERMANY', 'fr': 'FRANCE',
         'cn': 'CHINA', 'ca': 'CANADA', 'au': 'AUSTRALIA', 'mx': 'MEXICO', 'it': 'ITALY', 'es': 'SPAIN', 'kr': 'KOREA', 'ng': 'NIGERIA'}
CODES = list(NAMES)
GATE_T = 1.2
FINISH_Y = 7000
WW = 840; S = W / WW; VH = H / S     # world width, screen scale, visible world height
L, RW = 20, WW - 20          # walls
CXW = WW / 2


def build(seed):
    rnd = random.Random(seed)
    sp = pymunk.Space(); sp.gravity = (0, G)
    st = sp.static_body; segs = []
    def seg(a, b, r=6, kind='wall'):
        s = pymunk.Segment(st, a, b, r); s.elasticity = 0.55; s.friction = 0.5; sp.add(s); segs.append((a, b, r, kind)); return s
    seg((L, -400), (L, FINISH_Y + 400)); seg((RW, -400), (RW, FINISH_Y + 400))
    gate = pymunk.Segment(st, (L, 520), (RW, 520), 6); gate.elasticity = 0.3; sp.add(gate)
    pegs = []
    def peg(x, y, r=11):
        c = pymunk.Circle(st, r, (x, y)); c.elasticity = 0.6; c.friction = 0.3; sp.add(c); pegs.append((x, y, r))
    # peg field 1
    for row in range(12):
        y = 700 + row * 95; off = 55 if row % 2 else 0
        for x in range(L + 50 + off, RW - 30, 100): peg(x, y, 10)
    # zig-zag ramps
    y = 1950
    for k in range(6):
        if k % 2 == 0: seg((L, y), (RW - 120, y + 240), 8, 'ramp')
        else: seg((RW, y), (L + 120, y + 240), 8, 'ramp')
        y += 330
    # spinners
    spinners = []
    for k, (x, yy, w) in enumerate([(250, 3950, 1.6), (590, 4250, -1.9), (320, 4600, 2.2), (550, 4950, -1.5)]):
        b = pymunk.Body(body_type=pymunk.Body.KINEMATIC); b.position = (x, yy); b.angular_velocity = w
        s = pymunk.Segment(b, (-135, 0), (135, 0), 11); s.elasticity = 0.7; s.friction = 0.6; sp.add(b, s); spinners.append((b, 135))
    # peg field 2 (denser, bigger pegs)
    for row in range(10):
        y = 5300 + row * 85; off = 50 if row % 2 else 0
        for x in range(L + 45 + off, RW - 30, 92): peg(x, y, 12)
    # funnel to a one-ball chute
    seg((L, 6250), (CXW - 50, 6650), 8, 'ramp'); seg((RW, 6250), (CXW + 50, 6650), 8, 'ramp')
    seg((CXW - 50, 6650), (CXW - 50, FINISH_Y + 300), 6); seg((CXW + 50, 6650), (CXW + 50, FINISH_Y + 300), 6)
    balls = []
    order = CODES[:]; rnd.shuffle(order)
    for i, c in enumerate(order):
        x = L + 60 + (i % 8) * 96 + rnd.uniform(-6, 6); yy = 300 + (i // 8) * 80 + rnd.uniform(-5, 5)
        b = pymunk.Body(1, pymunk.moment_for_circle(1, 0, R)); b.position = (x, yy)
        s = pymunk.Circle(b, R); s.elasticity = 0.5; s.friction = 0.15; sp.add(b, s); balls.append((c, b))
    return sp, gate, balls, segs, pegs, spinners


def simulate(seed, tmax=40.0, record=False):
    sp, gate, balls, segs, pegs, spinners = build(seed)
    rnd_n = random.Random(seed + 99)
    dt = 1 / (FPS * SUB); t = 0.0; fin = {}; frames = []; events = []; gate_on = True
    nf = 0
    contacts = {}
    def hit(arb, space, data):
        if arb.is_first_contact and arb.total_impulse.length > 120:
            events.append(('hit', t, arb.total_impulse.length))
    sp.on_collision(post_solve=hit)
    while t < tmax:
        if gate_on and t >= GATE_T: sp.remove(gate); gate_on = False; events.append(('gate', t, 0))
        for _ in range(SUB):
            sp.step(dt); t += dt
        for c, b in balls:
            if t > GATE_T + 1 and b.velocity.length < 15 and b.position.y < 6600:
                b.apply_impulse_at_local_point((rnd_n.uniform(-90, 90), -60))
            if c not in fin and b.position.y > FINISH_Y: fin[c] = t; events.append(('finish', t, len(fin)))
        if record:
            frames.append((t, [(c, b.position.x, b.position.y, b.angle) for c, b in balls], [(sb.position.x, sb.position.y, sb.angle, ln) for sb, ln in spinners]))
        if len(fin) >= 3 and t > max(fin.values()) + 2.5: break
        if len(fin) == len(balls): break
    return dict(fin=fin, frames=frames, events=events, segs=segs, pegs=pegs)


def leaders(frames):
    out = []
    for t, bs, _ in frames:
        out.append(max(bs, key=lambda x: x[2])[0])
    return out


def search(n):
    best = []
    for seed in range(n):
        s = simulate(seed, 38, record=True)
        f = sorted(s['fin'].items(), key=lambda x: x[1])
        if len(f) < 3: continue
        t1 = f[0][1]; ld = leaders(s['frames'])
        changes = sum(1 for a, b in zip(ld, ld[1:]) if a != b)
        gap = f[1][1] - f[0][1]
        sc = -abs(t1 - 24) * 2 + min(changes, 25) * 0.6 - abs(gap - 0.6) * 4
        best.append((round(sc, 1), seed, round(t1, 1), changes, round(gap, 2), [c for c, _ in f[:3]]))
    best.sort(reverse=True)
    for b in best[:10]: print(b)


def flag_surfaces(fdir):
    import cairosvg
    out = {}
    for c in CODES:
        png = cairosvg.svg2png(url=os.path.join(fdir, c + '.svg'), output_width=2 * R * 2, output_height=2 * R * 2)
        out[c] = cairo.ImageSurface.create_from_png(io.BytesIO(png))
    return out


def text(c, s, x, y, size, col=(1, 1, 1), stroke=9, alpha=1.0):
    c.select_font_face('Archivo Black'); c.set_font_size(size); te = c.text_extents(s)
    c.move_to(x - te.width / 2 - te.x_bearing, y); c.text_path(s)
    c.set_source_rgba(0, 0, 0, alpha); c.set_line_width(stroke); c.stroke_preserve(); c.set_source_rgba(*col, alpha); c.fill()


def draw_ball(c, flags, code, x, y, ang, r=R):
    c.save(); c.translate(x, y)
    c.set_source_rgba(0, 0, 0, 0.35); c.arc(4, 6, r, 0, 2 * math.pi); c.fill()
    c.save(); c.rotate(ang); c.arc(0, 0, r, 0, 2 * math.pi); c.clip()
    sc = (2 * r) / flags[code].get_width(); c.scale(sc, sc); c.set_source_surface(flags[code], -flags[code].get_width() / 2, -flags[code].get_height() / 2); c.paint()
    c.restore()
    g = cairo.RadialGradient(-r * 0.35, -r * 0.4, 1, 0, 0, r)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.55); g.add_color_stop_rgba(0.45, 1, 1, 1, 0.0); g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    c.set_source(g); c.arc(0, 0, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(0.08, 0.08, 0.1); c.set_line_width(3.5); c.arc(0, 0, r, 0, 2 * math.pi); c.stroke()
    c.restore()


def render(fdir, seed, out, stills=None):
    flags = flag_surfaces(fdir)
    s = simulate(seed, 40, record=True)
    fin = sorted(s['fin'].items(), key=lambda x: x[1]); win = fin[0][0]; t_win = fin[0][1]
    frames = [f for f in s['frames'] if f[0] <= t_win + 3.2]
    cam = None; out_frames = []
    rng = np.random.default_rng(seed)
    ff = None
    if not stills:
        ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out + '.v.mp4'], stdin=subprocess.PIPE)
    want = set(round(x * FPS) for x in stills) if stills else None
    for fi, (t, bs, spn) in enumerate(frames):
        lead = max(bs, key=lambda x: x[2])
        target = min(max(lead[2] - VH * 0.55, -320), FINISH_Y + 250 - VH * 0.6)
        if t < GATE_T: target = -320
        cam = target if cam is None else cam + (target - cam) * 0.12
        if want is not None and fi not in want: continue
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
        # background: vertical colour drift by depth
        d = min(1, max(0, cam / FINISH_Y))
        top = (0.12 + 0.1 * d, 0.16, 0.32 - 0.1 * d); bot = (0.05, 0.07 + 0.05 * d, 0.16)
        g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot); c.set_source(g); c.paint()
        c.save(); c.scale(S, S); c.translate(0, -cam)
        # depth stripes for speed feel
        c.set_source_rgba(1, 1, 1, 0.035)
        for yy in range(int(cam // 240) * 240, int(cam + VH) + 240, 240): c.rectangle(L, yy, RW - L, 120); c.fill()
        for a, b, r, kind in s['segs']:
            c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(2 * r + 4)
            c.set_source_rgb(0.95, 0.75, 0.2) if kind == 'ramp' else c.set_source_rgb(0.55, 0.6, 0.85)
            c.move_to(*a); c.line_to(*b); c.stroke()
        for x, y, r in s['pegs']:
            if cam - 30 < y < cam + VH + 30:
                c.set_source_rgb(0.95, 0.35, 0.55); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
                c.set_source_rgba(1, 1, 1, 0.5); c.arc(x - 3, y - 3, r * 0.35, 0, 2 * math.pi); c.fill()
        for x, y, ang, ln in spn:
            c.save(); c.translate(x, y); c.rotate(ang)
            c.set_source_rgb(0.25, 0.9, 0.75); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(26); c.move_to(-ln, 0); c.line_to(ln, 0); c.stroke()
            c.set_source_rgb(0.1, 0.1, 0.15); c.arc(0, 0, 9, 0, 2 * math.pi); c.fill(); c.restore()
        if t < GATE_T:
            c.set_source_rgb(0.9, 0.2, 0.25); c.set_line_width(12); c.move_to(L, 520); c.line_to(RW, 520); c.stroke()
        # finish line chequers
        for k in range(0, int(RW - L), 28):
            for j in range(2):
                c.set_source_rgb(1, 1, 1) if (k // 28 + j) % 2 else c.set_source_rgb(0.05, 0.05, 0.05)
                c.rectangle(L + k, FINISH_Y + j * 28, 28, 28); c.fill()
        for code, x, y, ang in sorted(bs, key=lambda x: x[2]):
            draw_ball(c, flags, code, x, y, ang, R * (1.15 if code == lead[0] and t >= GATE_T else 1))
            if code == lead[0] and t >= GATE_T:
                c.set_source_rgba(1, 0.85, 0.2, 0.9); c.set_line_width(5); c.arc(x, y, R * 1.15 + 7, 0, 2 * math.pi); c.stroke()
        c.restore()
        # HUD (top, clear of the Shorts UI)
        if t < t_win:
            g2 = cairo.LinearGradient(0, 0, 0, 420); g2.add_color_stop_rgba(0, 0, 0, 0.05, 0.75); g2.add_color_stop_rgba(1, 0, 0, 0.05, 0)
            c.set_source(g2); c.rectangle(0, 0, W, 420); c.fill()
            text(c, 'WHICH COUNTRY WINS?', W / 2, 150, 70, stroke=11)
            if t < GATE_T + 0.6:
                lab = 'READY?' if t < GATE_T else 'GO!'
                a = 1 if t < GATE_T else 1 - (t - GATE_T) / 0.6
                text(c, lab, W / 2, 600, 150 if lab == 'GO!' else 120, col=(1, 0.85, 0.2) if lab == 'GO!' else (1, 1, 1), stroke=14, alpha=a)
            ranked = sorted(bs, key=lambda x: -x[2])[:3] if t >= GATE_T else []
            for k, (code, *_r) in enumerate(ranked):
                x = W / 2 - 230 + k * 230; y = 250
                draw_ball(c, flags, code, x - 46, y - 14, 0, 30)
                text(c, f'{k + 1}', x + 20, y + 4, 48, col=[(1, 0.85, 0.2), (0.85, 0.85, 0.9), (0.9, 0.55, 0.3)][k], stroke=8)
            if t >= GATE_T: text(c, f'LEADER: {NAMES[lead[0]]}', W / 2, 360, 46, col=(1, 0.85, 0.2), stroke=8)
        else:
            a = min(1, (t - t_win) / 0.25)
            c.set_source_rgba(0, 0, 0, 0.45 * a); c.rectangle(0, 0, W, H); c.fill()
            sc = 1 + 0.6 * a
            draw_ball(c, flags, win, W / 2, 700, 0, 110 * a + 1)
            text(c, f'{NAMES[win]} WINS!', W / 2, 950, 96 * (0.8 + 0.2 * a), col=(1, 0.85, 0.2), stroke=13, alpha=a)
            for k, (code, tt) in enumerate(fin[1:3]):
                if t >= tt:
                    text(c, f'{k + 2}. {NAMES[code]}', W / 2, 1080 + k * 80, 52, stroke=8)
            if t > t_win + 1.2:
                text(c, 'WHERE DID YOUR COUNTRY FINISH?', W / 2, 1330, 44, stroke=8, alpha=min(1, (t - t_win - 1.2) / 0.3))
        arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())
        if ff: ff.stdin.write(arr.tobytes())
        else: surf.write_to_png(f'{out}/t_{t:05.2f}.png')
    if ff:
        ff.stdin.close(); ff.wait()
        dur = frames[-1][0]
        audio(s['events'], dur, t_win, out + '.wav')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out + '.v.mp4', '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
        os.remove(out + '.v.mp4'); print('done', out, round(dur, 1), 'winner', win, [c for c, _ in fin[:3]])


def audio(events, dur, t_win, out, sr=44100):
    n = int((dur + 0.5) * sr); Lr = np.zeros(n); tt = np.arange(n) / sr; rng = np.random.default_rng(1)
    def add(t0, y, amp):
        i = int(t0 * sr); seg = Lr[i:i + len(y)]; seg += amp * y[:len(seg)]
    def x_(d): return np.arange(int(d * sr)) / sr
    # driving race music: 140 bpm kick + bass + arp until the win
    beat = 60 / 140; t = 0.0; k = 0
    roots = [110, 110, 130.8, 98]
    while t < t_win:
        x = x_(0.25); add(t, np.sin(2 * np.pi * 50 * x) * np.exp(-x * 16), 0.4)
        r = roots[(k // 8) % 4]; x = x_(beat * 0.95)
        add(t, np.sign(np.sin(2 * np.pi * r * x)) * np.exp(-x * 4) * 0.5, 0.06)
        for j, m in enumerate((1, 1.5, 2, 1.5)):
            x = x_(beat / 4); add(t + j * beat / 4, np.sin(2 * np.pi * r * 4 * m * x) * np.exp(-x * 18), 0.05)
        if k % 2: x = x_(0.12); add(t, rng.normal(0, 1, len(x)) * np.exp(-x * 30), 0.08)
        t += beat; k += 1
    last = -1
    for kind, t0, v in events:
        if kind == 'hit' and t0 - last > 0.04 and t0 < t_win + 3:
            f = rng.uniform(600, 1400); x = x_(0.08); add(t0, np.sin(2 * np.pi * f * x) * np.exp(-x * 60), min(0.12, v / 3000)); last = t0
        elif kind == 'gate':
            x = x_(0.5); add(t0, np.sin(2 * np.pi * 880 * x) * np.exp(-x * 5), 0.2)
        elif kind == 'finish' and v <= 3:
            fs = [(523, 659, 784, 1046), (440, 554), (392, 494)][v - 1]
            for j, f in enumerate(fs): x = x_(1.2); add(t0 + 0.06 * j, np.sin(2 * np.pi * f * x) * np.exp(-x * 2.5), 0.15)
    x = x_(1.0); add(t_win, rng.normal(0, 1, len(x)) * np.exp(-x * 4), 0.08)
    Lr *= np.minimum(1, (dur + 0.5 - tt) / 0.5).clip(0)
    Lr = np.tanh(Lr * 1.2) * 0.8
    with wave.open(out, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((Lr * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    fdir, mode = sys.argv[1], sys.argv[2]
    if mode == 'search': search(int(sys.argv[3]))
    else:
        st = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else None
        if st: os.makedirs(sys.argv[4], exist_ok=True)
        render(fdir, int(sys.argv[3]), sys.argv[4], st)
