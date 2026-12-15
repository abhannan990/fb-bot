"""Lab sample 5: evolution map. "How America got its 50 states" (statehood years), ghost map fills state by state.
python lab/sims/usmap.py GEOJSON OUT.mp4 | GEOJSON OUTDIR stills t1,t2"""
import sys, json, math, os, subprocess, wave
import numpy as np
import cairo
from scipy.ndimage import gaussian_filter

W, H, FPS = 1080, 1920, 30
YEAR = {'Delaware': 1787, 'Pennsylvania': 1787, 'New Jersey': 1787, 'Georgia': 1788, 'Connecticut': 1788, 'Massachusetts': 1788,
        'Maryland': 1788, 'South Carolina': 1788, 'New Hampshire': 1788, 'Virginia': 1788, 'New York': 1788, 'North Carolina': 1789,
        'Rhode Island': 1790, 'Vermont': 1791, 'Kentucky': 1792, 'Tennessee': 1796, 'Ohio': 1803, 'Louisiana': 1812, 'Indiana': 1816,
        'Mississippi': 1817, 'Illinois': 1818, 'Alabama': 1819, 'Maine': 1820, 'Missouri': 1821, 'Arkansas': 1836, 'Michigan': 1837,
        'Florida': 1845, 'Texas': 1845, 'Iowa': 1846, 'Wisconsin': 1848, 'California': 1850, 'Minnesota': 1858, 'Oregon': 1859,
        'Kansas': 1861, 'West Virginia': 1863, 'Nevada': 1864, 'Nebraska': 1867, 'Colorado': 1876, 'North Dakota': 1889,
        'South Dakota': 1889, 'Montana': 1889, 'Washington': 1889, 'Idaho': 1890, 'Wyoming': 1890, 'Utah': 1896, 'Oklahoma': 1907,
        'New Mexico': 1912, 'Arizona': 1912, 'Alaska': 1959, 'Hawaii': 1959}
ORDER = sorted(YEAR, key=lambda s: (YEAR[s], list(YEAR).index(s)))
T0 = 1.9                     # intro question
STEP = 0.36                  # seconds per state
T_LAST = T0 + STEP * (len(ORDER) - 1)
DUR = T_LAST + 3.6
MAP_Y = 640                  # top of the map box


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def back(x):
    x = min(1, max(0, x)); c1 = 1.9; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def load(path):
    d = json.load(open(path)); out = {}
    for f in d['features']:
        n = f['properties']['name']
        if n not in YEAR: continue
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        out[n] = [p[0] for p in polys]
    return out


def project(shapes):
    k = math.cos(math.radians(38))
    def pr(lon, lat, n):
        if n == 'Alaska':
            lon = lon if lon < 0 else lon - 360
            x, y = (lon + 150) * k * 0.36 - 118 * k * 0.0, lat
            return -122 * k + (lon + 152) * math.cos(math.radians(62)) * 0.36, 26 + (lat - 54) * 0.36
        if n == 'Hawaii':
            return -105 * k + (lon + 157) * k * 0.9, 25.5 + (lat - 20.5) * 0.9
        return lon * k, lat
    pts = {n: [[pr(x, y, n) for x, y in ring] for ring in rings] for n, rings in shapes.items()}
    xs = [p[0] for r in pts.values() for ring in r for p in ring]; ys = [p[1] for r in pts.values() for ring in r for p in ring]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    s = (W - 70) / (x1 - x0)
    def to(p): return 35 + (p[0] - x0) * s, MAP_Y + (y1 - p[1]) * s
    scr = {n: [[to(p) for p in ring] for ring in r] for n, r in pts.items()}
    cen = {}
    for n, rings in scr.items():
        big = max(rings, key=len); cen[n] = (sum(p[0] for p in big) / len(big), sum(p[1] for p in big) / len(big))
    return scr, cen, MAP_Y + (y1 - y0) * s


def colour(i):
    a = i / (len(ORDER) - 1)
    stops = [(0, (0.25, 0.45, 1.0)), (0.5, (0.72, 0.62, 0.98)), (1, (1.0, 0.25, 0.3))]
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if a <= p1:
            f = (a - p0) / (p1 - p0); return tuple(c0[j] * (1 - f) + c1[j] * f for j in range(3))


