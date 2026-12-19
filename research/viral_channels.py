"""Viral study part 2: every upload of the top outlier channels from research/viral/top.json (cheap: ~1 quota unit per 50 videos).
-> research/viral/channels.json: per channel subs, age, median views, and all uploads with views/secs/title/outlier-in-channel
   + research/viral/cthumbs/<id>.jpg for each channel's top 5 and bottom 3 videos (what worked vs what flopped on the SAME channel)."""
import datetime, json, os, statistics, sys, requests
sys.path.insert(0, os.path.dirname(__file__))
from shorts_scan import token, dur
API = 'https://www.googleapis.com/youtube/v3/'; OUT = 'research/viral'


def main():
    H = {'Authorization': 'Bearer ' + token()}
    top = json.load(open(OUT + '/top.json')); allv = json.load(open(OUT + '/videos.json'))
    byname = {}
    for k in ('short', 'long'):
        for x in top[k]: byname.setdefault(x['channel'], k)
    # channel ids: look up from video ids
    vid_of = {}
    for x in top['short'] + top['long']: vid_of.setdefault(x['channel'], x['id'])
    ids = list(vid_of.values()); cids = {}
    for i in range(0, len(ids), 50):
        for v in requests.get(API + 'videos', headers=H, timeout=30, params={'part': 'snippet', 'id': ','.join(ids[i:i + 50])}).json().get('items', []):
            cids[v['snippet']['channelId']] = v['snippet']['channelTitle']
    os.makedirs(OUT + '/cthumbs', exist_ok=True); res = []
    for cid, name in cids.items():
        c = requests.get(API + 'channels', headers=H, timeout=30, params={'part': 'snippet,statistics,contentDetails', 'id': cid}).json()['items'][0]
        up = c['contentDetails']['relatedPlaylists']['uploads']; vids, tok = [], None
        while True:
            r = requests.get(API + 'playlistItems', headers=H, timeout=30, params={'part': 'contentDetails', 'playlistId': up, 'maxResults': 50, **({'pageToken': tok} if tok else {})}).json()
            vids += [i['contentDetails']['videoId'] for i in r.get('items', [])]; tok = r.get('nextPageToken')
            if not tok or len(vids) >= 200: break
        out = []
        for i in range(0, len(vids), 50):
            for v in requests.get(API + 'videos', headers=H, timeout=30, params={'part': 'snippet,statistics,contentDetails', 'id': ','.join(vids[i:i + 50])}).json().get('items', []):
                s, st = v['snippet'], v.get('statistics', {})
                out.append(dict(id=v['id'], title=s['title'], published=s['publishedAt'][:10], secs=dur(v['contentDetails'].get('duration')),
                                views=int(st.get('viewCount', 0) or 0), likes=int(st.get('likeCount', 0) or 0), comments=int(st.get('commentCount', 0) or 0)))
        if not out: continue
        med = statistics.median(x['views'] for x in out) or 1
        for x in out: x['x_median'] = round(x['views'] / med, 2)
        out.sort(key=lambda x: x['published'])
        srt = sorted(out, key=lambda x: -x['views'])
        for x in srt[:5] + srt[-3:]:
            try:
                r = requests.get(f"https://i.ytimg.com/vi/{x['id']}/hqdefault.jpg", timeout=20)
                if r.status_code == 200: open(f"{OUT}/cthumbs/{x['id']}.jpg", 'wb').write(r.content)
            except Exception: pass
        res.append(dict(channel=name, id=cid, kind=byname.get(name), subs=int(c['statistics'].get('subscriberCount', 0) or 0),
                        born=c['snippet']['publishedAt'][:10], n=len(out), median=med, videos=out))
        print(f"{name[:28]:28} subs {res[-1]['subs']:>9,} videos {len(out):>4} median {int(med):>10,}")
    json.dump(res, open(OUT + '/channels.json', 'w'), indent=1, ensure_ascii=False)
    print('channels', len(res), 'videos', sum(r['n'] for r in res))


if __name__ == '__main__':
    main()
