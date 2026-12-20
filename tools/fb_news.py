#!/usr/bin/env python3
"""Hourly military-news IMAGE post for the Asma 6 Facebook page (20 Dec, person: "post(image) every hour").

One post per run: the newest defence-tech story (last 36 h) from trusted defence outlets that the page has not posted yet.
Image = our own 1080x1350 template (file photo of the system from Wikimedia Commons under a free licence, or a drawn
radar card when none fits) + big headline. Caption = headline, the outlet's short summary, source link, photo credit.
Safety: weapons / defence-tech news only; stories about deaths, casualties, attacks on people, elections or hostages are
skipped (no gore, no taking sides). Never prints a token.

env: FB_USER_TOKEN (user token; page token fetched from it), FB_PAGE (page id), FONT (Anton ttf), DRY=1 (render to
     out/ and post nothing), HASHTAGS
"""
import datetime as dt, email.utils, html, io, json, os, random, re, sys, textwrap, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFilter, ImageFont

UA = {"User-Agent": "NewsCardBot/1.0 (defence news image cards; python-urllib)"}
G = "https://graph.facebook.com/v21.0/"
FEEDS = [
    ("Defense News", "https://www.defensenews.com/arc/outboundfeeds/rss/"),
    ("Breaking Defense", "https://breakingdefense.com/feed/"),
    ("The War Zone", "https://www.twz.com/feed"),
    ("Naval News", "https://www.navalnews.com/feed/"),
    ("UK Defence Journal", "https://ukdefencejournal.org.uk/feed/"),
    ("The Aviationist", "https://theaviationist.com/feed/"),
]
BAD = re.compile(r"\b(kill(s|ed|ing)?|dead|deaths?|died|dies|casualt\w*|massacre|wounded|injur\w*|hostages?|rape|behead\w*|"
                 r"terror\w*|genocide|election\w*|protest\w*|funeral|obituary|lawsuit|podcast|webinar|sponsored|opinion|op-ed|"
                 r"letters?|commentary|civilians?|children|bodies)\b", re.I)
GOOD = re.compile(r"\b(tanks?|jets?|fighters?|aircraft|drones?|uav|missiles?|ships?|frigates?|destroyers?|carriers?|"
                  r"submarines?|helicopters?|rifles?|howitzers?|artillery|radar|laser|rockets?|bombers?|armou?r\w*|"
                  r"vehicles?|air defen[cs]e|interceptors?|navy|army|air force|marines?|unveil\w*|tests?|contract\w*|"
                  r"orders?|delivers?|deliver(y|ies)|prototype|hypersonic|stealth|troops|soldiers|draft|pay|recruit\w*|pentagon|nato|military|defen[cs]e)\b", re.I)
# known systems -> Commons search words (first match in the headline wins)
SYSTEMS = ["F-35", "F-16", "F-15EX", "F-15", "F/A-18", "F-22", "B-21", "B-52", "B-2", "A-10", "C-130", "KC-46", "E-7", "P-8",
           "Rafale", "Eurofighter", "Gripen", "Su-57", "Su-35", "Su-34", "MiG-29", "J-20", "J-35", "J-10", "JF-17",
           "KF-21", "Abrams", "Leopard 2", "Leopard", "Challenger 3", "Challenger 2", "K2 Black Panther",
           "K9", "T-90", "T-72", "Merkava", "Bradley", "Stryker", "Boxer", "CV90", "Lynx", "Puma", "HIMARS", "M777", "Caesar",
           "PzH 2000", "Patriot", "NASAMS", "IRIS-T", "Iron Dome", "THAAD", "S-400", "Javelin", "Stinger", "Tomahawk",
           "Storm Shadow", "Taurus", "Bayraktar", "MQ-9", "MQ-25", "Global Hawk", "Black Hawk", "Apache", "Chinook", "V-22",
           "Osprey", "Ford-class", "Nimitz", "Arleigh Burke", "Virginia-class", "Columbia-class", "Type 26", "Type 45",
           "Queen Elizabeth", "Shahed", "Lancet"]
