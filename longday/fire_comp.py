"""Flames, sparks and flicker on the fire ring still: python3 longday/fire_comp.py STILL.png OUT.mp4 [frames]"""
import sys, os, math, subprocess; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../reels3/nightkit'))
import numpy as np, cv2, ckit
IN, OUT = sys.argv[1:3]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 110; W, H = 1920, 1080; ckit.W, ckit.HH = W, H
base = cv2.cvtColor(cv2.resize(cv2.imread(IN), (W, H), interpolation=cv2.INTER_CUBIC), cv2.COLOR_BGR2RGB).astype(np.float32) / 255; rng = np.random.default_rng(3)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); X0, Y0 = 965, 800; sky = np.clip((330 - yy) / 330, 0, 1)[..., None]; base = base * (1 - .55 * sky); near = np.exp(-(((xx - X0) / 760) ** 2 + ((yy - Y0) / 420) ** 2))[..., None]
stars = np.zeros((H, W, 1), np.float32)
for _ in range(170): x, y = rng.integers(4, W - 4), rng.integers(4, 270); stars[y:y + 2, x:x + 2] = rng.uniform(.15, .6) * (1 - y / 300)
FL = [(-150, 0, 105, 330, 0.), (130, -5, 110, 350, 1.7), (-50, 10, 135, 520, 3.1), (60, 0, 125, 460, 4.4), (0, 20, 190, 610, 5.9), (-215, 20, 70, 190, 7.7), (205, 20, 72, 200, 9.1)]
SP = [(rng.uniform(-150, 150), rng.uniform(0, 1), rng.uniform(.5, 1.1), rng.uniform(0, 7), rng.uniform(1.5, 4)) for _ in range(60)]
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for f in range(N):
    t = f / 30; k = 1 + .13 * math.sin(t * 11) * math.sin(t * 6.3 + 1) + .07 * math.sin(t * 23 + 2); a = base * (1 + (k - 1) * (.4 + near)) * (1 + .45 * near) + stars; a = a + near * np.array([.30, .11, .02], np.float32) * .35 * k
    for i, (dx, dy, w, h, sd) in enumerate(FL): ckit.flame(a, X0 + dx, Y0 + dy, w, h * (.92 + .16 * math.sin(t * 5 + sd)), t * 1.15, g=.92, seed=sd, lean=.05 * math.sin(t * 1.7 + sd))
    for dx, ph, v, s, r in SP:
        u = (t * v * .55 + ph) % 1; x = X0 + dx * (1 + u * 1.6) + 40 * math.sin(u * 9 + s); y = Y0 - 220 - u * 720; q = (1 - u) ** 1.2
        cv2.circle(a, (int(x), int(y)), max(1, int(r * q + .6)), (float(1.0 * q + .2), float(.55 * q), float(.12 * q)), -1, cv2.LINE_AA)
    g = cv2.GaussianBlur(cv2.resize(np.clip(a - .55, 0, 1), (480, 270)), (0, 0), 16); a = a + cv2.resize(g, (W, H)) * .55
    ff.stdin.write((np.clip(a, 0, 1) * 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
