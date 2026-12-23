"""Public-domain WW2 footage finder + cutter (runs on GitHub Actions; sandbox IPs are rate-limited by Wikimedia/archive).
query.txt lines:
  ia: <archive.org search>      -> contact sheets of the top hits
  iaid: <identifier>            -> contact sheet of that item
  commons: <search>             -> contact sheets of Commons videos (public-domain licences only)
  full: <ia identifier> <name>  -> whole film (720p) in the run's artifact "full", not committed
  cut: <ia identifier or Commons File:...> <from s> <to s> <name>   -> best-quality clip <name>.mp4
Output: out/ (sheets/<id>.jpg with time labels, list.json, clips/) pushed to orphan branch media-pd-footage."""
import json, os, re, subprocess, time, requests
H = {"User-Agent": "pd-footage-finder/1.0 (research script)"}
OUT = "out"; os.makedirs(f"{OUT}/sheets", exist_ok=True); os.makedirs(f"{OUT}/clips", exist_ok=True)
LIST = f"{OUT}/list.json"; items = json.load(open(LIST)) if os.path.exists(LIST) else {}
def sh(*a): return subprocess.run(a, capture_output=True, text=True)
def dur(f):
    r = sh("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f)
    try: return float(r.stdout.strip())
    except: return 0
def ia_files(ident):
    m = requests.get(f"https://archive.org/metadata/{ident}", headers=H, timeout=60).json()
    fs = m.get("files", []); meta = m.get("metadata", {})
    vids = [f for f in fs if re.search(r"\.(mp4|mpeg|mpg|mov|avi|ogv|m4v|mkv)$", f["name"], re.I)]
    return meta, vids
def pick(vids, best):
    def sz(f): return int(f.get("size") or 0)
    if best:  # largest h264/mpeg2 = best quality
        return max(vids, key=sz) if vids else None
    mp4 = [f for f in vids if f["name"].lower().endswith(".mp4")] or vids
    small = [f for f in mp4 if 0 < sz(f) < 400e6]
    return min(small or mp4, key=sz) if (small or mp4) else None
def dl(url, path):
    with requests.get(url, headers=H, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(path, "wb") as f:
            for c in r.iter_content(1 << 20): f.write(c)
def sheet(src, name):
    d = dur(src); step = max(2, d / 120)
    sh("ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
       f"fps=1/{step:.3f},scale=256:-2", f"/tmp/{name}_%03d.jpg")
    fr = sorted(f for f in os.listdir("/tmp") if f.startswith(name + "_") and f.endswith(".jpg"))
    for i, f in enumerate(fr):
        t = i * step
        sh("ffmpeg", "-v", "error", "-y", "-i", f"/tmp/{f}", "-vf", f"drawbox=x=0:y=0:w=110:h=26:color=black@0.7:t=fill,drawtext=text='{int(t//60)}m{int(t%60):02d}s':x=4:y=4:fontsize=18:fontcolor=yellow", f"/tmp/L{f}")
    sh("ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", f"/tmp/L{name}_%03d.jpg", "-vf", "tile=10x12", "-frames:v", "1", "-q:v", "4", f"{OUT}/sheets/{name}.jpg")
    for f in fr: os.remove(f"/tmp/{f}"); os.remove(f"/tmp/L{f}")
    return d
def do_ia(ident):
    if ident in items: return
    meta, vids = ia_files(ident); f = pick(vids, False)
    if not f: print("no video", ident); return
    src = f"/tmp/src_{abs(hash(ident))}" + os.path.splitext(f["name"])[1]
    try: dl(f"https://archive.org/download/{ident}/{requests.utils.quote(f['name'])}", src)
    except Exception as e: print("dl fail", ident, e); return
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", ident)[:60]; d = sheet(src, safe); os.remove(src)
    items[ident] = dict(src="ia", title=str(meta.get("title"))[:150], date=str(meta.get("date", "")), rights=str(meta.get("licenseurl", meta.get("rights", "")))[:200], sheet=f"sheets/{safe}.jpg", dur=round(d, 1), file=f["name"])
    print("sheet", ident, round(d), "s", meta.get("title"))
def commons_search(q):
    r = requests.get("https://commons.wikimedia.org/w/api.php", headers=H, timeout=60, params=dict(action="query", format="json", generator="search", gsrsearch=f"filetype:video {q}", gsrnamespace=6, gsrlimit=15, prop="imageinfo", iiprop="url|extmetadata|size")).json()
    return list((r.get("query", {}).get("pages", {}) or {}).values())
def do_commons_page(p, best=False):
    ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {}); lic = md.get("LicenseShortName", {}).get("value", "")
    if not re.search(r"public domain|PD", lic, re.I): print("skip lic", p["title"], lic); return None
    return ii, lic
def main():
    qs = [l.strip() for l in open("query.txt") if l.strip() and not l.startswith("#")]
    for q in qs:
        time.sleep(1.5)
        k, _, v = q.partition(":"); v = v.strip()
        try:
            if k == "ia":
                r = requests.get("https://archive.org/advancedsearch.php", headers=H, timeout=60, params={"q": f"({v}) AND mediatype:movies", "fl[]": ["identifier", "title"], "rows": 6, "output": "json"}).json()
                for d in r["response"]["docs"]: do_ia(d["identifier"])
            elif k == "iaid": do_ia(v)
            elif k == "commons":
                for p in commons_search(v):
                    if p["title"] in items: continue
                    x = do_commons_page(p)
                    if not x: continue
                    ii, lic = x; src = "/tmp/c" + os.path.splitext(ii["url"])[1]
                    if int(ii.get("size", 0)) > 600e6: continue
                    dl(ii["url"], src); safe = re.sub(r"[^A-Za-z0-9_-]", "_", p["title"][5:])[:60]; d = sheet(src, safe); os.remove(src)
                    items[p["title"]] = dict(src="commons", title=p["title"], rights=lic, page=ii.get("descriptionurl"), sheet=f"sheets/{safe}.jpg", dur=round(d, 1))
                    print("sheet", p["title"], round(d))
            elif k == "full":   # whole film, best source, 720p-height h264 -> out/full (artifact only, not committed)
                ident, name = v.split()[:2]; os.makedirs(f"{OUT}/full", exist_ok=True)
                meta, vids = ia_files(ident); f = pick(vids, True); src = "/tmp/full" + os.path.splitext(f["name"])[1]
                dl(f"https://archive.org/download/{ident}/{requests.utils.quote(f['name'])}", src)
                sh("ffmpeg", "-v", "error", "-y", "-i", src, "-vf", "scale=-2:'min(720,ih)'", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", f"{OUT}/full/{name}.mp4")
                os.remove(src); items["full:" + name] = dict(src=ident, title=str(meta.get("title"))[:150], dur=round(dur(f"{OUT}/full/{name}.mp4"), 1)); print("full", name)
            elif k == "cut":
                ident, a, b, name = v.split()[:4]
                if ident.startswith("File:"):
                    p = list(requests.get("https://commons.wikimedia.org/w/api.php", headers=H, timeout=60, params=dict(action="query", format="json", titles=ident, prop="imageinfo", iiprop="url")).json()["query"]["pages"].values())[0]
                    url = p["imageinfo"][0]["url"]; ext = os.path.splitext(url)[1]
                else:
                    meta, vids = ia_files(ident); f = pick(vids, True); url = f"https://archive.org/download/{ident}/{requests.utils.quote(f['name'])}"; ext = os.path.splitext(f["name"])[1]
                src = "/tmp/cut" + ext
                if not os.path.exists(src + ".id") or open(src + ".id").read() != ident:
                    dl(url, src); open(src + ".id", "w").write(ident)
                sh("ffmpeg", "-v", "error", "-y", "-ss", a, "-to", b, "-i", src, "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", f"{OUT}/clips/{name}.mp4")
                r = sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f"{OUT}/clips/{name}.mp4")
                items["cut:" + name] = dict(src=ident, a=a, b=b, size=r.stdout.strip()); print("cut", name, r.stdout.strip())
        except Exception as e: print("ERR", q, e)
        json.dump(items, open(LIST, "w"), indent=1)
main()
