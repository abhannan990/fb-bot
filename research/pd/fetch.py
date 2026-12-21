"""Public-domain photo finder: Wikimedia Commons search -> keep only PD licences (US gov / PD-old) -> research/pd/out/<n>.jpg + list.json"""
import json, os, re, requests
H = {"User-Agent": "pd-photo-finder/1.0 (research script)"}
API = "https://commons.wikimedia.org/w/api.php"
qs = [l.strip() for l in open("research/pd/query.txt") if l.strip() and not l.startswith("#")]
os.makedirs("research/pd/out", exist_ok=True); out = []; seen = set()
for q in qs:
    import time; time.sleep(2)
    ps = dict(action="query", format="json", prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=1280)
    if q.startswith("File:"): ps.update(titles=q)
    elif q.startswith("Category:"): ps.update(generator="categorymembers", gcmtitle=q, gcmtype="file", gcmlimit=50)
    else: ps.update(generator="search", gsrsearch=f"filetype:bitmap {q}", gsrnamespace=6, gsrlimit=30)
    r = requests.get(API, headers=H, timeout=30, params=ps).json()
    for p in (r.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", ""); 
        print(p["title"][:80], "|", lic)
        if not re.search(r"public domain|PD", lic, re.I) or p["title"] in seen or ii.get("width", 0) < 700: continue
        seen.add(p["title"]); n = len(out)
        try:
            img = requests.get(ii["thumburl"], headers=H, timeout=60).content; open(f"research/pd/out/{n:02d}.jpg", "wb").write(img)
        except Exception as e: print("dl fail", e); continue
        out.append(dict(n=n, q=q, title=p["title"], license=lic, page=ii.get("descriptionurl"), credit=re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", ""))[:120]))
        print(n, lic, p["title"][:90])
json.dump(out, open("research/pd/out/list.json", "w"), indent=1)
