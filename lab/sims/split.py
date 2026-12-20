"""Lab sample: "Every ball that escapes = 2 new balls". One spinning ring with a gap; a ball that
gets out is replaced by two at the centre, so the count explodes.
python lab/sims/split.py search          -> try seeds, print counts at 20 s
python lab/sims/split.py render SEED OUT -> 1080x1920 mp4 with audio (loudnorm -14 LUFS)"""
import sys, math, os, json, subprocess, random
import numpy as np

W, H, FPS = 1080, 1920, 30
CX, CY = W / 2, 900
R = 400.0
LW = 12.0
BR = 13.0
GAP = math.radians(62)
SPIN = 1.15
G = 1500.0
DT = 1 / 480
DUR = 21.0
CAP = 700
PENTA = [0, 2, 4, 7, 9]


def simulate(seed, dur=DUR):
    rnd = np.random.default_rng(seed)
    def newball():
        a = rnd.uniform(0, 2 * math.pi); s = rnd.uniform(500, 800)
        return [rnd.normal(0, 6), rnd.normal(-40, 6), s * math.cos(a), s * math.sin(a), rnd.integers(0, 6), 0]
    B = np.array([newball()], float)             # x y vx vy hue
    out = np.zeros(1, bool)                     # passed through the gap, now flying away
    t = 0.0; nextf = 0.0; frames = []; ev = []; total = 1; dead = []
    while t < dur:
        if t >= nextf:
            frames.append((t, B[:, :2].copy(), B[:, 4].copy(), out.copy(), total)); nextf += 1 / FPS
        B[:, 3] += G * DT; B[:, :2] += B[:, 2:4] * DT; t += DT
        d = np.hypot(B[:, 0], B[:, 1])
        hit = (~out) & (d + BR >= R - LW / 2) & (d < R)
        if hit.any():
            idx = np.nonzero(hit)[0]
            ang = np.arctan2(B[idx, 1], B[idx, 0]); rot = SPIN * t
            rel = (ang - rot) % (2 * math.pi); m = BR / R
            ingap = (rel > m) & (rel < GAP - m)
            for k, i in enumerate(idx):
                if ingap[k]:
                    out[i] = True; continue
                n = B[i, :2] / d[i]; vn = B[i, 2:4] @ n
                if vn > 0:
                    B[i, 2:4] -= 2 * vn * n
                    sp = math.hypot(*B[i, 2:4])
                    if sp < 700: B[i, 2:4] *= 700 / sp
                    ev.append(('b', t))
                B[i, :2] = n * (R - LW / 2 - BR)
        # escaped balls fully outside: spawn 2 new
        gone = out & (d > R + LW + BR) & (B[:, 5] == 0)
        if gone.any():
            B[gone, 5] = 1
            for i in np.nonzero(gone)[0]:
                ev.append(('e', t, total))
                if (~out).sum() < CAP:
                    B = np.vstack([B, newball(), newball()]); out = np.append(out, [False, False]); total += 2
            # keep the flyers drawn until they leave the screen
        far = out & ((B[:, 1] > H) | (np.abs(B[:, 0]) > W))
        if far.any():
            B = B[~far]; out = out[~far]
    return dict(frames=frames, events=ev, total=total, inside=int((~out).sum()))


def search(n=200):
    res = []
    for s in range(n):
        r = simulate(s, 20)
        inside = [int((~f[3]).sum()) for f in r['frames']]
        first = next((f[0] for f in r['frames'] if f[4] > 1), 99)
        res.append((r['inside'], first, s))
    res.sort(key=lambda x: (-(x[0] > 150 and x[0] < 600), x[1]))
    for x in res[:12]: print(x)


HUES = [(1.0, 0.15, 0.3), (1.0, 0.5, 0.0), (1.0, 0.9, 0.0), (0.1, 0.95, 0.35), (0.0, 0.75, 1.0), (0.85, 0.25, 1.0)]


def text(c, s, y, size, rgb=(1, 1, 1), stroke=10):
    c.select_font_face('Archivo Black'); c.set_font_size(size)
    te = c.text_extents(s); c.move_to((W - te.width) / 2 - te.x_bearing, y); c.text_path(s)
    c.set_source_rgb(0, 0, 0); c.set_line_width(stroke); c.stroke_preserve(); c.set_source_rgb(*rgb); c.fill()


