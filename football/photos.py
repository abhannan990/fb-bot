"""Free player photos for the football screen: the player's own photo on Wikidata / Wikimedia Commons (free licences),
found by name and checked to be a footballer. Cropped round the face (head and shoulders). Cached on disk.
No photo found: the card shows the club badge instead (never a random or wrong photo)."""
import io
import os
import re
import threading
import time

import requests
from PIL import Image

from bot.util import log

UA = {"User-Agent": f"AHFootballLive/1.0 (https://github.com/{os.environ.get('GITHUB_REPOSITORY', 'abhannan990/fb-bot')})",
      "Accept": "application/json"}
WD = "https://www.wikidata.org/w/api.php"
FOOTBALLER = {"Q937857"}            # association football player
DIR = os.path.expanduser("~/.cache/football/photos")
_MEM = {}
_LOCK = threading.Lock()
_BUSY = set()
_FAILS = [0]


def _slug(name):
    return re.sub(r"[^a-z0-9]+", "-", (name or "").lower()).strip("-")


def _wikidata_image(name):
    r = requests.get(WD, params={"action": "wbsearchentities", "search": name, "language": "en", "type": "item",
                                 "limit": 6, "format": "json"}, headers=UA, timeout=15)
    if r.status_code != 200 or "json" not in r.headers.get("content-type", ""):
        raise RuntimeError(f"Wikidata answered {r.status_code}: {r.text[:120]!r}")
    ids = [x["id"] for x in r.json().get("search", [])]
    if not ids:
        return None
    r = requests.get(WD, params={"action": "wbgetentities", "ids": "|".join(ids), "props": "claims",
                                 "format": "json"}, headers=UA, timeout=15)
    ents = r.json().get("entities", {})
    for i in ids:
        cl = (ents.get(i) or {}).get("claims") or {}
        occ = {((c.get("mainsnak") or {}).get("datavalue") or {}).get("value", {}).get("id") for c in cl.get("P106", [])}
        if not (occ & FOOTBALLER):
            continue
        imgs = [((c.get("mainsnak") or {}).get("datavalue") or {}).get("value") for c in cl.get("P18", [])]
        imgs = [x for x in imgs if x]
        if imgs:
            return imgs[-1]           # the newest photo is usually listed last
        return None
    return None


def _crop(img):
    """Head and shoulders, 4:5, around the biggest face (or the top centre when faces cannot be checked)."""
    try:
        from bot import players as BP
        faces = BP._faces(img)
    except Exception:
        faces = None
    if faces == []:
        return None                   # no face: a crowd, a back view or a badge, so no photo
    if faces:
        x, y, w, h = faces[0][:4]
        cw = min(img.width, int(w * 3.0))
        ch = min(img.height, int(cw * 1.25))
        cw = int(ch / 1.25)
        cx, cy = x + w / 2, y + h / 2
        left = int(min(max(cx - cw / 2, 0), img.width - cw))
        top = int(min(max(cy - ch * 0.36, 0), img.height - ch))
        img = img.crop((left, top, left + cw, top + ch))
    else:
        cw = img.width
        ch = min(img.height, int(cw * 1.25))
        img = img.crop((0, 0, cw, ch))
    return img.resize((400, 500), Image.LANCZOS)


def fetch(name):
    """Downloads (once) and returns the photo, or None."""
    os.makedirs(DIR, exist_ok=True)
    path = os.path.join(DIR, _slug(name) + ".jpg")
    miss = path + ".none"
    if os.path.exists(path):
        return Image.open(path).convert("RGB")
    if os.path.exists(miss):
        return None
    f = None
    if _FAILS[0] >= 4:                # Wikidata keeps refusing us this run: badges instead, no more waiting
        return None
    for attempt in range(3):          # Wikimedia slows down quick callers: wait and try again
        try:
            f = _wikidata_image(name)
            _FAILS[0] = 0
            break
        except Exception as e:
            if attempt == 2:
                _FAILS[0] += 1
                log(f"photo {name}: {str(e)[:120]}")
                return None
            time.sleep(2 + 4 * attempt)
    try:
        if f:
            r = requests.get("https://commons.wikimedia.org/wiki/Special:FilePath/" + f.replace(" ", "_"),
                             params={"width": 900}, headers=UA, timeout=25)
            r.raise_for_status()
            img = _crop(Image.open(io.BytesIO(r.content)).convert("RGB"))
            if img is not None:
                img.save(path, quality=90)
                return img
    except Exception as e:
        log(f"photo {name}: {str(e)[:120]}")
    open(miss, "w").close()
    return None


def get(name):
    """Cached photo, or None (never waits for the network: use warm() first)."""
    with _LOCK:
        return _MEM.get(name)


def warm(names):
    """Finds the photos in the background (so the stream never waits)."""
    def run():
        for n in names:
            if not n or n in _MEM:
                continue
            img = fetch(n)
            time.sleep(0.4)
            with _LOCK:
                _MEM[n] = img
    threading.Thread(target=run, daemon=True).start()


def warm_now(names):
    for n in names:
        if n and n not in _MEM:
            _MEM[n] = fetch(n)
            time.sleep(0.4)
