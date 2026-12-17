"""Cut the Villers-Bocage minute: map frames + graded 3D shot frames + t10 tail + end title, then mux the mixed audio.
python3 vb/assemble_minute.py edit.json MAPDIR SHOTDIR T10DIR audio.wav out.mp4   (SHOTDIR/<m_shot>/fNNNN.png)"""
import sys, os, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
E = json.load(open(sys.argv[1])); MAP, SH, T10, wav, out = sys.argv[2:7]
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FD = f"{R}/reels3/tiger/fonts"
ft = lambda n, s: ImageFont.truetype(f"{FD}/{n}", s)
W, Hh = 1920, 1080; od = "/tmp/m1/cut"; os.makedirs(od, exist_ok=True)
yy, xx = np.mgrid[0:Hh, 0:W]; VIG = (1 - 0.28 * np.clip(np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - Hh / 2) / (Hh / 2)) ** 2) - 0.55, 0, 1) ** 1.6)[..., None]
def grade(im, seed):
    im = np.asarray(im.convert("RGB")).astype(np.float32) / 255; im = im ** 0.97; im = 0.5 + (im - 0.5) * 1.08; lum = im.mean(2, keepdims=True)
    im = im * np.array([1.03, 1.0, 0.95]) + (lum < 0.35) * np.array([-0.01, 0.0, 0.015]); im = lum + (im - lum) * 0.92
    im *= VIG; im += np.random.default_rng(seed).normal(0, 0.016, (Hh, W, 1)); return Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
def lower_third(im, k, n, l1, l2):
    a = min(1, k / 8) * min(1, (n - k) / 8)
    if a <= 0: return im
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); x, y = 110, Hh - 230
    d.rectangle((x - 22, y - 8, x - 14, y + 128), fill=(200, 40, 40, int(255 * a)))
    k1 = int(len(l1) * min(1, k / 16))
    d.text((x + 3, y + 3), l1[:k1], font=ft("Oswald.ttf", 64), fill=(0, 0, 0, int(160 * a))); d.text((x, y), l1[:k1], font=ft("Oswald.ttf", 64), fill=(245, 240, 228, int(255 * a)))
    d.text((x, y + 84), l2, font=ft("Oswald.ttf", 34), fill=(230, 200, 120, int(255 * a * min(1, max(0, k - 14) / 8))))
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
def end_card(k, n):
    im = Image.new("RGB", (W, Hh), (8, 8, 8)); d = ImageDraw.Draw(im); a = min(1, k / 10)
    c = lambda v: tuple(int(x * a) for x in v)
    for txt, f, y, col in (("ONE TIGER.", ft("Anton-Regular.ttf", 120), 400, (245, 240, 228)), ("ONE MORNING.", ft("Anton-Regular.ttf", 120), 540, (230, 60, 50)), ("VILLERS-BOCAGE  -  13 JUNE 1944", ft("Oswald.ttf", 36), 700, (200, 190, 170))):
        w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=c(col))
    return im
g = 0
for s in E["segs"]:
    for k in range(s["frames"]):
        g += 1; p = f"{od}/c{g:05d}.jpg"
        if os.path.exists(p): continue
        nm = s["name"]
        if nm == "map": im = Image.open(f"{MAP}/f_{k + 1:05d}.png").convert("RGB")
        elif nm == "tail": im = Image.open(f"{T10}/g{k + 125:04d}.jpg").convert("RGB")
        elif nm == "end": im = end_card(k, s["frames"])
        else:
            im = grade(Image.open(f"{SH}/m_{nm}/f{k + 1:04d}.png"), g)
            if nm == "hill2": im = lower_third(im, k - 6, s["frames"] - 4, "MICHAEL WITTMANN", "TIGER COMMANDER  -  SS HEAVY TANK BATTALION 101")
        im.save(p, quality=93)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", f"{od}/c%05d.jpg", "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True); print("ok", out, g)
