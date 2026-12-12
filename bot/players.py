"""Player photo library: finds an HD, free-to-use photo for every player automatically.

Order, for each player:
  1. Your own photo in assets/players/<player-name>.jpg (or .png/.webp). Always used first.
  2. The saved library (data/player_photos/), so a photo is found once and reused.
  3. A search of free-licence photos only:
       - Wikimedia Commons / Wikipedia (CC BY, CC BY-SA, CC0, public domain)
       - Openverse (Flickr and other Creative Commons photos)
       - Google Images with the "Creative Commons licences" filter, through SerpApi
         (only if SERPAPI_KEY is set)
     Agency and press photos (Getty, AFP, ICC...) are never used: they are copyrighted.
  4. No good photo: a clean player card in team colours (never a bad or random photo).

Each photo is checked: big enough for HD, exactly one clear face, sharp. The best one is cropped
around the face (head and shoulders, 4:5) and saved with the photographer credit.

Run by hand:
  python -m bot.players build                      # every player in data/players.txt
  python -m bot.players build "Babar Azam" "Shaheen Afridi"
  python -m bot.players show "Babar Azam"          # where the photo comes from
"""
import io
import json
import os
import re
import sys
import time

import requests
from PIL import Image, ImageDraw, ImageFont, ImageOps

from . import photos
from .util import log

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OWN_DIR = os.path.join(ROOT, "assets", "players")
LIB_DIR = os.path.join(ROOT, "data", "player_photos")
INDEX = os.path.join(LIB_DIR, "index.json")
LIST_FILE = os.path.join(ROOT, "data", "players.txt")
FONTS = os.path.join(ROOT, "assets", "fonts")

OUT_W, OUT_H = 800, 1000          # saved headshot size (4:5)
MIN_FACE = int(os.environ.get("PHOTO_MIN_FACE", "130"))   # face width in px: smaller crops look blurry when enlarged
MIN_SIDE = 600                    # photos smaller than this are too small for a sharp headshot
REFRESH_DAYS = 30                 # look for a newer photo once a month

TEAM_COLOURS = {
    "pakistan": (1, 102, 56), "india": (0, 83, 159), "sri lanka": (16, 44, 120), "australia": (0, 132, 61),
    "england": (0, 36, 125), "south africa": (0, 122, 77), "new zealand": (20, 20, 20),
    "bangladesh": (0, 106, 78), "afghanistan": (0, 56, 168), "west indies": (122, 0, 25),
}


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _index():
    try:
        with open(INDEX) as f:
            return json.load(f)
    except Exception:
        return {}


def _save_index(idx):
    os.makedirs(LIB_DIR, exist_ok=True)
    with open(INDEX, "w") as f:
        json.dump(idx, f, indent=1, sort_keys=True, ensure_ascii=False)


# ---------- checks ----------

YUNET_URL = ("https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/"
             "face_detection_yunet_2023mar.onnx")
YUNET = os.path.join(os.path.expanduser("~"), ".cache", "yunet_2023mar.onnx")


def _yunet():
    """Modern face detector (sees real faces only, with eyes/nose/mouth). Downloaded once, 0.2 MB."""
    if not os.path.exists(YUNET):
        try:
            os.makedirs(os.path.dirname(YUNET), exist_ok=True)
            r = requests.get(YUNET_URL, timeout=60)
            r.raise_for_status()
            with open(YUNET, "wb") as f:
                f.write(r.content)
        except Exception as e:
            log(f"Face model download failed: {e}")
            return None
    return YUNET


def _faces(img):
    """Real faces in the photo as (x, y, w, h, confidence), biggest first. None = cannot check."""
    try:
        import cv2
        import numpy as np
    except Exception:
        return None
    model = _yunet()
    small = img.copy()
    small.thumbnail((1600, 1600))
    scale = img.width / small.width
    bgr = cv2.cvtColor(np.array(small), cv2.COLOR_RGB2BGR)
    if model and hasattr(cv2, "FaceDetectorYN"):
        det = cv2.FaceDetectorYN.create(model, "", (small.width, small.height), 0.8, 0.3, 50)
        _, rows = det.detect(bgr)
        faces = [] if rows is None else [(*(int(v * scale) for v in r[:4]), float(r[-1]), _turn(r)) for r in rows]
    else:
        cas = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        faces = [(*(int(v * scale) for v in f), 0.8, 0.0) for f in
                 cas.detectMultiScale(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), 1.1, 7, minSize=(50, 50))]
    return sorted(faces, key=lambda f: -f[2] * f[3])


SFACE_URL = ("https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/"
             "face_recognition_sface_2021dec.onnx")
SFACE = os.path.join(os.path.expanduser("~"), ".cache", "face_recognition_sface_2021dec.onnx")
SAME_PERSON = 0.30   # SFace cosine similarity; below this the photo shows someone else
TWIN = 0.6           # a new photo this close to another player's saved face is the same man (strict: SFace is noisy)


def _face_feature(img):
    """Face fingerprint of the biggest face (to check a web photo shows the same man as his Wikipedia photo)."""
    try:
        import cv2
        import numpy as np
    except Exception:
        return None
    model = _yunet()
    if not model or not hasattr(cv2, "FaceRecognizerSF"):
        return None
    if not os.path.exists(SFACE):
        try:
            r = requests.get(SFACE_URL, timeout=120)
            r.raise_for_status()
            open(SFACE, "wb").write(r.content)
        except Exception as e:
            log(f"Face recognition model download failed: {e}")
            return None
    small = img.copy()
    small.thumbnail((1600, 1600))
    bgr = cv2.cvtColor(np.array(small.convert("RGB")), cv2.COLOR_RGB2BGR)
    det = cv2.FaceDetectorYN.create(model, "", (small.width, small.height), 0.8, 0.3, 50)
    _, rows = det.detect(bgr)
    if rows is None or not len(rows):
        return None
    row = max(rows, key=lambda r: r[2] * r[3])
    rec = cv2.FaceRecognizerSF.create(SFACE, "")
    return rec, rec.feature(rec.alignCrop(bgr, row))


def same_person(ref, img):
    """Cosine similarity between a reference fingerprint and the photo's face (None = cannot tell)."""
    if not ref:
        return None
    got = _face_feature(img)
    if not got:
        return None
    import cv2
    return float(ref[0].match(ref[1], got[1], cv2.FaceRecognizerSF_FR_COSINE))


