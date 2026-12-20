"""Reads news from RSS feeds, removes duplicates and banned topics, finds breaking stories."""
import calendar
import difflib
import hashlib
import html
import re
import time
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import urlparse, urlunparse

import feedparser
import requests

from .util import log

UA = "Mozilla/5.0 (compatible; NewsCardBot/1.0)"

SOURCE_NAMES = {
    "bbc": "BBC Sport", "espncricinfo": "ESPNcricinfo", "skysports": "Sky Sports", "theguardian": "The Guardian",
    "espn": "ESPN", "goal": "Goal", "90min": "90min", "football365": "Football365", "fourfourtwo": "FourFourTwo",
    "independent": "The Independent", "mirror": "Mirror", "wisden": "Wisden", "crictracker": "CricTracker",
    "cricketaddictor": "CricketAddictor", "dawn": "Dawn", "geo": "Geo News", "cricket": "cricket.com.au",
    "tribune": "The Express Tribune", "hindustantimes": "Hindustan Times",
    "autosport": "Autosport", "cbssports": "CBS Sports", "aljazeera": "Al Jazeera",
    "mmafighting": "MMA Fighting", "mmajunkie": "MMA Junkie", "motorsport": "Motorsport.com",
}


# Google News brings stories from thousands of sites. We only keep well-known sports media.
TRUSTED = ["bbc", "espn", "sky sports", "reuters", "associated press", "ap news", "the guardian", "the athletic",
           "cbs sports", "yahoo sports", "nbc sports", "fox sports", "goal", "marca", "as.com", "bleacher report",
           "cnn", "al jazeera", "the independent", "the telegraph", "mirror", "daily mail", "the sun", "evening standard",
           "times of india", "hindustan times", "ndtv", "dawn", "geo", "espncricinfo", "cricbuzz", "wisden",
           "formula 1", "formula1", "autosport", "motorsport", "the race", "planetf1", "ufc", "mma fighting",
           "mmajunkie", "atp tour", "wta", "nba.com", "nfl.com", "sporting news", "football london", "90min",
           "football365", "fourfourtwo", "talksport", "givemesport", "sportskeeda", "the times", "usa today",
           "si.com", "sports illustrated", "the ringer", "tennis.com", "golf digest", "pga tour", "boxing scene",
           "ring magazine", "dazn", "tnt sports", "fifa", "uefa", "icc", "pcb", "bcci", "arab news", "gulf news",
           "khaleej times", "the national", "express tribune", "news18", "india today", "firstpost",
           "crictracker", "cricket addictor", "cricketaddictor", "sportstar", "arynews", "ary news", "dunya", "samaa", "the news",
           "pakpassion", "cricket pakistan", "cricketpakistan", "cricket world", "rediff", "cricket.com.au",
           "england and wales cricket", "psl", "pakistan cricket", "telecom asia sport", "the cricketer"]
JUNK = re.compile(r"(university|college|high school|athletics announces|schedule announced|tickets? on sale|"
                  r"live stream|how to watch|tv channel|betting|odds|prediction|preview:|fantasy|mock draft|squads|all.access|"
                  r"podcast|quiz|ranking the|power rankings| \| |^[A-Z0-9-]+/?$)", re.I)


def _trusted(source):
    s = source.lower()
    return any(t in s for t in TRUSTED)


def _source_name(url):
    host = urlparse(url).netloc.lower().replace("www.", "")
    key = host.split(".")[0] if not host.startswith("feeds.bbci") else "bbc"
    return SOURCE_NAMES.get(key, host)


def _clean(text):
    text = re.sub(r"<[^>]+>", " ", html.unescape(text or ""))
    return re.sub(r"\s+", " ", text).strip()


def _norm_url(url):
    p = urlparse(url)
    return urlunparse((p.scheme, p.netloc.lower(), p.path.rstrip("/"), "", "", ""))


def norm_title(t):
    return re.sub(r"[^a-z0-9 ]", "", t.lower())


