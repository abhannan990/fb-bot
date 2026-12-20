"""Download CC0 VRM avatars (Polygonal Mind's 100Avatars, via the CC0 Open Source Avatars registry,
github.com/ToxSam/open-source-avatars) into story3/assets/avatars/, plus a contact sheet of the cast.
Run on GitHub Actions (arweave.net is not reachable from every sandbox):
  python story3/tools/fetch_avatars.py /tmp/oa story3/assets/avatars Robert Olivia ..."""
import io, json, os, sys, urllib.request
from PIL import Image

reg, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(out, exist_ok=True)
projects = {p["id"]: p for p in json.load(open(os.path.join(reg, "data", "projects.json")))}
found = {}
for f in sorted(os.listdir(os.path.join(reg, "data", "avatars"))):
    for a in json.load(open(os.path.join(reg, "data", "avatars", f))):
        if projects.get(a.get("project_id"), {}).get("license") == "CC0" and a.get("format") == "VRM":
            found.setdefault(a["name"], a)
cast, thumbs = [], []
for n in names:
    a = found.get(n)
    if not a:
        print("missing", n); continue
    dst = os.path.join(out, f"{n}.vrm")
    if not os.path.exists(dst):
        data = None
        for attempt in range(4):
            try:
                data = urllib.request.urlopen(urllib.request.Request(a["model_file_url"], headers={"User-Agent": "story3"}), timeout=180).read()
                break
            except Exception as e:
                print("retry", n, e)
        if data is None:
            continue
        open(dst, "wb").write(data)
    try:
        g = urllib.request.urlopen(urllib.request.Request(a["thumbnail_url"], headers={"User-Agent": "story3"}), timeout=60).read()
        im = Image.open(io.BytesIO(g)); im.seek(0); thumbs.append((n, im.convert("RGB").resize((200, 200))))
    except Exception as e:
        print("thumb", n, e)
    cast.append({"name": n, "file": f"{n}.vrm", "project": a["project_id"], "license": "CC0",
                 "source": a["model_file_url"], "kb": os.path.getsize(dst) // 1024})
    print(n, os.path.getsize(dst) // 1024, "KB")
json.dump(cast, open(os.path.join(out, "cast.json"), "w"), indent=1)
open(os.path.join(out, "LICENSE.txt"), "w").write(
    "Avatars: 100Avatars by Polygonal Mind, CC0 1.0 (public domain), listed in the Open Source Avatars registry "
    "(github.com/ToxSam/open-source-avatars). Credit is not required.\n")
if thumbs:
    from PIL import ImageDraw
    cols = 8; rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 200, rows * 230), (20, 20, 24)); d = ImageDraw.Draw(sheet)
    for i, (n, im) in enumerate(thumbs):
        x, y = (i % cols) * 200, (i // cols) * 230
        sheet.paste(im, (x, y)); d.text((x + 8, y + 205), n, fill=(255, 255, 255))
    os.makedirs("previews/story3", exist_ok=True); sheet.save("previews/story3/cast.jpg", quality=90)
