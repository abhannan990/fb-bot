"""Outlier scan: which recent Shorts beat their OWN channel's normal views (median) by 2x or more, on channels like ours.
job.json "scan": {"queries":[...], "days":120, "channels":30} -> outliers.json. Search has its own daily quota; the rest costs ~8 units a channel."""
import collections, datetime, json, re, statistics as st, requests
API = "https://www.googleapis.com/youtube/v3/"


def secs(d):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (86400, 3600, 60, 1))) if m else 0


def run(tok, cfg, out):
    def get(ep, **p):
        r = requests.get(API + ep, headers={"Authorization": f"Bearer {tok}"}, params=p, timeout=60)
        if r.status_code != 200: print(ep, r.status_code, r.text[:200]); return {}
        return r.json()
    now = datetime.datetime.now(datetime.timezone.utc); after = (now - datetime.timedelta(days=cfg["days"])).strftime("%Y-%m-%dT00:00:00Z")
    hits = collections.Counter()
    for q in cfg["queries"]:
        items = get("search", part="snippet", q=q, type="video", order="viewCount", publishedAfter=after, videoDuration="short", maxResults=50, relevanceLanguage="en").get("items", [])
        for c in {x["snippet"]["channelId"] for x in items}: hits[c] += 1
    ids = [c for c, _ in hits.most_common(150)]; ch = []
    for i in range(0, len(ids), 50): ch += get("channels", part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50])).get("items", [])
    ch = [c for c in ch if 1000 <= int(c["statistics"].get("subscriberCount", 0)) <= 3000000 and int(c["statistics"].get("videoCount", 0)) >= 15]
    ch.sort(key=lambda c: -hits[c["id"]]); res = []
    for c in ch[:cfg["channels"]]:
        up = c["contentDetails"]["relatedPlaylists"]["uploads"]; v = []; t = None
        for _ in range(3):
            r = get("playlistItems", part="contentDetails", playlistId=up, maxResults=50, **({"pageToken": t} if t else {}))
            j = [x["contentDetails"]["videoId"] for x in r.get("items", [])]
            if j: v += get("videos", part="snippet,statistics,contentDetails", id=",".join(j)).get("items", [])
            t = r.get("nextPageToken")
            if not t: break
        s = [dict(id=x["id"], title=x["snippet"]["title"], views=int(x["statistics"].get("viewCount", 0)), likes=int(x["statistics"].get("likeCount", 0)), secs=secs(x["contentDetails"].get("duration")), date=x["snippet"]["publishedAt"][:10], cat=x["snippet"].get("categoryId")) for x in v]
        # normal = median of its Shorts older than 3 days (new ones are still growing)
        s = [x for x in s if 0 < x["secs"] <= 180 and x["date"] < (now - datetime.timedelta(days=3)).strftime("%Y-%m-%d")]
        if len(s) < 12: continue
        med = st.median(x["views"] for x in s) or 1
        o = sorted([dict(x, times=round(x["views"] / med, 1)) for x in s if x["views"] >= 2 * med and x["date"] >= after[:10]], key=lambda x: -x["times"])
        res.append(dict(channel=c["snippet"]["title"], subs=int(c["statistics"]["subscriberCount"]), hits=hits[c["id"]], shorts=len(s), median=int(med), outliers=o[:15], flops=sorted(s, key=lambda x: x["views"])[:4]))
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False); print("channels", len(res))
