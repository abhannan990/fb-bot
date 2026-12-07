"""Render the thumbnail of the next matches into previews/ (test only)."""
import os
from bot import players as PL
from live import espn, thumb

print("SERPAPI_KEY set:", bool(os.environ.get("SERPAPI_KEY")))
os.makedirs("previews", exist_ok=True)
for league, event, st, name, start in espn.league_events("20921", days=2):
    if st != "pre":
        continue
    info = espn.Match(league, event).load_info()
    PL.register_ids(info.get("roster_ids"))
    print(name, thumb.for_match(league, event, info, f"previews/thumb-{event}.jpg", fetch=True))
