"""Finds REAL photos that are free to use, with the right credit line.

Order of sources:
  1. Wikimedia Commons / Wikipedia photos of the players or teams in the story (CC BY, CC BY-SA, CC0, public domain)
  2. Pexels and Pixabay (free licence, need a free API key each, optional)
  3. Openverse (millions of Creative Commons photos, no key)
  4. AI-made background (only if no real photo was found)
Press/agency photos (Getty, AP, Reuters...) are never used, because they are copyrighted.
"""
import html
import io
import os
import random
import re
import time

import requests
from urllib.parse import urlparse
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

from .util import log

UA = f"SportsPageBot/1.0 (https://github.com/{os.environ.get('GITHUB_REPOSITORY', 'sports-page-bot')})"
OK_LICENSE = re.compile(r"^(cc[ -]by(-sa)?[ -]?[\d.]*|cc0|public domain|pd\b|pdm|by|by-sa|godl)", re.I)
BAD = re.compile(r"\b(nc|nd|non-?commercial|no-?deriv|fair use|non-free|logo|crest|badge|emblem|kit|map|flag|signature|"
                 r"chart|diagram|programme|program|ticket|scan|document|poster|stamp|plaque|statue|card|cover|book|"
                 r"magazine|newspaper|autograph|shirt|jersey|military|air force|army|navy|volunteer|charity|"
                 r"hospital|school|building|exterior|construction|grave|memorial|museum|mural|sign|gala|met gala|red carpet|premiere|fashion|vogue|wedding|concert|festival|oscars?|grammys?|emmys?|golden globes?|fundraiser|dinner|party|white house|senate|congress|campaign|rally|cosplay)s?\b", re.I)
TEAM_WORDS = re.compile(r"\b(club|team|franchise|f\.c\.|fc|national .* team|association football|organisation|organization)\b", re.I)


class Photo:
    def __init__(self, img, credit, source):
        self.img, self.credit, self.source = img, credit, source

    def __repr__(self):
        return f"<Photo {self.img.size} {self.credit}>"


def _get(url, **kw):
    kw.setdefault("timeout", 25)
    kw.setdefault("headers", {"User-Agent": UA})
    r = requests.get(url, **kw)
    r.raise_for_status()
    return r


def _load(url, min_side=700):
    img = Image.open(io.BytesIO(_get(url, timeout=60).content))
    img = ImageOps.exif_transpose(img).convert("RGB")
    if min(img.size) < min_side:
        raise ValueError("photo too small")
    sat = img.convert("HSV").resize((64, 64)).getchannel("S")
    if sum(sat.getdata()) / 4096 < 25:
        raise ValueError("black-and-white photo")
    return img


def _short(text, n=38):
    text = re.sub(r"<[^>]+>", "", html.unescape(text or "")).strip()
    text = re.sub(r"\s+", " ", text)
    if text.startswith("http"):  # artist given only as a web link
        m = re.search(r"flickr\.com/(?:photos|people)/([^/]+)", text)
        text = f"{m[1]} (Flickr)" if m and "@" not in m[1] else ("Flickr user" if "flickr" in text else "Unknown")
    return text if len(text) <= n else text[: n - 1] + "…"


# ---------- 1. Wikimedia ----------

COMMONS = "https://commons.wikimedia.org/w/api.php"


