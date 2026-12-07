import requests, re
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9"}
for q in ["Sikandar Raza ILT20", "Jason Holder ILT20"]:
    r = requests.get("https://www.google.com/search", params={"q": q, "udm": "2", "hl": "en"}, headers=UA, timeout=25,
                     cookies={"CONSENT": "YES+", "SOCS": "CAESEwgDEgk0ODE3Nzk3MjQaAmVuIAEaBgiA_LyaBg"})
    urls = re.findall(r'\["(https?://[^"]+?\.(?:jpg|jpeg|png|webp)[^"]*)",(\d+),(\d+)\]', r.text)
    print("GOOGLE", q, r.status_code, len(r.text), len(urls), "sorry" in r.url)
    for u in urls[:8]:
        print("  G", u)
import sys; sys.exit(0)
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
