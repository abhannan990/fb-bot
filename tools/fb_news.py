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


USED = set()   # Commons file pages already on the page (from captions) or used in this run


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
        link = "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(p.get("title", "").replace(" ", "_"))
        if link in USED:
            continue   # never the same photo twice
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
        USED.add(link)
        return im, f"File photo: {artist[:60]}, {lic}, Wikimedia Commons {link}"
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


COUNTRIES = [(r"\b((?-i:U\.?S\.?)|united states|american|pentagon|usaf|marine corps)\b", "United_States"),
             (r"\b((?-i:UK|U\.K\.|RAF|MoD|MOD|HMS)|britain|british|royal navy)\b", "the_United_Kingdom"), (r"\bindia(n)?\b|\b(?-i:INS)\b", "India"),
             (r"\bcanad(a|ian)\b|\b(?-i:HMCS)\b", "Canada"), (r"\brussia(n)?\b", "Russia"), (r"\bukrain(e|ian)\b", "Ukraine"),
             (r"\bchina\b|\bchinese\b|\b(?-i:PLA)\b", "the_People's_Republic_of_China"), (r"\bisrael(i)?\b|\b(?-i:IDF)\b", "Israel"),
             (r"\biran(ian)?\b", "Iran"), (r"\bpakistan(i)?\b", "Pakistan"), (r"\bgerman(y)?\b|\bbundeswehr\b", "Germany"),
             (r"\bfrance\b|\bfrench\b", "France"), (r"\bjapan(ese)?\b", "Japan"), (r"\bsouth korea(n)?\b", "South_Korea"),
             (r"\btaiwan(ese)?\b", "the_Republic_of_China"), (r"\baustralia(n)?\b|\b(?-i:HMAS)\b", "Australia"),
             (r"\bpoland\b|\bpolish\b", "Poland"), (r"\bturk(ey|iye|ish)\b", "Turkey"), (r"\b(?-i:NATO)\b", "NATO"),
             (r"\bnorth korea(n)?\b", "North_Korea"), (r"\bsaudi\b", "Saudi_Arabia"), (r"\bital(y|ian)\b", "Italy"),
             (r"\bsweden\b|\bswedish\b", "Sweden"), (r"\bnorway\b|\bnorwegian\b", "Norway"), (r"\bphilippine", "the_Philippines")]


def flag(text):
    """(flag image, label, credit) for the first country the HEADLINE names (then the summary)"""
    for rx, name in COUNTRIES:
        if not re.search(rx, text, re.I):
            continue
        try:
            q = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(
                action="query", format="json", titles=f"File:Flag of {name.replace('_', ' ')}.svg", prop="imageinfo",
                iiprop="url", iiurlwidth=700))))
            ii = next(iter(q["query"]["pages"].values()))["imageinfo"][0]
            im = Image.open(io.BytesIO(get(ii["thumburl"], timeout=60))).convert("RGB")
            print(f"flag {name}"); return im, None, None
        except Exception as e:
            print(f"flag {name}: {type(e).__name__} {e}")
    return None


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


SHIP = re.compile(r"\b(INS|HMS|HMCS|HMAS|HMNZS|USS|USNS|JS|ROKS|PNS|FS|HNLMS|ITS|TCG|KRI|BRP)\s+([A-Z][\w'-]+(?:\s[A-Z][\w'-]+)?)")


NAVY = [(r"\bindia(n)?\b|\b(?-i:INS)\b", "INS"), (r"\bcanad(a|ian)\b|\b(?-i:HMCS)\b", "HMCS"),
        (r"\baustralia(n)?\b|\b(?-i:HMAS)\b", "HMAS"), (r"\b((?-i:UK|HMS)|britain|british|royal navy)\b", "HMS"),
        (r"\bnew zealand\b", "HMNZS"), (r"\bjapan(ese)?\b", "JS"), (r"\bsouth korea(n)?\b", "ROKS"), (r"\bpakistan(i)?\b", "PNS"),
        (r"\bturk(ey|iye|ish)\b", "TCG"), (r"\bphilippine", "BRP"), (r"\b((?-i:US|U\.S\.|USS)|american|united states)\b", "USS")]


def photo_for(title):
    m = SHIP.search(title)
    if m:
        r = commons(f"{m.group(1)} {m.group(2)}", must=re.escape(m.group(2).split()[0]))
        if r:
            return r
    for s in SYSTEMS:
        if re.search(r"(?<![\w-])" + re.escape(s) + r"(?![\w])", title, re.I):
            r = commons(s, must=re.escape(s).replace(r"\-", "[- ]?").replace(r"\ ", "[ _]"))
            if r:
                return r
    low = title.lower()
    navy = [pre for rx, pre in NAVY if re.search(rx, title, re.I)]
    if navy and re.search(r"\b(ship|navy|naval|frigate|destroyer|submarine|carrier|craft|vessel|corvette|patrol)", low):
        r = commons(f"{navy[0]} ship at sea", must=r"\b" + navy[0] + r"\b")   # that country's own ships only
        return r
    for k, q in KIND:
        if k in low:
            r = commons(q, must=MUST.get(k, k.split()[0]))
            if r:
                return r
    return None


