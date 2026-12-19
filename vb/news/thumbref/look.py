import os, sys, json, requests
sys.argv = ['x']; exec(open('vb/news/thumbref/scan.py').read().split("H = {")[0])
H = {'Authorization': 'Bearer ' + token()}
ids = [l.strip() for l in open('vb/news/thumbref/look.txt') if l.strip()]
r = requests.get('https://www.googleapis.com/youtube/v3/videos', headers=H, params=dict(part='snippet,statistics,contentDetails', id=','.join(ids)), timeout=30).json()
out = [dict(id=v['id'], title=v['snippet']['title'], channel=v['snippet']['channelTitle'], published=v['snippet']['publishedAt'], dur=v['contentDetails']['duration'], stats=v['statistics'], desc=v['snippet']['description'][:400]) for v in r.get('items', [])]
os.makedirs('vb/news/thumbref/out', exist_ok=True); json.dump(out, open('vb/news/thumbref/out/look.json', 'w'), indent=1); print(out)
