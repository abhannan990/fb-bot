"""Country shapes from Natural Earth (public domain), drawn at true size.

Each country is projected with a Lambert azimuthal equal-area projection centred on itself, so shapes and sizes in
kilometres are true wherever the country is on the globe (no Mercator stretching). Far-away overseas parts (French
Guiana for France, etc.) are left out so the shape is the one people recognise.
"""
import json
import math
import os
import urllib.request

import numpy as np

from bot.util import log

URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson"
CACHE = os.path.expanduser("~/.cache/explainer/ne50.geojson")
R = 6371.0088
_DATA = None


def load():
    global _DATA
    if _DATA is None:
        if not os.path.exists(CACHE):
            os.makedirs(os.path.dirname(CACHE), exist_ok=True)
            log("Downloading Natural Earth countries")
            urllib.request.urlretrieve(URL, CACHE + ".part")
            os.replace(CACHE + ".part", CACHE)
        with open(CACHE, encoding="utf-8") as f:
            _DATA = json.load(f)["features"]
    return _DATA


ALIASES = {"UK": "GBR", "BRITAIN": "GBR", "ENGLAND": "GBR", "USA": "USA", "US": "USA", "AMERICA": "USA",
           "UAE": "ARE", "RUSSIA": "RUS", "KOREA": "KOR", "SOUTH KOREA": "KOR", "NORTH KOREA": "PRK"}


def find(name):
    q = ALIASES.get(name.strip().upper(), name.strip().upper())
    for f in load():
        p = f["properties"]
        if q in (p.get("ADM0_A3"), p.get("ISO_A3"), str(p.get("NAME", "")).upper(), str(p.get("NAME_LONG", "")).upper(),
                 str(p.get("ADMIN", "")).upper()):
            return f
    raise SystemExit(f"Country not found: {name}")


def _outer_rings(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    return [np.asarray(p[0], dtype=float) for p in polys]


def laea(lon, lat, lon0, lat0):
    """Lambert azimuthal equal-area, km, x east, y north."""
    l, p, l0, p0 = map(np.radians, (lon, lat, lon0, lat0))
    k = np.sqrt(2 / (1 + np.sin(p0) * np.sin(p) + np.cos(p0) * np.cos(p) * np.cos(l - l0)))
    x = R * k * np.cos(p) * np.sin(l - l0)
    y = R * k * (np.cos(p0) * np.sin(p) - np.sin(p0) * np.cos(p) * np.cos(l - l0))
    return np.stack([x, y], axis=1)


def _area(xy):
    x, y = xy[:, 0], xy[:, 1]
    return 0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def _centroid(xy):
    x, y = xy[:, 0], xy[:, 1]
    c = x * np.roll(y, -1) - np.roll(x, -1) * y
    a = c.sum() / 2 or 1e-9
    return np.array([((x + np.roll(x, -1)) * c).sum() / (6 * a), ((y + np.roll(y, -1)) * c).sum() / (6 * a)])


class Shape:
    """A country at true size: rings in km around its own centre of mass."""

    def __init__(self, feature, max_km=1600):
        rings = _outer_rings(feature["geometry"])
        mi = max(range(len(rings)), key=lambda i: abs(_area(rings[i])))
        lon0, lat0 = rings[mi][:, 0].mean(), rings[mi][:, 1].mean()
        proj = [laea(r[:, 0], r[:, 1], lon0, lat0) for r in rings]
        mainp = proj[mi]
        mc = _centroid(mainp)
        keep = [p for p in proj if np.min(np.hypot(*(p - mc).T)) < max_km or abs(_area(p)) > abs(_area(mainp)) * 0.3]
        self.rings_ll = [r for r, p in zip(rings, proj) if any(p is k for k in keep)]
        self.area_km2 = float(sum(abs(_area(p)) for p in keep))
        cx = sum(_centroid(p) * abs(_area(p)) for p in keep) / self.area_km2
        self.rings = [p - cx for p in keep]
        self.center_ll = (float(lon0), float(lat0))
        self.lon0, self.lat0, self.offset = float(lon0), float(lat0), cx
        self.iso2 = (feature["properties"].get("ISO_A2_EH") or feature["properties"].get("ISO_A2") or "").lower()
        allp = np.vstack(self.rings)
        self.min, self.max = allp.min(0), allp.max(0)
        self.size = self.max - self.min   # km wide, km tall

    def px(self, scale, cx, cy, rot=0.0):
        """Rings in screen pixels: centre at (cx, cy), `scale` px per km, y flipped, optional rotation (radians)."""
        c, s = math.cos(rot), math.sin(rot)
        out = []
        for r in self.rings:
            x = r[:, 0] * c - r[:, 1] * s
            y = r[:, 0] * s + r[:, 1] * c
            out.append(np.stack([cx + x * scale, cy - y * scale], axis=1))
        return out


def laea_inv(x, y, lon0, lat0):
    """Inverse of laea(): km -> lon, lat (degrees)."""
    p0 = math.radians(lat0)
    rho = np.hypot(x, y)
    rho = np.where(rho < 1e-9, 1e-9, rho)
    c = 2 * np.arcsin(np.clip(rho / (2 * R), -1, 1))
    lat = np.arcsin(np.clip(np.cos(c) * math.sin(p0) + y * np.sin(c) * math.cos(p0) / rho, -1, 1))
    lon = math.radians(lon0) + np.arctan2(x * np.sin(c), rho * math.cos(p0) * np.cos(c) - y * math.sin(p0) * np.sin(c))
    return np.degrees(lon), np.degrees(lat)


def distance_km(a, b):
    (l1, p1), (l2, p2) = (map(math.radians, a), map(math.radians, b))
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))
