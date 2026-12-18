"""Vertical 9:16 Shorts cut from the episode: pieces = (video start in the episode, narration line ids).
python3 vertical.py NAME   (plans below). Needs /tmp/wtw/{mix_pre.wav,narration_raw.wav,timeline.json} + frames."""
import os, sys, json, math, subprocess
import numpy as np, soundfile as sf, librosa
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from gfx import font, ez
PLANS = {
 "drone-surrender": dict(hook="HOW DO YOU SURRENDER TO A DRONE?", pieces=[
    (65.5, ["p1_5"], 0.85), (8.1, ["p1_3"]), (59.9, ["p2_7"]), (63.9, ["p2_8", "p2_9"], 0.85),
    (68.6, ["p3_0"], 0.5625), (70.9, ["p3_1"]), (81.2, ["p3_4", "p3_5"]), (97.1, ["p3_9"]), (101.8, ["p4_0"])]),
 "real-or-trap": dict(hook="REAL SURRENDER OR A TRAP?", pieces=[
    (65.9, ["p2_9"], 0.85), (68.6, ["p3_0"], 0.5625), (70.9, ["p3_1"]), (8.1, ["p1_3"]), (37.3, ["p2_1"]), (43.6, ["p2_3"], 0.5625),
    (59.9, ["p2_7"]), (73.7, ["p3_2"]), (78.3, ["p3_3"]), (101.8, ["p4_0"]), (104.5, ["p4_1"])]),
}
NAME = sys.argv[1]; P = PLANS[NAME]; FPS = 30; SR = 48000; VW, VH = 1080, 1920
TL = {l["id"]: l for l in json.load(open("/tmp/wtw/timeline.json"))}
mix, _ = sf.read("/tmp/wtw/mix_pre.wav"); mix = mix.mean(1)
nar, _ = librosa.load("/tmp/wtw/narration_raw.wav", sr=SR, mono=True); nar = np.pad(nar, (0, max(0, len(mix) - len(nar))))[:len(mix)]
bed = mix - nar
PRE, POST = 0.12, 0.28
segs = []   # (video_t0, dur, narration audio, caption list [(t0,t1,text)])
for pc in P["pieces"]:
    v0, ids = pc[0], pc[1]; sc = pc[2] if len(pc) > 2 else 1.02
    a0 = TL[ids[0]]["t0"] - PRE; a1 = TL[ids[-1]]["t1"] + POST; d = a1 - a0
    caps = [(TL[i]["t0"] - a0, TL[i]["t1"] - a0, TL[i]["text"]) for i in ids]
    segs.append((v0, d, nar[int(a0 * SR):int(a1 * SR)], caps, sc))
T = sum(s[1] for s in segs); print(NAME, "duration", round(T, 2))
# ---- audio: narration + episode bed from the same picture range, 30 ms fades, whoosh-ish hit at joins
out = []; 
for v0, d, na, _, _ in segs:
    n = len(na); b = bed[int(v0 * SR):int(v0 * SR) + n]; b = np.pad(b, (0, n - len(b)))
    x = na + b; f = int(0.03 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); out.append(x)
au = np.concatenate(out); os.makedirs("/tmp/wtw/sh", exist_ok=True)
sf.write(f"/tmp/wtw/sh/{NAME}_pre.wav", au.astype(np.float32), SR)
subprocess.run(f"ffmpeg -loglevel error -y -i /tmp/wtw/sh/{NAME}_pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 /tmp/wtw/sh/{NAME}.wav", shell=True, check=True)
# ---- picture pieces rendered by assemble.py without captions (cached per range)
jobs = []
for v0, d, _, _, _ in segs:
    p = f"/tmp/wtw/sh/v_{v0:.2f}_{d:.2f}.mp4"
    if not os.path.exists(p): jobs.append(subprocess.Popen(["python3", f"{HERE}/assemble.py", p, f"{v0:.3f}", f"{v0 + d + 0.1:.3f}"], env={**os.environ, "NOCAP": "1"}))
    while len([j for j in jobs if j.poll() is None]) >= 4: __import__("time").sleep(1)
