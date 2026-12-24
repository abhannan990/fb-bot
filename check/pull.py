"""Read-only check of the Military YouTube channel and its Facebook page. Writes out/data.json + thumbnails. Never posts or changes anything."""
import json, os, urllib.parse, urllib.request, urllib.error, datetime as dt, concurrent.futures as cf
def call(url, data=None, h=None):
    try:
        r = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None, headers=h or {})
        return json.load(urllib.request.urlopen(r, timeout=60))
    except urllib.error.HTTPError as e: return {"error": e.code, "text": e.read().decode(errors="replace")[:500]}
    except Exception as e: return {"error": type(e).__name__}
os.makedirs("out/t", exist_ok=True); out = {"at": dt.datetime.utcnow().isoformat()}
E = os.environ
tok = call("https://oauth2.googleapis.com/token", {"client_id": E["CID"], "client_secret": E["CS"], "refresh_token": E["RT"], "grant_type": "refresh_token"})["access_token"]
H = {"Authorization": "Bearer " + tok}
def yt(p, **k): return call("https://www.googleapis.com/youtube/v3/" + p + "?" + urllib.parse.urlencode(k), None, H)
ch = yt("channels", part="snippet,statistics,brandingSettings,status,contentDetails,topicDetails,localizations", mine="true")["items"][0]
out["channel"] = ch; cid = ch["id"]; up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
ids, pg = [], ""
for _ in range(6):
    j = yt("playlistItems", part="contentDetails", playlistId=up, maxResults=50, **({"pageToken": pg} if pg else {}))
    ids += [x["contentDetails"]["videoId"] for x in j.get("items", [])]; pg = j.get("nextPageToken")
    if not pg: break
vs = []
for i in range(0, len(ids), 50): vs += yt("videos", part="snippet,status,statistics,contentDetails,topicDetails", id=",".join(ids[i:i+50])).get("items", [])
out["videos"] = vs
out["playlists"] = yt("playlists", part="snippet,contentDetails", mine="true", maxResults=50)
out["sections"] = yt("channelSections", part="snippet,contentDetails", mine="true")
out["comments"] = yt("commentThreads", part="snippet,replies", allThreadsRelatedToChannelId=cid, maxResults=100, order="time")
A = "https://youtubeanalytics.googleapis.com/v2/reports?"
out["ya"] = call(A + urllib.parse.urlencode(dict(ids="channel==MINE", startDate="2026-12-01", endDate=dt.date.today().isoformat(), dimensions="video", sort="-views", maxResults=50, metrics="views,averageViewDuration,averageViewPercentage,subscribersGained")), None, H)
def thumb(v):
    for n in ("oardefault", "maxresdefault", "hqdefault"):
        try: b = urllib.request.urlopen(f"https://i.ytimg.com/vi/{v}/{n}.jpg", timeout=20).read(); open(f"out/t/{v}.jpg", "wb").write(b); return
        except Exception: pass
with cf.ThreadPoolExecutor(8) as x: list(x.map(thumb, ids))
G = "https://graph.facebook.com/v21.0/"; U = E["FB"]; PAGE = "115260938264491"
def g(p, t, **k): k["access_token"] = t; return call(G + p + "?" + urllib.parse.urlencode(k))
acc = g("me/accounts", U, fields="id,name,access_token", limit=100).get("data", [])
t = next(p["access_token"] for p in acc if p["id"] == PAGE)
fb = out["fb"] = {}
fb["page"] = g(PAGE, t, fields="name,about,description,category,followers_count,fan_count,username,website,cover,link")
fb["perms"] = g("me/permissions", U)
def pages(p, n, **k):
    j = g(p, t, **k); r = j.get("data", []); err = j.get("error") and j
    for _ in range(n):
        nx = (j.get("paging") or {}).get("next")
        if not nx: break
        j = call(nx); r += j.get("data", [])
    return {"data": r, "err": err}
fb["posts"] = pages(PAGE + "/posts", 8, fields="id,message,created_time,permalink_url,status_type,shares,comments.limit(20).summary(true){message,created_time},reactions.summary(true).limit(0)", limit=50)
fb["reels"] = pages(PAGE + "/video_reels", 5, fields="id,description,created_time,length,views,permalink_url,post_id", limit=50)
fb["vids"] = pages(PAGE + "/videos", 5, fields="id,title,description,created_time,length,views", limit=50)
def ins(v): return v, g(v + "/video_insights", t)
with cf.ThreadPoolExecutor(6) as x: fb["ins"] = dict(x.map(ins, [r["id"] for r in fb["reels"]["data"]]))
S = (dt.date.today() - dt.timedelta(27)).isoformat(); fb["pi"] = {}
for m in ("page_daily_follows_unique", "page_daily_unfollows_unique", "page_impressions_unique", "page_video_views", "page_post_engagements", "page_views_total", "page_media_view", "page_follows"):
    fb["pi"][m] = g(PAGE + "/insights/" + m, t, period="day", since=S, until=dt.date.today().isoformat())
s = json.dumps(out)
import re; s = re.sub(r"access_token=[^\"&\\]+", "access_token=X", s)
for k in (tok, U, t): s = s.replace(k, "X")
open("out/data.json", "w").write(s); print("ok", len(vs), len(fb["reels"]["data"]), len(fb["posts"]["data"]))
