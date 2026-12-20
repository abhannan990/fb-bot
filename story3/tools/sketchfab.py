"""Find and fetch free characters from Sketchfab (official Data + Download API).

  search: python story3/tools/sketchfab.py search story3/chars/queries.txt OUT_DIR
          -> OUT_DIR/candidates.json + OUT_DIR/sheet-N.jpg (numbered thumbnails with name, licence, faces)
  fetch:  SKETCHFAB_TOKEN=... python story3/tools/sketchfab.py fetch story3/chars/pick.txt story3/assets/sketchfab
          -> <slug>.glb + credits.json (title, author, licence, url) for the video description

Only licences that allow commercial use are kept: CC0, CC-BY, CC-BY-SA (no NC/ND, no editorial).
"""
import io, json, os, sys, time, urllib.parse, urllib.request, zipfile

API = "https://api.sketchfab.com/v3"
OK_LICENSES = {"cc0", "by", "by-sa"}
UA = {"User-Agent": "story3-reels/1.0"}


def get(url, token=None, raw=False, tries=4):
    h = dict(UA)
    if token:
        h["Authorization"] = f"Token {token}"
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=120) as r:
                data = r.read()
                return data if raw else json.loads(data)
        except Exception as e:  # rate limits / blips
            print("  retry", i, url[:90], e, flush=True)
            time.sleep(3 + 5 * i)
    raise RuntimeError(f"failed: {url}")


def search(qfile, out):
    os.makedirs(out, exist_ok=True)
    seen, cands = set(), []
    for line in open(qfile):
        q = line.strip()
        if not q or q.startswith("#"):
            continue
        params = {"type": "models", "q": q, "downloadable": "true", "count": 24, "sort_by": "-likeCount",
                  "max_face_count": int(os.environ.get("MAXFACES", 150000))}
        for lic in sorted(OK_LICENSES):
            url = f"{API}/search?" + urllib.parse.urlencode({**params, "license": lic})
            try:
                res = get(url).get("results", [])
            except RuntimeError as e:
                print(e)
                continue
            for m in res:
                if m["uid"] in seen or m.get("isAgeRestricted"):
                    continue
                seen.add(m["uid"])
                imgs = sorted(m.get("thumbnails", {}).get("images", []), key=lambda i: abs(i.get("width", 0) - 256))
                cands.append({
                    "uid": m["uid"], "name": m["name"], "author": m["user"]["displayName"], "user": m["user"]["username"],
                    "license": (m.get("license") or {}).get("label") or lic, "lic": lic,
                    "faces": m.get("faceCount"), "anim": m.get("animationCount"), "likes": m.get("likeCount"),
                    "url": m.get("viewerUrl"), "thumb": imgs[0]["url"] if imgs else None, "query": q})
        print(q, "->", len(cands), flush=True)
    cands.sort(key=lambda c: -(c["likes"] or 0))
    json.dump(cands, open(f"{out}/candidates.json", "w"), indent=1)
    sheet(cands, out)


def sheet(cands, out, per=30):
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()
    for p in range(0, len(cands), per):
        chunk = cands[p:p + per]
        W, H, cols = 256, 230, 6
        img = Image.new("RGB", (W * cols, H * ((len(chunk) + cols - 1) // cols)), "white")
        d = ImageDraw.Draw(img)
        for i, c in enumerate(chunk):
            x, y = (i % cols) * W, (i // cols) * H
            try:
                t = Image.open(io.BytesIO(get(c["thumb"], raw=True))).convert("RGB")
                t.thumbnail((W - 6, 180))
                img.paste(t, (x + 3, y + 3))
            except Exception:
                pass
            n = p + i
            d.rectangle([x + 3, y + 3, x + 40, y + 22], fill="black")
            d.text((x + 6, y + 5), str(n), fill="yellow", font=font)
            d.text((x + 4, y + 186), c["name"][:34], fill="black", font=font)
            d.text((x + 4, y + 203), f'{c["lic"]} | {c["faces"] or 0:,} faces | anim {c["anim"] or 0} | {c["likes"]} likes', fill="#444", font=font)
        img.save(f"{out}/sheet-{p // per}.jpg", quality=85)


def fetch(pfile, out):
    token = os.environ["SKETCHFAB_TOKEN"]
    os.makedirs(out, exist_ok=True)
    cpath = f"{out}/credits.json"
    credits = json.load(open(cpath)) if os.path.exists(cpath) else {}
    for line in open(pfile):
        parts = line.split("#")[0].split()
        if not parts:
            continue
        uid, slug = parts[0], (parts[1] if len(parts) > 1 else parts[0])
        if os.path.exists(f"{out}/{slug}.glb") or os.path.isdir(f"{out}/{slug}"):
            continue   # already fetched (17 Dec: re-fetching every old pick hit the 429 rate limit)
        try:
            fetch_one(uid, slug, out, token, credits)
        except Exception as e:
            print("FAIL", slug, e, flush=True)
        time.sleep(8)
        json.dump(credits, open(cpath, "w"), indent=1)
    json.dump(credits, open(cpath, "w"), indent=1)


def fetch_one(uid, slug, out, token, credits):
    if True:
        info = get(f"{API}/models/{uid}")
        lic = ((info.get("license") or {}).get("slug") or "").lower()
        if lic not in OK_LICENSES:
            print("skip (licence)", uid, lic)
            return
        dl = get(f"{API}/models/{uid}/download", token=token)
        if "glb" in dl:
            data = get(dl["glb"]["url"], raw=True)
            open(f"{out}/{slug}.glb", "wb").write(data)
        else:   # gltf zip -> keep folder
            z = zipfile.ZipFile(io.BytesIO(get(dl["gltf"]["url"], raw=True)))
            z.extractall(f"{out}/{slug}")
        credits[slug] = {"uid": uid, "title": info["name"], "author": info["user"]["displayName"],
                         "license": (info.get("license") or {}).get("label"), "url": info.get("viewerUrl")}
        print("ok", slug, credits[slug], flush=True)


if __name__ == "__main__":
    {"search": search, "fetch": fetch}[sys.argv[1]](sys.argv[2], sys.argv[3])