def render(seed, out):
    import cairo
    from scipy.ndimage import gaussian_filter
    s = simulate(seed)
    os.makedirs('/tmp/split', exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-crf', '12', '-pix_fmt', 'yuv420p', '/tmp/split/v.mp4'], stdin=subprocess.PIPE)
    esc = [e for e in s['events'] if e[0] == 'e']
    for fi, (t, P, hue, outf, total) in enumerate(s['frames']):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
        g = cairo.RadialGradient(CX, CY, 60, CX, CY, 1300); g.add_color_stop_rgb(0, 0.2, 0.13, 0.4); g.add_color_stop_rgb(1, 0.07, 0.04, 0.17)
        c.set_source(g); c.paint()
        # camera: start pushed in on the single ball, pull out over 1.4 s
        z = 1 + 1.3 * max(0, 1 - t / 1.4) ** 2
        fx, fy = (P[0] if len(P) else (0, 0))
        k = max(0, 1 - t / 1.4) ** 2
        c.save(); c.translate(CX - fx * z * k * 0.6, CY - fy * z * k * 0.6); c.scale(z, z)
        last = max([e[1] for e in esc if e[1] <= t], default=-9)
        flash = max(0, 1 - (t - last) / 0.15)
        rot = SPIN * t
        c.set_line_width(LW + 4 * flash); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgb(0.95, 0.95 * (1 - 0.4 * flash) + 0.05, 1.0)
        c.arc(0, 0, R, rot + GAP, rot + 2 * math.pi); c.stroke()
        for (x, y), h, o in zip(P, hue, outf):
            r_, g_, b_ = HUES[int(h)]
            c.set_source_rgba(r_, g_, b_, 0.75 if o else 1.0)
            c.arc(x, y, BR, 0, 2 * math.pi); c.fill()
        c.restore()
        arr = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
        small = arr[::2, ::2, :3].astype(np.float32)
        bl = gaussian_filter(small, (12, 12, 0)) * 0.55 + gaussian_filter(small, (3, 3, 0)) * 0.2
        arr[..., :3] = np.clip(arr[..., :3] + np.repeat(np.repeat(bl, 2, 0), 2, 1), 0, 255).astype(np.uint8)
        surf2 = cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf2)
        text(c, '1 ESCAPES = 2 MORE', 250, 78, (1, 0.88, 0.15), 12)
        inside = int((~outf).sum())
        pop = max(0, 1 - (t - last) / 0.2)
        text(c, f'{inside}', 1395, 150 + 30 * pop, (1, 1, 1), 14)
        text(c, 'BALLS INSIDE', 1462, 44, (0.85, 0.85, 1), 8)
        if t < 2.6: text(c, 'GUESS THE FINAL NUMBER', 350, 58, (1, 1, 1), 8)
        ff.stdin.write(arr.tobytes())
    ff.stdin.close(); ff.wait()
    audio(s['events'], s['frames'][-1][0] + 1 / FPS, '/tmp/split/a.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/tmp/split/v.mp4', '-i', '/tmp/split/a.wav', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-14:TP=-1.5', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', out], check=True)
    json.dump(dict(seed=seed, final_inside=int((~s['frames'][-1][3]).sum()), total=s['total']), open(out + '.json', 'w'))
    print('done', out, s['total'])


def audio(ev, dur, out, sr=44100):
    import wave
    n = int(dur * sr); mix = np.zeros(n)
    def bell(f, t0, amp, length=0.6):
        i0 = int(t0 * sr); L = int(length * sr); tt = np.arange(L) / sr
        env = np.exp(-tt * 7) * np.minimum(1, tt / 0.003)
        w = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 9)
        seg = mix[i0:i0 + L]; seg += (amp * env * w)[:len(seg)]
    lastb = -1
    for e in ev:
        if e[0] == 'b' and e[1] - lastb > 0.06:
            bell(220 * 2 ** (random.Random(int(e[1] * 1e4)).choice(PENTA) / 12), e[1], 0.06, 0.25); lastb = e[1]
    laste = -1
    for e in ev:
        if e[0] == 'e' and e[1] - laste > 0.045:
            k = min(e[2], 60)
            semi = PENTA[k % 5] + 12 * (k // 5 % 3)
            bell(523.25 * 2 ** (semi / 12), e[1], 0.22); laste = e[1]
    tt = np.arange(n) / sr
    mix += 0.03 * np.sin(2 * np.pi * 65.4 * tt) * np.minimum(1, tt / 1.5)
    mix = np.tanh(mix * 1.2) * 0.85
    with wave.open(out, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((mix * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    if sys.argv[1] == 'search': search(int(sys.argv[2]) if len(sys.argv) > 2 else 60)
    else: render(int(sys.argv[2]), sys.argv[3])
