"""Read-only: public comments on a page's recent reels/posts (text only, no commenter names or ids) -> JSON.
env FB_USER_TOKEN, FB_PAGE, OUT. Never prints a token."""
import json, os, urllib.parse, urllib.request, urllib.error

G = "https://graph.facebook.com/v21.0/"
TOK = os.environ["FB_USER_TOKEN"].strip(); PAGE = os.environ["FB_PAGE"]


def get(path, tok, **p):
    p["access_token"] = tok
    try:
        with urllib.request.urlopen(G + path + "?" + urllib.parse.urlencode(p), timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        return {"error": e.read().decode(errors="replace").replace(tok, "***").replace(TOK, "***")[:300]}


pt = get(PAGE, TOK, fields="access_token")
ptok = pt.get("access_token") or TOK
if "error" in pt:
    print("page token:", pt["error"])
out, errs = [], []
for kind, fields in (("video_reels", "id,description,created_time,views"), ("posts", "id,message,created_time")):
    d = get(f"{PAGE}/{kind}", ptok, fields=fields, limit=40)
    if "error" in d:
        errs.append([kind, d["error"]])
    for v in d.get("data", []):
        c = get(f"{v['id']}/comments", ptok, fields="message,created_time,like_count", limit=100, filter="stream")
        if "error" in c:
            errs.append([v["id"], c["error"]])
        out.append({"kind": kind, "id": v["id"], "t": v["created_time"], "views": v.get("views"),
                    "title": (v.get("description") or v.get("message") or "")[:90],
                    "comments": [[x["created_time"], x.get("like_count", 0), x.get("message", "")] for x in c.get("data", [])]})
json.dump({"items": out, "errors": errs[:10]}, open(os.environ["OUT"], "w"), indent=1, ensure_ascii=False)
print(len(out), "posts", sum(len(o["comments"]) for o in out), "comments", errs[:3])
