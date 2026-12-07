"""Sample: the YouTube thumbnail for a match, with its current score (captains as the two stars)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from live import espn, thumb

lg, ev, out = sys.argv[1], sys.argv[2], sys.argv[3]
j = espn._get(espn.SUMMARY.format(league=lg), event=ev)
m = espn.Match(lg, ev)
info = m.load_info()
from bot import players as PL
PL.register_ids(info.get('roster_ids'))
stars = []
for r in j.get("rosters") or []:
    team = (r.get("team") or {}).get("displayName", "")
    ro = sorted(r.get("roster") or [], key=lambda p: not p.get("captain"))   # captain first, then the XI
    for p in ro:
        nm = (p.get("athlete") or {}).get("displayName", "")
        if nm and PL.get(nm, team, fetch=False)[0]:      # only a player we have a real photo of
            stars.append((nm, team))
            break
names = [t["name"] for t in info["teams"]]
stars.sort(key=lambda s: names.index(s[1]) if s[1] in names else 9)
bat = next((t for t in info["teams"] if t.get("score")), None)
import re
def short(t):
    sc = t["score"]
    ov = re.search(r"\((\d+(?:\.\d)?)/\d+ ov", sc)
    sc = re.sub(r"\s*\(.*?\)", "", sc).strip()
    return f"{t['abbr']} {sc}" + (f" ({ov.group(1)} OV)" if ov else "")
score = "  |  ".join(short(t) for t in info["teams"] if t.get("score"))
label = (info.get("description") or info.get("format") or "").split(",")[0].split("(")[0].strip()
print("stars", stars, "score", score, "label", label)
thumb.make(info, score, stars, out, label=label)
