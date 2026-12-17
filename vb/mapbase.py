"""Kingsmap-style relief base map of Normandy from AWS terrain tiles (terrarium, public). -> vb/map/base.png + geo.json"""
import numpy as np, json, math, sys
from PIL import Image, ImageFilter
E = np.load(sys.argv[1]); z, x0, y0, W, H = map(int, open(sys.argv[2]).read().split())
sea = E <= 0.5
# hillshade (sun from NW), exaggerated for the bocage
gy, gx = np.gradient(E * 3.0)
nx, ny, nz = -gx, -gy, np.full_like(E, 25.0); l = np.sqrt(nx**2 + ny**2 + nz**2); nx, ny, nz = nx / l, ny / l, nz / l
L = np.array([-0.6, -0.6, 0.55]); L /= np.linalg.norm(L)
hs = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
# land colours by height: lowland green -> olive -> tan
h = np.clip(E / 350.0, 0, 1)[..., None]
c_low = np.array([0.42, 0.56, 0.30]); c_mid = np.array([0.55, 0.58, 0.33]); c_hi = np.array([0.66, 0.58, 0.40])
land = np.where(h < 0.5, c_low + (c_mid - c_low) * (h / 0.5), c_mid + (c_hi - c_mid) * ((h - 0.5) / 0.5))
land = land * (0.55 + 0.75 * hs[..., None])
# sea: depth gradient + soft coast glow
from scipy import ndimage
dist = ndimage.distance_transform_edt(sea)
c_sh = np.array([0.30, 0.55, 0.68]); c_dp = np.array([0.08, 0.20, 0.35])
d = np.clip(dist / 35.0, 0, 1)[..., None] ** 0.7
seac = c_sh + (c_dp - c_sh) * d
img = np.where(sea[..., None], seac, land)
# coastline: thin light line
edge = sea & ~ndimage.binary_erosion(sea, iterations=2)
img[edge] = img[edge] * 0.3 + np.array([0.85, 0.88, 0.80]) * 0.7
# paper-ish noise
rng = np.random.default_rng(3); img *= (0.97 + 0.06 * rng.random(img.shape[:2]))[..., None]
im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
im = im.resize((W * 2, H * 2), Image.LANCZOS).filter(ImageFilter.SMOOTH)
im.save(sys.argv[3]); json.dump(dict(z=z, x0=x0, y0=y0, scale=2), open(sys.argv[3].replace(".png", ".json"), "w"))
print(im.size)
