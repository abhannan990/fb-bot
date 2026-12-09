"""Earth & Space Today: the day's real events from free public data, ranked by how good a Short each one makes.

Sources (all free, no paid key):
- NASA/JPL close approaches (ssd-api.jpl.nasa.gov/cad.api): asteroids passing Earth in the next days
- The Space Devs Launch Library 2 (ll.thespacedevs.com, free tier 15 calls/hour): rocket launches
- USGS earthquake feeds (earthquake.usgs.gov): earthquakes of the last day
- NOAA SWPC (services.swpc.noaa.gov): geomagnetic (aurora) forecast and the live aurora oval
- NASA EONET (eonet.gsfc.nasa.gov): open storms, wildfires and volcanoes

  python -m explainer.today            # print today's stories, best first
  python -m explainer.today --json f   # and save them
"""
import argparse
import datetime as dt
import json
import math

import requests

from bot.util import log

UA = {"User-Agent": "earth-space-today/1.0"}
UTC = dt.timezone.utc
LD_KM = 384_400
AU_KM = 149_597_870.7


def _get(url, **kw):
    r = requests.get(url, headers=UA, timeout=30, **kw)
    r.raise_for_status()
    return r.json()


def _t(s):
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return None


# ---------------------------------------------------------------- asteroids
def asteroids(days=7):
    j = _get("https://ssd-api.jpl.nasa.gov/cad.api", params={
        "date-min": "now", "date-max": f"+{days}", "dist-max": "10LD", "sort": "dist", "fullname": "true"})
    f = j.get("fields", [])
    out = []
    for row in j.get("data", []):
        d = dict(zip(f, row))
        dist_km = float(d["dist"]) * AU_KM
        h = float(d["h"]) if d.get("h") else None
        size_m = 1329 / math.sqrt(0.14) * 10 ** (-h / 5) * 1000 if h else None     # typical rock reflectivity
        when = dt.datetime.strptime(d["cd"], "%Y-%b-%d %H:%M").replace(tzinfo=UTC)
        out.append(dict(kind="asteroid", name=d.get("fullname", d["des"]).strip(), when=when.isoformat(),
                        dist_km=round(dist_km), dist_ld=round(dist_km / LD_KM, 2), speed_kms=round(float(d["v_rel"]), 1),
                        size_m=round(size_m) if size_m else None))
    return out


def _score_asteroid(a, now):
    hours = (_t(a["when"]) - now).total_seconds() / 3600
    if hours < -12 or hours > 72:
        return 0
    size = a["size_m"] or 10
    s = 3 * math.log10(max(size, 1)) + 4 / max(a["dist_ld"], 0.05) ** 0.5
    if a["dist_ld"] < 1:
        s += 3          # closer than the Moon
    return round(s, 2)


# ---------------------------------------------------------------- launches
BIG = ("starship", "artemis", "falcon heavy", "new glenn", "crew", "shenzhou", "soyuz ms", "gaganyaan", "sls",
       "ariane 6", "vulcan", "neutron", "long march 10", "dragon", "starliner", "moon", "mars", "lunar")


def launches(n=15):
    j = _get("https://ll.thespacedevs.com/2.3.0/launches/upcoming/", params={"limit": n, "mode": "detailed"})
    out = []
    for x in j.get("results", []):
        pad = x.get("pad") or {}
        loc = pad.get("location") or {}
        mis = x.get("mission") or {}
        out.append(dict(kind="launch", name=x.get("name"), when=x.get("net"), status=(x.get("status") or {}).get("abbrev"),
                        provider=(x.get("launch_service_provider") or {}).get("name"),
                        rocket=((x.get("rocket") or {}).get("configuration") or {}).get("full_name"),
                        mission=mis.get("name"), mission_type=mis.get("type"), orbit=(mis.get("orbit") or {}).get("name"),
                        about=(mis.get("description") or "")[:600], pad=pad.get("name"), place=loc.get("name"),
                        lat=float(pad["latitude"]) if pad.get("latitude") else None,
                        lon=float(pad["longitude"]) if pad.get("longitude") else None,
                        crewed=bool((x.get("rocket") or {}).get("spacecraft_stage")),
                        webcast=bool(x.get("webcast_live"))))
    return out


def _score_launch(l, now):
    t = _t(l["when"] or "")
    if not t:
        return 0
    hours = (t - now).total_seconds() / 3600
    if hours < -3 or hours > 36 or l["status"] not in ("Go", "TBC", "TBD"):
        return 0
    text = " ".join(str(l.get(k) or "") for k in ("name", "rocket", "mission", "about")).lower()
    s = 4.0
    if any(b in text for b in BIG):
        s += 6
    if l["crewed"]:
        s += 5
    if "starlink" in text or "kuiper" in text or "qianfan" in text:
        s -= 3
    return round(s, 2)