def _sharpness(img, box):
    try:
        import cv2
        import numpy as np
    except Exception:
        return 100.0
    x, y, w, h = box
    crop = img.crop((x, y, x + w, y + h)).convert("L").resize((200, 200))
    return float(cv2.Laplacian(np.array(crop), cv2.CV_64F).var())


OTHERS = re.compile(r"\b(and|with|vs|versus|against|dismiss\w*|bowl(ed|ing|s)? to|caught|wicket of|team|squad)\b", re.I)
NOT_PERSON = re.compile(r"\b(statue|bust|sculpture|bronze|mural|wax|painting|drawing|cartoon|poster)\b", re.I)


FRONTAL = float(os.environ.get("PHOTO_MAX_TURN", "0.36"))   # how far the head may be turned (0 = straight on)


def _turn(r):
    """How much the face is turned or tilted, from YuNet's eye / nose / mouth points: 0 straight on, 1 profile."""
    try:
        rex, rey, lex, ley, nx, ny, rmx, rmy, lmx, lmy = (float(v) for v in r[4:14])
        eye_w = abs(lex - rex) or 1.0
        mid = (rex + lex) / 2
        yaw = abs(nx - mid) / eye_w * 2              # nose off the centre between the eyes
        mouth = abs(nx - (rmx + lmx) / 2) / eye_w * 2
        roll = abs(ley - rey) / eye_w                # head tilted sideways
        return round(max(yaw, mouth) * 0.8 + roll * 0.5, 3)
    except Exception:
        return 0.0


def score(img, lead=False):
    """0 = unusable. Higher = better headshot. Needs exactly one clear, big-enough, sharp real face."""
    if min(img.size) < MIN_SIDE:
        return 0, None, "too small"
    faces = _faces(img)
    if faces is None:
        return 1, None, "no face check available"
    big = [f for f in faces if f[2] >= max(60, img.width * 0.035) and f[4] >= 0.85]
    if not big:
        return 0, None, "no clear face"
    if len(big) > 1 and big[1][2] > big[0][2] * (0.85 if lead else 0.7):
        return 0, None, "more than one person"
    face = big[0][:4]
    turn = big[0][5] if len(big[0]) > 5 else 0.0
    if turn > FRONTAL:
        return 0, None, f"face turned ({turn:.2f})"
    if face[2] < MIN_FACE:
        return 0, None, f"face too small ({int(face[2])}px)"
    if face[1] > img.height * 0.75:
        return 0, None, "face too low in the photo"
    sharp = _sharpness(img, face)
    if sharp < 30:
        return 0, None, "blurry face"
    size = face[2] / img.width           # bigger face = better portrait
    bonus = 8 if lead else 0             # the player's own Wikipedia main photo: surest it is really him
    straight = 10 * (1 - turn / max(FRONTAL, 0.01))   # straight-on faces win
    return round(min(sharp, 600) / 60 + size * 40 + min(img.width, 3000) / 1000 + bonus + straight, 2), face, \
        f"ok, turn {turn:.2f}"


TEST_KIT = re.compile(r"\btest (match|cricket|series|debut|century|hundred|ton|day)|\bday (one|two|three|four|five|[1-5])\b|"
                      r"\bwhites\b|ranji|county|first.class|sheffield shield|quaid.e.azam|\bwtc\b", re.I)
KIT = os.environ.get("PHOTO_KIT", "colour")   # colour: ODI / T20 kit wanted, photos in Test whites lose


def whites(img, face):
    """Share of the shirt area (under the face) that is white cloth: high = Test whites, low = coloured kit."""
    try:
        import numpy as np
    except Exception:
        return 0.0
    x, y, w, h = face
    x0, x1 = int(max(0, x - w * 1.2)), int(min(img.width, x + w * 2.2))
    y0, y1 = int(min(img.height - 2, y + h * 1.35)), int(min(img.height, y + h * 3.6))
    if y1 - y0 < 20 or x1 - x0 < 20:
        return 0.0
    a = np.asarray(img.crop((x0, y0, x1, y1)).convert("RGB").resize((120, 120)), dtype=np.int16)
    lo, hi = a.min(axis=2), a.max(axis=2)
    return float(((lo > 165) & (hi - lo < 38)).mean())


# national ODI / T20 shirt colours as hue ranges (degrees): a photo in another team's or a franchise shirt loses
KIT_HUES = {
    "pakistan": [(85, 185)], "south africa": [(85, 185), (45, 65)], "bangladesh": [(85, 185), (340, 360), (0, 10)],
    "india": [(190, 235)], "sri lanka": [(200, 245), (40, 60)], "australia": [(45, 65), (85, 185)],
    "england": [(195, 245), (345, 360), (0, 15)], "afghanistan": [(195, 245), (345, 360), (0, 15)],
    "west indies": [(330, 360), (0, 12)], "zimbabwe": [(345, 360), (0, 15), (40, 60)], "ireland": [(85, 185)],
}


def kit_match(img, face, team):
    """(share of the shirt in strong colour, share of that colour that is this team's) or None if unknown team."""
    hues = KIT_HUES.get((team or "").lower())
    if not hues or not face:
        return None
    try:
        import numpy as np
    except Exception:
        return None
    x, y, w, h = face
    x0, x1 = int(max(0, x - w * 1.2)), int(min(img.width, x + w * 2.2))
    y0, y1 = int(min(img.height - 2, y + h * 1.35)), int(min(img.height, y + h * 3.6))
    if y1 - y0 < 20 or x1 - x0 < 20:
        return None
    hsv = np.asarray(img.crop((x0, y0, x1, y1)).convert("HSV").resize((120, 120)), dtype=np.float32)
    hue, sat, val = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    strong = (sat > 0.4) & (val > 0.22) & ~((hue > 10) & (hue < 42))   # skin tones are not shirt colour
    share = float(strong.mean())
    if share < 0.08:
        return share, 0.0
    ok = np.zeros_like(strong)
    for a, b in hues:
        ok |= (hue >= a) & (hue <= b)
    return share, float((ok & strong).sum() / strong.sum())


HEAD_FACE = (257, 217, 286, 286)   # where headshot() puts the face in a saved photo


