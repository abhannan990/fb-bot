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


def _wapi(**params):
    """Wikipedia API call; waits and tries again when Wikipedia says 'too many requests'."""
    import time
    params.setdefault("format", "json")
    for i in range(5):
        try:
            r = requests.get("https://en.wikipedia.org/w/api.php", timeout=15, headers=UA, params=params)
            if r.status_code == 429 or not r.text.lstrip().startswith("{"):
                raise ValueError(f"busy ({r.status_code})")
            return r.json()
        except Exception:
            if i == 4:
                raise
            time.sleep(2 * 2 ** i)


def wiki_logo_url(name):
    """The logo from the team's / tournament's Wikipedia article.
    Team logos are usually non-free files, which the 'page image' API leaves out, so we look through the
    article's files for one with 'logo' in its name first."""
    try:
        j = _wapi(action="query", generator="search", gsrsearch=f"{name} cricket", gsrlimit=4,
                  prop="pageimages", piprop="original")
        pages = sorted((j.get("query", {}).get("pages") or {}).values(), key=lambda p: p.get("index", 99))
        words = [w.lower() for w in name.replace("(", " ").replace(")", " ").split() if len(w) > 2]
        good = [p for p in pages if sum(w in p["title"].lower() for w in words) >= max(1, len(words) - 1)]
        for p in good[:2]:
            files = _wapi(action="query", titles=p["title"], prop="images", imlimit=50)
            imgs = [i["title"] for pg in (files.get("query", {}).get("pages") or {}).values() for i in pg.get("images", [])]
            logos = [f for f in imgs if "logo" in f.lower() and not f.lower().startswith(("file:commons", "file:wikiquote"))]
            # the file must name this team (not a combined 'X vs Y' image)
            logos = [f for f in logos if sum(w in f.lower().replace("_", " ") for w in words) >= max(1, len(words) - 1)]
            logos.sort(key=lambda f: -sum(w in f.lower() for w in words))
            for f in logos[:3]:
                ii = _wapi(action="query", titles=f, prop="imageinfo", iiprop="url", iiurlwidth=400)
                for pg in (ii.get("query", {}).get("pages") or {}).values():
                    info = (pg.get("imageinfo") or [{}])[0]
                    u = info.get("thumburl") or info.get("url")
                    if u:
                        log(f"wiki logo for {name}: {f}")
                        return u
        for p in good:   # the article's main image, only when it is clearly a logo (not a stadium photo)
            src = (p.get("original") or {}).get("source", "")
            if "logo" in src.lower() or src.lower().endswith(".svg"):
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
            im.thumbnail((600, 600))
    except Exception as e:
        log(f"logo failed for {name or url}: {e}")
    _mem[key] = im
    return im
