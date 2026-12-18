"""Read-only: compare reels on My Daily Life (bot vs hand-posted). Never prints a token."""
import json, os, urllib.parse, urllib.request
G = "https://graph.facebook.com/v21.0/"
U = os.environ["FB_DAILY_TOKEN"]; PAGE = "102463732895689"
def get(path, tok, **p):
    p["access_token"] = tok
    try:
        with urllib.request.urlopen(G + path + "?" + urllib.parse.urlencode(p), timeout=60) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {"error": json.load(e).get("error", {}).get("message")}
pt = next(p["access_token"] for p in get("me/accounts", U, fields="id,access_token", limit=100)["data"] if p["id"] == PAGE)
def show(o): print(json.dumps(o, indent=1, ensure_ascii=False).replace(pt, "***").replace(U, "***"))
reels = get(f"{PAGE}/video_reels", pt, fields="id,description,created_time,updated_time,length,permalink_url,published,status,privacy,is_crossposting_eligible,content_category,source,from,application,post_id,custom_labels,universal_video_id", limit=50)
for v in reels.get("data", []):
    v.pop("source", None)
    print("=" * 60); show(v)
    show({"insights": get(f"{v['id']}/video_insights", pt).get("data", [{}])[:12] and [{k["name"]: k["values"][0]["value"]} for k in get(f"{v['id']}/video_insights", pt).get("data", [])][:15]})
    show({"thumbs": [{"pref": t.get("is_preferred"), "uri": t.get("uri", "")[:60]} for t in get(f"{v['id']}/thumbnails", pt).get("data", [])][:3]})
    if v.get("post_id"):
        show({"post": get(f"{PAGE}_{v['post_id']}", pt, fields="privacy,is_published,status_type,message,application,is_eligible_for_promotion")})
