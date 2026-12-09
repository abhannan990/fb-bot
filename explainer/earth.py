"""The Earth, drawn from NASA's Blue Marble (public domain satellite imagery):

- a spinning, lit 3D globe with an atmosphere glow and country borders (orthographic projection)
- "satellite sprites": a country's real terrain cut out along its border, at true scale, with a raised 3D edge
- a dark, blurred satellite backdrop that slowly pans behind the map scenes
"""
import math
import os
import urllib.request

import cv2
import numpy as np
from PIL import Image

from bot.util import log
from explainer import geo

Image.MAX_IMAGE_PIXELS = None
CACHE = os.path.expanduser("~/.cache/explainer")
# NASA Blue Marble Next Generation, July, with topography (public domain). The big one is decoded at half size.
SOURCES = [
    # NASA Blue Marble (land and oceans, no clouds), public domain, mirrored on Wikimedia Commons
    ("https://commons.wikimedia.org/wiki/Special:FilePath/Whole_world_-_land_and_oceans_12000.jpg", (12000, 6000), "NASA Blue Marble"),
    ("https://eoimages.gsfc.nasa.gov/images/imagerecords/74000/74004/world.topo.200407.3x21600x10800.jpg", (10800, 5400), "NASA Blue Marble"),
    ("https://eoimages.gsfc.nasa.gov/images/imagerecords/74000/74004/world.topo.200407.3x5400x2700.jpg", (5400, 2700), "NASA Blue Marble"),
    # development backup only (sandbox without NASA access): Solar System Scope texture, CC BY 4.0
    ("https://raw.githubusercontent.com/mrdoob/three.js/dev/examples/textures/planets/earth_day_4096.jpg", (4096, 2048), "Solar System Scope (CC BY 4.0)"),
]


def _download(url):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, url.rsplit("/", 1)[-1].replace(":", "_"))
    if not os.path.exists(path):
        log(f"Downloading {url.rsplit('/', 1)[-1]}")
        req = urllib.request.Request(url, headers={"User-Agent": "explainer-shorts/1.0"})
        with urllib.request.urlopen(req, timeout=40) as r, open(path + ".part", "wb") as f:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                f.write(b)
        os.replace(path + ".part", path)
    return path


