"""Probe: where does ESPN list upcoming matches of a tournament (the all-sports header misses some)?"""
import datetime as dt, json, sys
import requests
UA = {"User-Agent": "Mozilla/5.0"}
def get(u, **p):
    try:
        r = requests.get(u, params=p, headers=UA, timeout=20); return r.status_code, (r.json() if r.ok else r.text[:200])
    except Exception as e:
        return 0, str(e)
code, h = get("https://site.api.espn.com/apis/v2/scoreboard/header", sport="cricket")
lgs = {}
for sp in h.get("sports", []):
    for lg in sp.get("leagues", []):
        lgs[lg.get("id")] = lg.get("name"); print("league", lg.get("id"), lg.get("name"), len(lg.get("events", [])))
ilt = [k for k, v in lgs.items() if "International League" in (v or "")]
today = dt.datetime.utcnow().date()
for lg in ilt + ["1557442"]:
    for base in ("https://site.api.espn.com/apis/site/v2/sports/cricket/{}/scoreboard",
                 "https://site.web.api.espn.com/apis/site/v2/sports/cricket/{}/scoreboard",
                 "https://site.api.espn.com/apis/site/v2/sports/cricket/{}/schedule"):
        for p in ({}, {"dates": f"{today:%Y%m%d}"}, {"dates": f"{today:%Y%m%d}-{today + dt.timedelta(days=2):%Y%m%d}"},
                  {"dates": f"{today + dt.timedelta(days=1):%Y%m%d}"}):
            c, j = get(base.format(lg), **p)
            evs = j.get("events", []) if isinstance(j, dict) else []
            print(lg, base.split("/")[2], base.split("/")[-1], p, c, len(evs), [(e.get("id"), e.get("date"), e.get("shortName") or e.get("name")) for e in evs[:6]],
                  (list(j.keys())[:8] if isinstance(j, dict) else j)[:8])
for lg in ilt + ["1557442"]:
    c, j = get(f"https://site.api.espn.com/apis/site/v2/sports/cricket/{lg}/summary", event="1557465")
    hd = (j.get("header") or {}) if isinstance(j, dict) else {}
    comp = (hd.get("competitions") or [{}])[0]
    print("summary", lg, c, comp.get("date"), (comp.get("status") or {}).get("type", {}).get("state"), hd.get("league", {}).get("id") if hd else None)
