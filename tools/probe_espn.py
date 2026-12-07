"""One-off probe (sample build): what the ESPN feed gives for players and balls, and which AI voices the key can use."""
import json, os, sys
import requests
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from live import espn

out = "previews/probe"
os.makedirs(out, exist_ok=True)
words = (sys.argv[1] if len(sys.argv) > 1 else "South Africa,Bangladesh").split(",")
ms = [m for m in espn.matches() if all(w.lower() in m[3].lower() for w in words)]
json.dump(ms, open(f"{out}/matches.json", "w"), indent=1)
lg, ev = ms[0][0], ms[0][1]
j = espn._get(espn.SUMMARY.format(league=lg), event=ev)
json.dump({k: (v if k != "rosters" else None) for k, v in j.items() if k in ("header", "gameInfo")}, open(f"{out}/summary_header.json", "w"), indent=1)
ro = j.get("rosters") or []
json.dump([{"team": r.get("team", {}).get("displayName"), "first2": (r.get("roster") or [])[:2]} for r in ro], open(f"{out}/rosters.json", "w"), indent=1)
json.dump(sorted(j.keys()), open(f"{out}/summary_keys.json", "w"))
p = espn._get(espn.PBP.format(league=lg), event=ev, page=1)
items = (p.get("commentary") or {}).get("items", [])
json.dump(items[:3], open(f"{out}/balls.json", "w"), indent=1)
lines = []
for r in ro:
    for a in (r.get("roster") or [])[:3]:
        ath = a.get("athlete") or {}
        aid = ath.get("id")
        for url in [ (ath.get("headshot") or {}).get("href"),
                     f"https://a.espncdn.com/i/headshots/cricket/players/full/{aid}.png",
                     f"https://a.espncdn.com/combiner/i?img=/i/headshots/cricket/players/full/{aid}.png&w=350&h=254"]:
            if not url:
                continue
            try:
                rr = requests.get(url, timeout=20)
                lines.append(f"{ath.get('displayName')} {aid} {url} -> {rr.status_code} {rr.headers.get('content-type')} {len(rr.content)}")
            except Exception as e:
                lines.append(f"{url} -> {e}")
try:
    ath = (ro[0].get("roster") or [])[0].get("athlete") or {}
    aj = requests.get(f"https://site.web.api.espn.com/apis/common/v3/sports/cricket/athletes/{ath.get('id')}", timeout=20)
    lines.append(f"athlete api -> {aj.status_code} {aj.text[:1500]}")
except Exception as e:
    lines.append(f"athlete api -> {e}")
key = os.environ.get("GEMINI_API_KEY")
if key:
    try:
        mm = requests.get("https://generativelanguage.googleapis.com/v1beta/models", params={"key": key, "pageSize": 200}, timeout=30).json()
        lines.append("gemini models: " + ", ".join(m["name"] for m in mm.get("models", []) if "tts" in m["name"] or "audio" in m["name"]))
    except Exception as e:
        lines.append(f"gemini list -> {e}")
open(f"{out}/notes.txt", "w").write("\n".join(lines))
print("\n".join(lines))