KIND = [("submarine", "submarine navy"), ("frigate", "frigate navy ship"), ("destroyer", "destroyer warship"),
        ("carrier", "HMS Queen Elizabeth R08"), ("carrier", "USS Gerald R. Ford CVN-78"), ("carrier", "aircraft carrier"),
        ("drone", "MQ-9 Reaper"), ("drone", "Bayraktar TB2"), ("ship", "USS destroyer underway at sea"), ("ship", "HMS frigate at sea"), ("navy", "USS destroyer underway at sea"), ("navy", "HMS frigate at sea"), ("drone", "military drone uav"),
        ("helicopter", "military helicopter"), ("bomber", "bomber aircraft"), ("fighter", "fighter jet"), ("jet", "fighter jet"),
        ("missile", "missile launch test"), ("rocket", "rocket artillery launch"), ("air defen", "air defense missile launcher"),
        ("howitzer", "self-propelled howitzer"), ("artillery", "howitzer artillery firing"), ("tank", "main battle tank"),
        ("radar", "military radar"), ("rifle", "soldier rifle training"), ("marine", "marines training exercise"),
        ("army", "army exercise armored vehicle"), ("air force", "air force fighter jet")]
MUST = {"ship": r"(USS|HMS|HMCS|HMAS|INS|destroyer|frigate|DDG|FFG)", "navy": r"(USS|HMS|HMCS|HMAS|INS|destroyer|frigate|DDG|FFG)",
        "carrier": r"(carrier|CVN|R08|R09|Queen[ _]Elizabeth|Prince[ _]of[ _]Wales|Gerald[ _]R)",
        "drone": r"(drone|UAV|UAS|Reaper|MQ-9|Bayraktar|TB2)"}
FREE = re.compile(r"^(CC0|CC BY(-SA)? [\d.]+|CC BY(-SA)?|Public domain|PD.*)", re.I)


