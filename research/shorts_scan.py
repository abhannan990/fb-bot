"""Competitor scan: the most-viewed recent YouTube Shorts for each query (YouTube Data API, read-only).
research/scan.txt: line 1 = days back (e.g. 120), then one search query per line.
-> research/shorts/scan.json (title, channel, subs, views, likes, comments, duration, published, outlier = views/subs)
   + research/shorts/thumbs/<id>.jpg (hq thumbnails) for visual review. ~100 quota units per query."""
import json, os, re, sys, datetime, requests

def token():
    for p in ('YT_EXPLAINER_', 'YT_'):
        rt = os.environ.get(p + 'REFRESH_TOKEN')
        if not rt: continue
        r = requests.post('https://oauth2.googleapis.com/token', timeout=30, data={
            'client_id': os.environ.get(p + 'CLIENT_ID') or os.environ['YT_CLIENT_ID'],
            'client_secret': os.environ.get(p + 'CLIENT_SECRET') or os.environ['YT_CLIENT_SECRET'],
            'refresh_token': rt, 'grant_type': 'refresh_token'})
        if r.status_code == 200: print('auth', p); return r.json()['access_token']
        print('auth failed', p, r.status_code)
    sys.exit('no YouTube auth')

def dur(s):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', s or '') or None
    return sum(int(g or 0) * k for g, k in zip(m.groups(), (3600, 60, 1))) if m else 0

def channel(handle):
    """every video of one channel: full title, description, tags, stats, length + transcript when YouTube gives one
    -> research/channel/<handle>.json"""
    H = {'Authorization': 'Bearer ' + token()}; API = 'https://www.googleapis.com/youtube/v3/'
    c = requests.get(API + 'channels', headers=H, timeout=30, params={'part': 'snippet,statistics,contentDetails', 'forHandle': handle}).json()['items'][0]
    pl = c['contentDetails']['relatedPlaylists']['uploads']; ids, page = [], ''
    while True:
        j = requests.get(API + 'playlistItems', headers=H, timeout=30, params={'part': 'contentDetails', 'playlistId': pl, 'maxResults': 50, **({'pageToken': page} if page else {})}).json()
        ids += [x['contentDetails']['videoId'] for x in j.get('items', [])]; page = j.get('nextPageToken')
        if not page or len(ids) >= 300: break
    out = []
    for i in range(0, len(ids), 50):
        for v in requests.get(API + 'videos', headers=H, timeout=30, params={'part': 'snippet,statistics,contentDetails', 'id': ','.join(ids[i:i + 50])}).json().get('items', []):
            s, st = v['snippet'], v.get('statistics', {})
            out.append(dict(id=v['id'], title=s['title'], published=s['publishedAt'][:10], secs=dur(v['contentDetails'].get('duration')),
                            views=int(st.get('viewCount', 0) or 0), likes=int(st.get('likeCount', 0) or 0), comments=int(st.get('commentCount', 0) or 0),
                            desc=s.get('description', ''), tags=s.get('tags', [])))
    try:
        from youtube_transcript_api import YouTubeTranscriptApi as T
        api = T()
        for x in out:
            try: x['transcript'] = ' '.join(t.text for t in api.fetch(x['id'], languages=['en', 'en-US', 'en-GB']))
            except Exception as e: x['transcript_error'] = str(e)[:120]
    except Exception as e: print('transcripts skipped', e)
    os.makedirs('research/channel', exist_ok=True)
    json.dump(dict(channel=c['snippet']['title'], subs=c['statistics'].get('subscriberCount'), videos=out),
              open(f"research/channel/{handle.strip('@')}.json", 'w'), indent=1, ensure_ascii=False)
    print('channel', c['snippet']['title'], c['statistics'].get('subscriberCount'), 'subs,', len(out), 'videos,', sum('transcript' in x for x in out), 'transcripts')


