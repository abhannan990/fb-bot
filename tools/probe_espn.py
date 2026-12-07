"""One-off probe (sample build): can we get each player's current Cricinfo headshot by player id?"""
import json, os, re, sys
import requests
out = "previews/probe"
os.makedirs(out, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36",
      "Accept": "text/html,application/json", "Accept-Language": "en-US,en;q=0.9"}
lines = []
for pid, slug in [("629058", "najmul-hossain-shanto"), ("536936", "litton-das"), ("1255248", "jordan-hermann")]:
    for url in [f"https://www.espncricinfo.com/cricketers/{slug}-{pid}",
                f"https://www.cricinfo.com/ci/content/player/{pid}.html",
                f"https://hs-consumer-api.espncricinfo.com/v1/pages/player/home?playerId={pid}"]:
        try:
            r = requests.get(url, headers=UA, timeout=25, allow_redirects=True)
            imgs = re.findall(r'https://img1\.hscicdn\.com/image/upload/[^"\'\s<>]+?\.(?:png|jpg|jpeg)', r.text)
            og = re.search(r'property="og:image"\s+content="([^"]+)"', r.text)
            lines.append(f"{pid} {url} -> {r.status_code} final={r.url} og={og.group(1) if og else None} imgs={list(dict.fromkeys(imgs))[:4]}")
            if "consumer" in url and r.status_code == 200:
                j = r.json(); p = j.get("player", {})
                lines.append(f"   consumer: image={p.get('imageUrl')} headshot={p.get('headshotImageUrl')}")
        except Exception as e:
            lines.append(f"{pid} {url} -> {e}")
for u in ["https://img1.hscicdn.com/image/upload/f_auto,t_ds_square_w_320/lsci/db/PICTURES/CMS/316600/316605.png"]:
    try:
        r = requests.get(u, headers=UA, timeout=20); lines.append(f"img test {r.status_code} {r.headers.get('content-type')} {len(r.content)}")
    except Exception as e:
        lines.append(f"img test {e}")
open(f"{out}/notes2.txt", "w").write("\n".join(lines))
print("\n".join(lines))
