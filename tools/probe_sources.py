"""One-off check: which free live cricket sources answer from a server, and what they contain."""
import json, os, re, requests
os.makedirs("probe", exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
def save(name, text):
    open(f"probe/{name}", "w").write(text[:400000])
def get(url, **kw):
    try:
        r = requests.get(url, headers=UA, timeout=25, **kw); return r.status_code, r.text
    except Exception as e:
        return 0, str(e)
report = []
s, t = get("https://site.api.espn.com/apis/v2/scoreboard/header", params={"sport": "cricket"})
report.append(f"espn header {s} {len(t)}"); save("espn_header.json", t)
events = []
try:
    for sp in json.loads(t)["sports"]:
        for lg in sp["leagues"]:
            for ev in lg.get("events", []):
                events.append((lg.get("id"), lg.get("slug"), ev.get("id"), ev.get("status"), ev.get("name") or ev.get("shortName")))
except Exception as e:
    report.append(f"parse {e}")
report.append("events: " + json.dumps(events[:30]))
live = [e for e in events if e[3] == "in"] or events
for lg, slug, eid, st, nm in live[:2]:
    for url in (f"https://site.api.espn.com/apis/site/v2/sports/cricket/{lg}/summary?event={eid}",
                f"https://site.web.api.espn.com/apis/site/v2/sports/cricket/{lg}/playbyplay?event={eid}",
                f"https://hs-consumer-api.espncricinfo.com/v1/pages/match/comments?seriesId={lg}&matchId={eid}&inningNumber=1&commentType=ALL"):
        s, t = get(url)
        report.append(f"{s} {len(t)} {url}")
        save(re.sub(r"\W+", "_", url)[-80:] + ".json", t)
for url in ("https://www.cricbuzz.com/cricket-match/live-scores", "https://www.cricbuzz.com/api/cricket-match/live-matches"):
    s, t = get(url)
    report.append(f"{s} {len(t)} {url}")
    save(re.sub(r"\W+", "_", url)[-60:] + ".html", t)
    ids = re.findall(r"/live-cricket-scores/(\d+)/", t)
    if ids:
        report.append("cricbuzz ids " + " ".join(dict.fromkeys(ids)))
        mid = ids[0]
        for u in (f"https://www.cricbuzz.com/live-cricket-scores/{mid}/x", f"https://www.cricbuzz.com/api/cricket-match/commentary/{mid}",
                  f"https://www.cricbuzz.com/api/cricket-match/{mid}/full-commentary/1", f"https://www.cricbuzz.com/api/mcenter/comm/{mid}"):
            s2, t2 = get(u)
            report.append(f"{s2} {len(t2)} {u}")
            save(re.sub(r"\W+", "_", u)[-60:] + ".txt", t2)
open("probe/report.txt", "w").write("\n".join(report))
print("\n".join(report))
