#!/usr/bin/env python3
""""Did you know?" military fact IMAGE posts for the Asma 6 Facebook page (21 Dec 2026, replaces the hourly news cards).

Person 21 Dec: no random posts, no links in the description; "did you know" facts with clickbait, high quality images
related to the post, 2-3 pictures when needed, not the same format every time.

Facts are hand-written and checked by Claude in tools/fb_facts.json (hook, short line on the image, caption text, comment
question, Commons photo searches). One post per run, at most one every GAP_MIN minutes. Formats rotate (never the same
twice in a row): hero (1 big photo), split (2 photos + labels), trio (3 photos), stat (photo + huge number).
Photos: free-licence Wikimedia Commons files only, credited by author + licence in the caption (no URLs anywhere).
A fact counts as posted when its hook line is already in a page post.

env: FB_USER_TOKEN, FB_PAGE, HOOK_FONT (Anton ttf), BODY_FONT (Oswald ttf), DRY=1 (render every fact to out/, post nothing),
     ONLY=id1,id2 (dry: just these), GAP_MIN (default 170), HASHTAGS
"""
import datetime as dt, html, io, json, os, random, re, time, urllib.parse, urllib.request
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

UA = {"User-Agent": "FactCardBot/1.0 (military fact image cards; python-urllib)"}
G = "https://graph.facebook.com/v21.0/"
FREE = re.compile(r"^(CC0|CC BY(-SA)? [\d.]+|CC BY(-SA)?|Public domain|PD.*|No restrictions)", re.I)
W, H = 1080, 1350
YEL, RED = (255, 212, 0), (215, 31, 31)


def get(url, timeout=40):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read()


def clean(s):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    s = re.sub(r"https?://\S+", "", s)
    return re.sub(r"\s+", " ", s).strip()


def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({"format": "json", **params})
    for a in range(4):
        try:
            d = json.loads(get(url))
            if "error" in d:
                raise RuntimeError(str(d["error"])[:120])
            return d
        except Exception as e:
            print(f"  commons retry {a}: {type(e).__name__} {e}"); time.sleep(5 * (a + 1))
    return {}


USED = set()


def sat(im):
    return sum(im.convert("HSV").resize((64, 64)).split()[1].getdata()) / (64 * 64 * 255)


def photo(spec):
    """spec {file} or {q, must, bw} -> (PIL image, credit, title) or None. Colour photos first unless bw is allowed."""
    if spec.get("file"):
        pages = api(dict(action="query", titles=spec["file"], prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1600)).get("query", {}).get("pages", {}).values()
    else:
        pages = sorted(api(dict(action="query", generator="search", gsrsearch=f"{spec['q']} filetype:bitmap", gsrnamespace=6, gsrlimit=40,
                                prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1600)).get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    keep_bw = None
    for p in pages:
        t = p.get("title", ""); ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata") or {}
        lic = clean((md.get("LicenseShortName") or {}).get("value", ""))
        if t in USED or not FREE.match(lic) or ii.get("width", 0) < 800 or ii.get("height", 0) < 450:
            continue
        if not spec.get("file"):
            if spec.get("must") and not re.search(spec["must"], t, re.I):
                continue
            if re.search(r"(map|logo|diagram|chart|insignia|patch|seal|flag|drawing|svg|stamp|poster|coin|badge|schematic|plan[ _]view)", t, re.I):
                continue
        try:
            im = Image.open(io.BytesIO(get(ii.get("thumburl") or ii["url"], 90))).convert("RGB")
        except Exception:
            continue
        artist = clean((md.get("Artist") or {}).get("value", "")) or clean((md.get("Credit") or {}).get("value", "")) or "unknown"
        art = re.sub(r"\s*\(talk\)|\s*\|.*$", "", artist)[:70]
        got = (im, f"{art} ({lic}, Wikimedia Commons)", t)
        if sat(im) >= 0.12 or spec.get("file"):
            USED.add(t); print(f"  photo {t}"); return got
        if spec.get("bw") and keep_bw is None:
            keep_bw = got
    if keep_bw:
        USED.add(keep_bw[2]); print(f"  photo (b&w) {keep_bw[2]}")
    return keep_bw


def F(path, n, wt=None):
    f = ImageFont.truetype(path, n)
    if wt:
        try:
            f.set_variation_by_name(wt)
        except Exception:
            pass
    return f


def cover(im, w, h, fy=0.38):
    s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    x0 = (im.width - w) // 2; y0 = int(max(0, im.height - h) * fy)
    out = im.crop((x0, y0, x0 + w, y0 + h))
    if sat(out) >= 0.12:
        out = ImageEnhance.Color(out).enhance(1.12)
    out = ImageEnhance.Contrast(out).enhance(1.08)
    return out.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=3))