def similar(a, b):
    return difflib.SequenceMatcher(None, norm_title(a), norm_title(b)).ratio() > 0.72


def feed_list(niche):
    """feeds can be a plain list, or grouped by sport: {football: [...], cricket: [...]}"""
    f = niche["feeds"]
    if isinstance(f, dict):
        return [(sport, u) for sport, urls in f.items() for u in (urls or [])]
    return [("general", u) for u in f]


def _feed_image(e):
    """Big photo that some feeds attach to each story (Cricinfo 1400px, Wisden 1200px, BBC...)."""
    best, best_w = "", 0
    for m in (e.get("media_content") or []) + (e.get("media_thumbnail") or []):
        url = m.get("url", "")
        if not url or (m.get("medium") and m.get("medium") != "image"):
            continue
        url = re.sub(r"/standard/\d+/", "/standard/1024/", url)  # BBC: ask for the big version
        w = int(m.get("width") or 0) or (1024 if "/standard/1024/" in url else 500)
        if w > best_w:
            best, best_w = url, w
    for l in e.get("links", []):
        if (l.get("type") or "").startswith("image/") and not best:
            best = l.get("href", "")
    if best.startswith("http://p.imgci.com"):
        best = best.replace("http://", "https://")
    return best if best_w >= 600 or "1024" in best else ""


def _read_feed(item):
    sport, url = item
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=20)
        r.raise_for_status()
        d = feedparser.parse(r.content)
        if not d.entries:
            return url, [], "no stories"
    except Exception as e:  # dead feed: skip it, never crash the bot
        return url, [], str(e)[:80]
    items = []
    for e in d.entries[:40]:
        link, title = e.get("link", ""), _clean(e.get("title", ""))
        if not link or not title:
            continue
        ts = e.get("published_parsed") or e.get("updated_parsed")
        source = _source_name(url)
        if "news.google.com" in url:  # Google News: real site name is in <source>, title ends with " - Site"
            source = (e.get("source") or {}).get("title") or source
            title = re.sub(r"\s+-\s+[^-]+$", "", title)
            if not _trusted(source):
                continue
        if JUNK.search(title) or len(title.split()) < 4:
            continue
        items.append({
            "image": _feed_image(e),
            "id": hashlib.sha1(_norm_url(link).encode()).hexdigest()[:16],
            "title": title,
            "summary": _clean(e.get("summary", ""))[:600],
            "url": link,
            "source": source,
            "published": calendar.timegm(ts) if ts else time.time(),
            "sport": sport,
        })
    return url, items, None


def fetch_candidates(cfg, state):
    """Return fresh, not-yet-posted, allowed stories, newest first, grouped by topic."""
    niche = cfg["n"]
    feeds = feed_list(niche)
    with ThreadPoolExecutor(max_workers=16) as pool:
        results = list(pool.map(_read_feed, feeds))
    stories, dead = [], []
    for url, items, err in results:
        stories += items
        if err:
            dead.append(f"{url} ({err})")
    log(f"Read {len(feeds) - len(dead)}/{len(feeds)} feeds, {len(stories)} stories")
    for d in dead:
        log(f"  feed problem: {d}")

    max_age = cfg["max_story_age_hours"] * 3600
    seen_ids = {s["id"] for s in state["seen"]}
    seen_titles = [s["title"] for s in state["seen"][-300:]]
    banned = [w.lower() for w in niche.get("banned_words", [])]
    now = time.time()

    # matches we already posted a result card for: skip news reports of the same match for 4 hours
    done_matches = [m["teams"] for m in state.get("results_posted", []) if now - m["ts"] < 4 * 3600]

    stories.sort(key=lambda s: s["published"])  # oldest first, so a cluster keeps its earliest report
    clusters = []
    for s in stories:
        if now - s["published"] > max_age or s["id"] in seen_ids:
            continue
        text = f" {s['title']} {s['summary']} ".lower()
        if any(re.search(rf"\b{re.escape(w)}", text) for w in banned):  # also catches "raped", "abused"...
            continue
        if any(similar(s["title"], t) for t in seen_titles):
            continue
        if any(all(t.lower() in text for t in teams) for teams in done_matches):
            continue
        for c in clusters:  # same story from another site -> join its cluster
            if similar(s["title"], c["title"]):
                c["sources"].add(s["source"])
                if c["sport"] == "general":
                    c["sport"] = s["sport"]
                c["latest"] = max(c["latest"], s["published"])
                c["also"].append(s)
                break
        else:
            clusters.append({**s, "sources": {s["source"]}, "latest": s["published"], "also": []})
    clusters.sort(key=lambda c: (len(c["sources"]), c["latest"]), reverse=True)
    return clusters