def text(c, s, x, y, size, col=(1, 1, 1), stroke=9, alpha=1.0, anchor='c'):
    c.select_font_face('Archivo Black'); c.set_font_size(size); te = c.text_extents(s)
    xx = x - te.width / 2 - te.x_bearing if anchor == 'c' else x - te.x_bearing
    c.move_to(xx, y); c.text_path(s)
    if stroke: c.set_source_rgba(0, 0, 0, alpha); c.set_line_width(stroke); c.stroke_preserve()
    c.set_source_rgba(*col, alpha); c.fill()


def path(c, rings):
    for ring in rings:
        c.move_to(*ring[0]); [c.line_to(*p) for p in ring[1:]]; c.close_path()


def view(t, cen, map_bot):
    allc = (W / 2, (MAP_Y + map_bot) / 2)
    def cpos(i):
        i = max(0, min(len(ORDER) - 1, i)); pts = [cen[ORDER[j]] for j in range(max(0, i - 2), i + 1) if ORDER[j] not in ('Alaska', 'Hawaii')] or [allc]
        return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
    k = max(0.0, (t - T0) / STEP); i = int(k); f = ease((k - i) / 0.7)
    a, b = cpos(i), cpos(i + 1)
    cx, cy = a[0] * (1 - f) + b[0] * f, a[1] * (1 - f) + b[1] * f
    zin = ease((t - (T0 - 0.7)) / 0.7); zout = ease((t - (T_LAST - 0.5)) / 1.0)
    Z = 1 + 0.72 * zin * (1 - zout)
    m = zin * (1 - zout)
    cx = allc[0] * (1 - m) + cx * m; cy = allc[1] * (1 - m) + cy * m
    half = W / 2 / Z
    cx = min(max(cx, 35 + half - 20), W - 35 - half + 20)
    return Z, cx, cy


def frame(t, scr, cen, map_bot, stars):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.03, 0.05, 0.13); g.add_color_stop_rgb(1, 0.02, 0.02, 0.06); c.set_source(g); c.paint()
    for x, y, r in stars: c.set_source_rgba(1, 1, 1, 0.25); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    k = (t - T0) / STEP
    Z, CX, CY = view(t, cen, map_bot)
    def M(p): return (W / 2 + (p[0] - CX) * Z, 960 + (p[1] - CY) * Z)
    c.save(); c.translate(W / 2, 960); c.scale(Z, Z); c.translate(-CX, -CY)
    # ghost map
    for n, rings in scr.items():
        path(c, rings); c.set_source_rgba(1, 1, 1, 0.06); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 0.22); c.set_line_width(1.6); c.stroke()
    newest = None
    for i, n in enumerate(ORDER):
        a = k - i
        if a < 0: break
        cx, cy = cen[n]; sc = max(0.02, back(a / 0.6)); flash = max(0, 1 - a / 0.5)
        col = colour(i)
        c.save(); c.translate(cx, cy); c.scale(sc, sc); c.translate(-cx, -cy)
        path(c, scr[n]); c.set_source_rgb(*(min(1, col[j] + flash * 0.6) for j in range(3))); c.fill_preserve()
        c.set_source_rgba(0.02, 0.03, 0.08, 0.9); c.set_line_width(1.6); c.stroke()
        c.restore(); newest = (i, n, a)
    c.restore()
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
    small = arr[::2, ::2, :3].astype(np.float32)
    arr[..., :3] = np.clip(arr[..., :3] + np.repeat(np.repeat(gaussian_filter(small, (9, 9, 0)) * 0.45, 2, 0), 2, 1), 0, 255).astype(np.uint8)
    s2 = cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s2)
    if t < T0:
        text(c, 'HOW AMERICA GOT', W / 2, 230, 82, stroke=12)
        text(c, 'ITS 50 STATES', W / 2, 330, 82, col=(1, 0.85, 0.25), stroke=12)
        text(c, 'in 20 seconds', W / 2, 410, 44, col=(0.8, 0.85, 1), stroke=7)
    else:
        i, n, a = newest
        yr = YEAR[n] if a >= 0 else 1787
        # year rolls between events
        if i + 1 < len(ORDER) and k - i > 0:
            f = ease((k - i) * 1.0); yr = round(YEAR[n] + (YEAR[ORDER[i + 1]] - YEAR[n]) * 0 * f)
        text(c, str(yr), W / 2, 260, 150, stroke=14)
        cnt = i + 1
        text(c, f'{cnt} STATE' + ('S' if cnt > 1 else ''), W / 2, 360, 64, col=colour(i), stroke=10)
        # name of the state that just joined, near its spot, then fades
        for j in range(max(0, i - 1), i + 1):
            nj = ORDER[j]; aj = k - j
            if 0 <= aj < 1.4:
                al = min(1, aj / 0.15) * min(1, (1.4 - aj) / 0.4)
                x, y = M(cen[nj])
                x = min(max(x, 190), W - 190)
                c.select_font_face('Archivo Black'); c.set_font_size(30); te = c.text_extents(nj.upper())
                w = te.width + 30; yy = y - 52
                c.set_source_rgba(0, 0, 0, 0.75 * al); c.new_sub_path(); c.arc(x - w / 2 + 22, yy, 22, math.pi / 2, 3 * math.pi / 2); c.arc(x + w / 2 - 22, yy, 22, -math.pi / 2, math.pi / 2); c.close_path(); c.fill()
                c.move_to(x - te.width / 2 - te.x_bearing, yy + 11); c.set_source_rgba(*colour(j), al); c.show_text(nj.upper())
        # era notes
        y0 = 1440
        notes = [(1812, 1812, 'FROM THE LOUISIANA PURCHASE'), (1845, 1850, 'TEXAS + THE WEST'), (1861, 1865, 'CIVIL WAR YEARS'), (1959, 1959, 'THE LAST TWO')]
        for a0, a1, s in notes:
            if a0 <= YEAR[n] <= a1 and t < T_LAST + 1.0:
                text(c, s, W / 2, y0 + 40, 46, col=(1, 0.85, 0.3), stroke=8)
    if t > T_LAST + 1.0:
        al = ease((t - T_LAST - 1.0) / 0.35)
        text(c, 'SHOULD THERE BE A 51ST?', W / 2, 1360, 60, stroke=10, alpha=al)
        text(c, 'TELL ME WHICH ONE', W / 2, 1440, 46, col=(1, 0.85, 0.25), stroke=8, alpha=al)
    return arr


