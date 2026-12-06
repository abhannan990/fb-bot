"""Real stadium crowd recordings for the stream's background sound, from Wikimedia Commons (free licences).

python -m live.crowd -> assets/crowd/<slug>.<ext> (+ credits in assets/crowd/CREDITS.md)
"""
import os
import re
import time

import requests

API = "https://commons.wikimedia.org/w/api.php"
H = {"User-Agent": "fb-bot-crowd/1.0 (cricket stream ambience)"}
OUT = "assets/crowd"
QUERIES = ["crowd", "audience", "applause", "cheering", "stadium", "match atmosphere", "spectators", "cricket crowd", "cricket stadium crowd", "stadium crowd ambience", "crowd cheering stadium",
           "football crowd", "crowd applause", "stadium atmosphere", "crowd roar", "fans cheering", "crowd noise"]
OK_LIC = ("cc0", "public domain", "pd", "cc by", "cc-by")
EXT = (".ogg", ".oga", ".wav", ".flac", ".mp3", ".opus")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:70]


def api(**p):
    for i in range(5):
        r = requests.get(API, params={"format": "json", **p}, headers=H, timeout=30)
        if r.status_code == 429:
            time.sleep(5 * (i + 1)); continue
        return r.json()
    return {}


def main():
    os.makedirs(OUT, exist_ok=True)
    seen, credits = set(), []
    for q in QUERIES:
        j = api(action="query", generator="search", gsrsearch=f"{q} filemime:audio", gsrnamespace=6, gsrlimit=50,
                prop="imageinfo|videoinfo", iiprop="url|size|extmetadata|mediatype", viprop="size")
        for p in (j.get("query") or {}).get("pages", {}).values():
            t = p.get("title", ""); ii = (p.get("imageinfo") or [{}])[0]
            if t in seen or not t.lower().endswith(EXT):
                continue
            seen.add(t)
            meta = ii.get("extmetadata", {})
            lic = (meta.get("LicenseShortName") or {}).get("value", "")
            dur = float(ii.get("duration") or 0)
            print("cand", t, round(dur), lic, ii.get("size"))
            if not lic.lower().startswith(OK_LIC) or "-nc" in lic.lower() or "-nd" in lic.lower():
                continue
            if (dur and dur < 8) or ii.get("size", 0) > 40e6:
                continue
            name = slug(t.split(":", 1)[1].rsplit(".", 1)[0]) + "." + t.rsplit(".", 1)[1].lower()
            r = requests.get(ii["url"], headers=H, timeout=120)
            if r.status_code != 200:
                continue
            open(f"{OUT}/{name}", "wb").write(r.content)
            author = re.sub("<[^>]+>", "", (meta.get("Artist") or {}).get("value", "")).strip()
            desc = re.sub("<[^>]+>", "", (meta.get("ImageDescription") or {}).get("value", "")).strip()[:160]
            credits.append(f"- `{name}` ({dur:.0f}s): [{t}]({ii.get('descriptionurl', '')}), {author}, {lic}. {desc}")
            print("got", name, round(dur), lic)
            time.sleep(1)
    open(f"{OUT}/CREDITS.md", "w").write("# Crowd sound credits (Wikimedia Commons)\n\n" + "\n".join(credits) + "\n")


if __name__ == "__main__":
    main()
