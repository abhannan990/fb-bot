"""Lab sample: "Can the ball escape N rings?" bouncing-ball sim with a melody note on every bounce.
python lab/sims/escape.py search            -> try seeds, print the best story arcs
python lab/sims/escape.py render SEED OUT   -> 1080x1920 mp4 with audio
Deterministic: physics at 480 Hz, events logged, audio built from the event log."""
import sys, math, json, subprocess, os, random
import numpy as np

W, H, FPS = 1080, 1920, 30
CX, CY = W / 2, H * 0.53
DT = 1 / 480
G = 1900.0
BR = 15.0                      # ball radius
NR = 7
RADII = [110 + i * 56 for i in range(NR)]
LW = 9.0                       # ring line width
GAP = math.radians(34)

# Ode to Joy (Beethoven, public domain). semitones from C5
ODE = "E E F G G F E D C C D E E D D E E F G G F E D C C D E D C C D D E C D E F E C D E F E D C D G3 E E F G G F E D C C D E D C C".split()
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def note_hz(n):
    o = 5
    if n[-1].isdigit(): o = int(n[-1]) + 1; n = n[:-1]
    return 523.25 * 2 ** ((NOTE[n] + 12 * (o - 5)) / 12)


def simulate(seed, tmax=40.0):
    rnd = random.Random(seed)
    speeds = [rnd.choice([-1, 1]) * rnd.uniform(0.55, 1.25) for _ in range(NR)]
    phase = [rnd.uniform(0, 2 * math.pi) for _ in range(NR)]
    p = np.array([rnd.uniform(-20, 20), -30.0]); v = np.array([rnd.uniform(-260, 260), 0.0])
    ring = 0; t = 0.0; ev = []; frames = []; nextf = 0.0; vmin = 820.0
    while t < tmax:
        if t >= nextf:
            frames.append((t, p.copy(), ring)); nextf += 1 / FPS
        v[1] += G * DT; p += v * DT; t += DT
        if ring < NR:
            R = RADII[ring] - LW / 2; d = math.hypot(*p)
            if d >= RADII[ring] + LW / 2 + BR * 0.2:
                ev.append(('break', t, ring)); ring += 1; continue
            if d + BR >= R:
                ang = math.atan2(p[1], p[0]); rot = phase[ring] + speeds[ring] * t
                rel = (ang - rot) % (2 * math.pi)
                margin = BR / R
                in_gap = margin < rel < GAP - margin
                if not in_gap and d < RADII[ring]:
                    n = p / d; vn = v @ n
                    if vn > 0:
                        v = v - 2 * vn * n
                        sp = math.hypot(*v)
                        if sp < vmin: v *= vmin / sp
                        ev.append(('bounce', t, ring))
                    p = n * (R - BR)
        elif t - ev[-1][1] > 2.2:
            break
    return dict(seed=seed, speeds=speeds, phase=phase, events=ev, frames=frames, t_end=t)


def score(s):
    br = [e[1] for e in s['events'] if e[0] == 'break']
    if len(br) < NR: return -1e9, br
    gaps = np.diff([0] + br)
    sc = -abs(br[-1] - 26) * 3 - sum(max(0, 1.6 - g) * 10 for g in gaps) - sum(max(0, g - 6.5) * 4 for g in gaps)
    sc += 6 if gaps[-1] > gaps[:-1].mean() else 0     # last ring is the hardest = tension
    return sc, br


def search(n=4000):
    best = []
    for seed in range(n):
        s = simulate(seed, 34)
        sc, br = score(s)
        if sc > -1e8: best.append((sc, seed, [round(b, 1) for b in br]))
    best.sort(reverse=True)
    for b in best[:12]: print(b)


# ---------------- render ----------------
HUES = [(1.0, 0.25, 0.35), (1.0, 0.55, 0.1), (1.0, 0.9, 0.15), (0.3, 1.0, 0.4), (0.1, 0.85, 1.0), (0.35, 0.45, 1.0), (0.85, 0.3, 1.0)]