# ---------------------------------------------------------------- earthquakes
def quakes():
    j = _get("https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson")
    out = []
    for f in j.get("features", []):
        p, (lon, lat, depth) = f["properties"], f["geometry"]["coordinates"]
        out.append(dict(kind="quake", name=p.get("title"), mag=p.get("mag"), place=p.get("place"),
                        when=dt.datetime.fromtimestamp(p["time"] / 1000, UTC).isoformat(), lat=lat, lon=lon,
                        depth_km=round(depth), tsunami=bool(p.get("tsunami")), alert=p.get("alert"),
                        felt=p.get("felt"), url=p.get("url")))
    return out


def _score_quake(q, now):
    m = q["mag"] or 0
    if m < 6:
        return 0
    if q.get("alert") in ("orange", "red"):
        return 0        # likely deaths: not a topic for an upbeat Short
    return round((m - 5.5) * 6 + (2 if q["tsunami"] else 0) + (1 if (q.get("felt") or 0) > 1000 else 0), 2)


# ---------------------------------------------------------------- aurora
def aurora():
    rows = _get("https://services.swpc.noaa.gov/products/noaa-planetary-k-index-forecast.json")
    head, rows = rows[0], rows[1:]
    out = []
    for r in rows:
        d = dict(zip(head, r))
        if d.get("observed") in ("predicted", "estimated"):
            out.append(dict(time=d["time_tag"], kp=float(d["kp"])))
    if not out:
        return []
    peak = max(out, key=lambda x: x["kp"])
    return [dict(kind="aurora", name=f"Kp {peak['kp']:.1f} geomagnetic storm forecast", kp=peak["kp"],
                 when=peak["time"].replace(" ", "T") + "+00:00", storm_level=_g(peak["kp"]))]


def _g(kp):
    return 0 if kp < 5 else min(5, int(kp) - 4)      # NOAA G-scale: Kp 5 = G1 ... Kp 9 = G5


def _score_aurora(a, now):
    return {0: 0, 1: 3, 2: 7, 3: 12, 4: 16, 5: 20}[a["storm_level"]]


# ---------------------------------------------------------------- storms, fires, volcanoes
def eonet():
    j = _get("https://eonet.gsfc.nasa.gov/api/v3/events", params={"status": "open", "days": 5})
    out = []
    for e in j.get("events", []):
        cat = (e.get("categories") or [{}])[0].get("id")
        g = (e.get("geometry") or [])
        if not g:
            continue
        last = g[-1]
        c = last.get("coordinates")
        if last.get("type") != "Point":
            continue
        out.append(dict(kind={"severeStorms": "storm", "wildfires": "fire", "volcanoes": "volcano"}.get(cat, cat),
                        name=e.get("title"), when=last.get("date"), lon=c[0], lat=c[1],
                        wind_kts=last.get("magnitudeValue") if last.get("magnitudeUnit") == "kts" else None,
                        track=[(p["coordinates"][0], p["coordinates"][1]) for p in g if p.get("type") == "Point"][-40:]))
    return out


def _score_eonet(e, now):
    if e["kind"] == "storm":
        w = e.get("wind_kts") or 0
        return 0 if w < 64 else round(4 + (w - 64) / 8, 2)      # hurricane strength and up
    if e["kind"] == "volcano":
        return 5
    return 0


SCORE = {"asteroid": _score_asteroid, "launch": _score_launch, "quake": _score_quake, "aurora": _score_aurora,
         "storm": _score_eonet, "volcano": _score_eonet, "fire": _score_eonet}


def stories(now=None):
    now = now or dt.datetime.now(UTC)
    found = []
    for name, fn in (("asteroids", asteroids), ("launches", launches), ("quakes", quakes), ("aurora", aurora),
                     ("eonet", eonet)):
        try:
            items = fn()
            log(f"{name}: {len(items)} items")
            found += items
        except Exception as e:
            log(f"{name} failed: {str(e)[:160]}")
    for x in found:
        x["score"] = SCORE.get(x["kind"], lambda *_: 0)(x, now)
    found.sort(key=lambda x: x["score"], reverse=True)
    return found


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    s = stories()
    for x in s[:25]:
        print(f"{x['score']:6.2f}  {x['kind']:8s} {x['name']}  {x.get('when')}")
    if a.json:
        json.dump(s, open(a.json, "w"), indent=1, default=str)
