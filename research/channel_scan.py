"""Channel analyser (YouTube Data API, read-only): every upload of a channel with stats, thumbnails and outlier score.
research/channel.txt: one line per channel: "<@handle or channel URL or UC id> [shorts|long|all]"
-> research/channels/<handle>/videos.json, videos.csv, sheet.jpg (top 40 thumbnails with views), summary.txt
Quota: ~1 unit per 50 videos (playlistItems + videos.list), so a whole channel costs a few units."""
import csv, json, os, re, sys, statistics, requests
sys.path.insert(0, os.path.dirname(__file__))
from shorts_scan import token, dur          # same auth + ISO duration parser

API = 'https://www.googleapis.com/youtube/v3/'


def channel_id(H, ref):
    ref = ref.strip()
    m = re.search(r'(UC[\w-]{22})', ref)
    if m: return m.group(1)
    h = re.search(r'@([\w.-]+)', ref); h = h.group(1) if h else ref.rstrip('/').split('/')[-1]
    r = requests.get(API + 'channels', headers=H, timeout=30, params={'part': 'id', 'forHandle': '@' + h}).json()
    return (r.get('items') or [{}])[0].get('id')


def scan(H, ref, kind):
    cid = channel_id(H, ref)
    if not cid: print('channel not found', ref); return
    ch = requests.get(API + 'channels', headers=H, timeout=30, params={'part': 'snippet,statistics,contentDetails', 'id': cid}).json()['items'][0]
    name = ch['snippet']['title']; subs = int(ch['statistics'].get('subscriberCount', 0) or 0)
    up = ch['contentDetails']['relatedPlaylists']['uploads']
    ids, tok = [], None
    while True:
        r = requests.get(API + 'playlistItems', headers=H, timeout=30, params={'part': 'contentDetails', 'playlistId': up, 'maxResults': 50, **({'pageToken': tok} if tok else {})}).json()
        ids += [i['contentDetails']['videoId'] for i in r.get('items', [])]; tok = r.get('nextPageToken')
        if not tok or len(ids) >= 2000: break
    vids = []
    for i in range(0, len(ids), 50):
        for v in requests.get(API + 'videos', headers=H, timeout=30, params={'part': 'snippet,statistics,contentDetails', 'id': ','.join(ids[i:i + 50])}).json().get('items', []):
            s, st = v['snippet'], v.get('statistics', {}); secs = dur(v['contentDetails'].get('duration'))
            vids.append(dict(id=v['id'], url=('https://youtube.com/shorts/' if secs <= 180 else 'https://youtu.be/') + v['id'], title=s['title'],
                             published=s['publishedAt'][:10], secs=secs, views=int(st.get('viewCount', 0) or 0), likes=int(st.get('likeCount', 0) or 0),
                             comments=int(st.get('commentCount', 0) or 0), desc=s.get('description', '')[:1500], tags=s.get('tags', [])[:20]))
    if kind == 'shorts': vids = [v for v in vids if v['secs'] <= 180]
    elif kind == 'long': vids = [v for v in vids if v['secs'] > 180]
    if not vids: print('no videos', name); return
    med = statistics.median(v['views'] for v in vids) or 1
    for v in vids: v['outlier'] = round(v['views'] / med, 1)
    vids.sort(key=lambda v: -v['views'])
    slug = re.sub(r'\W+', '_', name).strip('_').lower()[:40]; out = f'research/channels/{slug}'
    os.makedirs(out + '/thumbs', exist_ok=True)
    json.dump(dict(channel=name, id=cid, subs=subs, kind=kind, median_views=med, videos=vids), open(out + '/videos.json', 'w'), indent=1, ensure_ascii=False)
    with open(out + '/videos.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['views', 'outlier_x_median', 'seconds', 'published', 'title', 'url'])
        for v in vids: w.writerow([v['views'], v['outlier'], v['secs'], v['published'], v['title'], v['url']])
    try:
        from PIL import Image, ImageDraw
        tw, th = 320, 180; top = vids[:40]; sheet = Image.new('RGB', (tw * 5, (th + 34) * ((len(top) + 4) // 5)), 'white'); d = ImageDraw.Draw(sheet)
        for k, v in enumerate(top):
            r = requests.get(f"https://i.ytimg.com/vi/{v['id']}/mqdefault.jpg", timeout=20)
            if r.status_code != 200: continue
            p = f"{out}/thumbs/{v['id']}.jpg"; open(p, 'wb').write(r.content)
            im = Image.open(p).convert('RGB').resize((tw, th)); x, y = (k % 5) * tw, (k // 5) * (th + 34); sheet.paste(im, (x, y))
            d.text((x + 3, y + th + 2), f"{v['views']:,} ({v['outlier']}x) {v['secs']}s", fill='black'); d.text((x + 3, y + th + 17), v['title'][:52], fill='black')
        sheet.save(out + '/sheet.jpg', quality=85)
    except Exception as e: print('sheet failed', e)
    cs = ch['statistics']; created = ch['snippet'].get('publishedAt', '')[:10]
    lines = [f"{name}: {subs:,} subs, created {created}, total views {int(cs.get('viewCount', 0) or 0):,}, {len(vids)} {kind} videos, median {int(med):,} views",
             'channel description: ' + ch['snippet'].get('description', '')[:600].replace('\n', ' | '), ''] + \
            [f"{v['views']:>12,}  {v['outlier']:>6}x  {v['secs']:>4}s  {v['published']}  {v['title']}" for v in vids[:60]]
    open(out + '/summary.txt', 'w').write('\n'.join(lines)); print('\n'.join(lines[:25]))


if __name__ == '__main__':
    H = {'Authorization': 'Bearer ' + token()}
    for line in open('research/channel.txt'):
        line = line.strip()
        if not line or line.startswith('#'): continue
        parts = line.split(); scan(H, parts[0], parts[1] if len(parts) > 1 else 'shorts')
