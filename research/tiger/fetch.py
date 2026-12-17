"""Public-domain photo finder: Wikimedia Commons search -> keep only PD licences (US gov / PD-old) -> research/tiger/out/<n>.jpg + list.json"""
import json, os, re, requests
H = {"User-Agent": "pd-photo-finder/1.0 (research script)"}
API = "https://commons.wikimedia.org/w/api.php"
qs = [l.strip() for l in open("research/tiger/query.txt") if l.strip() and not l.startswith("#")]
os.makedirs("research/tiger/out", exist_ok=True); out = []; seen = set()
for q in qs:
    import time; time.sleep(2)
    ps = dict(action="query", format="json", prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=1920)
    if q.startswith("Category:"): ps.update(generator="categorymembers", gcmtitle=q, gcmtype="file", gcmlimit=60)
    else: ps.update(generator="search", gsrsearch=f"filetype:bitmap {q}", gsrnamespace=6, gsrlimit=15)
    r = requests.get(API, headers=H, timeout=30, params=ps).json()
    for p in (r.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", ""); 
        if re.search(r"NC|ND", lic) or not re.search(r"public domain|PD|CC BY|CC-BY|CC0", lic, re.I) or p["title"] in seen or ii.get("width", 0) < 700: continue
        seen.add(p["title"]); n = len(out)
        try:
            img = None
            for k in range(5):
                time.sleep(2 + k * 6); rr = requests.get(ii["thumburl"], headers=H, timeout=60)
                if rr.ok and rr.headers.get("content-type", "").startswith("image"): img = rr.content; break
            if img is None: print("dl fail", p["title"]); continue
            open(f"research/tiger/out/{n:02d}.jpg", "wb").write(img)
        except Exception as e: print("dl fail", e); continue
        out.append(dict(n=n, q=q, title=p["title"], license=lic, page=ii.get("descriptionurl"), credit=re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", ""))[:120]))
        print(n, lic, p["title"][:90])
json.dump(out, open("research/tiger/out/list.json", "w"), indent=1)