def render(seed, out):
    import cairo
    from scipy.ndimage import gaussian_filter
    s = simulate(seed, 40)
    ev = s['events']; br = [e for e in ev if e[0] == 'break']; bounces = [e for e in ev if e[0] == 'bounce']
    t_end = br[-1][1] + 1.0
    frames = [f for f in s['frames'] if f[0] <= t_end]
    # particles from each break
    rng = np.random.default_rng(seed)
    parts = []
    for _, tb, ri in br:
        R = RADII[ri]
        nk = 140 if ri < NR - 1 else 520
        for k in range(nk):
            a = rng.uniform(0, 2 * math.pi); sp = rng.uniform(150, 900)
            hue = ri if ri < NR - 1 else int(rng.integers(0, NR))
            if ri == NR - 1: sp *= 1.6
            parts.append((tb, R * math.cos(a), R * math.sin(a), sp * math.cos(a) + rng.normal(0, 80), sp * math.sin(a) - rng.uniform(0, 300), hue, rng.uniform(0.6, 1.6) if ri < NR - 1 else rng.uniform(1.2, 2.0)))
    os.makedirs('/tmp/escape', exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '/tmp/escape/v.mp4'], stdin=subprocess.PIPE)
    trail = []
    for fi, (t, p, ring) in enumerate(frames):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
        # background: deep radial gradient
        g = cairo.RadialGradient(CX, CY, 50, CX, CY, 1300); g.add_color_stop_rgb(0, 0.07, 0.05, 0.14); g.add_color_stop_rgb(1, 0.0, 0.0, 0.02)
        c.set_source(g); c.paint()
        # camera: gentle zoom-out as rings break + shake on break
        zoom = 1.13
        shake = 0
        for _, tb, _ in br:
            if 0 <= t - tb < 0.25: shake = 14 * (1 - (t - tb) / 0.25)
        c.save(); c.translate(CX + rng.normal(0, shake), CY + rng.normal(0, shake)); c.scale(zoom, zoom)
        last_b = {}
        for _, tb, ri in bounces:
            if tb <= t: last_b[ri] = tb
        for ri in range(ring, NR):
            rot = s['phase'][ri] + s['speeds'][ri] * t
            hit = max(0, 1 - (t - last_b.get(ri, -9)) / 0.18) if ri == ring else 0
            r, gg, b = HUES[ri]
            active = ri == ring
            al = 1.0 if active else 0.42
            c.set_line_width(LW + 5 * hit); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_source_rgba(min(1, r + hit), min(1, gg + hit), min(1, b + hit), al)
            c.arc(0, 0, RADII[ri], rot + GAP, rot + 2 * math.pi); c.stroke()
        # particles
        for tb, x0, y0, vx, vy, ri, life in parts:
            a = t - tb
            if 0 <= a < life:
                x = x0 + vx * a; y = y0 + vy * a + 0.5 * G * 0.6 * a * a
                r, gg, b = HUES[ri]; c.set_source_rgba(r, gg, b, 1 - a / life)
                c.arc(x, y, 4.5 * (1 - a / life) + 1, 0, 2 * math.pi); c.fill()
        # trail + ball
        trail.append(p.copy()); trail = trail[-10:]
        for k, q in enumerate(trail[:-1]):
            c.set_source_rgba(1, 1, 1, 0.08 * (k + 1)); c.arc(q[0], q[1], BR * (0.4 + 0.06 * k), 0, 2 * math.pi); c.fill()
        c.set_source_rgb(1, 1, 1); c.arc(p[0], p[1], BR, 0, 2 * math.pi); c.fill()
        c.restore()
        # glow: blur a half-res copy and add
        arr = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
        small = arr[::2, ::2, :3].astype(np.float32)
        bl = gaussian_filter(small, (14, 14, 0)) * 1.6 + gaussian_filter(small, (4, 4, 0)) * 0.7
        bl = np.repeat(np.repeat(bl, 2, 0), 2, 1)
        arr[..., :3] = np.clip(arr[..., :3] + bl, 0, 255).astype(np.uint8)
        surf2 = cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf2)
        # HUD
        left = NR - ring
        nb = sum(1 for e in bounces if e[1] <= t)
        c.select_font_face('Archivo Black'); c.set_font_size(74)
        title = 'CAN IT ESCAPE?' if left else 'IT ESCAPED!'
        te = c.text_extents(title); c.move_to((W - te.width) / 2 - te.x_bearing, 250)
        c.text_path(title); c.set_source_rgb(0, 0, 0); c.set_line_width(10); c.stroke_preserve(); c.set_source_rgb(1, 1, 1); c.fill()
        sub = f'{left} RINGS LEFT' if left > 1 else ('LAST RING!' if left == 1 else f'{nb} BOUNCES')
        c.set_font_size(56); te = c.text_extents(sub); c.move_to((W - te.width) / 2 - te.x_bearing, 345)
        pop = 0
        for _, tb, _ in br:
            if 0 <= t - tb < 0.3: pop = 1 - (t - tb) / 0.3
        c.text_path(sub); c.set_source_rgb(0, 0, 0); c.set_line_width(8); c.stroke_preserve()
        hr, hg, hb = HUES[min(ring, NR - 1)] if left else (1, 0.85, 0.2)
        c.set_source_rgb(min(1, hr + pop), min(1, hg + pop), min(1, hb + pop)); c.fill()
        c.select_font_face('Archivo Black'); c.set_font_size(50); g2 = 'GUESS THE SONG'
        te = c.text_extents(g2); c.move_to((W - te.width) / 2 - te.x_bearing, 1720); c.text_path(g2)
        c.set_source_rgb(0, 0, 0); c.set_line_width(8); c.stroke_preserve(); c.set_source_rgba(1, 1, 1, 0.92); c.fill()
        fl = max(0, 1 - (t - br[-1][1]) / 0.35) if t >= br[-1][1] else 0
        if fl: c.set_source_rgba(1, 1, 1, 0.55 * fl); c.paint()
        ff.stdin.write(arr.tobytes())
    ff.stdin.close(); ff.wait()
    audio(ev, t_end, '/tmp/escape/a.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/tmp/escape/v.mp4', '-i', '/tmp/escape/a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    json.dump(dict(seed=seed, breaks=[round(e[1], 2) for e in br], bounces=len(bounces), dur=round(t_end, 2)), open(out + '.json', 'w'))
    print('done', out, round(t_end, 1), 's', len(bounces), 'bounces')


def audio(ev, dur, out, sr=44100):
    import wave
    n = int((dur + 1) * sr); mix = np.zeros(n)
    def bell(f, t0, amp, length=1.1):
        i0 = int(t0 * sr); L = int(length * sr); tt = np.arange(L) / sr
        env = np.exp(-tt * 4.5) * np.minimum(1, tt / 0.004)
        w = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 6) + 0.12 * np.sin(2 * np.pi * 3.01 * f * tt) * np.exp(-tt * 9)
        seg = mix[i0:i0 + L]; seg += (amp * env * w)[:len(seg)]
    k = 0
    for kind, t, ri in ev:
        if kind == 'bounce':
            bell(note_hz(ODE[k % len(ODE)]), t, 0.32); k += 1
        else:
            for f in (note_hz('C'), note_hz('E'), note_hz('G'), note_hz('C6')):
                bell(f, t, 0.16, 1.8)
            i0 = int(t * sr); L = int(0.5 * sr); tt = np.arange(L) / sr
            noise = np.random.default_rng(int(t * 1000)).normal(0, 1, L) * np.exp(-tt * 9) * 0.18
            mix[i0:i0 + L] += noise[:len(mix[i0:i0 + L])]
    # soft low pad under everything
    tt = np.arange(n) / sr
    mix += 0.035 * (np.sin(2 * np.pi * 65.4 * tt) + 0.5 * np.sin(2 * np.pi * 98 * tt)) * np.minimum(1, tt / 2) * np.minimum(1, (dur + 1 - tt) / 1.5).clip(0)
    mix = np.tanh(mix * 1.1) * 0.85
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(out, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(pcm.tobytes())


if __name__ == '__main__':
    if sys.argv[1] == 'search': search(int(sys.argv[2]) if len(sys.argv) > 2 else 1500)
    else: render(int(sys.argv[2]), sys.argv[3])
