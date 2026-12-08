"""Test: captains by AI + thumbnails for AUS v NZ and SW v ADKR (temporary)."""
import os
from bot import players as PL
from live import espn, thumb, captains as CP
os.makedirs("previews", exist_ok=True)
for lg, ev in (("24270", "1528711"), ("20921", "1557466")):
    info = espn.Match(lg, ev).load_info()
    PL.register_ids(info.get("roster_ids"))
    print("CAPT", info["title"], CP.ask(info))
    print(thumb.for_match(lg, ev, info, f"previews/thumb-{ev}.jpg", fetch=True))