def main():
    lines = [l.strip() for l in open(os.environ.get('SCAN_FILE','research/scan.txt')) if l.strip() and not l.startswith('#')]
    if lines[0].startswith('channel '): return channel(lines[0].split()[1])
    days, queries = int(lines[0].split()[0]), lines[1:]
    mode = lines[0].split()[1] if len(lines[0].split()) > 1 else 'short'
    OUT = os.environ.get('SCAN_OUT') or ('research/claude' if mode != 'short' else 'research/shorts')
    H = {'Authorization': 'Bearer ' + token()}
    after = (datetime.datetime.utcnow() - datetime.timedelta(days=days)).strftime('%Y-%m-%dT00:00:00Z')
    API = 'https://www.googleapis.com/youtube/v3/'
    seen = {}
    for q in queries:
        r = requests.get(API + 'search', headers=H, timeout=30, params={'part': 'snippet', 'q': q, 'type': 'video', **({'videoDuration': 'short'} if mode == 'short' else {'videoDuration': 'medium'} if mode == 'wide' else {}),
                         'order': 'viewCount' if mode in ('short', 'wide') else 'relevance', 'publishedAfter': after, 'maxResults': 50 if mode != 'short' else 25, 'relevanceLanguage': 'en', 'safeSearch': 'none'})
        if r.status_code != 200: print('search failed', q, r.status_code, r.text[:200]); continue
        for it in r.json().get('items', []):
            vid = it['id']['videoId']; seen.setdefault(vid, {'q': q})
        print('q', q, len(r.json().get('items', [])))
    ids = list(seen)
    vids = {}
    for i in range(0, len(ids), 50):
        r = requests.get(API + 'videos', headers=H, timeout=30, params={'part': 'snippet,statistics,contentDetails', 'id': ','.join(ids[i:i + 50])})
        for v in r.json().get('items', []): vids[v['id']] = v
    chs = {}
    cids = list({v['snippet']['channelId'] for v in vids.values()})
    for i in range(0, len(cids), 50):
        r = requests.get(API + 'channels', headers=H, timeout=30, params={'part': 'statistics,snippet', 'id': ','.join(cids[i:i + 50])})
        for c in r.json().get('items', []): chs[c['id']] = c
    out = []
    for vid, v in vids.items():
        s, st, c = v['snippet'], v.get('statistics', {}), chs.get(v['snippet']['channelId'], {})
        subs = int(c.get('statistics', {}).get('subscriberCount', 0) or 0); views = int(st.get('viewCount', 0) or 0)
        out.append(dict(id=vid, q=seen[vid]['q'], title=s['title'], channel=s['channelTitle'], subs=subs, channel_videos=int(c.get('statistics', {}).get('videoCount', 0) or 0),
                        views=views, likes=int(st.get('likeCount', 0) or 0), comments=int(st.get('commentCount', 0) or 0),
                        secs=dur(v['contentDetails'].get('duration')), published=s['publishedAt'][:10], outlier=round(views / max(subs, 1000), 1),
                        desc=s.get('description', '')[:5000] if mode != 'short' else s.get('description', '')[:300], tags=s.get('tags', [])[:15]))
    out.sort(key=lambda x: -x['views'])
    os.makedirs(OUT + '/thumbs', exist_ok=True)
    json.dump(out, open(OUT + '/scan.json', 'w'), indent=1, ensure_ascii=False)
    for x in out[:120]:
        try:
            r = requests.get(f"https://i.ytimg.com/vi/{x['id']}/hqdefault.jpg", timeout=20)
            if r.status_code == 200: open(f"{OUT}/thumbs/{x['id']}.jpg", 'wb').write(r.content)
        except Exception as e: print('thumb', x['id'], e)
    print('videos', len(out))
    for x in out[:40]: print(f"{x['views']:>11,} {x['outlier']:>7} {x['secs']:>3}s {x['channel'][:22]:22} {x['title'][:70]}")


if __name__ == '__main__':
    main()