def get(url, timeout=30, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def clean(s):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    return re.sub(r"\s+", " ", s).strip()


def stories():
    out, now = [], dt.datetime.now(dt.timezone.utc)
    for name, url in FEEDS:
        try:
            root = ET.fromstring(get(url))
        except Exception as e:
            print(f"feed {name}: {type(e).__name__}"); continue
        items = list(root.iter("item")); kept = 0
        for it in items:
            t = clean(it.findtext("title")); link = (it.findtext("link") or "").strip(); d = it.findtext("pubDate")
            desc = clean(it.findtext("description"))
            try:
                when = email.utils.parsedate_to_datetime(d)
            except Exception:
                continue
            if when.tzinfo is None:
                when = when.replace(tzinfo=dt.timezone.utc)
            age = (now - when).total_seconds() / 3600
            if not t or not link or age > 36 or age < 0:
                continue
            if t.startswith("Then ") or re.search(r"\b(declassified|archives?|in 19\d\d|in 200\d)\b", t + " " + desc[:200], re.I):
                continue   # history-from-the-archives pieces are not news
            if BAD.search(t + " " + desc) or not GOOD.search(t + " " + desc):
                continue
            out.append(dict(src=name, title=t, link=link, desc=desc, when=when)); kept += 1
        print(f"feed {name}: {len(items)} items, {kept} kept")
    def score(s):   # visual weapons stories first (a named system, then a kind of machine), newest first within a score
        t = s["title"]; sys_ = any(re.search(r"(?<![\w-])" + re.escape(x) + r"(?![\w])", t, re.I) for x in SYSTEMS)
        kind = any(k in t.lower() for k, _ in KIND)
        return (2 if sys_ else 0) + (1 if kind else 0)
    out.sort(key=lambda s: (score(s), s["when"]), reverse=True)
    return out


def commons(query, must=None):
    """first free-licence photo on Wikimedia Commons for the query -> (PIL image, credit) or None"""
    api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(
        action="query", format="json", generator="search", gsrsearch=f"{query} filetype:bitmap", gsrnamespace=6, gsrlimit=30,
        prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1400))
    for attempt in range(3):
        try:
            data = json.loads(get(api))
            if "query" not in data and "batchcomplete" not in data:
                raise RuntimeError(str(data.get("error") or data)[:160])
            break
        except Exception as e:
            print(f"commons {query!r}: {type(e).__name__} {getattr(e, 'code', '')} {e}, retry"); time.sleep(6 * (attempt + 1))
    else:
        return None
    pages = sorted((data.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    print(f"commons {query!r}: {len(pages)} files")
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata") or {}
        lic = clean((md.get("LicenseShortName") or {}).get("value", ""))
        if not FREE.match(lic) or ii.get("width", 0) < 900 or ii.get("height", 0) < 500:
            continue
        if re.search(r"(map|logo|diagram|chart|insignia|patch|seal|flag|drawing|svg|ceremony|portrait|group|museum|model|replica|exhibit|memorial|park)", p.get("title", ""), re.I):
            continue
        if must and not re.search(must, p.get("title", ""), re.I):
            continue
        when = clean((md.get("DateTimeOriginal") or md.get("DateTime") or {}).get("value", "")); yr = re.search(r"(19|20)\d\d", when)
        if not yr or int(yr.group()) < 2008:
            continue   # modern photos only: old/WW2 pictures would mislead on a news card
        who = clean((md.get("Artist") or {}).get("value", "")) + " " + clean((md.get("Credit") or {}).get("value", ""))
        if re.search(r"(tasnim|fars|mehr|irna|sputnik|ria novosti|tass|kremlin|mil\.ru)", who + " " + p.get("title", ""), re.I):
            continue   # agency watermarks / state media
        try:
            im = Image.open(io.BytesIO(get(ii.get("thumburl") or ii["url"], timeout=60))).convert("RGB")
        except Exception:
            continue
        sat = sum(im.convert("HSV").resize((64, 64)).split()[1].getdata()) / (64 * 64 * 255)
        if sat < 0.12:
            continue   # black-and-white / washed-out
        artist = clean((md.get("Artist") or {}).get("value", "")) or "unknown"
        return im, f"File photo: {artist[:60]}, {lic}, via Wikimedia Commons"
    return None


# named leaders: shown as a small round photo only when the story itself names them (or the White House for Trump)
LEADERS = [(r"\btrump\b|white house", "Donald_Trump", "TRUMP"), (r"\bputin\b|kremlin", "Vladimir_Putin", "PUTIN"),
           (r"zelensk", "Volodymyr_Zelenskyy", "ZELENSKYY"), (r"\bhegseth\b", "Pete_Hegseth", "HEGSETH"),
           (r"\bstarmer\b", "Keir_Starmer", "STARMER"), (r"\bxi jinping\b|\bpresident xi\b", "Xi_Jinping", "XI JINPING"),
           (r"\bnetanyahu\b", "Benjamin_Netanyahu", "NETANYAHU"), (r"\brutte\b", "Mark_Rutte", "RUTTE"),
           (r"\bmodi\b", "Narendra_Modi", "MODI"), (r"\bmacron\b", "Emmanuel_Macron", "MACRON"),
           (r"\bmerz\b", "Friedrich_Merz", "MERZ"), (r"erdo[gğ]an", "Recep_Tayyip_Erdoğan", "ERDOGAN"),
           (r"kim jong", "Kim_Jong_Un", "KIM JONG UN"), (r"khamenei", "Ali_Khamenei", "KHAMENEI"),
           (r"shehbaz|shahbaz", "Shehbaz_Sharif", "SHEHBAZ SHARIF"), (r"asim munir", "Asim_Munir", "ASIM MUNIR"),
           (r"\bvance\b", "JD_Vance", "VANCE"), (r"\brubio\b", "Marco_Rubio", "RUBIO")]


def leader(text):
    """(round-crop source image, label, credit) for the first leader the story names, from the Wikipedia lead photo if free"""
    for rx, page, label in LEADERS:
        if not re.search(rx, text, re.I):
            continue
        try:
            q = json.loads(get("https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(dict(
                action="query", format="json", prop="pageimages", piprop="name", redirects=1, titles=page))))
            name = next(iter(q["query"]["pages"].values())).get("pageimage")
            ii = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(
                action="query", format="json", titles="File:" + name, prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=600))))
            ii = next(iter(ii["query"]["pages"].values()))["imageinfo"][0]; md = ii.get("extmetadata") or {}
            lic = clean((md.get("LicenseShortName") or {}).get("value", ""))
            if not FREE.match(lic):
                print(f"leader {label}: licence {lic!r}, skipped"); continue
            im = Image.open(io.BytesIO(get(ii.get("thumburl") or ii["url"], timeout=60))).convert("RGB")
            artist = clean((md.get("Artist") or {}).get("value", "")) or "unknown"
            print(f"leader {label}: {name} ({lic})")
            return im, label, f"{label.title()} photo: {artist[:50]}, {lic}, via Wikimedia Commons"
        except Exception as e:
            print(f"leader {label}: {type(e).__name__} {e}")
    return None


