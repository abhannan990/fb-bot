"""Read-only: which Facebook pages can FB_PAGE_TOKEN reach? Never prints the token."""
import os, json, urllib.request, urllib.parse

G = "https://graph.facebook.com/v21.0/"
TOK = os.environ.get("FB_PAGE_TOKEN", "")
PID = os.environ.get("FB_PAGE_ID", "")


def get(path, **p):
    p.setdefault("access_token", TOK)
    url = G + path + "?" + urllib.parse.urlencode(p)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return json.load(e)
        except Exception:
            return {"error": {"message": str(e)}}


def clean(o):
    s = json.dumps(o, indent=1)
    return s.replace(TOK, "***") if TOK else s


print("token set:", bool(TOK), "| FB_PAGE_ID set:", bool(PID))
me = get("me", fields="id,name")
print("ME:", clean(me))
dbg = get("debug_token", input_token=TOK)
d = dbg.get("data", {})
print("DEBUG:", clean({k: d.get(k) for k in ("type", "app_id", "application", "is_valid", "expires_at", "data_access_expires_at", "profile_id", "scopes", "granular_scopes", "error")}))
acc = get("me/accounts", fields="id,name,tasks", limit=100)
print("ACCOUNTS:", clean(acc))
ids = set()
for g in d.get("granular_scopes") or []:
    ids.update(g.get("target_ids") or [])
for a in (acc.get("data") or []):
    ids.add(a["id"])
for i in sorted(ids):
    print("PAGE", i, clean(get(i, fields="id,name,category,followers_count,link")))
if PID:
    print("FB_PAGE_ID page:", clean(get(PID, fields="id,name,category,followers_count,link")))
