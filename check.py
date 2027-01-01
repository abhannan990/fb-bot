"""Read-only: our channels' videos, status and whether YouTube Analytics is reachable. Only GET calls to YouTube."""
import datetime as dt, json, os, requests
E = os.environ.get
def jl(v):
    try: return json.loads(v or "null") or ""
    except ValueError: return v
def run(ch):
    i, s = E(ch + "_ID") or E("ID"), E(ch + "_SE") or E("SE")
    rt = jl(E(ch)) if ch != "CRICKET" else E("RT")
    if not rt: return {"error": "no token"}
    t = requests.post("https://oauth2.googleapis.com/token", data=dict(client_id=i, client_secret=s, refresh_token=rt, grant_type="refresh_token"), timeout=30).json()
    if "access_token" not in t: return {"error": t.get("error")}
    H = {"Authorization": "Bearer " + t["access_token"]}
    def get(p, **q):
        r = requests.get("https://www.googleapis.com/youtube/v3/" + p, params=q, headers=H, timeout=30)
        return r.json()
    c = get("channels", part="snippet,status,statistics,contentDetails", mine="true")
    if not c.get("items"): return {"error": str(c)[:300]}
    c = c["items"][0]
    ids, pg = [], ""
    for _ in range(6):
        j = get("playlistItems", part="contentDetails", maxResults=50, playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"], **({"pageToken": pg} if pg else {}))
        ids += [x["contentDetails"]["videoId"] for x in j.get("items", [])]; pg = j.get("nextPageToken")
        if not pg: break
    vs = []
    for k in range(0, len(ids), 50):
        vs += get("videos", part="snippet,status,statistics,contentDetails,liveStreamingDetails", id=",".join(ids[k:k + 50])).get("items", [])
    a = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", headers=H, timeout=30, params=dict(ids="channel==MINE", startDate="2026-12-01",
        endDate=dt.date.today().isoformat(), dimensions="insightTrafficSourceType", metrics="views"))
    return dict(at=dt.datetime.now(dt.timezone.utc).isoformat(), channel=c["snippet"]["title"], created=c["snippet"]["publishedAt"], country=c["snippet"].get("country"),
        status=c["status"], stats=c["statistics"], scope=t.get("scope"), analytics=dict(code=a.status_code, text=a.text[:600]),
        videos=[dict(id=v["id"], title=v["snippet"]["title"], published=v["snippet"]["publishedAt"], dur=v["contentDetails"].get("duration"), live=bool(v.get("liveStreamingDetails")),
            views=v["statistics"].get("viewCount"), likes=v["statistics"].get("likeCount"), status=v["status"],
            region=v["contentDetails"].get("regionRestriction"), rating=v["contentDetails"].get("contentRating"), licensed=v["contentDetails"].get("licensedContent")) for v in vs])
os.makedirs("out", exist_ok=True)
for ch in "MILITARY FACTORY WHATIF CRICKET FOOTBALL MARKETS".split():
    try: r = run(ch)
    except Exception as e: r = {"error": type(e).__name__}
    json.dump(r, open(f"out/{ch}.json", "w"), indent=1); print(ch, r.get("error"), len(r.get("videos", [])))