def fit_words(d, words, font, maxw):
    lines, cur = [], []
    for w in words:
        if cur and d.textlength(" ".join(x for x, _ in cur + [w]), font=font) > maxw:
            lines.append(cur); cur = []
        cur.append(w)
    return lines + ([cur] if cur else [])


def hot_words(title):
    """words of the headline to paint yellow: systems, ship names, countries, leaders, numbers, money"""
    spans = []
    pats = [re.escape(x) for x in SYSTEMS] + [r"\b(INS|HMS|HMCS|HMAS|USS|USNS)\s+[A-Z][\w'-]+", r"[$£€]?\d[\d,.]*(\s?(%|bn|billion|million)\b)?"]
    pats += [rx for rx, _ in COUNTRIES] + [rx for rx, _, _ in LEADERS]
    for pt in pats:
        for m in re.finditer(pt, title, re.I):
            spans.append((m.start(), m.end()))
    out, pos = [], 0
    for w in title.split():
        i = title.index(w, pos); pos = i + len(w)
        out.append((w, any(a < pos and i < b for a, b in spans)))
    if not any(h for _, h in out):   # nothing named: light up the first 3 words
        out = [(w, k < 3) for k, (w, _) in enumerate(out)]
    return out


def card(st, photo, font, out, lead=None):
    """1080x1350 v2 (person 20 Dec: richer, like big news pages): photo on top with a round inset (leader or flag),
    divider with tag, mixed-case headline with key words in yellow, one-line fact from the story, source line"""
    W, H, PH = 1080, 1350, 800
    im = Image.new("RGB", (W, H), (6, 6, 8))
    if photo:
        p, _ = photo; s_ = max(W / p.width, PH / p.height); p = p.resize((int(p.width * s_) + 1, int(p.height * s_) + 1))
        x0 = (p.width - W) // 2; y0 = max(0, (p.height - PH) // 3); im.paste(p.crop((x0, y0, x0 + W, y0 + PH)), (0, 0))
    else:   # drawn radar scope when no free photo fits
        d0 = ImageDraw.Draw(im)
        for i in range(0, W, 60):
            d0.line([(i, 0), (i, PH)], fill=(18, 36, 30)); d0.line([(0, i), (W, i)], fill=(18, 36, 30))
        for r in range(90, 700, 110):
            d0.ellipse([W / 2 + 120 - r, 420 - r, W / 2 + 120 + r, 420 + r], outline=(40, 120, 85), width=3)
        d0.pieslice([W / 2 + 120 - 650, 420 - 650, W / 2 + 120 + 650, 420 + 650], -60, -20, fill=(30, 90, 60))
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(120):   # soft fade at the bottom of the photo
        d.line([(0, PH - 120 + y), (W, PH - 120 + y)], fill=(6, 6, 8, int(255 * (y / 120) ** 1.8)))
    def F(n, wt="Bold"):
        f = ImageFont.truetype(font, n)
        try:
            f.set_variation_by_name(wt)
        except Exception:
            pass
        return f
    if photo:
        d.text((W - 36 - d.textlength("FILE PHOTO", font=F(24, "Medium")), 30), "FILE PHOTO", font=F(24, "Medium"), fill=(255, 255, 255, 200))
    if lead:   # round inset like the big pages: leader the story names, else the country's flag
        src, label, _ = lead; R = 400
        if label:
            side = min(src.width, src.height); top = int(min(src.height - side, src.height * 0.03))
            face = src.crop(((src.width - side) // 2, top, (src.width - side) // 2 + side, top + side))
        else:
            side = min(src.width, src.height); face = src.crop(((src.width - side) // 2, (src.height - side) // 2, (src.width + side) // 2, (src.height + side) // 2))
        face = face.resize((R, R)); mask = Image.new("L", (R, R), 0); ImageDraw.Draw(mask).ellipse([0, 0, R - 1, R - 1], fill=255)
        cx, cy = 34, 150
        d.ellipse([cx - 10, cy - 10, cx + R + 10, cy + R + 10], fill="white"); im.paste(face, (cx, cy), mask)
        if label:
            lw = d.textlength(label, font=F(40)); bx = cx + R / 2 - lw / 2 - 18
            d.rounded_rectangle([bx, cy + R - 30, bx + lw + 36, cy + R + 30], 8, fill="#d71f1f"); d.text((bx + 18, cy + R - 32), label, font=F(40), fill="white")
    # divider with the tag in the middle
    yd = PH + 22; tag = "MILITARY NEWS"; tw = d.textlength(tag, font=F(30))
    d.line([(24, yd), (W / 2 - tw / 2 - 40, yd)], fill="white", width=2); d.line([(W / 2 + tw / 2 + 40, yd), (W - 24, yd)], fill="white", width=2)
    d.rounded_rectangle([W / 2 - tw / 2 - 24, yd - 26, W / 2 + tw / 2 + 24, yd + 26], 6, fill="#d71f1f")
    d.text((W / 2 - tw / 2, yd - 25), tag, font=F(30), fill="white")
    # headline + fact line, sized to fill the band
    words = hot_words(st["title"].strip())
    fact = re.sub(r"\s*\([^)]{1,30}\)", "", st.get("fact", "")).replace("[…]", "").replace("…", "").strip()
    sents = re.split(r"(?<![A-Z][a-z]{2}\.)(?<![A-Z]\.)(?<=[.!?])\s+(?=[A-Z])", fact); fact = sents[0] if sents else ""
    if len(fact) > 190 or not fact.endswith((".", "!", "?")):
        fact = fact[:190].rsplit(" ", 1)[0].rstrip(",;:") + "..."
    top, bottom = yd + 52, H - 84
    for size in (84, 78, 72, 66, 60, 56, 52, 48, 44):
        hf = F(size); lines = fit_words(d, words, hf, 1010); lh = int(size * 1.16)
        ff = F(max(30, int(size * 0.46)), "Regular"); flines = textwrap.wrap(fact, width=int(1000 / (ff.size * 0.43))) if fact else []
        fl = int(ff.size * 1.3); hgt = len(lines) * lh + (18 + len(flines) * fl if flines else 0)
        if hgt <= bottom - top and len(flines) <= 3:
            break
    y = top + (bottom - top - hgt) // 2
    for ln in lines:
        x = (W - d.textlength(" ".join(w for w, _ in ln), font=hf)) / 2
        for w, hot in ln:
            d.text((x + 3, y + 3), w, font=hf, fill=(0, 0, 0, 160)); d.text((x, y), w, font=hf, fill="#ffd400" if hot else "white")
            x += d.textlength(w + " ", font=hf)
        y += lh
    if flines:
        y += 18
        for fl_ in flines:
            d.text(((W - d.textlength(fl_, font=ff)) / 2, y), fl_, font=ff, fill=(200, 200, 205)); y += fl
    src = f"{st['src'].upper()}  |  {st['when'].strftime('%d %b %Y').upper()}"; sf = F(28, "Medium"); sw = d.textlength(src, font=sf)
    d.text(((W - sw) / 2, H - 56), src, font=sf, fill=(160, 160, 165))
    d.line([(60, H - 40), ((W - sw) / 2 - 24, H - 40)], fill=(200, 30, 30), width=3); d.line([((W + sw) / 2 + 24, H - 40), (W - 60, H - 40)], fill=(200, 30, 30), width=3)
    im.save(out, quality=93)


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
            USED.update(re.findall(r"https://commons\.wikimedia\.org/wiki/\S+", p.get("message", "")))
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
        summ = re.sub(r"\s*The post .*? (first )?appeared (first )?on .*$", "", st["desc"]).strip(); summ = (summ[:420].rsplit(". ", 1)[0] + ".") if len(summ) > 420 else summ
        st["fact"] = summ
        ld = leader(st["title"] + " " + summ[:400]) or flag(st["title"]) or flag(summ[:300]); card(st, ph, font, out, ld)
        cap = f"{st['title']}\n\n{summ}\n\nSource: {st['src']} - {st['link']}\n" + (ph[1] + "\n" if ph else "") + (ld[2] + "\n" if ld and ld[2] else "") + f"\n{tags}"
        open(out.replace(".jpg", ".txt"), "w").write(cap)
        print(f"[{st['src']}] {st['title']}  photo={'yes' if ph else 'radar card'}")
        if not dry:
            body, ct = multipart({"caption": cap, "published": "true"}, "news.jpg", open(out, "rb").read())
            r = fb(f"{page}/photos", ptok, data=body, ctype=ct)
            print("posted", r.get("post_id") or r.get("id"))
    if dry:   # preview of the leader badge even when no story names a leader
        c0 = dict(cands[0], fact=cands[0].get("fact", "")); card(c0, photo_for(c0["title"]), font, "out/leader-test.jpg", leader("trump"))


if __name__ == "__main__":
    main()
