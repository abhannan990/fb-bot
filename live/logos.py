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
    if name:
        return web_logo(name)
    return None


def web_logo(name):
    """Last try: Google Images (SerpApi, when SERPAPI_KEY is set) or Bing for '<team> logo'. Picks a clean,
    roughly square picture, transparent PNGs first. The result is kept in data/logos."""
    import html as H
    import json as J
    import re
    k = ("web", name)
    if k in _mem:
        return _mem[k]
    urls = []
    key = os.environ.get("SERPAPI_KEY")
    for q in (f"{name} cricket team logo transparent png", f"{name} logo png"):
        try:
            if key:
                j = requests.get("https://serpapi.com/search.json", timeout=40, params={
                    "engine": "google_images", "q": q, "api_key": key}).json()
                urls += [(r.get("original", ""), (r.get("title") or "") + " " + (r.get("link") or ""))
                         for r in j.get("images_results", [])[:30]]
            else:
                html = requests.get("https://www.bing.com/images/search", timeout=25, params={"q": q, "form": "IRFLTR"},
                                    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                                             "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}).text
                for raw in re.findall(r'\bm="(\{.*?\})"', html)[:30]:
                    try:
                        it = J.loads(H.unescape(raw))
                        urls.append((it.get("murl", ""), (it.get("t") or "") + " " + (it.get("purl") or "")))
                    except Exception:
                        pass
        except Exception as e:
            log(f"logo search failed for {name}: {e}")
    words = [w for w in re.sub(r"[^a-z0-9 ]", " ", name.lower()).split() if len(w) > 2]
    best, why = None, {}
    for u, title in dict.fromkeys(x for x in urls if x[0]):
        text = (u + " " + title).lower().replace("-", " ").replace("_", " ")
        if "logo" not in text or sum(w in text for w in words) < max(1, len(words) - 1):
            why["not named as this team's logo"] = why.get("not named as this team's logo", 0) + 1
            continue
        if re.search(r"shutterstock|alamy|gettyimages|istockphoto|dreamstime|123rf|depositphotos|vecteezy|freepik", u):
            continue
        try:
            r = requests.get(u, timeout=15, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                             "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"})
            r.raise_for_status()
            im = Image.open(io.BytesIO(r.content)).convert("RGBA")
        except Exception:
            why["download failed"] = why.get("download failed", 0) + 1
            continue
        w, h = im.size
        if min(w, h) < 120 or not 0.5 <= w / h <= 2.0:
            why["size or shape"] = why.get("size or shape", 0) + 1
            continue
        a = im.getchannel("A")
        transparent = a.getextrema()[0] < 20 and sum(1 for x in a.resize((64, 64)).getdata() if x < 20) > 400
        small = im.convert("RGB").resize((96, 96))
        flat = len(set(small.getdata())) < 2600   # few colours: artwork, not a photo
        named = all(x in u.lower() for x in words)
        sc = (3 if transparent else 0) + (2 if flat else 0) + (1 if named else 0)
        if best is None or sc > best[0]:
            best = (sc, im, u)
        if sc >= 5:
            break
    log(f"logo search for {name}: {len(urls)} results, skipped {why}, {'found one' if best else 'none usable'}")
    im = None
    if best:
        im = best[1]
        bb = im.getchannel("A").getbbox()
        if bb:
            im = im.crop(bb)
        im.thumbnail((600, 600))
        try:
            os.makedirs(DIR, exist_ok=True)
            im.save(os.path.join(DIR, hashlib.md5(best[2].encode()).hexdigest() + ".png"))
        except Exception:
            pass
        log(f"logo found on the web for {name}: {best[2]}")
    _mem[k] = im
    return im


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