def _commons_info(titles):
    """Licence + url for Commons files. Only free licences pass."""
    if not titles:
        return []
    j = _get(COMMONS, params={
        "action": "query", "format": "json", "titles": "|".join(titles[:20]), "prop": "imageinfo",
        "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 1600}).json()
    out = []
    for page in (j.get("query", {}).get("pages") or {}).values():
        info = (page.get("imageinfo") or [None])[0]
        if not info or info.get("mime") not in ("image/jpeg", "image/png", "image/webp"):
            continue
        meta = info.get("extmetadata", {})
        lic = (meta.get("LicenseShortName", {}) or {}).get("value", "")
        desc = (meta.get("ImageDescription", {}) or {}).get("value", "") + page.get("title", "")
        if (not OK_LICENSE.match(lic.strip()) or BAD.search(lic) or BAD.search(page.get("title", ""))
                or BAD.search(re.sub(r"<[^>]+>", " ", desc)[:300])):
            continue
        if min(info.get("width", 0), info.get("height", 0)) < 700:
            continue
        artist = _short((meta.get("Artist", {}) or {}).get("value", "") or "Unknown", 30)
        when = ((meta.get("DateTimeOriginal", {}) or {}).get("value", "") + " " +
                (meta.get("DateTime", {}) or {}).get("value", ""))
        years = re.findall(r"(?:19|20)\d\d", when)
        out.append({"url": info.get("thumburl") or info["url"], "credit": f"{artist} / {lic} / Wikimedia Commons",
                    "title": page["title"], "desc": desc, "year": int(years[0]) if years else 0,
                    "landscape": info.get("width", 0) >= info.get("height", 0)})
    order = {t: i for i, t in enumerate(titles)}
    # newest photos first (players look like they do today, current kit); then search order
    return sorted(out, key=lambda x: (-x["year"], order.get(x["title"], 99)))


def _wiki_page(name, hint=""):
    """Find the right Wikipedia page ('Haaland' -> 'Erling Haaland') and whether it is a team, not a person."""
    j = _get("https://en.wikipedia.org/w/api.php", params={
        "action": "query", "format": "json", "generator": "search", "gsrsearch": f"{name} {hint}".strip(),
        "gsrlimit": 1, "prop": "description"}).json()
    pages = list((j.get("query", {}).get("pages") or {}).values())
    if not pages:
        return name, False
    return pages[0]["title"], bool(TEAM_WORDS.search(pages[0].get("description", "") or ""))


def wikimedia_people(name, limit=3, hint=""):
    """Photos of a player: their Wikipedia main photo first, then other recent Commons photos."""
    files, lead = [], None
    try:
        title, is_team = _wiki_page(name, hint)
        if title != name:
            log(f"Wikipedia: '{name}' -> '{title}'")
        if is_team:  # team searches return programmes, buildings, crests... use player/match photos instead
            log(f"'{title}' is a team - skipping team photo search")
            return []
        name = re.sub(r"\s*\(.*?\)", "", title)
        j = _get("https://en.wikipedia.org/w/api.php", params={
            "action": "query", "format": "json", "titles": title, "redirects": 1,
            "prop": "pageimages", "piprop": "name"}).json()
        for p in (j.get("query", {}).get("pages") or {}).values():
            if p.get("pageimage"):
                lead = "File:" + p["pageimage"].replace("_", " ")
                files.append(lead)
    except Exception as e:
        log(f"Wikipedia lookup failed for {name}: {e}")
    try:
        j = _get(COMMONS, params={"action": "query", "format": "json", "list": "search", "srnamespace": 6,
                                  "srsearch": f'"{name}" filetype:bitmap', "srlimit": 20}).json()
        files += [r["title"] for r in j.get("query", {}).get("search", []) if r["title"] not in files]
    except Exception as e:
        log(f"Commons search failed for {name}: {e}")
    tokens = [t for t in re.sub(r"[^\w\s-]", " ", name.lower()).split() if len(t) > 1]
    min_year = time.gmtime().tm_year - 8
    found = []
    for f in _commons_info(files):
        text = (f["title"] + " " + re.sub(r"<[^>]+>", " ", f["desc"])).lower()
        if f["title"] != lead:
            if not all(t in text for t in tokens):
                continue  # full name must match (avoids an old hockey player with the same surname)
            if f["year"] < min_year:
                continue  # only recent photos: current team, current kit
        try:
            found.append(Photo(_load(f["url"]), f["credit"], "wikimedia"))
        except Exception:
            continue
        if len(found) >= limit:
            break
    return found


def wikimedia_event(query, keys, limit=2):
    """Photos of the actual match/event, if someone uploaded free ones (e.g. 'Arsenal Chelsea 2025')."""
    if not query:
        return []
    j = _get(COMMONS, params={"action": "query", "format": "json", "list": "search", "srnamespace": 6,
                              "srsearch": f"{query} filetype:bitmap", "srlimit": 20}).json()
    files = [r["title"] for r in j.get("query", {}).get("search", [])]
    keys = [k.lower() for k in keys if len(k) > 2]
    found = []
    for f in _commons_info(files):
        if keys and not any(k in (f["title"] + f["desc"]).lower() for k in keys):
            continue
        if "cricket" not in (f["title"] + f["desc"]).lower():
            continue  # never a football / other-sport photo
        if f["year"] < time.gmtime().tm_year - 1:  # only recent photos count as "this event"
            continue
        try:
            found.append(Photo(_load(f["url"]), f["credit"], "wikimedia-event"))
        except Exception:
            continue
        if len(found) >= limit:
            break
    return found


def wikimedia_generic(query, limit=2):
    """Any good free photo for the topic (e.g. 'cricket match stadium'), picked at random so posts don't repeat."""
    j = _get(COMMONS, params={"action": "query", "format": "json", "list": "search", "srnamespace": 6,
                              "srsearch": f"{query} filetype:bitmap", "srlimit": 40,
                              "sroffset": random.choice([0, 0, 40, 80])}).json()
    files = [r["title"] for r in j.get("query", {}).get("search", [])]
    random.shuffle(files)
    found = []
    for f in _commons_info(files[:20]):
        words = query.lower().split()[:1]  # e.g. "cricket": the photo must really be about it
        if not all(w in (f["title"] + f["desc"]).lower() for w in words):
            continue
        try:
            found.append(Photo(_load(f["url"]), f["credit"], "wikimedia-general"))
        except Exception:
            continue
        if len(found) >= limit:
            break
    return found


# ---------- 0. the news article's own photo ----------

def article_photos(urls, limit=1):
    """The photo the news site itself used (og:image): usually a fresh, professional action shot."""
    from .news import page_image, resolve_url
    out, tried = [], 0
    for url in urls:
        if len(out) >= limit or tried >= 4:
            break
        tried += 1
        real = resolve_url(url)
        if "news.google.com" in real:
            continue
        img_url = page_image(real)
        if not img_url:
            continue
        try:
            img = _load(img_url, min_side=450)
        except Exception:
            continue
        site = urlparse(real).netloc.replace("www.", "")
        out.append(Photo(img, f"Photo: {site}", "article"))
    return out


BAD_HOSTS = re.compile(r"gettyimages|shutterstock|alamy|istockphoto|dreamstime|123rf|depositphotos|pinterest|"
                       r"pinimg|facebook|fbcdn|instagram|tiktok|youtube|ytimg|wallpaper|clipart|vectorstock|"
                       r"freepik|logo|icon|\.svg|\.gif", re.I)


def bing_images(query, limit=2, keys=()):
    """Web image search (Bing Images, large photos only), like picking a photo from Google Images."""
    import json as _json
    r = requests.get("https://www.bing.com/images/search", timeout=20,
                     params={"q": query, "qft": "+filterui:imagesize-large+filterui:photo-photo", "form": "IRFLTR"},
                     headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, "
                              "like Gecko) Chrome/124 Safari/537.36", "Accept-Language": "en-US,en;q=0.9"})
    out, keys = [], [k.lower() for k in keys if len(k) > 2]
    for m in re.finditer(r'class="iusc"[^>]*?\sm="([^"]+)"', r.text):
        try:
            j = _json.loads(html.unescape(m[1]))
        except Exception:
            continue
        url, title = j.get("murl", ""), j.get("t", "") + " " + j.get("purl", "")
        if not url or BAD_HOSTS.search(url):
            continue
        if keys and not any(k in (title + url).lower() for k in keys):
            continue  # must really be about this player / team
        try:
            img = _load(url, min_side=650)
        except Exception:
            continue
        out.append(Photo(img, urlparse(j.get("purl", url)).netloc.replace("www.", ""), "web"))
        if len(out) >= limit:
            break
    return out


def _good(p):
    return max(p.img.size) >= 1000 and min(p.img.size) >= 600


JUDGE_PROMPT = """You choose the background photo for a cricket news post on Facebook.
HEADLINE: {title}
MAIN PEOPLE: {people}

There are {n} candidate photos, in order (photo 1, photo 2, ...).
For EACH photo give:
- score 0-10: how good it is as THE photo for this exact story. 10 = sharp, real photo where the main
  person's face is clearly visible (or the exact match / event), looks like a professional news photo.
  Give 0-2 if: it is a screenshot (video player, browser bar, phone UI, tweet), a collage, has big text /
  graphics / watermarks, shows the wrong person or another sport, is blurry, or the person is tiny or cut off.
- shows: which MAIN PEOPLE are clearly visible (exact names from the list, [] if none).
Also say needs_both = true if the story is equally about TWO of the main people (e.g. a wedding of A attended
by B, A replaces B, A vs B) so the post should show both faces.

Return ONLY JSON: {{"photos": [{{"score": 7, "shows": ["Name"]}}, ...], "needs_both": false}}"""


def _judge(cfg, cands, title, people):
    """Ask the AI (it can see images) which candidate photo really fits the story."""
    from .writer import _ask_gemini, _parse
    thumbs = []
    for p in cands:
        t = p.img.copy()
        t.thumbnail((640, 640))
        thumbs.append(t)
    prompt = JUDGE_PROMPT.format(title=title, people=", ".join(people) or "(not given)", n=len(cands))
    data = _parse(_ask_gemini(cfg, [prompt] + thumbs, first="gemini-flash-lite-latest"))  # own free quota
    rows = data.get("photos") or []
    out = []
    for i, p in enumerate(cands):
        r = rows[i] if i < len(rows) and isinstance(rows[i], dict) else {}
        out.append((float(r.get("score", 0) or 0), [x for x in (r.get("shows") or []) if isinstance(x, str)], p))
    return out, bool(data.get("needs_both"))


def _split(a, b, W=1080, H=1350):
    """Two people side by side (each half cropped on the face), thin dark line between."""
    from PIL import ImageDraw
    left, right = smart_crop(a.img, W // 2, H), smart_crop(b.img, W - W // 2, H)
    img = Image.new("RGB", (W, H))
    img.paste(left, (0, 0))
    img.paste(right, (W // 2, 0))
    ImageDraw.Draw(img).rectangle((W // 2 - 3, 0, W // 2 + 3, H), fill=(10, 10, 10))
    return Photo(img, f"{a.credit} · {b.credit}", "split")


def news_photos(data, people, keys, want=1, cfg=None):
    """Collect candidate photos (news site's own, web image search for each person / the event),
    then let the AI look at them and pick the one that really fits. Two-person stories get a split photo."""
    cands = []
    for url in (data.get("feed_images") or [])[:2]:
        try:
            cands.append(Photo(_load(url, min_side=500), urlparse(url).netloc, "feed"))
            break
        except Exception:
            continue
    if data.get("article_urls"):
        try:
            cands += article_photos(data["article_urls"], limit=1)
        except Exception as e:
            log(f"Article photo failed: {e}")
    searches = []
    for person in people[:2]:
        if not TEAM_WORDS.search(person):
            searches.append((f"{person} cricketer", [w for w in person.split() if len(w) > 2][-1:], 2))
    if data.get("photo_search"):
        searches.append((data["photo_search"], [k for k in keys if k[:1].isupper()][-2:], 2))
    elif people:
        searches.append((f"{people[0]} cricket", [k for k in keys if k[:1].isupper()][-2:], 1))
    for q, k, n in searches[:3]:
        try:
            got = bing_images(q, limit=n, keys=k)
            log(f"Web image search: {len(got)} for '{q}'")
            cands += got
        except Exception as e:
            log(f"Web image search failed: {e}")
    if not cands:
        return []
    if cfg is not None and len(cands) > 1:
        try:
            scored, needs_both = _judge(cfg, cands, data.get("title_hint") or data.get("image_headline", ""), people)
            log("Photo judge: " + ", ".join(f"{p.source}={sc:.0f}{'/' + '+'.join(w) if w else ''}"
                                            for sc, w, p in scored))
            scored.sort(key=lambda x: -x[0])
            ok = [x for x in scored if x[0] >= 6]
            if needs_both and len(people) >= 2 and want == 1:
                both = [x for x in ok if len(set(x[1]) & set(people[:2])) >= 2]
                if not both:
                    a = next((x for x in ok if people[0] in x[1]), None)
                    b = next((x for x in ok if people[1] in x[1] and x is not a), None)
                    if a and b:
                        log(f"Split photo: {people[0]} + {people[1]}")
                        return [_split(a[2], b[2])]
            if ok:
                return [x[2] for x in ok][:want]
            log("Photo judge: no candidate fits well, trying other sources")
            return []
        except Exception as e:
            log(f"Photo judge unavailable ({str(e)[:80]}), using the usual order")
    good = [p for p in cands if _good(p)]
    return (good or cands)[:want]


# ---------- 2. Pexels / Pixabay (optional keys) ----------

def pexels(query, limit=3):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return []
    j = _get("https://api.pexels.com/v1/search", headers={"Authorization": key, "User-Agent": UA},
             params={"query": query, "per_page": 15}).json()
    out = []
    for p in j.get("photos", [])[:limit * 2]:
        try:
            out.append(Photo(_load(p["src"]["large2x"]), f"{_short(p['photographer'], 28)} / Pexels", "pexels"))
        except Exception:
            continue
        if len(out) >= limit:
            break
    return out


def pixabay(query, limit=3):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return []
    j = _get("https://pixabay.com/api/", params={"key": key, "q": query[:100], "image_type": "photo",
                                                "safesearch": "true", "per_page": 15}).json()
    out = []
    for p in j.get("hits", [])[:limit * 2]:
        try:
            out.append(Photo(_load(p["largeImageURL"]), f"{_short(p['user'], 28)} / Pixabay", "pixabay"))
        except Exception:
            continue
        if len(out) >= limit:
            break
    return out


# ---------- 3. Openverse (no key) ----------

def openverse(query, limit=3):
    j = _get("https://api.openverse.org/v1/images/", params={
        "q": query, "license_type": "commercial,modification", "page_size": 20, "mature": "false"}).json()
    out = []
    for r in j.get("results", []):
        if BAD.search(r.get("title") or "") or (r.get("width") or 0) < 900:
            continue
        lic = f"CC {r.get('license', '').upper()} {r.get('license_version') or ''}".strip()
        if r.get("license") in ("cc0", "pdm"):
            lic = "CC0" if r["license"] == "cc0" else "Public domain"
        try:
            out.append(Photo(_load(r["url"]), f"{_short(r.get('creator') or 'Unknown', 26)} / {lic} / {(r.get('source') or 'Openverse').title()}", "openverse"))
        except Exception:
            continue
        if len(out) >= limit:
            break
    return out


# ---------- put it together ----------

def find_photos(data, want=4, cfg=None):
    """Return up to `want` real photos: the actual match first, then the main player, other people, then stock."""
    people = [p for p in (data.get("people") or []) if p][:3]
    if not people and data.get("title_hint"):  # AI gave no names: take them from the headline ("Mooney hits...")
        t = data["title_hint"]
        t = t.split()[0].title() if t.isupper() else t  # "MOONEY HITS HER FIFTH CENTURY" -> "Mooney"
        names = re.findall(r"\b[A-Z][a-z]+(?:[ -][A-Z][a-z]+)*\b", t)
        stop = {"The", "A", "An", "In", "On", "At", "After", "Breaking", "Watch", "Test", "Day", "Final", "Record"}
        people = [n for n in names if n not in stop][:2]
    keys = [w for p in people for w in p.replace(".", " ").split() if w.lower() not in ("f", "c", "fc", "national", "team")]
    photos = []
    # 1-3: the news photo itself (feed / article page), then a web image search for this exact story / player
    best = news_photos(data, people, keys, want, cfg)
    photos += best
    if len(photos) >= want:
        return photos[:want]
    try:
        got = wikimedia_event(data.get("event_photo_search"), keys, limit=1 if want == 1 else 2)
        log(f"Wikimedia event photos: {len(got)} for '{data.get('event_photo_search')}'")
        photos += got
    except Exception as e:
        log(f"Wikimedia event search failed: {e}")
    if people and len(photos) < want:
        try:
            got = wikimedia_people(people[0], limit=1 if want == 1 else 2, hint=data.get("sport_hint", ""))
            log(f"Wikimedia: {len(got)} photo(s) of {people[0]}")
            photos += got
        except Exception as e:
            log(f"Wikimedia failed for {people[0]}: {e}")
    for name in people[1:]:
        if len(photos) >= want:
            break
        try:
            got = wikimedia_people(name, limit=2 if len(data.get("people") or []) > 1 else 3,
                                   hint=data.get("sport_hint", ""))
            log(f"Wikimedia: {len(got)} photo(s) of {name}")
            photos += got
        except Exception as e:
            log(f"Wikimedia failed for {name}: {e}")
    # general stock photos only when we found NOTHING about this story (better to reuse a relevant photo)
    query = data.get("photo_keywords") or "sports stadium"
    for fn in (pexels, pixabay):  # (Openverse photos were too random for news, so it is not used)
        if photos:
            break
        try:
            got = fn(query, limit=min(want, 2))
            log(f"{fn.__name__}: {len(got)} photo(s) for '{query}'")
            photos += got
        except Exception as e:
            log(f"{fn.__name__} failed: {e}")
    # last resort: a free photo of a ground / match in this sport from Wikimedia Commons (never a blank card)
    if not photos:
        try:
            got = wikimedia_generic(data.get("generic_photo_search") or query, limit=min(want, 2))
            log(f"Wikimedia general: {len(got)} photo(s) for '{data.get('generic_photo_search') or query}'")
            photos += got
        except Exception as e:
            log(f"Wikimedia general search failed: {e}")
    unique, keys_seen = [], set()
    for p in photos:
        k = (p.credit, p.img.size)
        if k not in keys_seen:
            keys_seen.add(k)
            unique.append(p)
    return unique[:want]


# ---------- editing helpers ----------

def grade(img, warm=True):
    """Punchy 'sports page' look: bright, more contrast and colour, a little sharper."""
    lum = sum(img.convert("L").resize((64, 64)).getdata()) / 4096
    if lum < 105:  # dark photo: lift it so the post looks bright on the feed
        img = ImageOps.autocontrast(img, cutoff=1)
        img = ImageEnhance.Brightness(img).enhance(min(1.35, 115 / max(lum, 40)))
    img = ImageEnhance.Contrast(img).enhance(1.12)
    img = ImageEnhance.Color(img).enhance(1.25)
    img = ImageEnhance.Brightness(img).enhance(1.05)
    return img.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))


def _face_center(img):
    """Centre of the biggest face (x, y as 0-1), or None. Needs opencv; without it the crop is centred."""
    try:
        import cv2
        import numpy as np
    except Exception:
        return None
    small = img.copy()
    small.thumbnail((900, 900))
    found = []
    try:
        gray = cv2.cvtColor(np.array(small), cv2.COLOR_RGB2GRAY)
        for name in ("haarcascade_frontalface_default.xml", "haarcascade_profileface.xml"):
            cas = cv2.CascadeClassifier(cv2.data.haarcascades + name)
            found += list(cas.detectMultiScale(gray, 1.1, 6, minSize=(small.width // 30, small.width // 30)))
            if found:
                break
    except Exception:
        return None
    if not found:  # no face visible (side-on / helmet): look for a whole person instead
        try:
            hog = cv2.HOGDescriptor()
            hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
            rects, _ = hog.detectMultiScale(np.array(small), winStride=(8, 8))
            if len(rects):
                x, y, fw, fh = max(rects, key=lambda f: f[2] * f[3])
                return (x + fw / 2) / small.width, (y + fh * 0.18) / small.height
        except Exception:
            pass
        return None
    x, y, fw, fh = max(found, key=lambda f: f[2] * f[3])
    return (x + fw / 2) / small.width, (y + fh / 2) / small.height


def smart_crop(img, w, h, focus_y=0.3):
    """Fill w x h. Keeps the player's face in the picture (face detection), else the top-centre part."""
    s = max(w / img.width, h / img.height)
    img = img.resize((max(w, int(img.width * s + 0.5)), max(h, int(img.height * s + 0.5))), Image.LANCZOS)
    face = _face_center(img)
    if face:
        x = int(min(max(face[0] * img.width - w / 2, 0), img.width - w))
        y = int(min(max(face[1] * img.height - h * 0.3, 0), img.height - h))  # face in the upper third
    else:
        x = (img.width - w) // 2
        y = int((img.height - h) * focus_y)
    return img.crop((x, y, x + w, y + h))
