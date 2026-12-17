"""Grade the rendered t10 frames, add the place/date card on cut 1, encode with the synthesised sound.
python3 vb/assemble_t10.py FRAMEDIR audio.wav out_1080.mp4"""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
fd, wav, out = sys.argv[1:4]; R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F1 = ImageFont.truetype(f"{R}/reels3/tiger/fonts/Oswald.ttf", 64); F2 = ImageFont.truetype(f"{R}/reels3/tiger/fonts/Oswald.ttf", 34)
gd = fd + "_g"; os.makedirs(gd, exist_ok=True)
def card(im, f):
    # typewriter place card, bottom-left, frames 10-80
    if not 10 <= f <= 82: return im
    a = min(1, (f - 10) / 8) * min(1, (82 - f) / 8); l1 = "VILLERS-BOCAGE, NORMANDY"; l2 = "13 JUNE 1944  -  9:00 AM"
    k1 = int(len(l1) * min(1, (f - 10) / 22)); k2 = int(len(l2) * min(1, max(0, f - 30) / 18))
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); x, y = 110, im.size[1] - 230
    d.rectangle((x - 22, y - 8, x - 14, y + 128), fill=(230, 200, 120, int(255 * a)))
    for dx, dy in ((3, 3),): d.text((x + dx, y + dy), l1[:k1], font=F1, fill=(0, 0, 0, int(160 * a))); d.text((x + dx, y + 84 + dy), l2[:k2], font=F2, fill=(0, 0, 0, int(160 * a)))
    d.text((x, y), l1[:k1], font=F1, fill=(245, 240, 228, int(255 * a))); d.text((x, y + 84), l2[:k2], font=F2, fill=(230, 200, 120, int(255 * a)))
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
fr = sorted(int(n[1:5]) for n in os.listdir(fd) if n.startswith("f") and n.endswith(".png"))
for f in fr:
    p = f"{gd}/g{f:04d}.jpg"
    if os.path.exists(p): continue
    im = np.asarray(Image.open(f"{fd}/f{f:04d}.png").convert("RGB")).astype(np.float32) / 255; h, w, _ = im.shape
    im = im ** 0.97; im = 0.5 + (im - 0.5) * 1.08; lum = im.mean(2, keepdims=True)
    im = im * np.array([1.03, 1.0, 0.95]) + (lum < 0.35) * np.array([-0.01, 0.0, 0.015]); im = lum + (im - lum) * 0.92
    yy, xx = np.mgrid[0:h, 0:w]; r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    im *= (1 - 0.28 * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None]; im += np.random.default_rng(f).normal(0, 0.016, (h, w, 1))
    card(Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)), f).save(p, quality=94)
assert fr == list(range(1, 241)), f"missing frames: {sorted(set(range(1, 241)) - set(fr))}"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-i", f"{gd}/g%04d.jpg", "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
print("ok", out)