def saved_check(path, team):
    """Kit check of a saved headshot: (white share, (colour share, own-team share) or None)."""
    try:
        im = Image.open(path).convert("RGB").resize((OUT_W, OUT_H))
    except Exception:
        return 0.0, None
    return whites(im, HEAD_FACE), kit_match(im, HEAD_FACE, team)


def _saved_wrong_kit(path, team):
    """The saved photo shows another team's or a franchise shirt: better the player card than maybe the wrong man."""
    if KIT != "colour":
        return False
    _, km = saved_check(path, team)
    if km and km[0] >= 0.3 and km[1] < 0.2:
        log(f"  saved photo is in another team's colours ({km[1]:.0%} own colours): dropped")
        return True
    return False


_FACE_CACHE = {}


def _teammate_faces(idx, me, team):
    """(name, face fingerprint) of every other player with a saved photo (any team: a photo found for
    two different men is wrong for at least one of them). Cached for the run."""
    out = []
    for k, e in idx.items():
        if k == me or not e.get("file"):
            continue
        key = (k, e["file"], e.get("checked"))
        if key not in _FACE_CACHE:
            try:
                _FACE_CACHE[key] = _face_feature(Image.open(os.path.join(LIB_DIR, e["file"])).convert("RGB"))
            except Exception:
                _FACE_CACHE[key] = None
        out.append((e.get("name", k), _FACE_CACHE[key]))
    return out


def _crowd_check(name, found):
    """When there is no reference photo: for each web photo, how many of the other results show the same face.
    The real player is the face that keeps coming back; a one-off face is usually someone else."""
    web = [p for p in found if p.source == "web"]
    if len(web) < 3:
        return {}
    feats = {id(p): _face_feature(p.img) for p in web}
    have = {k: f for k, f in feats.items() if f}
    if len(have) < 3:
        return {}
    import cv2
    out = {}
    for k, f in have.items():
        out[k] = sum(1 for k2, f2 in have.items() if k2 != k and
                     f[0].match(f[1], f2[1], cv2.FaceRecognizerSF_FR_COSINE) >= SAME_PERSON + 0.05)
    log(f"  {name}: faces agreeing across results: {sorted(out.values(), reverse=True)}")
    return out


def headshot(img, face):
    """Crop head and shoulders around the face, 4:5, face in the upper third."""
    x, y, w, h = face
    cw = min(img.width, int(w * 2.8))
    ch = min(img.height, int(cw * OUT_H / OUT_W))
    cw = int(ch * OUT_W / OUT_H)
    cx, cy = x + w / 2, y + h / 2
    left = int(min(max(cx - cw / 2, 0), img.width - cw))
    top = int(min(max(cy - ch * 0.36, 0), img.height - ch))
    out = img.crop((left, top, left + cw, top + ch)).resize((OUT_W, OUT_H), Image.LANCZOS)
    return photos.grade(out)


# ---------- sources ----------

_OV_TOKEN = []


def _openverse_token():
    """Openverse now limits anonymous use. With OPENVERSE_CLIENT_ID/SECRET set, a free token is used."""
    if _OV_TOKEN:
        return _OV_TOKEN[0]
    cid, sec = os.environ.get("OPENVERSE_CLIENT_ID"), os.environ.get("OPENVERSE_CLIENT_SECRET")
    tok = None
    if cid and sec:
        try:
            tok = requests.post("https://api.openverse.org/v1/auth_tokens/token/", timeout=20, data={
                "grant_type": "client_credentials", "client_id": cid, "client_secret": sec}).json().get("access_token")
        except Exception as e:
            log(f"Openverse token failed: {e}")
    _OV_TOKEN.append(tok)
    return tok


def _openverse(name, limit=4):
    """Openverse search, kept only when the photo title or tags name the player."""
    out = []
    headers = {"User-Agent": photos.UA}
    token = _openverse_token()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        j = photos._get("https://api.openverse.org/v1/images/", headers=headers, params={
            "q": f"{name} cricket", "license_type": "commercial,modification", "page_size": 30,
            "mature": "false"}).json()
    except Exception as e:
        log(f"Openverse failed for {name}: {e}")
        return out
    surname = name.split()[-1].lower()
    for r in j.get("results", []):
        text = ((r.get("title") or "") + " " + " ".join(t.get("name", "") for t in r.get("tags") or [])).lower()
        if surname not in text or photos.BAD.search(r.get("title") or ""):
            continue
        if (r.get("width") or 0) < MIN_SIDE:
            continue
        lic = "CC0" if r.get("license") == "cc0" else (
            "Public domain" if r.get("license") == "pdm" else f"CC {r.get('license', '').upper()} {r.get('license_version') or ''}".strip())
        try:
            img = photos._load(r["url"], min_side=MIN_SIDE)
        except Exception:
            continue
        credit = f"{photos._short(r.get('creator') or 'Unknown', 26)} / {lic} / {(r.get('source') or 'Openverse').title()}"
        out.append(photos.Photo(img, credit, "openverse"))
        if len(out) >= limit:
            break
    return out


def _google_cc(name, limit=4):
    """Google Images, 'Creative Commons licences' filter only, through SerpApi (needs SERPAPI_KEY)."""
    key = os.environ.get("SERPAPI_KEY")
    if not key:
        return _google_direct(name, limit)
    try:
        j = requests.get("https://serpapi.com/search.json", timeout=40, params={
            "engine": "google_images", "q": f"{name} cricketer", "tbs": "il:cl", "api_key": key}).json()
    except Exception as e:
        log(f"Google (SerpApi) failed for {name}: {e}")
        return []
    surname = name.split()[-1].lower()
    out = []
    for r in j.get("images_results", []):
        url, page = r.get("original", ""), r.get("link", "")
        if not url or photos.BAD_HOSTS.search(url) or photos.BAD_HOSTS.search(page):
            continue
        if surname not in ((r.get("title") or "") + " " + page).lower():
            continue
        if min(r.get("original_width") or 0, r.get("original_height") or 0) and \
                min(r.get("original_width") or 0, r.get("original_height") or 0) < MIN_SIDE:
            continue
        try:
            img = photos._load(url, min_side=MIN_SIDE)
        except Exception:
            continue
        site = re.sub(r"^www\.", "", requests.utils.urlparse(page or url).netloc)
        out.append(photos.Photo(img, f"Creative Commons / {site}", "google-cc"))
        if len(out) >= limit:
            break
    return out


