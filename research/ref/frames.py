"""Reference video storyboard frames (YouTube's own preview sprite sheets, no video download).
For each id in research/ref/ids.txt -> research/ref/<id>/sb_NNN.jpg (grids of frames across the whole video) + info.json"""
import json, os, re, sys, time, requests
H = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36", "Accept-Language": "en-US,en;q=0.9"}
for vid in [l.strip() for l in open("research/ref/ids.txt") if l.strip() and not l.startswith("#")]:
    d = f"research/ref/{vid}"; os.makedirs(d, exist_ok=True)
    html = requests.get(f"https://www.youtube.com/watch?v={vid}&rco=1", headers=H, timeout=30).text
    m = re.search(r'"playerStoryboardSpecRenderer":\{"spec":"([^"]+)"', html)
    if not m: print("no storyboard", vid); continue
    spec = m.group(1).replace("\\u0026", "&"); parts = spec.split("|"); base = parts[0]
    L = len(parts) - 2; lv = parts[-1].split("#")   # best level = last
    w, h, cnt, cols, rows, _, name, sigh = lv[:8]
    n_sheets = (int(cnt) + int(cols) * int(rows) - 1) // (int(cols) * int(rows))
    info = dict(id=vid, w=w, h=h, count=cnt, cols=cols, rows=rows, sheets=n_sheets, dur=re.search(r'"lengthSeconds":"(\d+)"', html).group(1))
    print(info)
    for k in range(n_sheets):
        u = base.replace("$L", str(L)).replace("$N", name.replace("$M", str(k))) + "&sigh=" + sigh
        r = requests.get(u, headers=H, timeout=30)
        if r.ok: open(f"{d}/sb_{k:03d}.jpg", "wb").write(r.content)
        else: print("fail", k, r.status_code)
        time.sleep(0.3)
    json.dump(info, open(f"{d}/info.json", "w"))
