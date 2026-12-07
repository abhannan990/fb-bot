"""Saves raw ESPN football answers (recent big matches) to a folder, to check the data shape."""
import datetime as dt
import json
import os
import sys

from live.espn import _get

out = sys.argv[1] if len(sys.argv) > 1 else "probe"
os.makedirs(out, exist_ok=True)
today = dt.date.today()
rng = f"{today - dt.timedelta(days=8):%Y%m%d}-{today + dt.timedelta(days=2):%Y%m%d}"
B = "https://site.api.espn.com/apis/site/v2/sports/soccer/{}/"
lst = []
for lg in ("eng.1", "uefa.champions", "esp.1", "ita.1", "ger.1", "ksa.1", "fra.1"):
    evs = []
    for k in range(-8, 2):
        d = today + dt.timedelta(days=k)
        try:
            j = _get(B.format(lg) + "scoreboard", dates=f"{d:%Y%m%d}")
        except Exception as e:
            print(lg, d, "failed", e)
            continue
        evs += j.get("events", [])
    for ev in evs:
        c = ev["competitions"][0]
        sc = [x.get("score") for x in c["competitors"]]
        lst.append([lg, ev["id"], ev["date"], ev["name"], ev["status"]["type"]["state"], sc])
    if lg == "eng.1":
        json.dump(j, open(f"{out}/scoreboard-{lg}.json", "w"), indent=1)
json.dump(lst, open(f"{out}/list.json", "w"), indent=1)
done = [m for m in lst if m[4] == "post" and m[0] == "eng.1"]
done.sort(key=lambda m: -sum(int(s or 0) for s in m[5]))
for m in done[:2]:
    j = _get(B.format(m[0]) + "summary", event=m[1])
    json.dump(j, open(f"{out}/summary-{m[1]}.json", "w"), indent=1)
    print("saved", m)