GOOGLE_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
                           "Chrome/131.0 Safari/537.36", "Accept-Language": "en-US,en;q=0.9"}


def _google_direct(name, limit=4):
    """Google Images with the 'Creative Commons licences' filter (tbs=il:cl), read straight from the results page
    (no key needed). Only photos Google lists as free to reuse come back."""
    try:
        r = requests.get("https://www.google.com/search", timeout=25, headers=GOOGLE_UA,
                         params={"q": f"{name} cricketer", "tbm": "isch", "tbs": "il:cl", "hl": "en"})
        html = r.text
    except Exception as e:
        log(f"Google failed for {name}: {e}")
        return []
    # full-size images appear in the page data as ["https://...jpg",height,width]
    urls = re.findall(r'\["(https?://[^"\\]+?\.(?:jpe?g|png|webp)[^"\\]*)",(\d+),(\d+)\]', html)
    out, seen = [], set()
    for url, h, w in urls:
        url = url.encode().decode("unicode_escape") if "\\u" in url else url
        if "gstatic.com" in url or url in seen or photos.BAD_HOSTS.search(url):
            continue
        seen.add(url)
        if min(int(h), int(w)) < MIN_SIDE:
            continue
        try:
            img = photos._load(url, min_side=MIN_SIDE)
        except Exception:
            continue
        site = re.sub(r"^www\.", "", requests.utils.urlparse(url).netloc)
        out.append(photos.Photo(img, f"Creative Commons / {site}", "google-cc"))
        if len(out) >= limit:
            break
    log(f"  {name}: Google (free-to-use filter) gave {len(out)} photos ({len(urls)} results, status {r.status_code})")
    if not out:  # Google often hides results from servers; DuckDuckGo and Bing have the same licence filter
        out = _ddg_free(name, limit) or _bing_free(name, limit)
    return out


OPEN_SITES = re.compile(r"wikipedia|wikimedia|flickr|staticflickr|pexels|unsplash|pixabay", re.I)


def _ddg_free(name, limit=4):
    """DuckDuckGo Images (ddgs library) with the 'free to share and use commercially' licence filter."""
    q = f"{name} cricketer"
    try:  # same requests the ddgs library makes, done directly (its client fails on some servers)
        page_html = requests.get("https://duckduckgo.com/", params={"q": q, "iax": "images", "ia": "images"},
                                 headers=GOOGLE_UA, timeout=20).text
        m = re.search(r'vqd=["\']?([\d-]+)', page_html)
        if not m:
            raise ValueError("no search token")
        j = requests.get("https://duckduckgo.com/i.js", headers={**GOOGLE_UA, "Referer": "https://duckduckgo.com/"},
                         timeout=20, params={"l": "us-en", "o": "json", "q": q, "vqd": m.group(1), "p": "1",
                                             "f": ",,,,,license:ShareCommercially"}).json()
        res = j.get("results", [])
    except Exception as e:
        log(f"DuckDuckGo failed for {name}: {e}")
        return []
    parts = [p.lower() for p in name.split() if len(p) > 2]
    out = []
    for it in res or []:
        url, page, title = it.get("image", ""), it.get("url", ""), it.get("title", "") or ""
        if not url or photos.BAD_HOSTS.search(url) or photos.BAD_HOSTS.search(page):
            continue
        if not OPEN_SITES.search(url + " " + page):  # news pages slip through licence filters
            continue
        text = (title + " " + url + " " + page).lower().replace("-", " ").replace("_", " ")
        if not all(p in text for p in parts[-2:]):
            continue
        try:
            img = photos._load(url, min_side=MIN_SIDE)
        except Exception:
            continue
        site = re.sub(r"^www\.", "", requests.utils.urlparse(page or url).netloc)
        out.append(photos.Photo(img, f"Free licence (DuckDuckGo filter) / {site}", "ddg-free"))
        if len(out) >= limit:
            break
    log(f"  {name}: DuckDuckGo (free licence filter) gave {len(out)} photos ({len(res or [])} results)")
    return out


def _bing_free(name, limit=4):
    """Bing Images, 'free to share and use commercially' licence filter, read from the results page."""
    try:
        r = requests.get("https://www.bing.com/images/search", timeout=25, headers=GOOGLE_UA, params={
            "q": f"{name} cricketer", "qft": "+filterui:license-L2_L3_L4+filterui:imagesize-large", "form": "IRFLTR"})
        html = r.text
    except Exception as e:
        log(f"Bing failed for {name}: {e}")
        return []
    import html as H
    import json as J
    items = []
    for raw in re.findall(r'\bm="(\{.*?\})"', html):
        try:
            items.append(J.loads(H.unescape(raw)))
        except Exception:
            pass
    parts = [p.lower() for p in name.split() if len(p) > 2]
    out = []
    for it in items[:30]:
        url, page, title = it.get("murl", ""), it.get("purl", ""), it.get("t", "") or ""
        if not url or photos.BAD_HOSTS.search(url) or photos.BAD_HOSTS.search(page):
            continue
        # news sites often show up under the licence filter by mistake: only trust real open-licence sites
        if not re.search(r"wikipedia|wikimedia|flickr|staticflickr|pexels|unsplash|pixabay", url + " " + page, re.I):
            continue
        text = (title + " " + url + " " + page).lower().replace("-", " ").replace("_", " ")
        if not all(p in text for p in parts[-2:]):  # the photo's title or page must name this player
            continue
        try:
            img = photos._load(url, min_side=MIN_SIDE)
        except Exception:
            continue
        site = re.sub(r"^www\.", "", requests.utils.urlparse(page).netloc)
        out.append(photos.Photo(img, f"Free licence (Bing filter) / {site}", "bing-free"))
        if len(out) >= limit:
            break
    log(f"  {name}: Bing (free licence filter) gave {len(out)} photos ({len(items)} results)")
    return out


NOT_KIT = re.compile(r"\b(shalwar|kameez|kurta|sherwani|wedding|nikah|marriage|marries|married|eid|wife|daughter|award|awards|"
                     r"ceremony|launch|meets|meeting|tuxedo|press conference|airport|birthday|brand ambassador|photoshoot|"
                     r"fashion|movie|actress|selfie|umrah|hajj)\b", re.I)
