"""Where can we get clean front-facing player headshots? (test only)"""
import io, json, os, re
import requests
from PIL import Image
from live import espn

os.makedirs("previews/headshots", exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
m = espn.find(["Dubai Capitals"], finished=True)
print("MATCH", m)
league, event = m[0], m[1]
s = requests.get(espn.SUMMARY.format(league=league), params={"event": event}, timeout=30).json()
rosters = s.get("rosters") or []
got = []
for r in rosters:
    for e in (r.get("roster") or [])[:6]:
        a = e.get("athlete") or {}
        if not got:
            print("ATHLETE KEYS", sorted(a.keys()), json.dumps(a)[:800])
        aid, nm = a.get("id"), a.get("displayName")
        hs = (a.get("headshot") or {}).get("href")
        urls = [hs] if hs else []
        urls += [f"https://a.espncdn.com/i/headshots/cricket/players/full/{aid}.png",
                 f"https://a.espncdn.com/combiner/i?img=/i/headshots/cricket/players/full/{aid}.png"]
        try:
            j = requests.get(f"https://site.web.api.espn.com/apis/common/v3/sports/cricket/athletes/{aid}", timeout=20).json()
            h2 = ((j.get("athlete") or j).get("headshot") or {}).get("href")
            print("COMMON", nm, h2, list((j.get("athlete") or j).keys())[:30])
            if h2:
                urls.insert(0, h2)
        except Exception as ex:
            print("COMMON fail", nm, ex)
        for u in urls:
            try:
                rr = requests.get(u, timeout=20, headers=UA)
                ok = rr.status_code == 200 and rr.headers.get("content-type", "").startswith("image")
                print("TRY", nm, u, rr.status_code, rr.headers.get("content-type"), len(rr.content))
                if ok:
                    im = Image.open(io.BytesIO(rr.content)).convert("RGB")
                    im.save(f"previews/headshots/espn-{aid}.jpg")
                    got.append((nm, f"espn-{aid}.jpg", im.size))
                    break
            except Exception as ex:
                print("TRY fail", u, ex)
print("GOT", got)
# league site squad pages
for u in ["https://www.ilt20.ae/teams/dubai-capitals", "https://www.ilt20.ae/team/dubai-capitals/squad",
          "https://www.ilt20.ae/squads", "https://www.ilt20.ae/teams"]:
    try:
        rr = requests.get(u, timeout=20, headers=UA)
        imgs = re.findall(r'(https?://[^"\' ]+\.(?:png|jpg|jpeg|webp))', rr.text)
        print("SITE", u, rr.status_code, len(rr.text), imgs[:15])
    except Exception as ex:
        print("SITE fail", u, ex)