def audio(out, sr=44100):
    n = int((DUR + 0.4) * sr); L = np.zeros(n); tt = np.arange(n) / sr
    def add(t0, y, amp):
        i = int(t0 * sr); seg = L[i:i + len(y)]; seg += amp * y[:len(seg)]
    def x_(d): return np.arange(int(d * sr)) / sr
    scale = [0, 2, 4, 7, 9]
    for i in range(len(ORDER)):
        t0 = T0 + i * STEP; semi = scale[i % 5] + 12 * (i // 5) // 2
        f = 220 * 2 ** (min(semi, 36) / 12); x = x_(0.35)
        add(t0, (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 11), 0.16)
        x = x_(0.05); add(t0, np.random.default_rng(i).normal(0, 1, len(x)) * np.exp(-x * 90), 0.08)
    # drum pulse
    beat = 0.36 * 2
    t = 0.0
    while t < DUR:
        x = x_(0.3); add(t, np.sin(2 * np.pi * 52 * x) * np.exp(-x * 14), 0.35); t += beat
    pad = 0.04 * (np.sin(2 * np.pi * 110 * tt) + 0.6 * np.sin(2 * np.pi * 164.8 * tt) + 0.4 * np.sin(2 * np.pi * 220 * tt))
    L += pad * np.minimum(1, tt / 1.5)
    for j, f in enumerate((261.6, 329.6, 392, 523.2)):
        x = x_(2.0); add(T_LAST + 0.05 * j, np.sin(2 * np.pi * f * x) * np.exp(-x * 2), 0.14)
    L *= np.minimum(1, (DUR + 0.4 - tt) / 0.6).clip(0)
    L = np.tanh(L * 1.2) * 0.8
    with wave.open(out, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((L * 32767).astype(np.int16).tobytes())


def main():
    scr, cen, map_bot = project(load(sys.argv[1]))
    rng = np.random.default_rng(1); stars = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 1.8)) for _ in range(150)]
    out = sys.argv[2]
    if len(sys.argv) > 3:
        os.makedirs(out, exist_ok=True)
        for t in map(float, sys.argv[4].split(',')):
            arr = frame(t, scr, cen, map_bot, stars); cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, W, H).write_to_png(f'{out}/t_{t:05.2f}.png')
        print('map bottom', map_bot); return
    tmp = out + '.v.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)): ff.stdin.write(frame(i / FPS, scr, cen, map_bot, stars).tobytes())
    ff.stdin.close(); ff.wait()
    audio(out + '.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    print('done', out, DUR)


if __name__ == '__main__':
    main()
