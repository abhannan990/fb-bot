"""Sample: find every player's photo for the match before the sample is drawn (the live stream does this in the background)."""
import os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bot import players as PL
from live import espn

m = espn.Match(sys.argv[1], sys.argv[2])
info = m.load_info()
PL.register_ids(info.get("roster_ids"))
todo = [(nm, team) for team, names in info["rosters"].items() for nm in names if nm]
def one(x):
    try:
        p, _ = PL.get(x[0], x[1], refresh=True)
        print("photo", "OK " if p else "-- ", x[0])
    except Exception as e:
        print("photo fail", x[0], e)
with ThreadPoolExecutor(1) as ex:
    list(ex.map(one, todo))
