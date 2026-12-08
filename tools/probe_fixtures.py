import requests, json
H = {"User-Agent": "Mozilla/5.0"}
def get(u, **p):
    try:
        r = requests.get(u, params=p, headers=H, timeout=20); return r.status_code, r.text
    except Exception as e:
        return 0, str(e)
for d in ("20261209", "20261210"):
    for u in ["https://site.api.espn.com/apis/site/v2/sports/cricket/scoreboard",
              "https://site.web.api.espn.com/apis/v2/scoreboard/header",
              "https://sports.core.api.espn.com/v2/sports/cricket/events"]:
        p = {"dates": d}
        if "header" in u: p.update(sport="cricket")
        c, t = get(u, **p)
        print("URL", u, d, c, len(t))
        try:
            j = json.loads(t)
            for ev in (j.get("events") or [])[:40]:
                print("   EV", ev.get("id"), ev.get("name"), ev.get("date"), ((ev.get("leagues") or ev.get("season") or {}) if False else ""))
            for sp in j.get("sports", []):
                for lg in sp.get("leagues", []):
                    for ev in lg.get("events", []):
                        print("   H", lg.get("id"), lg.get("name"), ev.get("id"), ev.get("name"), ev.get("date"))
            for it in (j.get("items") or [])[:40]:
                print("   ITEM", it)
        except Exception as e:
            print("   not json", t[:200])
c, t = get("https://site.api.espn.com/apis/site/v2/sports/cricket/leagues")
print("LEAGUES", c, t[:1500])
