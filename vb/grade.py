"""Film look for vb stills/frames: slight warm grade, contrast S-curve, vignette, fine grain, letterbox-free. python vb/grade.py in.png out.jpg"""
import sys, numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32) / 255
h, w, _ = im.shape
im = im ** 0.97
im = 0.5 + (im - 0.5) * 1.08                                   # contrast
lum = im.mean(2, keepdims=True)
im = im * np.array([1.03, 1.0, 0.95]) + (lum < 0.35) * np.array([-0.01, 0.0, 0.015])   # warm highs, slightly cool shadows
im = lum + (im - lum) * 0.92                                   # a touch less saturated (period feel)
yy, xx = np.mgrid[0:h, 0:w]; r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
im *= (1 - 0.28 * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None]      # vignette
rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 1)
im += rng.normal(0, 0.018, (h, w, 1))                          # grain
Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(sys.argv[2], quality=92)
