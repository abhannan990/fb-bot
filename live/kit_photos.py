"""Find free-licensed photos of players in cricket kit (batting, bowling, fielding) on Wikimedia Commons.

python -m live.kit_photos [slug ...] -> previews/kit-candidates/<slug>-<n>.jpg + candidates.json (for a person to pick)
"""
import io
import json
import os
import re
import sys
import time

import requests
from PIL import Image

API = "https://commons.wikimedia.org/w/api.php"
H = {"User-Agent": "fb-bot-kit-photos/1.0 (cricket stream player photos; https://github.com/abhannan990/fb-bot)"}
OUT = "previews/kit-candidates"
GOOD = re.compile(r"bat|bowl|field|cricket|odi|t20|test match|nets|practice|innings|wicket|psl|ipl|bbl|cpl|world cup|v |vs", re.I)
BAD = re.compile(r"award|ceremony|wedding|meet|launch|press|minister|president|event|premiere|signature|autograph|wax|statue|poster|logo|family|with fans|selfie|dinner|party|interview", re.I)
OK_LIC = re.compile(r"^(cc0|public domain|pd|cc by(-sa)? [0-9.]+|cc-by)", re.I)


def api(**p):
    for i in range(5):
        r = requests.get(API, params={"format": "json", **p}, headers=H, timeout=30)
        if r.status_code == 429:
            time.sleep(5 * (i + 1)); continue
        return r.json()
    return {}


def find(name, n=8):
    seen, out = set(), []
    for q in (f'"{name}" batting', f'"{name}" bowling', f'"{name}" cricket', f'"{name}"'):
        j = api(action="query", generator="search", gsrsearch=q, gsrnamespace=6, gsrlimit=40, prop="imageinfo",
                iiprop="url|size|extmetadata", iiurlwidth=900)
        for p in sorted((j.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
            t = p.get("title", ""); ii = (p.get("imageinfo") or [{}])[0]
            if t in seen or not t.lower().endswith((".jpg", ".jpeg", ".png")):
                continue
            seen.add(t)
            meta = ii.get("extmetadata", {})
            lic = (meta.get("LicenseShortName") or {}).get("value", "")
            desc = re.sub("<[^>]+>", " ", (meta.get("ImageDescription") or {}).get("value", ""))
            cats = (meta.get("Categories") or {}).get("value", "")
            text = f"{t} {desc} {cats}"
            last = name.split()[-1].lower()
            if last not in text.lower() or not OK_LIC.search(lic) or re.search(r"-nc|-nd", lic, re.I):
                continue
            if BAD.search(text) or not GOOD.search(text) or min(ii.get("width", 0), ii.get("height", 0)) < 500:
                continue
            out.append({"title": t, "url": ii.get("thumburl") or ii.get("url"), "page": ii.get("descriptionurl", ""),
                        "licence": lic, "author": re.sub("<[^>]+>", "", (meta.get("Artist") or {}).get("value", "")).strip(),
                        "desc": desc.strip()[:200]})
            if len(out) >= n:
                return out
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    idx = json.load(open("data/player_photos/index.json"))
    slugs = sys.argv[1:] or list(idx)
    allc = {}
    for s in slugs:
        name = idx.get(s, {}).get("name") or s.replace("-", " ").title()
        got = []
        for k, c in enumerate(find(name)):
            try:
                r = requests.get(c["url"], headers=H, timeout=60)
                im = Image.open(io.BytesIO(r.content)).convert("RGB")
            except Exception as e:
                print("fail", c["title"], e); continue
            im.thumbnail((900, 900))
            f = f"{OUT}/{s}-{k + 1}.jpg"; im.save(f, quality=88)
            c["file"] = f; got.append(c)
            time.sleep(0.5)
        allc[s] = got
        print(s, len(got), flush=True)
    json.dump(allc, open(f"{OUT}/candidates.json", "w"), indent=1)


if __name__ == "__main__":
    main()
