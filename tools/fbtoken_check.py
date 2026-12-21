"""Read-only: list pages the FB_DAILY_TOKEN reaches + the newest posts on the renamed Rich or Broke page. Never prints a token."""
import json, os, urllib.parse, urllib.request
G = "https://graph.facebook.com/v21.0/"
U = os.environ["FB_DAILY_TOKEN"]
def get(path, tok, **p):
    p["access_token"] = tok
    try:
        with urllib.request.urlopen(G + path + "?" + urllib.parse.urlencode(p), timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {"error": json.load(e).get("error", {}).get("message")}
acc = get("me/accounts", U, fields="id,name,category,fan_count,followers_count,tasks,access_token", limit=100).get("data", [])
for a in acc: print(a["id"], "|", a["name"], "|", a.get("category"), "| fans", a.get("fan_count"), "| followers", a.get("followers_count"), "|", ",".join(a.get("tasks", [])))
for a in acc:
    if a["id"] == "100094757330603" or "rich" in a["name"].lower():
        pt = a["access_token"]; print("== page", a["id"], a["name"])
        for p in get(f"{a['id']}/posts", pt, fields="message,created_time,status_type", limit=15).get("data", []):
            print(p["created_time"][:10], p.get("status_type"), "|", (p.get("message") or "").split("\n")[0][:90])
        r = get(f"{a['id']}/video_reels", pt, fields="description,created_time", limit=10)
        print("reels:", len(r.get("data", [])), [ (v["created_time"][:10], (v.get("description") or "")[:50]) for v in r.get("data", [])])
