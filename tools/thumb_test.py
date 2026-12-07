"""Render the thumbnail of the next matches into previews/ (test only)."""
import os
from bot import players as PL
from live import auto, espn, thumb

os.makedirs("previews", exist_ok=True)
evs = espn.league_events("20921", days=2)
print(evs)
for league, event, st, name, start in evs[:3]:
    info = espn.Match(league, event).load_info()
    print(name, info.get("league_logo"), [t.get("logo") for t in info["teams"]])
    PL.register_ids(info.get("roster_ids"))
    print(thumb.for_match(league, event, info, f"previews/thumb-{event}.jpg", fetch=True))
import requests, json
from live import logos as LG
H = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
for u in ["https://hs-consumer-api.espncricinfo.com/v1/pages/match/home?lang=en&seriesId=1557442&matchId=1557465",
          "https://hs-consumer-api.espncricinfo.com/v1/pages/series/home?lang=en&seriesId=1557442"]:
    try:
        r = requests.get(u, headers=H, timeout=20)
        print("CI", r.status_code, len(r.text))
        for m in set(__import__("re").findall(r'"image":\{[^}]*"url":"([^"]+)"[^}]*\}', r.text))[:0]:
            pass
        import re
        for nm, url in re.findall(r'"longName":"([^"]+)"[^{}]*?"imageUrl":"([^"]+)"', r.text)[:12]:
            print("TEAMIMG", nm, url)
        for url in set(re.findall(r'"imageUrl":"([^"]+)"', r.text)):
            print("IMG", url)
    except Exception as e:
        print("CI fail", e)
try:
    j = LG._wapi(action="query", titles="Dubai Capitals", prop="images", imlimit=50, redirects=1)
    print("PAGEIMGS", json.dumps(j)[:1500])
except Exception as e:
    print("wapi", e)
