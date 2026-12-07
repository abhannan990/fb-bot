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