for j in jobs: j.wait()
F1 = font("Anton-Regular.ttf", 92); F2 = font("Oswald.ttf", 64)
def wrap(s, f, maxw):
    lines, cur = [], ""
    for w in s.split():
        if f.getlength((cur + " " + w).strip()) > maxw and cur: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    return lines + [cur]
def chunks(text, t0, t1, n=3):
    w = text.split(); k = max(1, math.ceil(len(w) / n)); parts = [" ".join(w[i * n:(i + 1) * n]) for i in range(k)]
    L = sum(len(p) for p in parts); t = t0; out = []
    for p in parts: dt = (t1 - t0) * len(p) / L; out.append((t, t + dt, p)); t += dt
    return out
enc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS), "-i", "-",
                        "-i", f"/tmp/wtw/sh/{NAME}.wav", "-c:v", "libx264", "-preset", "medium", "-b:v", "9M", "-maxrate", "12M", "-bufsize", "16M", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", f"/tmp/wtw/sh/{NAME}.mp4"], stdin=subprocess.PIPE)
gt = 0.0
for si, (v0, d, _, caps, sc) in enumerate(segs):
    p = f"/tmp/wtw/sh/v_{v0:.2f}_{d:.2f}.mp4"
    dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", p, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    cc = [c for (a, b, s) in caps for c in chunks(s, a, b)]
    N = int(round(d * FPS)); last = None
    for k in range(N):
        raw = dec.stdout.read(1920 * 1080 * 3)
        if len(raw) == 1920 * 1080 * 3: last = Image.frombytes("RGB", (1920, 1080), raw)
        src = last; t = k / FPS
        # background: blurred fill; foreground: 16:9 scaled to 1500 high, centre crop, slow push-in
        bg = src.resize((3413, 1920)).crop((1166, 0, 2246, 1920)).filter(ImageFilter.GaussianBlur(30))
        bg = Image.eval(bg, lambda v: int(v * 0.5))
        z = sc * (1.0 + 0.04 * t / d); fh = int(1080 * z); fw = int(fh * 16 / 9)
        fg = src.resize((fw, fh), Image.BILINEAR); cx = fw // 2; cw = min(VW, fw)
        fg = fg.crop((cx - cw // 2, 0, cx + cw // 2, fh)); FY = 910 - fh // 2; FX = (VW - cw) // 2
        im = bg.copy(); im.paste(fg, (FX, FY)); d_ = ImageDraw.Draw(im)
        # hook question, top area, yellow, whole video (first piece slams in)
        hy = 190
        for i, ln in ([] if 0 < si < len(segs) - 1 else enumerate(wrap(P['hook'], F1, 960))):
            pass
        for i, ln in ([] if 0 < si < len(segs) - 1 else enumerate(wrap(P["hook"], F1, 960))):
            d_.text((VW / 2, hy + i * 104), ln, font=F1, fill=(255, 214, 0), anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
        # caption at ~66% height, 3-word chunks
        c = next((s for (a0, a1, s) in cc if a0 <= t < a1), None)
        if c:
            for i, ln in enumerate(wrap(c.upper(), F2, 900)):
                d_.text((VW / 2, 1180 + i * 76), ln, font=F2, fill=(255, 255, 255), anchor="mm", stroke_width=7, stroke_fill=(0, 0, 0))
        lum = np.asarray(im.convert("L").resize((108, 192)), np.float32)
        if np.percentile(lum, 95) < 150 or lum.mean() < 70:   # phone-readable: lift dark/thermal frames
            a_ = np.asarray(im, np.float32) / 255; a_ = 0.17 + 0.83 * a_ ** 0.55   # raise the floor + open the shadows
            im = Image.fromarray((a_ * 255).astype(np.uint8))
        enc.stdin.write(im.tobytes()); gt += 1 / FPS
    dec.stdout.close(); dec.wait()
enc.stdin.close(); enc.wait(); print("wrote", f"/tmp/wtw/sh/{NAME}.mp4")
