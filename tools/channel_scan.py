"""Public facts about other YouTube channels (read-only Data API): channel stats + last uploads with views,
duration, live details. python tools/channel_scan.py research/channel.txt research/channels/"""
import json
import os
import sys

import requests

API = "https://www.googleapis.com/youtube/v3"


def token():
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}, timeout=30)
    r.raise_for_status()
    return r.json()["access_token"]


def get(h, path, **p):
    r = requests.get(f"{API}/{path}", params=p, headers=h, timeout=30)
    r.raise_for_status()
    return r.json()


def main():
    h = {"Authorization": f"Bearer {token()}"}
    os.makedirs(sys.argv[2], exist_ok=True)
    for line in open(sys.argv[1]):
        handle = line.strip()
        if not handle or handle.startswith("#"):
            continue
        ch = get(h, "channels", part="snippet,statistics,contentDetails,brandingSettings,topicDetails", forHandle=handle)
        items = ch.get("items") or []
        if not items:
            print("not found", handle)
            continue
        c = items[0]
        ups = c["contentDetails"]["relatedPlaylists"]["uploads"]
        ids, tok = [], None
        for _ in range(4):
            pl = get(h, "playlistItems", part="contentDetails", playlistId=ups, maxResults=50, **({"pageToken": tok} if tok else {}))
            ids += [i["contentDetails"]["videoId"] for i in pl.get("items", [])]
            tok = pl.get("nextPageToken")
            if not tok:
                break
        vids = []
        for k in range(0, len(ids), 50):
            v = get(h, "videos", part="snippet,statistics,contentDetails,liveStreamingDetails,status", id=",".join(ids[k:k + 50]))
            for x in v.get("items", []):
                vids.append({"id": x["id"], "title": x["snippet"]["title"], "published": x["snippet"]["publishedAt"],
                             "views": int(x["statistics"].get("viewCount", 0)), "likes": int(x["statistics"].get("likeCount", 0) or 0),
                             "comments": int(x["statistics"].get("commentCount", 0) or 0), "duration": x["contentDetails"]["duration"],
                             "live": x.get("liveStreamingDetails"), "tags": x["snippet"].get("tags", [])[:15],
                             "desc": x["snippet"]["description"][:600], "made_for_kids": x["status"].get("madeForKids")})
        out = {"handle": handle, "title": c["snippet"]["title"], "desc": c["snippet"]["description"],
               "created": c["snippet"]["publishedAt"], "country": c["snippet"].get("country"), "stats": c["statistics"],
               "keywords": c.get("brandingSettings", {}).get("channel", {}).get("keywords"), "videos": vids}
        json.dump(out, open(os.path.join(sys.argv[2], handle.strip("@") + ".json"), "w"), indent=1, ensure_ascii=False)
        print(handle, c["statistics"], len(vids), "videos")


if __name__ == "__main__":
    main()
