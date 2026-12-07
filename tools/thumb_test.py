"""Test: DuckDuckGo images on Actions."""
import re, requests
from bot.players import GOOGLE_UA
for q in ["Sikandar Raza ILT20", "Jason Holder ILT20", "Sam Billings ILT20"]:
    try:
        h = requests.get("https://duckduckgo.com/", params={"q": q, "iax": "images", "ia": "images"}, headers=GOOGLE_UA, timeout=20).text
        m = re.search(r'vqd=["\']?([\d-]+)', h)
        j = requests.get("https://duckduckgo.com/i.js", headers={**GOOGLE_UA, "Referer": "https://duckduckgo.com/"}, timeout=20,
                         params={"l": "us-en", "o": "json", "q": q, "vqd": m.group(1), "p": "1", "f": ",size:Large,,,,"}).json()
        res = j.get("results", [])
        print("DDG", q, len(res))
        for it in res[:8]:
            print("  D", it.get("width"), it.get("height"), it.get("title", "")[:70], "|", it.get("image", "")[:90])
    except Exception as e:
        print("DDG fail", q, e)