def photo_for(title):
    for s in SYSTEMS:
        if re.search(r"(?<![\w-])" + re.escape(s) + r"(?![\w])", title, re.I):
            r = commons(s, must=re.escape(s).replace(r"\-", "[- ]?").replace(r"\ ", "[ _]"))
            if r:
                return r
    low = title.lower()
    for k, q in KIND:
        if k in low:
            r = commons(q, must=MUST.get(k, k.split()[0]))
            if r:
                return r
    return None


def card(st, photo, font, out, lead=None):
    """1080x1350 like the big news pages: full photo on top, black band, red tag, huge centred headline, source line"""
    W, H, PH = 1080, 1350, 930
    im = Image.new("RGB", (W, H), (8, 8, 10))
    if photo:
        p, _ = photo; s_ = max(W / p.width, PH / p.height); p = p.resize((int(p.width * s_) + 1, int(p.height * s_) + 1))
        x0 = (p.width - W) // 2; y0 = max(0, (p.height - PH) // 3); im.paste(p.crop((x0, y0, x0 + W, y0 + PH)), (0, 0))
    else:   # drawn radar scope when no free photo fits
        d0 = ImageDraw.Draw(im)
        for i in range(0, W, 60):
            d0.line([(i, 0), (i, PH)], fill=(18, 36, 30)); d0.line([(0, i), (W, i)], fill=(18, 36, 30))
        for r in range(90, 760, 110):
            d0.ellipse([W / 2 - r, 470 - r, W / 2 + r, 470 + r], outline=(40, 120, 85), width=3)
        d0.pieslice([W / 2 - 650, 470 - 650, W / 2 + 650, 470 + 650], -60, -20, fill=(30, 90, 60))
        d0.line([(W / 2, 470), (W / 2 + 560, 470 - 320)], fill=(110, 240, 160), width=6)
        for (x, y) in [(700, 300), (380, 620), (820, 560)]:
            d0.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(150, 255, 190))
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(330):   # photo fades into the black band
        d.line([(0, PH - 330 + y), (W, PH - 330 + y)], fill=(8, 8, 10, int(255 * (y / 330) ** 1.6)))
    F = lambda n: ImageFont.truetype(font, n)
    if photo:
        d.text((W - 40 - d.textlength("FILE PHOTO", font=F(28)), 36), "FILE PHOTO", font=F(28), fill=(255, 255, 255, 190))
    if lead:   # small round leader photo, bottom-left of the picture, with a name bar
        src, label, _ = lead; side = min(src.width, src.height); top = int(min(src.height - side, src.height * 0.04))
        face = src.crop(((src.width - side) // 2, top, (src.width - side) // 2 + side, top + side)).resize((250, 250))
        mask = Image.new("L", (250, 250), 0); ImageDraw.Draw(mask).ellipse([0, 0, 249, 249], fill=255)
        cx, cy = 50, PH - 520
        d.ellipse([cx - 9, cy - 9, cx + 259, cy + 259], fill="white"); im.paste(face, (cx, cy), mask)
        lw = d.textlength(label, font=F(38)); bx = cx + 125 - lw / 2 - 16
        d.rectangle([bx, cy + 236, bx + lw + 32, cy + 290], fill="#d71f1f"); d.text((bx + 16, cy + 238), label, font=F(38), fill="white")
    head = st["title"].upper()
    for size in (112, 100, 90, 80, 72, 64, 58, 52):
        lines = textwrap.wrap(head, width=max(10, int(1000 / (size * 0.44))))
        if len(lines) <= 4 and all(d.textlength(l, font=F(size)) <= 1000 for l in lines):
            break
    lh = int(size * 1.02); block = len(lines) * lh
    y = H - 112 - block   # headline sits in the band, bottom-aligned above the source line
    tag = "MILITARY NEWS"; tw = d.textlength(tag, font=F(50)); d.rectangle([(W - tw) / 2 - 34, y - 96, (W + tw) / 2 + 34, y - 22], fill="#d71f1f")
    d.text(((W - tw) / 2, y - 95), tag, font=F(50), fill="white")
    hi = max(1, len(lines) // 2)
    for i, l in enumerate(lines):
        w = d.textlength(l, font=F(size)); d.text(((W - w) / 2, y), l, font=F(size), fill="#ffd84a" if i < hi else "white"); y += lh
    src = f"{st['src'].upper()}  |  {st['when'].strftime('%d %b %Y').upper()}"; sw = d.textlength(src, font=F(34))
    d.text(((W - sw) / 2, H - 70), src, font=F(34), fill=(190, 190, 190))
    d.line([(60, H - 50), ((W - sw) / 2 - 24, H - 50)], fill=(200, 30, 30), width=3); d.line([((W + sw) / 2 + 24, H - 50), (W - 60, H - 50)], fill=(200, 30, 30), width=3)
    im.save(out, quality=92)


def multipart(fields, fname, data):
    b = "----newsbot" + str(random.random())[2:]; body = io.BytesIO()
    for k, v in fields.items():
        body.write(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    body.write(f"--{b}\r\nContent-Disposition: form-data; name=\"source\"; filename=\"{fname}\"\r\nContent-Type: image/jpeg\r\n\r\n".encode())
    body.write(data); body.write(f"\r\n--{b}--\r\n".encode())
    return body.getvalue(), f"multipart/form-data; boundary={b}"


def fb(path, tok, data=None, ctype=None, **p):
    p["access_token"] = tok; url = G + path + "?" + urllib.parse.urlencode(p)
    req = urllib.request.Request(url, data=data, headers={"Content-Type": ctype} if ctype else {}, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Facebook error {e.code}: {e.read().decode(errors='replace').replace(tok, '***')[:600]}")


def main():
    dry = os.environ.get("DRY", "0") == "1"; font = os.environ.get("FONT", "Anton-Regular.ttf"); os.makedirs("out", exist_ok=True)
    tags = os.environ.get("HASHTAGS", "#military #defence #news")
    posted = set()
    if not dry or os.environ.get("FB_USER_TOKEN"):
        user = os.environ["FB_USER_TOKEN"]; page = os.environ["FB_PAGE"]
        acc = [a for a in fb("me/accounts", user, fields="id,name,access_token", limit=100).get("data", []) if a["id"] == page]
        if not acc:
            raise SystemExit("page not found for this token")
        ptok = acc[0]["access_token"]
        for p in fb(f"{page}/posts", ptok, fields="message,created_time", limit=60).get("data", []):
            posted.update(re.findall(r"https?://\S+", p.get("message", "")))
            if not dry and "Source:" in p.get("message", ""):
                age = (dt.datetime.now(dt.timezone.utc) - dt.datetime.strptime(p["created_time"], "%Y-%m-%dT%H:%M:%S%z")).total_seconds() / 60
                if age < 50:
                    print(f"last news post {age:.0f} min ago: wait"); return
    cands = [s for s in stories() if s["link"] not in posted]
    print(f"{len(cands)} new stories")
    if not cands:
        print("nothing new to post"); return
    n = 3 if dry else 1
    for i, st in enumerate(cands[:n]):
        ph = photo_for(st["title"]); out = f"out/news-{i}.jpg"
        ld = leader(st["title"] + " " + st["desc"][:400]); card(st, ph, font, out, ld)
        summ = re.sub(r"\s*The post .*? (first )?appeared (first )?on .*$", "", st["desc"]).strip(); summ = (summ[:420].rsplit(". ", 1)[0] + ".") if len(summ) > 420 else summ
        cap = f"{st['title']}\n\n{summ}\n\nSource: {st['src']} - {st['link']}\n" + (ph[1] + "\n" if ph else "") + (ld[2] + "\n" if ld else "") + f"\n{tags}"
        open(out.replace(".jpg", ".txt"), "w").write(cap)
        print(f"[{st['src']}] {st['title']}  photo={'yes' if ph else 'radar card'}")
        if not dry:
            body, ct = multipart({"caption": cap, "published": "true"}, "news.jpg", open(out, "rb").read())
            r = fb(f"{page}/photos", ptok, data=body, ctype=ct)
            print("posted", r.get("post_id") or r.get("id"))
    if dry:   # preview of the leader badge even when no story names a leader
        ld = leader("trump"); card(cands[0], photo_for(cands[0]["title"]), font, "out/leader-test.jpg", ld)


if __name__ == "__main__":
    main()
