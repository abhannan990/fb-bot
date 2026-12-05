"""Team and tournament logos from the score feed, downloaded once and kept on disk."""
import hashlib
import io
import os

import requests
from PIL import Image

from bot.util import log

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "logos")
OWN = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "logos")
_mem = {}


def _slug(s):
    return "".join(c if c.isalnum() else "-" for c in (s or "").lower()).strip("-")


def get(url, name=""):
    """RGBA logo image or None. Your own file assets/logos/<team-name>.png always wins."""
    own = os.path.join(OWN, _slug(name) + ".png")
    key = own if name and os.path.exists(own) else url
    if not key:
        return None
    if key in _mem:
        return _mem[key]
    im = None
    try:
        if key == own:
            im = Image.open(own).convert("RGBA")
        else:
            os.makedirs(DIR, exist_ok=True)
            path = os.path.join(DIR, hashlib.md5(url.encode()).hexdigest() + ".png")
            if not os.path.exists(path):
                r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
                r.raise_for_status()
                Image.open(io.BytesIO(r.content)).convert("RGBA").save(path)
            im = Image.open(path).convert("RGBA")
            bb = im.getchannel("A").getbbox()
            if bb:
                im = im.crop(bb)
    except Exception as e:
        log(f"logo failed for {name or url}: {e}")
    _mem[key] = im
    return im
