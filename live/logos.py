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


UA = {"User-Agent": "AlfhaLiveBot/1.0 (cricket live score stream)"}


def wiki_logo_url(name):
    """The main image of the team's / tournament's Wikipedia article (usually its logo)."""
    try:
        j = requests.get("https://en.wikipedia.org/w/api.php", timeout=15, headers=UA, params={
            "action": "query", "format": "json", "generator": "search", "gsrsearch": f"{name} cricket",
            "gsrlimit": 3, "prop": "pageimages", "piprop": "original"}).json()
        pages = sorted((j.get("query", {}).get("pages") or {}).values(), key=lambda p: p.get("index", 99))
        words = [w.lower() for w in name.split() if len(w) > 2]
        for p in pages:
            if p.get("original") and sum(w in p["title"].lower() for w in words) >= max(1, len(words) - 1):
                src = p["original"]["source"]
                if src.lower().endswith(".svg"):  # ask for a PNG rendering
                    fn = src.rsplit("/", 1)[-1]
                    src = f"https://commons.wikimedia.org/wiki/Special:FilePath/{fn}?width=400"
                return src
    except Exception as e:
        log(f"wiki logo search failed for {name}: {e}")
    return None


def get(url, name=""):
    """RGBA logo image or None. Your own file assets/logos/<team-name>.png wins, then the score feed's logo,
    then the logo from the Wikipedia article."""
    for u in (None, url, "wiki"):
        im = _get(u, name)
        if im is not None:
            return im
    return None


def _get(url, name=""):
    own = os.path.join(OWN, _slug(name) + ".png")
    if url is None:
        key = own if name and os.path.exists(own) else None
    elif url == "wiki":
        key = wiki_logo_url(name) if name else None
        url = key
    else:
        key = url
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
                r = requests.get(url, timeout=15, headers=UA)
                r.raise_for_status()
                Image.open(io.BytesIO(r.content)).convert("RGBA").save(path)
            im = Image.open(path).convert("RGBA")
            log(f"logo ready: {name}")
            bb = im.getchannel("A").getbbox()
            if bb:
                im = im.crop(bb)
    except Exception as e:
        log(f"logo failed for {name or url}: {e}")
    _mem[key] = im
    return im
