"""Compare a rival live video with our own channel's recent lives (read-only, test only)."""
import json, os, requests
from live import ytlive
tok = ytlive._token(); H = {"Authorization": f"Bearer {tok}"}; API = "https://www.googleapis.com/youtube/v3/"
def g(path, **p): return requests.get(API + path, headers=H, params=p, timeout=30).json()
out = {}
vid = os.environ["VID"]
it = (g("videos", part="snippet,liveStreamingDetails,statistics,contentDetails,status", id=vid).get("items") or [{}])[0]
out["ref"] = it
cid = it.get("snippet", {}).get("channelId")
if cid: out["ref_channel"] = g("channels", part="snippet,statistics,brandingSettings", id=cid)
out["ref_channel_recent"] = g("search", part="snippet", channelId=cid, order="date", maxResults=15, type="video") if cid else None
me = g("channels", part="snippet,statistics,status,brandingSettings,contentDetails", mine="true")
out["me"] = me
bc = g("liveBroadcasts", part="snippet,status,contentDetails,statistics", mine="true", maxResults=25)
out["my_broadcasts"] = bc
ids = [b["id"] for b in bc.get("items", [])]
if ids: out["my_videos"] = g("videos", part="snippet,statistics,status,liveStreamingDetails", id=",".join(ids))
os.makedirs("previews/views", exist_ok=True)
open("previews/views/info.json", "w").write(json.dumps(out, indent=1, ensure_ascii=False))
th = it.get("snippet", {}).get("thumbnails", {})
best = (th.get("maxres") or th.get("high") or {}).get("url")
if best: open("previews/views/ref-thumb.jpg", "wb").write(requests.get(best).content)
for v in out.get("my_videos", {}).get("items", [])[:3]:
    t = v["snippet"].get("thumbnails", {}); u = (t.get("maxres") or t.get("high") or {}).get("url")
    if u: open(f"previews/views/my-{v['id']}.jpg", "wb").write(requests.get(u).content)
print("done")