IN_KIT = re.compile(r"batting|bowling|\bbats\b|\bbowls\b|celebrat|during|match|innings|century|fifty|wicket|"
                    r"\bshot\b|\bodi\b|\bt20|test\b|psl|ipl|bbl|world cup|nets|practice|training|fielding|jersey|kit", re.I)


def _web_latest(name, limit=14, ctx=None, team=None):
    """Normal image search (newest photos first): Google Images through SerpApi when SERPAPI_KEY is set,
    otherwise Bing Images. Stock-photo sites (watermarks) and social sites are skipped, and the result's
    title or page must name the player."""
    parts = [p.lower() for p in re.sub(r"[^\w\s-]", " ", name).split() if len(p) > 2]
    results = []   # (url, page, title)
    key = os.environ.get("SERPAPI_KEY")
    if key:
        first = ([(f"{name} cricket {ctx}", "qdr:y"), (f"{name} cricket {ctx}", None)] if ctx else []) + [(f"{name} cricket", None)]
        if team and ctx:
            first.append((f"{name} {team}", None))
        for q, tbs in first + [(f"{name} batting", None), (f"{name} ODI", "qdr:y"), (f"{name} bowling", None),
                       (f"{name} cricketer", None)]:   # this tournament's photos first, then cricket kit
            try:
                params = {"engine": "google_images", "q": q, "api_key": key}
                if tbs:
                    params["tbs"] = tbs
                j = requests.get("https://serpapi.com/search.json", timeout=40, params=params).json()
                results += [(r.get("original", ""), r.get("link", ""), r.get("title") or "") for r in j.get("images_results", [])]
            except Exception as e:
                log(f"Google (SerpApi) failed for {name}: {e}")
            if len(results) >= 60:
                break
    if len(results) < 10:
        import html as H
        import json as J
        first = ([f"{name} cricket {ctx}", f"{name} cricket {ctx} {time.strftime('%Y')}"] + ([f"{name} {team} cricket"] if team else [])
                 if ctx else []) + [f"{name} cricket"]
        for q in first + ([f"{name} batting", f"{name} bowling", f"{name} ODI cricket", f"{name} cricketer"] if KIT == "colour"
                          else [f"{name} batting", f"{name} bowling", f"{name} cricketer"]):
            qft = "+filterui:imagesize-large"
            try:
                html = requests.get("https://www.bing.com/images/search", timeout=25, headers=GOOGLE_UA, params={
                    "q": q, "qft": qft, "form": "IRFLTR"}).text
            except Exception as e:
                log(f"Bing failed for {name}: {e}")
                continue
            got = re.findall(r'\bm="(\{.*?\})"', html)
            if sum(name.split()[-1].lower() in H.unescape(g).lower() for g in got) < 3:   # odd page: try once more
                time.sleep(4)
                try:
                    html = requests.get("https://www.bing.com/images/search", timeout=25, headers=GOOGLE_UA, params={
                        "q": q, "qft": qft, "form": "IRFLTR"}).text
                    got = re.findall(r'\bm="(\{.*?\})"', html)
                except Exception:
                    pass
            for raw in got:
                try:
                    it = J.loads(H.unescape(raw))
                    results.append((it.get("murl", ""), it.get("purl", ""), it.get("t", "") or ""))
                except Exception:
                    pass
            if len(results) >= 400:
                break
    out, seen = [], set()
    cw = [w.lower() for w in re.findall(r"\w+", f"{ctx or ''} {team or ''}") if len(w) > 2]
    here = lambda t: bool(cw) and any(w in t.lower().replace("-", " ") for w in cw)
    ranked = sorted(results[:400], key=lambda r: (0 if here(r[2] + " " + r[1] + " " + r[0]) else 1,
                                                  0 if IN_KIT.search(r[2] + " " + r[1]) else 1))
    why = {}
    for url, page, title in ranked:
        if not url or url in seen or photos.BAD_HOSTS.search(url) or photos.BAD_HOSTS.search(page):
            continue
        seen.add(url)
        text = (title + " " + url + " " + page).lower().replace("-", " ").replace("_", " ")
        if not all(p in text for p in parts[-2:]):
            why["name missing"] = why.get("name missing", 0) + 1
            continue
        if NOT_KIT.search(title + " " + page):   # not in cricket kit (shalwar kameez, events, ads...)
            why["not in kit"] = why.get("not in kit", 0) + 1
            continue
        try:
            img = photos._load(url, min_side=MIN_SIDE)
        except Exception:
            why["load failed or small"] = why.get("load failed or small", 0) + 1
            continue
        site = re.sub(r"^www\.", "", requests.utils.urlparse(page or url).netloc)
        ph = photos.Photo(img, site, "web")
        ph.kit = 6 if IN_KIT.search(text) else 0   # the page says it is a match / batting / bowling photo
        if KIT == "colour":
            if re.search(r"\bodi\b|t20|one.day|world cup|champions trophy", text):
                ph.kit += 5
            if TEST_KIT.search(text):
                ph.kit -= 8
        if here(text):           # a photo from this tournament / for this team: latest kit
            ph.kit += 15
        if not re.search(r"cricket|batting|bowling|wicket|\bt20|\bodi\b|\btest\b|ipl|psl|bbl", text):
            ph.kit -= 12         # nothing says cricket: maybe another man with the same name
        out.append(ph)
        if len(out) >= limit:
            break
    log(f"  {name}: web image search gave {len(out)} photos ({len(results)} results, skipped {why})")
    return out


WIKI = "https://en.wikipedia.org/w/api.php"


# Cricinfo player ids from the match feed (name -> id), so the right person is found even when names are alike
CRICINFO_IDS = {}


