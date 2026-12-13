"""Find small or inactive YouTube restoration / factory channels to ask for permission.

  python scout.py            -> output/scout/creators.csv and creators.md

Read-only: uses yt-dlp search and public channel pages (no login, no API key).
"""
import csv
import datetime as dt
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

from yt_dlp import YoutubeDL

QUERIES = [
    "rusty tool restoration", "old tool restoration", "rusty knife restoration", "antique restoration rusty",
    "vise restoration", "axe restoration", "old lighter restoration", "rusty lock restoration",
    "toy car restoration", "restoration asmr no talking", "rusty plane restoration", "old pliers restoration",
    "antique lamp restoration", "rusty hammer restoration", "old padlock restoration", "blowtorch restoration",
    "how it's made factory process", "factory mass production satisfying", "amazing factory process",
    "making process factory", "forging process factory", "manufacturing process satisfying",
]
PK_QUERIES = [
    "pakistani factory making process", "making process in pakistan", "amazing skills pakistan workshop",
    "sialkot factory manufacturing", "gujranwala factory process", "lahore factory making", "karachi workshop restoration",
    "pakistan old engine restoration", "pakistani mechanic restoration", "how it's made pakistan", "pakistani hands skills",
    "truck art pakistan making", "pakistan steel factory process", "peshawar factory making", "pakistan forging process",
    "faisalabad factory process", "pakistani craftsman making", "restoration pakistan rusty",
]
PAYOFF_QUERIES = [  # videos where something actually happens (rescue, crash repair, extreme load, transformation)
    "truck accident recovery pakistan", "overturned truck lifting crane pakistan", "pakistani mechanic rebuild accident car",
    "accident truck repair pakistan", "rusty engine rebuild pakistan", "crane recovery pakistan", "heavy load truck pakistan dangerous",
    "broken crankshaft repair pakistan", "lathe machine amazing repair pakistan", "welding broken part pakistan",
    "bus accident repair pakistan", "tractor restoration pakistan", "old car restoration pakistan", "damaged truck chassis repair",
    "amazing repair skills pakistan", "dangerous truck recovery", "engine rebuild from scrap pakistan",
]
PER_QUERY = 40
OUT = Path("status")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"(?:\+?92|0)3\d{2}[\s-]?\d{7}")


def last_upload(channel_id):
    """Newest upload date from the channel's public RSS feed (works without login, unlike video pages)."""
    try:
        r = requests.get(f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}", timeout=20,
                         headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code != 200:
            return None
        ns = {"a": "http://www.w3.org/2005/Atom"}
        dates = [e.findtext("a:published", namespaces=ns) for e in ET.fromstring(r.content).findall("a:entry", ns)]
        dates = [d[:10] for d in dates if d]
        return dt.date.fromisoformat(max(dates)) if dates else None
    except Exception:
        return None


def main():
    payoff = "payoff" in sys.argv[1:]
    pk = "pk" in sys.argv[1:] or payoff
    queries = PAYOFF_QUERIES if payoff else (PK_QUERIES if pk else QUERIES)
    OUT.mkdir(parents=True, exist_ok=True)
    flat = YoutubeDL({"quiet": True, "extract_flat": True, "skip_download": True, "ignoreerrors": True})
    chans = {}
    for q in queries:
        res = flat.extract_info(f"ytsearch{PER_QUERY}:{q}", download=False) or {}
        for e in res.get("entries") or []:
            if not e or not e.get("channel_id"):
                continue
            c = chans.setdefault(e["channel_id"], {"id": e["channel_id"], "name": e.get("channel") or e.get("uploader"),
                                                    "hits": 0, "views": [], "queries": set()})
            c["hits"] += 1
            c["views"].append(e.get("view_count") or 0)
            c["queries"].add(q)
        print(f"{q}: {len(chans)} channels so far", flush=True)

    ranked = sorted(chans.values(), key=lambda c: -max(c["views"] or [0]))[:80]
    rows = []
    today = dt.date.today()
    name = "creators_payoff" if payoff else ("creators_pk" if pk else "creators")
    chan_dl = YoutubeDL({"quiet": True, "extract_flat": True, "skip_download": True, "ignoreerrors": True,
                         "playlistend": 30, "socket_timeout": 20})  # only the newest 30 videos: listing whole channels was too slow
    for i, c in enumerate(ranked):
        url = f"https://www.youtube.com/channel/{c['id']}/videos"
        info = chan_dl.extract_info(url, download=False)
        if not info:
            continue
        ents = [e for e in (info.get("entries") or []) if e][:30]
        last = last_upload(c["id"])
        desc = info.get("description") or ""
        vids_views = sorted([e.get("view_count") or 0 for e in ents], reverse=True)
        rows.append({
            "channel": c["name"], "url": f"https://www.youtube.com/channel/{c['id']}",
            "subscribers": info.get("channel_follower_count"),
            "last_upload": str(last) if last else "",
            "days_since_upload": (today - last).days if last else "",
            "top_video_views": vids_views[0] if vids_views else 0,
            "median_recent_views": vids_views[len(vids_views) // 2] if vids_views else 0,
            "videos_seen": len(ents),
            "email_in_about": ", ".join(sorted(set(EMAIL.findall(desc))))[:120],
            "phone_in_about": ", ".join(sorted(set(PHONE.findall(desc))))[:80],
            "mentions_facebook": "facebook.com" in desc.lower() or "fb.com" in desc.lower(),
            "found_by": "; ".join(sorted(c["queries"]))[:120],
        })
        print(f"[{i + 1}/{len(ranked)}] {c['name']}: subs {info.get('channel_follower_count')}, last {last}", flush=True)
        if len(rows) % 10 == 0:
            save(rows, name)  # partial results survive a timeout

    if not rows:
        print("no channels found (YouTube may be blocking this server)")
        return
    save(rows, name)
    print(f"saved {len(rows)} channels to {OUT.resolve()}")


def save(rows, name):
    with open(OUT / f"{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (OUT / f"{name}.json").write_text(json.dumps(rows, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
