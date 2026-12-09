"""Dump what ESPN gives per ball and in the summary, to find extra text for commentary."""
import json, os, sys
sys.path.insert(0, os.getcwd())
from live import espn
os.makedirs("previews/probe", exist_ok=True)
for lg, ev, state, name, start in espn.matches():
    if state != "in":
        continue
    print("MATCH", name, lg, ev)
    m = espn.Match(lg, ev)
    m.load_info()
    items = m.load_all(max_pages=3)
    keys = {}
    for it in items:
        for k, v in it.items():
            keys.setdefault(k, v)
    json.dump({"keys": list(keys), "last": items[-6:]}, open(f"previews/probe/pbp-{ev}.json", "w"), indent=1, default=str)
    s = espn._get(espn.SUMMARY.format(league=lg), event=ev)
    json.dump({k: (v if len(json.dumps(v, default=str)) < 20000 else str(v)[:3000]) for k, v in s.items()},
              open(f"previews/probe/summary-{ev}.json", "w"), indent=1, default=str)
    print(" keys:", list(keys))
    print(" summary keys:", list(s))