def _espn_headshot(name):
    """ESPN's studio headshot for this player (face straight to camera, plain background), by his Cricinfo id.
    RGBA (the background is already transparent) or None when ESPN has only its grey placeholder."""
    pid = CRICINFO_IDS.get(slug(name))
    if not pid:
        return None
    urls = [f"https://a.espncdn.com/i/headshots/cricket/players/full/{pid}.png"]
    try:   # the athlete page names its own headshot picture
        j = requests.get(f"https://site.web.api.espn.com/apis/common/v3/sports/cricket/athletes/{pid}", timeout=20).json()
        a = j.get("athlete") or j
        h = (a.get("headshot") or {}).get("href")
        if h and h not in urls:
            urls.append(h)
    except Exception as e:
        log(f"  {name}: ESPN athlete page failed ({e})")
    for u in urls:
        try:
            r = requests.get(u, timeout=20)
            ok = r.status_code == 200 and r.headers.get("content-type", "").startswith("image") and len(r.content) >= 40000
            log(f"  {name}: ESPN headshot {u.rsplit('/', 1)[-1]} -> {r.status_code}, {len(r.content)} bytes{'' if ok else ' (not used)'}")
            if ok:
                return Image.open(io.BytesIO(r.content)).convert("RGBA")
        except Exception as e:
            log(f"  {name}: ESPN headshot failed ({e})")
    return None


