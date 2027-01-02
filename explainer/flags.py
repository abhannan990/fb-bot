"""Country flags from the flag-icons project (MIT licence), rasterised locally, with a waving-cloth effect."""
import math
import os
import urllib.request

import cv2
import numpy as np

from bot.util import log

URL = "https://raw.githubusercontent.com/lipis/flag-icons/main/flags/4x3/{}.svg"
CACHE = os.path.expanduser("~/.cache/explainer/flags")
_MEM = {}


def flag(iso2, width=360):
    """RGBA uint8 array (4:3), or None."""
    key = (iso2, width)
    if key in _MEM:
        return _MEM[key]
    out = None
    if iso2 and len(iso2) == 2:
        try:
            import cairosvg
            os.makedirs(CACHE, exist_ok=True)
            svg = os.path.join(CACHE, iso2 + ".svg")
            if not os.path.exists(svg):
                urllib.request.urlretrieve(URL.format(iso2), svg)
            png = cairosvg.svg2png(url=svg, output_width=width, output_height=width * 3 // 4)
            im = cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_UNCHANGED)
            if im.shape[2] == 3:
                im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
            out = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)
            # rounded corners
            h, w = out.shape[:2]
            m = np.zeros((h, w), np.uint8)
            r = max(4, w // 22)
            cv2.rectangle(m, (r, 0), (w - r, h), 255, -1)
            cv2.rectangle(m, (0, r), (w, h - r), 255, -1)
            for cx, cy in ((r, r), (w - r - 1, r), (r, h - r - 1), (w - r - 1, h - r - 1)):
                cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
            out[..., 3] = (out[..., 3].astype(np.uint16) * m // 255).astype(np.uint8)
        except Exception as e:
            log(f"Flag {iso2} not available ({str(e)[:60]})")
    _MEM[key] = out
    return out


def wave(img, t, amp=None, speed=3.2):
    """The flag rippling like cloth: columns move up and down, with light and shade on the folds."""
    h, w = img.shape[:2]
    amp = amp if amp is not None else h * 0.05
    pad = int(amp) + 2
    xs = np.arange(w, dtype=np.float32)
    ph = xs / w * 2 * math.pi * 1.3 - t * speed
    k = xs / w                           # pole side moves less
    dy = np.sin(ph) * amp * k
    shade = 1 + np.cos(ph) * 0.18 * k
    map_x = np.tile(xs, (h + 2 * pad, 1))
    map_y = (np.arange(h + 2 * pad, dtype=np.float32)[:, None] - pad - dy[None, :]).astype(np.float32)
    out = cv2.remap(img, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    f = out.astype(np.float32)
    f[..., :3] *= shade[None, :, None]
    return np.clip(f, 0, 255).astype(np.uint8)
