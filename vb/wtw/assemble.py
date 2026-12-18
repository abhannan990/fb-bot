"""WTW ep1 final assembly: frames of every shot + overlays (thermal grade, drone HUD, tags, word slams, captions, snow, grain) -> mp4 with the mix.
python3 assemble.py OUT.mp4 [from_s to_s]"""
import os, sys, math, json, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx import *
from edit import EDIT, ACCOUNT
FPS = 30; B = "/tmp/wtw/b"; F2 = "/tmp/wtw/frames"
TL = json.load(open("/tmp/wtw/timeline.json"))
def caption_at(t):
    for x in TL:
        if x["t0"] - 0.05 <= t <= x["t1"] + 0.25: return x["text"].replace("...", "…"), t - x["t0"], x["t1"] + 0.25 - t
    return None
NOCAP = os.environ.get("NOCAP") == "1"   # vertical Shorts: captions/account drawn by vertical.py
DZOOM = {"b_second_ir": (1.45, 1.75, 0.5, 0.52)}
def frame_path(n, src, k):
    if src == "b": return f"{B}/{n}/f{k + 1:04d}.png"
    if src == "3": return f"{F2}/{n}/f{k + 1:04d}.png"
    return f"{F2}/{n}/f{k + 1:04d}.jpg"
_snow = {}
def snow(img, t, seed, n=260, wind=0.6):
    if seed not in _snow:
        r = np.random.default_rng(seed); _snow[seed] = (r.uniform(0, W, n), r.uniform(0, H, n), r.uniform(0.4, 1.0, n), r.uniform(0, 6.28, n))
    x0, y0, z, ph = _snow[seed]; x = (x0 + t * 160 * wind * z + 20 * np.sin(t * 1.3 + ph)) % W; y = (y0 + t * 120 * z) % H
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for xi, yi, zi in zip(x, y, z):
        r = 1.2 + 3.2 * zi ** 2; d.ellipse([xi - r, yi - r, xi + r, yi + r], fill=(255, 255, 255, int(110 + 120 * zi)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(0.8)))
def ir_grade(im, t):
    a = np.asarray(im.convert("L"), np.float32) / 255
    a = np.clip((a - 0.30) / 0.62, 0, 1) ** 1.15   # ground dark, people white-hot
    rng = np.random.default_rng(int(t * 997) % 9999); a = a + rng.normal(0, 0.035, a.shape).astype(np.float32)
    g = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    return Image.blend(g, g.filter(ImageFilter.GaussianBlur(5)), 0.22).convert("RGBA")
def day_grade(im):
    a = np.asarray(im.convert("RGB"), np.float32) / 255
    a = a * np.array([0.97, 1.0, 1.04]); a = (a - 0.5) * 1.08 + 0.5   # cold, a bit of contrast
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
def overlays(img, n, x, t, dur):
    left = dur - t
    if "hud" in x:
        hud(img, t, x["hud"], {"b_hold_ir": 31, "b_zone_ir": 160, "b_hunt_ir": 72, "b_stepout_ir": 18, "b_second_ir": 24, "b_kneel_ir": 15, "b_scan": 70, "b_paper_eo": 22, "b_four": 22, "b_walk_top": 27}.get(n, 40),
            zoom={"b_second_ir": 1.45 + 0.3 * ez(t / dur), "b_paper_eo": 24.0, "b_hunt_ir": 2.0 + 4 * ez(t / dur), "b_scan": 3.0}.get(n, 1.0))
    if x.get("lock"):
        u = t - 0.4; d = ImageDraw.Draw(img)
        if u > 0:
            p = eob(u / 0.3); s = 1.8 - 0.8 * p; cx, cy, w2 = W / 2 + 10, H / 2 - 120, 110 * s
            for sx in (-1, 1):
                for sy in (-1, 1):
                    X, Y = cx + sx * w2, cy + sy * w2; d.line([(X, Y - sy * 30), (X, Y), (X - sx * 30, Y)], fill=(255, 70, 60, 255), width=5)
            if u > 0.25: d.text((cx, cy - w2 - 30), "PAPER: \"HELP\"", font=font("Oswald.ttf", 32), fill=(255, 70, 60, 255), anchor="mm")
    if x.get("kz"):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); a_ = ez(t / 0.4)
        for k in range(0, W + H, 60): dl.line([(k, 0), (k - H, H)], fill=(232, 52, 44, int(40 * a_)), width=3)
        img.alpha_composite(lay); mt(img, (W / 2, H / 2), "THE KILL ZONE", "Anton-Regular.ttf", 170, (255, 80, 70), t - 0.25, "slam", 0.3, left)
    if x.get("scanbox"):
        d = ImageDraw.Draw(img)
        for k, (bx, by) in enumerate(((560, 520), (1180, 470), (1500, 560))):
            if t > 0.8 + k * 0.9: d.rectangle([bx - 60, by - 40, bx + 60, by + 40], outline=(*HUDC, 255), width=3); d.text((bx, by - 62), "SCAN", font=font("Oswald.ttf", 26), fill=(*HUDC, 255), anchor="mm")
        mt(img, (W / 2, 210), "SEARCHING THE SECTOR", "Oswald.ttf", 44, HUDC, t - 0.3, "type", 0.8, left)
    if x.get("zoomtxt"):
        mt(img, (W / 2, 210), "SOMETHING STRANGE", "Oswald.ttf", 48, (255, 120, 110), t - 1.0, "type", 0.7, left)
    if x.get("count"):
        d = ImageDraw.Draw(img); pos = [(640, 560), (850, 600), (1060, 570), (1270, 610)]
        for k, (px, py) in enumerate(pos):
            u = t - 0.3 - k * 0.45
            if u > 0:
                p = eob(u / 0.3); w2 = 80 * (1.6 - 0.6 * p); d.rectangle([px - w2 * 0.6, py - w2, px + w2 * 0.6, py + w2], outline=(255, 70, 60, 255), width=4)
                d.text((px, py - w2 - 28), str(k + 1), font=font("Anton-Regular.ttf", 48), fill=(255, 70, 60, 255), anchor="mm")
        n_ = sum(1 for k in range(4) if t - 0.3 - k * 0.45 > 0)
        if n_: mt(img, (W / 2, 210), f"{n_} {'MAN' if n_ == 1 else 'MEN'}", "Anton-Regular.ttf", 110, WHITE, t - 0.3, "slam", 0.25, left)
    if x.get("warn") and int(t * 3) % 2 == 0 and t > 0.8:
        d = ImageDraw.Draw(img); d.rectangle([W / 2 - 330, 150, W / 2 + 330, 250], fill=(160, 20, 20, 200), outline=(255, 80, 70, 255), width=4)
        d.text((W / 2, 200), "⚠  UNKNOWN DRONE", font=font("Anton-Regular.ttf", 64), fill=(255, 255, 255, 255), anchor="mm")
    if x.get("words3"):
        for k, w in enumerate(("EXHAUSTED.", "HUNGRY.", "ALIVE.")):
            mt(img, (W / 2, 260 + k * 130), w, "Anton-Regular.ttf", 120, AMB if k == 2 else WHITE, t - 0.15 - k * 0.8, "slam", 0.25, left)
    for (wt, w, kind) in x.get("words", []):
        mt(img, (W / 2, 220 if kind == "slam" else 360), w, "Anton-Regular.ttf", 120, WHITE, t - wt, kind, 0.3, left)
    if x.get("tag"): tag(img, (120, 160), x["tag"][1], t - x["tag"][0], left, AMB, 40)
