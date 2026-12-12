"""Fetch ESPN studio headshots for the fan-look mockups (test only)."""
import os, requests
IDS = {"babar": 348144, "rizwan": 323389, "shaheen": 1072470, "kohli": 253802, "rohit": 34102, "bumrah": 625383,
       "fakhar": 512191, "naseem": 1158100, "gill": 1070173, "pant": 931581}
os.makedirs("previews/fan/heads", exist_ok=True)
for k, i in IDS.items():
    r = requests.get(f"https://a.espncdn.com/i/headshots/cricket/players/full/{i}.png", timeout=20,
                     headers={"User-Agent": "Mozilla/5.0"})
    print(k, r.status_code, len(r.content))
    if r.ok and len(r.content) > 5000:
        open(f"previews/fan/heads/{k}.png", "wb").write(r.content)
