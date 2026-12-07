"""Render the thumbnail of the next matches into previews/ (test only)."""
import os
from bot import players as PL
from live import espn, thumb

os.makedirs("previews", exist_ok=True)
for league, event, st, name, start in espn.league_events("20921", days=2):
    if st != "pre":
        continue
    info = espn.Match(league, event).load_info()
    PL.register_ids(info.get("roster_ids"))
    print(name, thumb.for_match(league, event, info, f"previews/thumb-{event}.jpg", fetch=True))
import requests, re, html as H, json as J
r = requests.get("https://www.bing.com/images/search", timeout=25, headers=PL.GOOGLE_UA,
                 params={"q": "Sikandar Raza ILT20", "qft": "+filterui:imagesize-large", "form": "IRFLTR"}).text
for raw in re.findall(r'\bm="(\{.*?\})"', r)[:15]:
    it = J.loads(H.unescape(raw)); print("BING", it.get("t"), "|", it.get("purl"), "|", it.get("murl"))