def is_breaking(story, cfg):
    b = cfg.get("breaking", {})
    if not b.get("enabled"):
        return False
    if time.time() - story["published"] > b["max_age_minutes"] * 60:
        return False
    if len(story["sources"]) >= b["min_sources"]:
        return True
    title = story["title"].lower()
    return any(re.search(rf"\b{re.escape(k.lower())}\b", title) for k in b["keywords"])


class _P(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inp, self.parts = False, []

    def handle_starttag(self, tag, attrs):
        if tag == "p":
            self.inp = True

    def handle_endtag(self, tag):
        if tag == "p":
            self.inp = False

    def handle_data(self, data):
        if self.inp and data.strip():
            self.parts.append(data.strip())


def resolve_url(url):
    """Google News links hide the real article behind a redirect page. Find the real link (best effort)."""
    if "news.google.com" not in url:
        return url
    try:
        import json as _json
        aid = urlparse(url).path.rstrip("/").split("/")[-1]
        page = requests.get(f"https://news.google.com/articles/{aid}", headers={"User-Agent": UA}, timeout=15).text
        sg = re.search(r'data-n-a-sg="([^"]+)"', page)
        ts = re.search(r'data-n-a-ts="([^"]+)"', page)
        if not (sg and ts):
            return url
        inner = ('["garturlreq",[["X","X",["X","X"],null,null,1,1,"US:en",null,1,null,null,null,null,null,0,1],'
                 f'"X","X",1,[1,1,1],1,1,null,0,0,null,0],"{aid}",{ts[1]},"{sg[1]}"]')
        body = {"f.req": _json.dumps([[["Fbv4je", inner, None, "generic"]]])}
        r = requests.post("https://news.google.com/_/DotsSplashUi/data/batchexecute", data=body, timeout=15,
                          headers={"User-Agent": UA, "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8"})
        m = re.search(r'garturlres\\",\\"(https?://[^"\\]+)', r.text)
        return m[1] if m else url
    except Exception:
        return url


def page_image(url):
    """The article's own main photo (og:image), e.g. a big action shot of the player."""
    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                                       "(KHTML, like Gecko) Chrome/124 Safari/537.36"}, timeout=20)
        head = r.text[:300000]
    except Exception:
        return ""
    for pat in (r'<meta[^>]+(?:property|name)=["\'](?:og:image|og:image:url|twitter:image)["\'][^>]*content=["\']([^"\']+)',
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\'](?:og:image|twitter:image)'):
        m = re.search(pat, head, re.I)
        if m:
            img = html.unescape(m[1]).strip()
            if img.startswith("//"):
                img = "https:" + img
            if re.search(r"logo|default|placeholder|fallback|favicon|sprite", img, re.I):
                return ""
            return img
    return ""


def article_text(url, limit=3000):
    """Best effort: grab the article's paragraphs so the AI has real facts to use."""
    try:
        r = requests.get(url, headers={"User-Agent": UA}, timeout=20, allow_redirects=True)
        p = _P()
        p.feed(r.text)
        text = " ".join(x for x in p.parts if len(x) > 40)
        return text[:limit]
    except Exception:
        return ""
