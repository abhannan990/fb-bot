"""Edit the soft-roller segments into one Short: labels, result badges, intro question, synthesized sound.
python lab/sims/soft_edit.py IN_DIR OUT.mp4   (IN_DIR has soft0.mp4 soft15.mp4 ... + *.track.json)"""
import sys, json, math, subprocess, wave, os
import numpy as np
import cairo

W, H, FPS = 1080, 1920, 30
SEGS = [('soft0', '0% SOFT', 'STUCK', (1, 0.25, 0.3)), ('soft15', '15% SOFT', 'SQUEEZED THROUGH', (0.3, 1, 0.45)),
        ('soft50', '50% SOFT', 'EASY', (0.3, 1, 0.45)), ('soft100', '100% SOFT', 'SPLAT', (1, 0.8, 0.2))]
TRAY_TOP, GAP_Z = -2.175, 1.0


def text(c, s, x, y, size, col=(1, 1, 1), stroke=10, alpha=1.0):
    c.select_font_face('Archivo Black'); c.set_font_size(size); te = c.text_extents(s)
    c.move_to(x - te.width / 2 - te.x_bearing, y); c.text_path(s)
    c.set_source_rgba(0, 0, 0, alpha); c.set_line_width(stroke); c.stroke_preserve(); c.set_source_rgba(*col, alpha); c.fill()


def events(track, rigid):
    """frame numbers (1-based) of: first roller contact, pass through gap, tray landing"""
    ev = {}
    zs = [(f, zc, zm) for f, zc, zm in track]
    for f, zc, zm in zs:
        if 'hit' not in ev and zm < 2.3: ev['hit'] = f
        if 'through' not in ev and zc < GAP_Z - 0.2: ev['through'] = f
        if 'land' not in ev and zm < TRAY_TOP + 0.08: ev['land'] = f
    return ev


