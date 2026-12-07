"""Sample: the YouTube thumbnail for a match, with its current score and the in-form player of each side."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from live import espn, thumb
from bot import players as PL

lg, ev, out = sys.argv[1], sys.argv[2], sys.argv[3]
info = espn.Match(lg, ev).load_info()
PL.register_ids(info.get("roster_ids"))
print("thumbnail", thumb.for_match(lg, ev, info, out))
