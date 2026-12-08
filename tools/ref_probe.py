"""Look at a reference YouTube live: title, description, tags, thumbnail, a few frames (test only)."""
import json, os, subprocess, requests
from live import ytlive
VID = os.environ["VID"]
os.makedirs("previews/ref", exist_ok=True)
tok = ytlive._token()
j = requests.get("https://www.googleapis.com/youtube/v3/videos", headers={"Authorization": f"Bearer {tok}"},
                 params={"part": "snippet,liveStreamingDetails,statistics,contentDetails", "id": VID}).json()
it = (j.get("items") or [{}])[0]
sn = it.get("snippet", {})
open("previews/ref/info.json", "w").write(json.dumps(it, indent=1, ensure_ascii=False))
print("TITLE", sn.get("title")); print("CHANNEL", sn.get("channelTitle")); print("TAGS", sn.get("tags"))
print("STATS", it.get("statistics"), it.get("liveStreamingDetails"))
th = sn.get("thumbnails", {})
best = (th.get("maxres") or th.get("standard") or th.get("high") or {}).get("url")
if best:
    open("previews/ref/thumb.jpg", "wb").write(requests.get(best).content)
try:
    url = subprocess.check_output(["yt-dlp", "-g", "-f", "best[height<=1080]", f"https://www.youtube.com/watch?v={VID}"],
                                  text=True, timeout=120).strip().splitlines()[0]
    for i in range(6):
        subprocess.run([__import__("imageio_ffmpeg").get_ffmpeg_exe(), "-loglevel", "error", "-y", "-i", url, "-ss", str(i * 15), "-frames:v", "1",
                        f"previews/ref/frame-{i}.jpg"], timeout=120)
    print("FRAMES ok")
except Exception as e:
    print("FRAMES failed", e)
