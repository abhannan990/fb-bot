"""Fetch YouTube storyboard sprites (largest level) + max-res thumbnail for each "<id> <secs> <spec>" line in research/sb/specs.txt."""
import os, requests, math
S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
for line in open("research/sb/specs.txt"):
    p = line.split()
    if len(p) < 3 or p[0].startswith("#"): continue
    vid, secs, spec = p[0], int(p[1]), p[2]
    parts = spec.split("|"); base = parts[0]; L = len(parts) - 2; lv = parts[-1].split("#")
    w, h, n, cols, rows = map(int, lv[:5]); sigh = lv[7].replace("$", "%24")
    od = f"research/sb/{vid}"; os.makedirs(od, exist_ok=True)
    for k in range(math.ceil(n / (cols * rows))):
        u = base.replace("$L", str(L)).replace("$N", f"M{k}") + "&sigh=" + sigh
        r = S.get(u, timeout=30); print(vid, k, r.status_code, len(r.content))
        if r.ok: open(f"{od}/M{k:02d}.jpg", "wb").write(r.content)
    for t in ("maxresdefault", "hqdefault"):
        r = S.get(f"https://i.ytimg.com/vi/{vid}/{t}.jpg", timeout=30)
        if r.ok and len(r.content) > 5000: open(f"{od}/thumb.jpg", "wb").write(r.content); break
    open(f"{od}/info.txt", "w").write(f"{vid} {secs} {w}x{h} n={n} grid={cols}x{rows} step={secs/n:.2f}s\n")