def main(ind, out):
    tmp = out + '.v.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    t_global = 0; sound = []; total = 0
    for si, (name, label, result, rcol) in enumerate(SEGS):
        track = json.load(open(f'{ind}/{name}.track.json'))
        ev = events(track, si == 0)
        dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', f'{ind}/{name}.mp4', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-'], stdout=subprocess.PIPE)
        n = 0
        res_f = ev.get('land', ev.get('hit', 20) + 40) + 6
        if si == 0: res_f = ev.get('hit', 20) + 30
        for k, e in ev.items(): sound.append((k, (total + e - 1) / FPS, si))
        sound.append(('seg', total / FPS, si))
        while True:
            buf = dec.stdout.read(W * H * 4)
            if len(buf) < W * H * 4: break
            n += 1
            arr = np.frombuffer(buf, np.uint8).reshape(H, W, 4).copy()
            s = cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
            pop = min(1, n / 6)
            text(c, label, W / 2, 330, 100 * (0.7 + 0.3 * pop), stroke=14)
            if si == 0 and n < 50:
                a = 1 if n < 42 else (50 - n) / 8
                text(c, 'HOW SOFT DOES IT', W / 2, 1520, 70, stroke=11, alpha=a)
                text(c, 'NEED TO BE?', W / 2, 1610, 70, col=(1, 0.85, 0.2), stroke=11, alpha=a)
            if n >= res_f:
                p = min(1, (n - res_f) / 5); sc = 1.25 - 0.25 * p
                c.save(); c.translate(W / 2, 1560); c.scale(sc, sc)
                c.select_font_face('Archivo Black'); c.set_font_size(76); te = c.text_extents(result)
                c.set_source_rgba(*rcol, 0.95); w = te.width + 70
                c.new_sub_path(); c.arc(w / 2 - 50, -30, 50, -math.pi / 2, math.pi / 2); c.arc(-w / 2 + 50, -30, 50, math.pi / 2, 3 * math.pi / 2); c.close_path(); c.fill()
                c.move_to(-te.width / 2 - te.x_bearing, 0); c.set_source_rgb(0.05, 0.05, 0.08); c.show_text(result)
                c.restore()
                if n == res_f: sound.append(('result', (total + n - 1) / FPS, si))
            if si == len(SEGS) - 1 and n > res_f + 20:
                text(c, 'WHICH WAS MOST SATISFYING?', W / 2, 1760, 52, stroke=9)
            ff.stdin.write(arr.tobytes())
        total += n
    ff.stdin.close(); ff.wait()
    dur = total / FPS
    audio(sound, dur, out + '.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    os.remove(tmp); print('done', out, dur, sound)


def audio(sound, dur, out, sr=44100):
    from scipy.signal import butter, sosfilt
    n = int((dur + 0.3) * sr); L = np.zeros(n); rng = np.random.default_rng(4); tt = np.arange(n) / sr
    def add(t0, y, amp):
        i = int(t0 * sr); seg = L[i:i + len(y)]; seg += amp * y[:len(seg)]
    def x_(d): return np.arange(int(d * sr)) / sr
    # machine: low hum + tooth clicks (14 teeth x 0.3 rev/s per roller)
    hum = np.sin(2 * np.pi * 48 * tt) + 0.5 * np.sin(2 * np.pi * 96 * tt)
    L += 0.05 * hum
    for k in range(int(dur * 4.2 * 2)):
        t0 = k / (4.2 * 2); x = x_(0.03)
        add(t0, rng.normal(0, 1, len(x)) * np.exp(-x * 220), 0.05)
    # music: soft plucks, 100 bpm
    beat = 0.6; notes = [261.6, 329.6, 392.0, 329.6, 293.7, 349.2, 440.0, 349.2]
    for k in range(int(dur / beat * 2)):
        t0 = k * beat / 2; f = notes[k % 8] * (1 if (k // 8) % 2 == 0 else 0.89)
        x = x_(0.4); add(t0, np.sin(2 * np.pi * f * x) * np.exp(-x * 9), 0.06)
        if k % 2 == 0: x = x_(0.2); add(t0, np.sin(2 * np.pi * 55 * x * (1 - x)) * np.exp(-x * 18), 0.25)
    for kind, t0, si in sound:
        if kind == 'hit':
            if si == 0:   # hard: metallic clank
                x = x_(0.5); add(t0, (np.sin(2 * np.pi * 820 * x) + 0.6 * np.sin(2 * np.pi * 1310 * x) + 0.4 * np.sin(2 * np.pi * 2250 * x)) * np.exp(-x * 9), 0.22)
            else:         # squish: band-passed noise sliding down
                d = 0.5 + 0.2 * si; x = x_(d)
                nz = sosfilt(butter(2, [250, 1400], 'band', fs=sr, output='sos'), rng.normal(0, 1, len(x)))
                wob = 1 + 0.6 * np.sin(2 * np.pi * 9 * x)
                add(t0, nz * wob * np.sin(np.pi * x / d), 0.35)
        elif kind == 'through':
            x = x_(0.25); add(t0, np.sin(2 * np.pi * (600 - 1200 * x) * x) * np.exp(-x * 10), 0.25)   # pop
        elif kind == 'land':
            x = x_(0.4); thump = np.sin(2 * np.pi * 70 * x) * np.exp(-x * 12)
            if si == 3: thump += sosfilt(butter(2, 900, 'low', fs=sr, output='sos'), rng.normal(0, 1, len(x))) * np.exp(-x * 7) * 0.8
            add(t0, thump, 0.55)
        elif kind == 'result':
            fs = (220, 185) if si == 0 else ((523, 659, 784) if si < 3 else (523, 659, 784, 1046))
            for j, f in enumerate(fs):
                x = x_(0.5); add(t0 + 0.07 * j, np.sin(2 * np.pi * f * x) * np.exp(-x * 6), 0.14)
        elif kind == 'seg' and si > 0:
            x = x_(0.3); nz = sosfilt(butter(2, [800, 5000], 'band', fs=sr, output='sos'), rng.normal(0, 1, len(x)))
            add(max(0, t0 - 0.12), nz * np.sin(np.pi * x / 0.3) ** 2, 0.2)   # whoosh into next try
    L = np.tanh(L * 1.3) * 0.8
    with wave.open(out, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((L * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
