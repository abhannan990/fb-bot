"""Join frames + words + sound. python3 wj/spy/edit.py FRAMES WORK OUT.mp4 (FRAMES/S1_0000.jpg ..., WORK/mix.wav)"""
import os, sys, subprocess, numpy as np, cv2, cairosvg
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FR, W, OUT = sys.argv[1:4]; FPS = 30
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots.py')).read(); ln = next(l for l in src.split('\n') if l.startswith('T = [')); exec(ln); END = T[-1][0]
def svg(body): x = cv2.imdecode(np.frombuffer(cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080">{body}</svg>'.encode()), np.uint8), cv2.IMREAD_UNCHANGED).astype(np.float32); return x[..., :3], x[..., 3:] / 255
tx = lambda x, y, s, t, c='#f4efe4', a='start', sp=0: ''.join(f'<text x="{x}" y="{y}" font-family="DejaVu Sans Mono" font-weight="bold" font-size="{s}" text-anchor="{a}" letter-spacing="{sp}" {k}>{t}</text>' for k in ('fill="#000" stroke="#000" stroke-width="10" stroke-linejoin="round" opacity=".55"', f'fill="{c}"'))
C = {}; PUNCH = [('S1b', 3.05, 4.55, 1.35, .46, .48), ('S8', 17.05, 18.3, 1.55, .66, .42), ('S10', 22.95, 24.25, 1.65, .36, .30), ('S14', 33.0, 36.4, 1.3, .47, .42)]
def words(t):
    if .15 <= t < 2.05: n = min(7, int((t - .15) / .045)); return tx(96, 980, 78, '3:00 AM'[:n])
    if 2.05 <= t < 11.35: r = max(0., 9 * (1 - (t - 2.05) / 9.1)); return tx(96, 980, 78, f'0:0{r:.1f}', '#ff5a46' if r < 3 else '#f4efe4')
    if 21.15 <= t < 23.3: n = int((t - 21.15) / .045); return tx(96, 980, 64, 'TWO HOURS EARLIER'[:n])
    return ''
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1920x1080', '-r', '30', '-i', '-', '-i', f'{W}/mix.wav', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-map_metadata', '-1', '-bsf:v', 'filter_units=remove_types=6', '-metadata:s:v:0', 'encoder=', '-fflags', '+bitexact', '-flags:v', '+bitexact', '-flags:a', '+bitexact', '-movflags', '+faststart', '-t', str(END), OUT], stdin=subprocess.PIPE); miss = 0; x = None
for (t0, s), (t1, _) in zip(T, T[1:]):
    f0, f1 = round(t0 * FPS), round(t1 * FPS)
    for f in range(f0, f1):
        q = f'{FR}/{s}_{f - f0:04d}.jpg'; y = cv2.imread(q) if os.path.exists(q) else None
        if y is None: miss += 1; y = x if x is not None else np.zeros((1080, 1920, 3), np.uint8)
        if s == 'S3':            # the hidden phone: start close, pull back; a little brighter
            u = min(1, (f - f0) / 27); z = 1 + .75 * (1 - u * u * (3 - 2 * u)); h_, w_ = 1080 / z, 1920 / z; X0 = min(max(0, .455 * 1920 - w_ / 2), 1920 - w_); Y0 = min(max(0, .55 * 1080 - h_ / 2), 1080 - h_)
            y = cv2.warpAffine(y, np.float32([[z, 0, -X0 * z], [0, z, -Y0 * z]]), (1920, 1080), flags=cv2.INTER_CUBIC); y = (255 * (y / 255.) ** .86).astype(np.uint8)
        for c, a0, a1, z, cx, cy in PUNCH:      # cuts inside a long shot: a closer picture of the same moment
            if c == s and a0 <= f / FPS < a1: z += .04 * (f / FPS - a0); w_, h_ = 1920 / z, 1080 / z; X0 = min(max(0, cx * 1920 - w_ / 2), 1920 - w_); Y0 = min(max(0, cy * 1080 - h_ / 2), 1080 - h_); y = cv2.warpAffine(y, np.float32([[z, 0, -X0 * z], [0, z, -Y0 * z]]), (1920, 1080), flags=cv2.INTER_LANCZOS4); y = cv2.addWeighted(y, 1.35, cv2.GaussianBlur(y, (0, 0), 1.6), -.35, 0)
        x = y; t = f / FPS; o = y.astype(np.float32); b = words(t)
        if b:
            if b not in C: C.clear(); C[b] = svg(b)
            c, a = C[b]; o = o * (1 - a) + c * a
        k = min(1, max(0, (END - .08 - t) / .55)) if t > END - .7 else 1; p.stdin.write((o * k).clip(0, 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print('missing frames', miss)
