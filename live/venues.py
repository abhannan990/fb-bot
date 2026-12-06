"""Real stadium photos for the stream background, from Wikimedia Commons (free licences).

python -m live.venues ["Venue name" ...] -> assets/venues/<slug>.jpg (+ credits in assets/venues/CREDITS.md)
"""
import json
import os
import re
import sys
import time

import requests

API = "https://commons.wikimedia.org/w/api.php"
H = {"User-Agent": "fb-bot-venues/1.0 (cricket stream backgrounds)"}
OUT = "assets/venues"
DEFAULT = ["Dubai International Cricket Stadium", "Sheikh Zayed Cricket Stadium", "Sharjah Cricket Stadium",
           "Gaddafi Stadium", "National Stadium Karachi", "Rawalpindi Cricket Stadium"]
BAD = ("logo", "map", "plan", "svg", "diagram", "ticket", "flag", "seal")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def api(**p):
    for i in range(5):
        r = requests.get(API, params={"format": "json", **p}, headers=H, timeout=30)
        if r.status_code == 429:
            time.sleep(5 * (i + 1)); continue
        return r.json()
    return {}


def find(venue, n=3):
    j = api(action="query", generator="search", gsrsearch=f"{venue} cricket", gsrnamespace=6, gsrlimit=30,
            prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1920)
    pages = sorted((j.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    out = []
    for p in pages:
        t = p.get("title", "").lower()
        ii = (p.get("imageinfo") or [{}])[0]
        if not t.endswith((".jpg", ".jpeg")) or any(b in t for b in BAD):
            continue
        if ii.get("width", 0) < 1600 or ii.get("width", 0) < ii.get("height", 1) * 1.2:   # wide photos only
            continue
        meta = ii.get("extmetadata", {})
        out.append({"title": p["title"], "url": ii.get("thumburl") or ii.get("url"),
                    "author": re.sub("<[^>]+>", "", (meta.get("Artist") or {}).get("value", "")).strip(),
                    "licence": (meta.get("LicenseShortName") or {}).get("value", "")})
        if len(out) >= n:
            break
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    credits = []
    for v in sys.argv[1:] or DEFAULT:
        for k, c in enumerate(find(v)):
            path = f"{OUT}/{slug(v)}-{k + 1}.jpg"
            r = requests.get(c["url"], headers=H, timeout=60)
            if r.ok and r.headers.get("content-type", "").startswith("image"):
                open(path, "wb").write(r.content)
                credits.append(f"- {os.path.basename(path)}: {c['title']} by {c['author'] or 'unknown'} ({c['licence']})")
                print("saved", path, c["title"])
            time.sleep(1)
    with open(f"{OUT}/CREDITS.md", "a") as f:
        f.write("\n".join(credits) + "\n")


if __name__ == "__main__":
    main()