def shade(im, y0, y1, a0, a1, col=(0, 0, 0)):
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(int(y0), int(y1)):
        k = (y - y0) / max(1, (y1 - y0)); d.line([(0, y), (W, y)], fill=(*col, int(a0 + (a1 - a0) * k ** 1.4)))


def words(hook):
    """'This plane was *built around its gun*' -> [(word, yellow?)]"""
    out, hot = [], False
    for w in hook.split():
        st = w.startswith("*"); en = w.rstrip(".,!?'\"").endswith("*")
        if st:
            hot = True
        out.append((w.replace("*", ""), hot))
        if en:
            hot = False
    return out


def fit(d, ws, font, maxw):
    lines, cur = [], []
    for w in ws:
        if cur and d.textlength(" ".join(x for x, _ in cur + [w]), font=font) > maxw:
            lines.append(cur); cur = []
        cur.append(w)
    return lines + ([cur] if cur else [])


def hook_block(im, hook, top, bottom, fonts, maxw=1000, sizes=(132, 120, 110, 100, 92, 84, 76, 70), align="c", x0=40):
    d = ImageDraw.Draw(im, "RGBA"); ws = words(hook.upper())
    for s in sizes:
        f = F(fonts[0], s); ls = fit(d, ws, f, maxw); lh = int(s * 1.08)
        if len(ls) * lh <= bottom - top and len(ls) <= 4:
            break
    y = top + (bottom - top - len(ls) * lh) // 2
    for ln in ls:
        tw = d.textlength(" ".join(w for w, _ in ln), font=f); x = (W - tw) / 2 if align == "c" else x0
        for w, hot in ln:
            d.text((x, y), w, font=f, fill=YEL if hot else "white", stroke_width=max(3, s // 22), stroke_fill=(0, 0, 0))
            x += d.textlength(w + " ", font=f)
        y += lh
    return y


def badge(im, fonts, x=36, y=36, txt="DID YOU KNOW?"):
    d = ImageDraw.Draw(im, "RGBA"); f = F(fonts[0], 50); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([x + 6, y + 8, x + tw + 52, y + 84], 10, fill=(0, 0, 0, 120))
    d.rounded_rectangle([x, y, x + tw + 46, y + 76], 10, fill=YEL); d.text((x + 23, y + 6), txt, font=f, fill=(12, 12, 12))


def label(im, fonts, txt, x, y, col=YEL):
    d = ImageDraw.Draw(im, "RGBA"); f = F(fonts[1], 40, "Bold"); tw = d.textlength(txt, font=f)
    d.rounded_rectangle([x, y, x + tw + 40, y + 62], 8, fill=(12, 12, 14, 225)); d.rectangle([x, y, x + 10, y + 62], fill=col)
    d.text((x + 24, y + 6), txt, font=f, fill="white")


def subline(im, fonts, txt, y, size=40, col=(225, 225, 230)):
    d = ImageDraw.Draw(im, "RGBA"); f = F(fonts[1], size, "Regular"); ls = fit(d, [(w, 0) for w in txt.split()], f, 960)
    for ln in ls:
        s = " ".join(w for w, _ in ln); d.text(((W - d.textlength(s, font=f)) / 2, y), s, font=f, fill=col, stroke_width=2, stroke_fill=(0, 0, 0)); y += int(size * 1.3)
    return y


def arrow(im, a, b, col=RED, wdt=16):
    d = ImageDraw.Draw(im, "RGBA"); import math
    d.line([a, b], fill=(0, 0, 0, 150), width=wdt + 8); d.line([a, b], fill=col, width=wdt)
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L = 52
    pts = [b, (b[0] - L * math.cos(ang - 0.5), b[1] - L * math.sin(ang - 0.5)), (b[0] - L * math.cos(ang + 0.5), b[1] - L * math.sin(ang + 0.5))]
    d.polygon(pts, fill=col)


def render(fact, pics, fmt, fonts, out):
    im = Image.new("RGB", (W, H), (8, 8, 10)); fy = fact.get("fy", [0.38] * 3)
    if fmt == "hero":
        im.paste(cover(pics[0][0], W, H, fy[0]), (0, 0)); shade(im, 0, 260, 120, 0); shade(im, 640, H, 0, 245)
        badge(im, fonts); y = hook_block(im, fact["hook"], 800, 1180, fonts); subline(im, fonts, fact["sub"], min(y + 18, 1210))
    elif fmt == "split":
        im.paste(cover(pics[0][0], W, 560, fy[0]), (0, 0)); im.paste(cover(pics[1][0], W, 560, fy[1]), (0, H - 560))
        d = ImageDraw.Draw(im); d.rectangle([0, 556, W, H - 556], fill=(10, 10, 12)); d.rectangle([0, 556, W, 562], fill=YEL); d.rectangle([0, H - 562, W, H - 556], fill=YEL)
        badge(im, fonts); y = hook_block(im, fact["hook"], 574, H - 574 - 52, fonts, sizes=(92, 84, 76, 70, 64, 58)); subline(im, fonts, fact["sub"], y + 4, 34)
        labs = fact.get("labels") or []
        if len(labs) > 0 and labs[0]:
            label(im, fonts, labs[0], 30, 470)
        if len(labs) > 1 and labs[1]:
            label(im, fonts, labs[1], 30, H - 92)
    elif fmt == "trio":
        im.paste(cover(pics[0][0], W, 760, fy[0]), (0, 0)); im.paste(cover(pics[1][0], 534, 330, fy[1]), (0, 770)); im.paste(cover(pics[2][0], 536, 330, fy[2]), (544, 770))
        d = ImageDraw.Draw(im); d.rectangle([0, 760, W, 770], fill=YEL); d.rectangle([534, 770, 544, 1100], fill=YEL); d.rectangle([0, 1100, W, 1108], fill=YEL)
        shade(im, 0, 240, 120, 0); badge(im, fonts)
        labs = fact.get("labels") or []
        for i, (x, y) in enumerate([(30, 680), (20, 1030), (564, 1030)]):
            if i < len(labs) and labs[i]:
                label(im, fonts, labs[i], x, y)
        y = hook_block(im, fact["hook"], 1112, H - 70, fonts, sizes=(84, 76, 70, 64, 58, 52)); subline(im, fonts, fact["sub"], y, 32)
    else:   # stat
        im.paste(cover(pics[0][0], W, 860, fy[0]), (0, 0)); shade(im, 0, 260, 120, 0); shade(im, 520, 860, 0, 255, (8, 8, 10)); badge(im, fonts)
        d = ImageDraw.Draw(im); n = fact["stat"]; s = 250
        while d.textlength(n, font=F(fonts[0], s)) > 1000:
            s -= 10
        f = F(fonts[0], s); d.text(((W - d.textlength(n, font=f)) / 2, 640), n, font=f, fill=YEL, stroke_width=8, stroke_fill=(0, 0, 0))
        u = fact.get("unit", ""); fu = F(fonts[1], 54, "Bold"); d.text(((W - d.textlength(u, font=fu)) / 2, 640 + s * 1.2), u, font=fu, fill="white")
        y = hook_block(im, fact["hook"], 640 + s * 1.2 + 80, H - 110, fonts, sizes=(76, 70, 64, 58, 52)); subline(im, fonts, fact["sub"], y + 6, 32)
    if fact.get("arrow"):
        a = fact["arrow"]; arrow(im, tuple(a[:2]), tuple(a[2:4]))
    d = ImageDraw.Draw(im, "RGBA"); f = F(fonts[1], 26, "Medium"); t = "MILITARY MACHINES 3D"
    d.text((W - 30 - d.textlength(t, font=f), H - 40), t, font=f, fill=(255, 255, 255, 150))
    im.save(out, quality=94, subsampling=0)


NEED = {"hero": 1, "stat": 1, "split": 2, "trio": 3}


def build(fact, fonts, out):
    fmt = fact["fmt"]; pics = []
    for spec in fact["imgs"]:
        if len(pics) >= NEED[fmt]:
            break
        p = photo(spec)
        if p:
            pics.append(p)
    if len(pics) < NEED[fmt]:   # fall back to a format the photos can fill
        fmt = {3: "trio", 2: "split", 1: "stat" if fact.get("stat") else "hero"}.get(len(pics))
        if not fmt:
            print(f"  no photo for {fact['id']}: skipped"); return None
        print(f"  format -> {fmt} ({len(pics)} photos)")
    render(fact, pics, fmt, fonts, out)
    cred = "; ".join(dict.fromkeys(p[1] for p in pics))
    hook = fact["hook"].replace("*", "")
    cap = f"{hook}\n\n{fact['text']}\n\n{fact['ask']}\n\nPhoto{'s' if len(pics) > 1 else ''}: {cred}\n\n{os.environ.get('HASHTAGS', '#didyouknow #military #history #militaryhistory #army #ww2')}"
    assert "http" not in cap and "www." not in cap, "no links in captions"
    open(out.replace(".jpg", ".txt"), "w").write(cap)
    return fmt, cap


def multipart(fields, fname, data):
    b = "----factbot" + str(random.random())[2:]; body = io.BytesIO()
    for k, v in fields.items():
        body.write(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode())
    body.write(f"--{b}\r\nContent-Disposition: form-data; name=\"source\"; filename=\"{fname}\"\r\nContent-Type: image/jpeg\r\n\r\n".encode())
    body.write(data); body.write(f"\r\n--{b}--\r\n".encode())
    return body.getvalue(), f"multipart/form-data; boundary={b}"


def fb(path, tok, data=None, ctype=None, **p):
    p["access_token"] = tok; url = G + path + "?" + urllib.parse.urlencode(p)
    req = urllib.request.Request(url, data=data, headers={"Content-Type": ctype} if ctype else {}, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Facebook error {e.code}: {e.read().decode(errors='replace').replace(tok, '***')[:600]}")


def main():
    dry = os.environ.get("DRY", "0") == "1"; os.makedirs("out", exist_ok=True)
    fonts = (os.environ.get("HOOK_FONT", "Anton.ttf"), os.environ.get("BODY_FONT", "Oswald.ttf"))
    facts = [f for f in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fb_facts.json")))["facts"] if not f.get("hold")]
    if dry:
        only = [x for x in os.environ.get("ONLY", "").split(",") if x]
        for f in facts:
            if only and f["id"] not in only:
                continue
            print(f"[{f['id']}] {f['fmt']}"); r = build(f, fonts, f"out/{f['id']}.jpg")
            if r:
                print(f"  -> {r[0]}")
        return
    user = os.environ["FB_USER_TOKEN"]; page = os.environ["FB_PAGE"]; gap = int(os.environ.get("GAP_MIN", "170"))
    acc = [a for a in fb("me/accounts", user, fields="id,name,access_token", limit=100).get("data", []) if a["id"] == page]
    if not acc:
        raise SystemExit("page not found for this token")
    ptok = acc[0]["access_token"]; hooks = {f["hook"].replace("*", ""): f for f in facts}
    posts = fb(f"{page}/posts", ptok, fields="message,created_time", limit=100).get("data", [])
    done, last = set(), None
    for p in posts:   # newest first
        first = (p.get("message") or "").split("\n", 1)[0].strip()
        if first in hooks:
            done.add(hooks[first]["id"])
            if last is None:
                last = (hooks[first], dt.datetime.strptime(p["created_time"], "%Y-%m-%dT%H:%M:%S%z"))
    if last:
        age = (dt.datetime.now(dt.timezone.utc) - last[1]).total_seconds() / 60
        if age < gap:
            print(f"last fact post {age:.0f} min ago (gap {gap}): wait"); return
    todo = [f for f in facts if f["id"] not in done]
    if not todo:
        print("all facts posted: add more to tools/fb_facts.json"); return
    nxt = next((f for f in todo if not last or f["fmt"] != last[0]["fmt"]), todo[0])   # never the same format twice in a row
    print(f"posting [{nxt['id']}] {nxt['fmt']} ({len(todo) - 1} left after this)")
    r = build(nxt, fonts, "out/fact.jpg")
    if not r:
        return
    body, ct = multipart({"caption": r[1], "published": "true"}, "fact.jpg", open("out/fact.jpg", "rb").read())
    res = fb(f"{page}/photos", ptok, data=body, ctype=ct); print("posted", res.get("post_id") or res.get("id"))


if __name__ == "__main__":
    main()