class Earth:
    def __init__(self):
        self.tex, self.credit = None, ""
        only = os.environ.get("EXPLAINER_TEXTURE")
        for url, size, credit in SOURCES:
            if only and only not in url:
                continue
            try:
                path = _download(url)
                im = Image.open(path)
                im.draft("RGB", size)
                im = im.convert("RGB")
                if im.size != size:
                    im = im.resize(size, Image.LANCZOS)
                self.tex = np.asarray(im)
                self.credit = credit
                log(f"Earth texture: {credit} {im.size[0]}x{im.size[1]}")
                break
            except Exception as e:
                log(f"Earth texture {url.rsplit('/', 1)[-1]} failed: {str(e)[:80]}")
        if self.tex is None:
            raise SystemExit("No Earth texture available")
        # a little more punch than the raw imagery: contrast + saturation
        hsv = cv2.cvtColor(self.tex, cv2.COLOR_RGB2HSV).astype(np.float32)
        hsv[..., 1] = np.clip(hsv[..., 1] * 1.25, 0, 255)
        hsv[..., 2] = np.clip((hsv[..., 2] - 128) * 1.08 + 132, 0, 255)
        self.tex = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
        self.th, self.tw = self.tex.shape[:2]
        self._borders = None

    # ---------- sampling ----------
    def sample(self, lon, lat):
        """Bilinear sample of the texture at lon/lat (degrees) arrays of any shape -> uint8 RGB."""
        mx = ((np.asarray(lon) + 180.0) % 360.0) / 360.0 * self.tw - 0.5
        my = (90.0 - np.asarray(lat)) / 180.0 * self.th - 0.5
        return cv2.remap(self.tex, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)

    # ---------- globe ----------
    def borders(self):
        if self._borders is None:
            rings = []
            for f in geo.load():
                for r in geo._outer_rings(f["geometry"]):
                    if len(r) > 6:
                        rings.append(np.radians(r))
            self._borders = rings
        return self._borders

    @staticmethod
    def project(lon, lat, lon0, lat0):
        """Orthographic: radians in -> unit-disc x, y and visibility (cos c > 0)."""
        p0, l0 = math.radians(lat0), math.radians(lon0)
        cl = np.cos(lat)
        x = cl * np.sin(lon - l0)
        y = math.cos(p0) * np.sin(lat) - math.sin(p0) * cl * np.cos(lon - l0)
        cc = math.sin(p0) * np.sin(lat) + math.cos(p0) * cl * np.cos(lon - l0)
        return x, y, cc

    def globe(self, arr, cx, cy, R, lon0, lat0, highlights=(), border_alpha=0.22, res=0.5, glow=True):
        """Draw a lit globe of radius R px centred at (cx, cy) on arr, looking at (lon0, lat0).
        highlights: [(Shape-or-feature rings in degrees, rgb, fill_alpha)]"""
        H, W = arr.shape[:2]
        pad = R * 1.12
        x0, x1 = int(max(0, cx - pad)), int(min(W, cx + pad))
        y0, y1 = int(max(0, cy - pad)), int(min(H, cy + pad))
        if x1 <= x0 or y1 <= y0:
            return
        w, h = max(2, int((x1 - x0) * res)), max(2, int((y1 - y0) * res))
        xs = (x0 + (np.arange(w) + 0.5) / res - cx) / R
        ys = (cy - (y0 + (np.arange(h) + 0.5) / res)) / R
        nx, ny = np.meshgrid(xs, ys)
        rr = nx * nx + ny * ny
        inside = rr < 1
        z = np.sqrt(np.clip(1 - rr, 0, 1))
        p0 = math.radians(lat0)
        lat = np.degrees(np.arcsin(np.clip(ny * math.cos(p0) + z * math.sin(p0), -1, 1)))
        lon = lon0 + np.degrees(np.arctan2(nx, z * math.cos(p0) - ny * math.sin(p0)))
        col = self.sample(lon, lat).astype(np.float32)
        # light from upper left + front, soft terminator, limb darkening
        L = np.array([-0.45, 0.5, 0.74])
        L /= np.linalg.norm(L)
        d = nx * L[0] + ny * L[1] + z * L[2]
        shade = 0.28 + 0.92 * np.clip(d, 0, 1) ** 0.8
        shade *= 0.75 + 0.25 * z
        col *= shade[..., None]
        # thin atmosphere scattering on the lit edge
        rim = np.clip((rr - 0.82) / 0.18, 0, 1) ** 2 * np.clip(d + 0.3, 0, 1)
        col += rim[..., None] * np.array([70, 130, 255]) * 0.55
        alpha = np.clip((1 - rr) * R * 1.5, 0, 1) * inside
        if glow:
            r = np.sqrt(rr)
            g = np.exp(-np.clip(r - 1, 0, None) * 18) * (r >= 1)
            gcol = np.array([60, 140, 255], np.float32)
            col = np.where(inside[..., None], col, gcol * g[..., None])
            alpha = np.maximum(alpha, g * 0.65)
        rgb = np.clip(col, 0, 255).astype(np.uint8)
        rgb = cv2.resize(rgb, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
        a = cv2.resize(alpha.astype(np.float32), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)[..., None]
        sub = arr[y0:y1, x0:x1].astype(np.float32)
        arr[y0:y1, x0:x1] = (sub * (1 - a) + rgb.astype(np.float32) * a).astype(np.uint8)

        # borders: only the parts on the visible side
        if border_alpha > 0:
            lines = []
            for ring in self.borders():
                x, y, cc = self.project(ring[:, 0], ring[:, 1], lon0, lat0)
                vis = cc > 0.02
                if not vis.any():
                    continue
                px = np.stack([cx + x * R, cy - y * R], 1)
                if vis.all():
                    lines.append(px)
                    continue
                idx = np.flatnonzero(np.diff(np.concatenate([[0], vis.astype(np.int8), [0]])))
                for s, e in zip(idx[::2], idx[1::2]):
                    if e - s > 1:
                        lines.append(px[s:e])
            if lines:
                ov = arr[y0:y1, x0:x1].copy()
                cv2.polylines(ov, [np.round((l - [x0, y0]) * 8).astype(np.int32) for l in lines], False,
                              (235, 240, 255), 1, cv2.LINE_AA, shift=3)
                cv2.addWeighted(ov, border_alpha, arr[y0:y1, x0:x1], 1 - border_alpha, 0, dst=arr[y0:y1, x0:x1])

        for rings_deg, color, fa in highlights:
            polys = []
            for r in rings_deg:
                rad = np.radians(r)
                x, y, cc = self.project(rad[:, 0], rad[:, 1], lon0, lat0)
                if (cc <= 0).all():
                    continue
                n = np.hypot(x, y)
                hid = cc <= 0
                x = np.where(hid, x / np.maximum(n, 1e-9), x)
                y = np.where(hid, y / np.maximum(n, 1e-9), y)
                polys.append(np.stack([cx + x * R, cy - y * R], 1))
            if not polys:
                continue
            pts = [np.round(p * 16).astype(np.int32) for p in polys]
            ov = arr.copy()
            cv2.fillPoly(ov, pts, color, cv2.LINE_AA, shift=4)
            cv2.addWeighted(ov, fa, arr, 1 - fa, 0, dst=arr)
            cv2.polylines(arr, pts, True, tuple(min(255, int(c * 0.5 + 128)) for c in color), 2, cv2.LINE_AA, shift=4)

    # ---------- country sprites ----------
    def sprite(self, shape, scale, tint, tint_amt=0.22, margin=40):
        """The country's real terrain inside its border, `scale` px per km. Returns a Sprite."""
        rings = shape.px(scale, 0, 0)
        allp = np.vstack(rings)
        mn, mx = np.floor(allp.min(0)) - margin, np.ceil(allp.max(0)) + margin
        w, h = int(mx[0] - mn[0]), int(mx[1] - mn[1])
        X, Y = np.meshgrid(np.arange(w) + mn[0] + 0.5, np.arange(h) + mn[1] + 0.5)
        xk = X / scale + shape.offset[0]
        yk = -Y / scale + shape.offset[1]
        lon, lat = geo.laea_inv(xk, yk, shape.lon0, shape.lat0)
        rgb = self.sample(lon, lat).astype(np.float32)
        mask = np.zeros((h, w), np.uint8)
        cv2.fillPoly(mask, [np.round((r - mn) * 16).astype(np.int32) for r in rings], 255, cv2.LINE_AA, shift=4)
        m = mask.astype(np.float32) / 255
        # raised tile: light from the top-left on the edges, darker toward the bottom-right edge
        blur = cv2.GaussianBlur(m, (0, 0), 6)
        gx = cv2.Sobel(blur, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(blur, cv2.CV_32F, 0, 1, ksize=3)
        emb = np.clip((gx + gy) * 6, -1, 1)
        rgb = rgb * (1 - tint_amt) + np.array(tint, np.float32) * tint_amt
        rgb += emb[..., None] * 70
        inner = cv2.GaussianBlur(m, (0, 0), 14)
        rgb *= (0.72 + 0.28 * np.clip(inner * 1.6, 0, 1))[..., None]
        rgba = np.dstack([np.clip(rgb, 0, 255), m * 255]).astype(np.uint8)
        # outer glow in the team colour
        edge = cv2.dilate(mask, np.ones((5, 5), np.uint8))
        g = cv2.GaussianBlur(edge.astype(np.float32) / 255, (0, 0), 12) * (1 - m)
        glow = np.dstack([np.ones((h, w, 3), np.float32) * np.array(tint, np.float32), g * 255 * 0.95]).astype(np.uint8)
        return Sprite(rgba, glow, -mn, [r - mn for r in rings])

    # ---------- backdrop ----------
    def backdrop(self, lon, lat, W, H, span_deg=55, dark=0.32):
        """A big dark blurred satellite view around (lon, lat), bigger than the screen so it can pan."""
        bw, bh = int(W * 1.35), int(H * 1.35)
        k = math.cos(math.radians(lat))
        xs = lon + (np.arange(bw) / bw - 0.5) * span_deg / max(k, 0.3)
        ys = lat - (np.arange(bh) / bh - 0.5) * span_deg * bh / bw
        LON, LAT = np.meshgrid(xs, np.clip(ys, -89, 89))
        img = self.sample(LON, LAT)
        img = cv2.GaussianBlur(img, (0, 0), 5).astype(np.float32)
        img = img * dark + np.array([8, 14, 34], np.float32) * (1 - dark)
        yy, xx = np.mgrid[0:bh, 0:bw]
        v = 1 - 0.55 * (((xx - bw / 2) / bw) ** 2 + ((yy - bh / 2) / bh) ** 2) * 2.2
        return np.clip(img * v[..., None], 0, 255).astype(np.uint8)


class Sprite:
    def __init__(self, rgba, glow, origin, rings):
        self.rgba, self.glow, self.origin, self.rings = rgba, glow, origin, rings   # origin: where (0,0) km sits
        self.h, self.w = rgba.shape[:2]


def blit(arr, rgba, x, y, alpha=1.0, add=False):
    """Alpha-blend an RGBA uint8 image onto arr with its top-left at (x, y)."""
    H, W = arr.shape[:2]
    h, w = rgba.shape[:2]
    x, y = int(round(x)), int(round(y))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0 or alpha <= 0.003:
        return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    a = src[..., 3:4] / 255 * alpha
    dst = arr[y0:y1, x0:x1].astype(np.float32)
    if add:
        out = dst + src[..., :3] * a
    else:
        out = dst * (1 - a) + src[..., :3] * a
    arr[y0:y1, x0:x1] = np.clip(out, 0, 255).astype(np.uint8)


def draw_sprite(arr, sp, cx, cy, k=1.0, alpha=1.0, glow=1.0, rot=0.0, sweep=None, outline=None):
    """Place a sprite with its country centre at (cx, cy), scaled by k and rotated (radians)."""
    rgba, gl, org = sp.rgba, sp.glow, sp.origin
    if abs(k - 1) > 0.005 or abs(rot) > 0.002:
        Mx = cv2.getRotationMatrix2D((float(org[0]), float(org[1])), math.degrees(rot), k)
        # output big enough for the scaled, rotated sprite
        corners = np.array([[0, 0, 1], [sp.w, 0, 1], [0, sp.h, 1], [sp.w, sp.h, 1]], np.float32) @ Mx.T
        mn, mx = corners.min(0), corners.max(0)
        Mx[:, 2] -= mn
        size = (int(mx[0] - mn[0]) + 1, int(mx[1] - mn[1]) + 1)
        rgba = cv2.warpAffine(rgba, Mx, size, flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        gl = cv2.warpAffine(gl, Mx, size, flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        org = Mx[:, :2] @ np.asarray(org, np.float32) + Mx[:, 2]
    x, y = cx - org[0], cy - org[1]
    if glow > 0:
        blit(arr, gl, x, y, alpha * glow)
    if sweep is not None:
        # a soft diagonal light band crossing the country
        h, w = rgba.shape[:2]
        pos = sweep * (w + h) * 1.4 - h * 0.7
        yy, xx = np.mgrid[0:h, 0:w]
        band = np.exp(-((xx + yy * 0.6 - pos) / (w * 0.09)) ** 2)
        lit = rgba.astype(np.float32)
        lit[..., :3] = np.clip(lit[..., :3] + band[..., None] * 90, 0, 255)
        rgba = lit.astype(np.uint8)
    blit(arr, rgba, x, y, alpha)
    if outline is not None:
        rings = [(r - sp.origin) * k for r in sp.rings]
        if abs(rot) > 0.002:
            c, s = math.cos(-rot), math.sin(-rot)
            rings = [np.stack([r[:, 0] * c - r[:, 1] * s, r[:, 0] * s + r[:, 1] * c], 1) for r in rings]
        pts = [np.round((r + [cx, cy]) * 16).astype(np.int32) for r in rings]
        cv2.polylines(arr, pts, True, outline, 3, cv2.LINE_AA, shift=4)
