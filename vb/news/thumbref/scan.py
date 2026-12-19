"""Top defence-news long videos (last 30 days) -> thumbnail sheets with views/subs. Out: vb/news/thumbref/out/"""
import os, sys, json, io, requests
from PIL import Image, ImageDraw, ImageFont
def token():
    for p in ('YT_EXPLAINER_', 'YT_'):
        rt = os.environ.get(p + 'REFRESH_TOKEN')
        if not rt: continue
        r = requests.post('https://oauth2.googleapis.com/token', timeout=30, data={'client_id': os.environ.get(p + 'CLIENT_ID') or os.environ['YT_CLIENT_ID'],
            'client_secret': os.environ.get(p + 'CLIENT_SECRET') or os.environ['YT_CLIENT_SECRET'], 'refresh_token': rt, 'grant_type': 'refresh_token'})
        if r.status_code == 200: return r.json()['access_token']
    sys.exit('no auth')
H = {'Authorization': 'Bearer ' + token()}; API = 'https://www.googleapis.com/youtube/v3/'
from datetime import datetime, timedelta, timezone
after = (datetime.now(timezone.utc) - timedelta(days=30)).strftime('%Y-%m-%dT%H:%M:%SZ')
Q = [l.strip() for l in open('vb/news/thumbref/queries.txt') if l.strip()]
ids = {}
for q in Q:
    for dur in ('medium', 'long'):
        r = requests.get(API + 'search', headers=H, params=dict(part='snippet', q=q, type='video', order='viewCount', publishedAfter=after, videoDuration=dur, maxResults=25), timeout=30).json()
        for it in r.get('items', []): ids[it['id']['videoId']] = q
V = []; L = list(ids)
for i in range(0, len(L), 50):
    r = requests.get(API + 'videos', headers=H, params=dict(part='snippet,statistics,contentDetails', id=','.join(L[i:i + 50])), timeout=30).json()
    V += r.get('items', [])
ch = {}
cids = list({v['snippet']['channelId'] for v in V})
for i in range(0, len(cids), 50):
    r = requests.get(API + 'channels', headers=H, params=dict(part='statistics', id=','.join(cids[i:i + 50])), timeout=30).json()
    for c in r.get('items', []): ch[c['id']] = int(c['statistics'].get('subscriberCount', 0) or 0)
rows = []
for v in V:
    vw = int(v['statistics'].get('viewCount', 0)); s = ch.get(v['snippet']['channelId'], 0)
    rows.append(dict(id=v['id'], title=v['snippet']['title'], channel=v['snippet']['channelTitle'], views=vw, subs=s, x=round(vw / max(s, 1000), 2), q=ids[v['id']]))
rows.sort(key=lambda r: -r['views']); os.makedirs('vb/news/thumbref/out', exist_ok=True)
json.dump(rows, open('vb/news/thumbref/out/videos.json', 'w'), indent=1)
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
def sheet(sel, name):
    S = Image.new('RGB', (4 * 480, ((len(sel) + 3) // 4) * 310), (20, 20, 20)); d = ImageDraw.Draw(S)
    for k, r in enumerate(sel):
        try:
            b = requests.get(f"https://i.ytimg.com/vi/{r['id']}/hqdefault.jpg", timeout=20).content; im = Image.open(io.BytesIO(b)).convert('RGB')
            im = im.crop((0, 45, 480, 315))
        except Exception: continue
        x, y = (k % 4) * 480, (k // 4) * 310; S.paste(im, (x, y))
        d.text((x + 6, y + 274), f"{r['views']/1000:.0f}k views · {r['subs']/1000:.0f}k subs · {r['channel'][:22]}", font=F, fill=(255, 230, 120))
    S.save(f'vb/news/thumbref/out/{name}.jpg', quality=85)
top = rows[:40]; out = sorted([r for r in rows if r['views'] > 20000], key=lambda r: -r['x'])[:40]
sheet(top[:20], 'top_views_1'); sheet(top[20:40], 'top_views_2'); sheet(out[:20], 'top_outliers_1'); sheet(out[20:40], 'top_outliers_2')
print(len(rows), 'videos')
