"""Fetch Commons photos (any free licence, recorded) on a runner: vb/news/zm/photos.txt lines = File:/Category:/search -> vb/news/zm/ph/<n>.jpg + list.json"""
import json, os, re, time, requests
H = {"User-Agent": "zm-photo-fetch/1.0 (research script)"}; API = "https://commons.wikimedia.org/w/api.php"
L = [l.strip() for l in open("vb/news/zm/photos.txt") if l.strip()]
D = next((l.split()[1] for l in L if l.startswith("#out ")), "vb/news/zm/ph")   # "#out <dir>" line picks the output folder
qs = [l for l in L if not l.startswith("#")]
os.makedirs(D, exist_ok=True); out = []; seen = set()
for q in qs:
    time.sleep(2); ps = dict(action="query", format="json", prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=1280)
    if q.startswith("File:"): ps.update(titles=q)
    elif q.startswith("Category:"): ps.update(generator="categorymembers", gcmtitle=q, gcmtype="file", gcmlimit=15)
    else: ps.update(generator="search", gsrsearch=f"filetype:bitmap {q}", gsrnamespace=6, gsrlimit=8)
    for k in range(4):
        try: r = requests.get(API, headers=H, timeout=30, params=ps).json(); break
        except Exception as e: print("retry", e); time.sleep(10)
    else: continue
    for p in (r.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {}); lic = md.get("LicenseShortName", {}).get("value", "")
        if p["title"] in seen or not ii.get("thumburl"): continue
        seen.add(p["title"]); n = len(out)
        for k in range(4):
            try:
                img = requests.get(ii["thumburl"], headers=H, timeout=40)
                if img.status_code == 429: w = int(img.headers.get("retry-after", "20") or 20); print("429 wait", w, flush=True); time.sleep(min(w, 40)); continue
                assert img.status_code == 200, img.status_code; open(f"{D}/{n:02d}.jpg", "wb").write(img.content); time.sleep(1.5); break
            except Exception as e: print("dl retry", e, flush=True); time.sleep(5)
        else: continue
        out.append(dict(n=n, q=q, title=p["title"], license=lic, w=ii.get("width"), h=ii.get("height"), page=ii.get("descriptionurl"),
                        credit=re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", ""))[:120], desc=re.sub("<[^>]+>", "", md.get("ImageDescription", {}).get("value", ""))[:200]))
        print(n, lic, p["title"][:100], flush=True)
        json.dump(out, open(f"{D}/list.json", "w"), indent=1)
json.dump(out, open(f"{D}/list.json", "w"), indent=1)