def captions(img, gt):
    c = caption_at(gt)
    if not c: return
    s, u, left = c; f = font("Oswald.ttf", 46); a = min(1, u / 0.12) * min(1, left / 0.12)
    words = s.split(); lines = []; cur = ""
    for w in words:
        if f.getlength(cur + " " + w) > 1300 and cur: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    y = H - 70 - (len(lines) - 1) * 56
    for i, ln in enumerate(lines):
        d.text((W / 2, y + i * 56), ln, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0, 255))
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a))); img.alpha_composite(lay)
def render(out, t_from=0, t_to=None):
    t_to = t_to or EDIT[-1][1]
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-ss", str(t_from), "-t", str(t_to - t_from), "-i", "/tmp/wtw/mix.wav", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for gi in range(int(t_from * FPS), int(t_to * FPS)):
        gt = gi / FPS
        e = next(e for e in EDIT if e[0] <= gt < e[1]); a, b, src, n, x = e; t = gt - a; dur = b - a; k = int(round(t * FPS))
        p = frame_path(n, src, k)
        while not os.path.exists(p) and k > 0: k -= 1; p = frame_path(n, src, k)
        im = Image.open(p).convert("RGBA")
        if im.size != (W, H): im = im.resize((W, H), Image.LANCZOS)
        if n in DZOOM:   # digital drone zoom into tiny far figures
            z0, z1, cx, cy = DZOOM[n]; z = z0 + (z1 - z0) * ez(t / dur); cw, ch = W / z, H / z
            l = min(max(cx * W - cw / 2, 0), W - cw); u = min(max(cy * H - ch / 2, 0), H - ch)
            im = im.crop((int(l), int(u), int(l + cw), int(u + ch))).resize((W, H), Image.LANCZOS)
        if src == "b":
            im = ir_grade(im, gt) if n.endswith("_ir") else day_grade(im)
            if not n.endswith("_ir") and n not in ("b_inside",): snow(im, t, hash(n) % 1000, 200 if n != "b_note" else 120)
        if n == "b_hunt_ir":   # a warm shape in the hole: heat leaking from the shelter
            u = ez(t / dur); r = 18 + 70 * u; cx, cy = W / 2 + 40 - 40 * u, H / 2 + 30 - 30 * u
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            dl.rectangle([cx - r * 1.6, cy - r * 0.9, cx + r * 1.6, cy + r * 0.9], fill=(70, 70, 70, 255))
            a = int(150 + 90 * (0.5 + 0.5 * math.sin(t * 5)))
            dl.ellipse([cx - r * 0.55, cy - r * 0.6, cx + r * 0.25, cy + r * 0.45], fill=(235, 235, 235, a))
            im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(4 + r * 0.12)))
        overlays(im, n, x, t, dur)
        if ACCOUNT[0] <= gt < ACCOUNT[1] and src == "b" and not NOCAP: txt(im, (W / 2, 34), "ACCOUNT: UKRAINE'S 14TH ARMY CORPS  ·  ANIMATED RECONSTRUCTION", font("Oswald.ttf", 24), (225, 225, 215), 0.85, "mm", 2, False)
        if not NOCAP: captions(im, gt)
        im = grain(im, gt, 6 if src != "b" else 8, 0.5)
        if t < 2 / FPS and gi > 0: im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), 0.18 if n in ("g_title", "g_helpred", "g_end", "b_zone_ir") else 0.0)
        ff.stdin.write(np.asarray(im.convert("RGB"), np.uint8).tobytes())
    ff.stdin.close(); ff.wait()
if __name__ == "__main__":
    out = sys.argv[1]; a = float(sys.argv[2]) if len(sys.argv) > 2 else 0; b = float(sys.argv[3]) if len(sys.argv) > 3 else None
    render(out, a, b)