def _save_espn(name, team, im):
    """Saves ESPN's headshot: the library photo (4:5, on a soft studio background) and its ready cut-out."""
    s = slug(name)
    a = im.getchannel("A")
    box = a.point(lambda v: 255 if v > 30 else 0).getbbox() or (0, 0, im.width, im.height)
    person = im.crop(box)
    cut_dir = os.path.join(ROOT, "data", "cutouts")
    os.makedirs(cut_dir, exist_ok=True)
    big = person.resize((int(person.width * 900 / person.height), 900), Image.LANCZOS) if person.height < 900 else person
    bg = Image.new("RGB", (OUT_W, OUT_H), (232, 236, 242))
    g = Image.linear_gradient("L").resize((OUT_W, OUT_H))
    bg = Image.composite(Image.new("RGB", (OUT_W, OUT_H), (200, 208, 220)), bg, g)
    k = OUT_W * 1.05 / big.width
    sc = big.resize((int(big.width * k), int(big.height * k)), Image.LANCZOS)
    bg.paste(sc, ((OUT_W - sc.width) // 2, OUT_H - sc.height), sc)
    fn = f"{s}.jpg"
    bg.save(os.path.join(LIB_DIR, fn), quality=92)
    big.save(os.path.join(cut_dir, f"{s}.png"), optimize=True)   # written after the photo: the cut-out stays newer
    return fn


def register_ids(mapping):
    for nm, pid in (mapping or {}).items():
        if nm and pid:
            CRICINFO_IDS[slug(nm)] = str(pid)


def _page_by_cricinfo_id(name):
    """The exact Wikipedia article for this Cricinfo player id (Wikidata property P2697), or None."""
    pid = CRICINFO_IDS.get(slug(name))
    if not pid or not pid.isdigit():
        return None
    q = ('SELECT ?t WHERE { ?p wdt:P2697 "%s" . ?a schema:about ?p ; schema:isPartOf <https://en.wikipedia.org/> ;'
         ' schema:name ?t . }' % pid)
    try:
        j = requests.get("https://query.wikidata.org/sparql", params={"query": q, "format": "json"}, timeout=25,
                         headers={"User-Agent": "AlfhaCricketBot/1.0 (player photos)"}).json()
        rows = j.get("results", {}).get("bindings", [])
        if rows:
            t = rows[0]["t"]["value"]
            log(f"  {name}: Wikipedia page found by Cricinfo id {pid}: {t}")
            return t
    except Exception as e:
        log(f"  {name}: Wikidata lookup failed ({e})")
    return None


def _cricketer_page(name):
    """The player's English Wikipedia page, only if Wikipedia describes them as a cricketer."""
    exact = _page_by_cricinfo_id(name)
    if exact:
        return exact
    j = photos._get(WIKI, params={"action": "query", "format": "json", "generator": "search",
                                  "gsrsearch": f"{name} cricketer", "gsrlimit": 5, "prop": "description"}).json()
    pages = sorted((j.get("query", {}).get("pages") or {}).values(), key=lambda p: p.get("index", 99))
    surname = name.split()[-1].lower()
    for p in pages:
        if "cricket" in (p.get("description") or "").lower() and surname in p["title"].lower():
            return p["title"]
    return None


def _wikimedia(name, limit=6):
    """Photos from the player's own Wikipedia article (main photo + photos used in it) and Commons
    photos that mention both the player and cricket. Same-name people are never mixed up."""
    title = _cricketer_page(name)
    if not title:
        log(f"  {name}: no cricketer page on Wikipedia")
        return []
    if title != name:
        log(f"  Wikipedia: '{name}' -> '{title}'")
    files, has_lead = [], False
    j = photos._get(WIKI, params={"action": "query", "format": "json", "titles": title, "redirects": 1,
                                  "prop": "pageimages|images", "piprop": "name", "imlimit": 50}).json()
    surname = re.sub(r"\s*\(.*?\)", "", title).split()[-1].lower()
    for p in (j.get("query", {}).get("pages") or {}).values():
        if p.get("pageimage"):
            files.append("File:" + p["pageimage"].replace("_", " "))
            has_lead = True
        for im in p.get("images") or []:
            if surname in im["title"].lower() and im["title"] not in files:
                files.append(im["title"])
    from_article = set(files)
    lead = files[0] if has_lead else None
    clean = re.sub(r"\s*\(.*?\)", "", title)
    try:
        j = photos._get(photos.COMMONS, params={"action": "query", "format": "json", "list": "search", "srnamespace": 6,
                                                "srsearch": f'"{clean}" cricket filetype:bitmap', "srlimit": 20}).json()
        files += [r["title"] for r in j.get("query", {}).get("search", []) if r["title"] not in files]
    except Exception as e:
        log(f"  Commons search failed for {name}: {e}")
    tokens = [t for t in re.sub(r"[^\w\s-]", " ", clean.lower()).split() if len(t) > 1]
    out = []
    for f in photos._commons_info(files):
        text = (f["title"] + " " + re.sub(r"<[^>]+>", " ", f["desc"])).lower()
        if f["title"] not in from_article and not all(t in text for t in tokens):
            continue
        if NOT_PERSON.search(text[:400]):
            continue
        if f["title"] != lead and OTHERS.search(text[:300]):
            continue  # "X bowling to Babar", "Babar and Rizwan": may show someone else
        try:
            out.append(photos.Photo(photos._load(f["url"], min_side=MIN_SIDE), f["credit"],
                                    "wikimedia-lead" if f["title"] == lead else "wikimedia"))
        except Exception:
            continue
        if len(out) >= limit:
            break
    return out


def candidates(name):
    found = []
    try:
        found += _wikimedia(name)
    except Exception as e:
        log(f"Wikimedia failed for {name}: {e}")
    if not os.environ.get("OPENVERSE_OFF"):
        found += _openverse(name)
    found += _google_cc(name)
    log(f"  {name}: {len(found)} free-licence photos found")
    return found


# ---------- player card (no photo) ----------

def player_card(name, team=None):
    """Clean card in team colours with the player's initials. Used when no good free photo exists."""
    col = TEAM_COLOURS.get((team or "").lower(), (30, 60, 50))
    img = Image.new("RGB", (OUT_W, OUT_H), col)
    d = ImageDraw.Draw(img)
    for y in range(OUT_H):  # soft vertical gradient
        t = y / OUT_H
        d.line((0, y, OUT_W, y), fill=tuple(int(c * (1.15 - 0.6 * t)) for c in col))
    initials = "".join(w[0] for w in name.split()[:2]).upper()
    try:
        big = ImageFont.truetype(os.path.join(FONTS, "Anton-Regular.ttf"), 360)
        small = ImageFont.truetype(os.path.join(FONTS, "Inter-Bold.otf"), 54)
    except Exception:
        big = small = ImageFont.load_default()
    d.text((OUT_W / 2 - d.textlength(initials, font=big) / 2, 220), initials, font=big, fill=(255, 255, 255))
    label = name.upper()
    d.text((OUT_W / 2 - d.textlength(label, font=small) / 2, 800), label, font=small, fill=(255, 255, 255))
    return img


# ---------- main entry ----------

def _own_photo(name):
    for ext in ("jpg", "jpeg", "png", "webp"):
        p = os.path.join(OWN_DIR, f"{slug(name)}.{ext}")
        if os.path.exists(p):
            return p
    return None


def get(name, team=None, refresh=False, fetch=True, ctx=None):
    """Path to the best headshot for this player, and its credit. Never raises.
    fetch=False: only look in the folder and the library, never search the web (for live rendering)."""
    own = _own_photo(name)
    if own:
        return own, ""
    idx = _index()
    s = slug(name)
    entry = idx.get(s)
    fresh = entry and time.time() - entry.get("checked", 0) < REFRESH_DAYS * 86400
    # ESPN's studio headshot first: clear, face straight to the camera, same style for every player
    if fetch and os.environ.get("PHOTO_ESPN", "1") != "0" and not (entry and entry.get("source") == "espn" and fresh) \
            and not (entry and entry.get("espn_none", 0) > time.time() - 7 * 86400):
        im = _espn_headshot(name)
        if im is not None:
            os.makedirs(LIB_DIR, exist_ok=True)
            fn = _save_espn(name, team, im)
            idx[s] = {"name": name, "team": team, "file": fn, "credit": "ESPN", "source": "espn", "score": 99,
                      "checked": int(time.time()), "check": "espn studio headshot", "ctx": ctx}
            _save_index(idx)
            log(f"  {name}: ESPN studio headshot saved")
            return os.path.join(LIB_DIR, fn), "ESPN"
        if CRICINFO_IDS.get(s):
            entry = idx.setdefault(s, {"name": name, "team": team, "file": None, "checked": 0})
            entry["espn_none"] = int(time.time())
    if entry and entry.get("source") == "espn" and entry.get("file") and os.path.exists(os.path.join(LIB_DIR, entry["file"])):
        return os.path.join(LIB_DIR, entry["file"]), entry.get("credit", "")
    rebuild = os.environ.get("PHOTO_REBUILD")   # search again even if a recent photo exists
    if ctx and fetch and entry and entry.get("ctx") != ctx:   # new tournament / team: look for a photo in that kit
        rebuild = True
    if entry and entry.get("file") and os.path.exists(os.path.join(LIB_DIR, entry["file"])) and (fresh or not refresh) and not rebuild:
        return os.path.join(LIB_DIR, entry["file"]), entry.get("credit", "")
    if not refresh and entry and fresh and not entry.get("file") and not rebuild:
        return None, ""  # searched recently, nothing good: caller shows the player card
    if not fetch:
        return None, ""
    best = None
    # normal web image search first (newest photos); free-licence sources only when it finds nothing usable
    ref = None   # his Wikipedia main photo: web photos must show the same face
    try:
        lead = next((p for p in _wikimedia(name, limit=2) if p.source == "wikimedia-lead"), None)
        ref = _face_feature(lead.img) if lead else None
    except Exception as e:
        log(f"  {name}: no reference face ({e})")
    # photos a person marked as the wrong man: data/player_photos/not-him/<slug>-<n>.jpg
    not_him = []
    nd = os.path.join(LIB_DIR, "not-him")
    for f in sorted(os.listdir(nd)) if os.path.isdir(nd) else []:
        if f.startswith(s + "-"):
            try:
                ft = _face_feature(Image.open(os.path.join(nd, f)).convert("RGB"))
                if ft:
                    not_him.append(ft)
            except Exception:
                pass
    mates = None   # teammates' saved faces: one man's photo must never be saved for another player
    for group in ((lambda: [] if os.environ.get("PHOTO_FREE_ONLY") else _web_latest(name, ctx=ctx, team=team)), lambda: candidates(name)):
        found = group()
        agree = _crowd_check(name, found)
        for p in found:
            if ref is None and id(p) in agree:   # no Wikipedia face to compare with: the face must show up in other results too
                n = agree[id(p)]
                if n == 0:
                    log(f"  {name}: web photo's face is in no other result (maybe someone else), skipped")
                    continue
                p.kit = getattr(p, "kit", 0) + 4 * min(n, 3)
            if p.source == "web":
                if mates is None:
                    mates = _teammate_faces(idx, s, team)
                pf = _face_feature(p.img)   # once per photo, then compared with every saved face (cheap)
                import cv2
                twin = next((m for m, f in mates if f and pf and
                             f[0].match(f[1], pf[1], cv2.FaceRecognizerSF_FR_COSINE) >= TWIN), None) if pf else None
                if twin:
                    log(f"  {name}: web photo shows {twin} (already saved for him), skipped")
                    continue
                wrong = [w for w in not_him if (same_person(w, p.img) or 0) >= SAME_PERSON]
                if wrong:
                    log(f"  {name}: web photo shows a man marked as not him, skipped")
                    continue
                sim = same_person(ref, p.img)
                if sim is not None and sim < SAME_PERSON and agree.get(id(p), 0) >= 3:
                    log(f"  {name}: Wikipedia face differs ({sim:.2f}) but {agree[id(p)]} other results show this face: kept")
                    p.kit = getattr(p, "kit", 0) + 4
                elif sim is not None and sim < SAME_PERSON:
                    log(f"  {name}: web photo shows someone else (face match {sim:.2f}), skipped")
                    continue
            sc, face, why = score(p.img, lead=p.source == "wikimedia-lead")
            if sc:
                sc += getattr(p, "kit", 0)
                if KIT == "colour" and face:
                    wh = whites(p.img, face)
                    if wh > 0.3:                      # Test whites: only if nothing in coloured kit is found
                        sc = max(0.5, sc - 25)
                        why += f", white kit {wh:.0%}"
                    km = kit_match(p.img, face, team)
                    if km and km[0] >= 0.15:
                        if km[1] >= 0.5:              # his country's shirt colours
                            sc += 10
                            why += f", team kit {km[1]:.0%}"
                        elif km[1] < 0.2:             # another team's or a franchise shirt (or someone else)
                            sc = max(0.3, sc - 30)
                            why += f", other kit {km[1]:.0%}"
            log(f"  {name}: {p.source} {p.img.size} -> {why} ({sc})")
            if sc and (best is None or sc > best[0]):
                best = (sc, face, p, why)
        if best:
            break
    os.makedirs(LIB_DIR, exist_ok=True)
    if best and KIT == "colour" and re.search(r"white kit|other kit", best[3]):
        have = entry and entry.get("file") and os.path.join(LIB_DIR, entry["file"])
        if "other kit" in best[3] and not have:
            log(f"  {name}: best photo is in another team's colours (maybe someone else): not used")
            best = None
        elif have and os.path.exists(have):
            wh, km = saved_check(have, team)
            if wh <= 0.3 and not (km and km[0] >= 0.15 and km[1] < 0.2):
                log(f"  {name}: the saved photo (coloured kit) beats the new one ({best[3]}): kept")
                best = None
            elif "other kit" in best[3]:
                best = None
    if best:
        sc, face, p, why = best
        out = headshot(p.img, face) if face else ImageOps.fit(p.img, (OUT_W, OUT_H), centering=(0.5, 0.3))
        fn = f"{s}.jpg"
        out.save(os.path.join(LIB_DIR, fn), quality=90)
        idx[s] = {"name": name, "team": team, "file": fn, "credit": p.credit, "source": p.source,
                  "score": sc, "checked": int(time.time()), "check": why, "ctx": ctx}
        log(f"  {name}: saved ({p.source}, score {sc})")
    elif entry and entry.get("file") and os.path.exists(os.path.join(LIB_DIR, entry["file"])) \
            and not _saved_wrong_kit(os.path.join(LIB_DIR, entry["file"]), team):
        entry["checked"] = int(time.time())   # nothing better found: keep the photo we have
        entry["ctx"] = ctx
        log(f"  {name}: nothing better found, keeping the saved photo")
    else:
        idx[s] = {"name": name, "team": team, "file": None, "checked": int(time.time())}
        log(f"  {name}: no good free photo, the player card will be used")
    _save_index(idx)
    return (os.path.join(LIB_DIR, idx[s]["file"]), idx[s]["credit"]) if idx[s]["file"] else (None, "")


def image_for(name, team=None, fetch=True):
    """PIL image ready to place on screen: the headshot, or the player card."""
    return photo_or_card(name, team, fetch)[0]


def photo_or_card(name, team=None, fetch=True):
    """(image, is_real_photo)."""
    path, _ = get(name, team, fetch=fetch)
    if path:
        try:
            return Image.open(path).convert("RGB"), True
        except Exception:
            pass
    return player_card(name, team), False


def _read_list():
    out = []
    try:
        with open(LIST_FILE) as f:
            for line in f:
                line = line.split("#")[0].strip()
                if line:
                    name, _, team = line.partition(",")
                    out.append((name.strip(), team.strip() or None))
    except FileNotFoundError:
        pass
    return out


FLAGS_DIR = os.path.join(ROOT, "assets", "flags")
FLAG_FILES = {"pakistan": "Flag of Pakistan.svg", "india": "Flag of India.svg", "sri lanka": "Flag of Sri Lanka.svg",
              "australia": "Flag of Australia (converted).svg", "england": "Flag of England.svg",
              "south africa": "Flag of South Africa.svg", "new zealand": "Flag of New Zealand.svg",
              "bangladesh": "Flag of Bangladesh.svg", "afghanistan": "Flag of Afghanistan (2013–2021).svg",
              "west indies": "WestIndiesCricketFlagPre1999.svg"}


def build_flags():
    """Country flags (public domain, Wikimedia Commons) as PNG, for the team badges."""
    os.makedirs(FLAGS_DIR, exist_ok=True)
    for team, file in FLAG_FILES.items():
        try:
            r = photos._get("https://commons.wikimedia.org/wiki/Special:FilePath/" + file.replace(" ", "_"),
                            params={"width": 600}, timeout=40)
            Image.open(io.BytesIO(r.content)).convert("RGB").save(os.path.join(FLAGS_DIR, f"{slug(team)}.png"))
            log(f"Flag saved: {team}")
        except Exception as e:
            log(f"Flag failed: {team} ({e})")


def flag(team):
    p = os.path.join(FLAGS_DIR, f"{slug(team or '')}.png")
    return Image.open(p).convert("RGB") if os.path.exists(p) else None


def main(argv):
    if argv and argv[0] == "flags":
        build_flags()
        return
    if not argv or argv[0] not in ("build", "show"):
        print(__doc__)
        return
    names = [(n, None) for n in argv[1:]] or _read_list()
    teams = dict(_read_list())
    for name, team in names:
        team = team or teams.get(name)
        if argv[0] == "show":
            print(name, "->", get(name, team))
        else:
            log(f"Player: {name} ({team or '?'})")
            try:
                get(name, team, refresh=True)
            except Exception as e:
                log(f"  {name}: failed ({e})")
            time.sleep(1)


if __name__ == "__main__":
    main(sys.argv[1:])
