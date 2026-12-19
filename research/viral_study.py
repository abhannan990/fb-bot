"""Viral study (19 Dec): what is going viral NOW on YouTube, Shorts AND long videos, across many faceless niches.
research/viral/queries.txt: line 1 = "DAYS", then lines "short: query" or "long: query" ("# ..." = comment).
-> research/viral/videos.json (all hits with views/subs/outlier/channel age), research/viral/thumbs/<id>.jpg,
   research/viral/sheet_short_N.jpg + sheet_long_N.jpg (top outliers, 4x5 per sheet, views/subs/age on each),
   research/viral/deep/<id>.* (auto subtitles + first 6 s frames) for the top outliers when YouTube lets the runner fetch them.
Read-only Data API: ~100 units per query."""
import datetime, glob, json, os, re, statistics, subprocess, sys, requests
sys.path.insert(0, os.path.dirname(__file__))
from shorts_scan import token, dur

API = 'https://www.googleapis.com/youtube/v3/'
OUT = 'research/viral'


def get(H, ep, **p):
    r = requests.get(API + ep, headers=H, timeout=30, params=p)
    if r.status_code != 200: print('api', ep, r.status_code, r.text[:200]); return {}
    return r.json()


def main():
    lines = [l.strip() for l in open(OUT + '/queries.txt') if l.strip() and not l.startswith('#')]
    days = int(lines[0].split()[0]); H = {'Authorization': 'Bearer ' + token()}
    after = (datetime.datetime.utcnow() - datetime.timedelta(days=days)).strftime('%Y-%m-%dT00:00:00Z')
    seen = {}
    for l in lines[1:]:
        kind, q = [s.strip() for s in l.split(':', 1)]
        j = get(H, 'search', part='snippet', q=q, type='video', order='viewCount', publishedAfter=after, maxResults=25 if kind == 'short' else 20,
                relevanceLanguage='en', videoDuration='short' if kind == 'short' else 'medium')
        for it in j.get('items', []): seen.setdefault(it['id']['videoId'], dict(q=q, kind=kind))
        print(kind, q, len(j.get('items', [])))
        if kind == 'long':   # long = 4-20 min ("medium") plus 20 min+ ("long")
            j = get(H, 'search', part='snippet', q=q, type='video', order='viewCount', publishedAfter=after, maxResults=10, relevanceLanguage='en', videoDuration='long')
            for it in j.get('items', []): seen.setdefault(it['id']['videoId'], dict(q=q, kind=kind))
    ids = list(seen); vids = {}
    for i in range(0, len(ids), 50):
        for v in get(H, 'videos', part='snippet,statistics,contentDetails', id=','.join(ids[i:i + 50])).get('items', []): vids[v['id']] = v
    cids = list({v['snippet']['channelId'] for v in vids.values()}); chs = {}
    for i in range(0, len(cids), 50):
        for c in get(H, 'channels', part='statistics,snippet', id=','.join(cids[i:i + 50])).get('items', []): chs[c['id']] = c
    now = datetime.datetime.utcnow(); out = []
    for vid, v in vids.items():
        s, st = v['snippet'], v.get('statistics', {}); c = chs.get(s['channelId'], {}); cs = c.get('statistics', {})
        subs = int(cs.get('subscriberCount', 0) or 0); views = int(st.get('viewCount', 0) or 0); secs = dur(v['contentDetails'].get('duration'))
        born = c.get('snippet', {}).get('publishedAt', '')[:10]
        age = (now - datetime.datetime.strptime(born, '%Y-%m-%d')).days if born else None
        out.append(dict(id=vid, kind=seen[vid]['kind'], q=seen[vid]['q'], title=s['title'], channel=s['channelTitle'], subs=subs,
                        channel_videos=int(cs.get('videoCount', 0) or 0), channel_age_days=age, views=views,
                        likes=int(st.get('likeCount', 0) or 0), comments=int(st.get('commentCount', 0) or 0), secs=secs,
                        published=s['publishedAt'][:10], outlier=round(views / max(subs, 1000), 1),
                        lang=s.get('defaultAudioLanguage') or s.get('defaultLanguage'), desc=s.get('description', '')[:1500], tags=s.get('tags', [])[:20]))
    os.makedirs(OUT + '/thumbs', exist_ok=True); os.makedirs(OUT + '/deep', exist_ok=True)
    json.dump(out, open(OUT + '/videos.json', 'w'), indent=1, ensure_ascii=False)
    print('videos', len(out))
    # top outliers per kind: real reach (>=200k Shorts / >=50k long) from channels under 1M subs, ranked by views/subs
    from PIL import Image, ImageDraw, ImageFont
    try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    except Exception: F = None
    top = {}
    for kind, floor in (('short', 200000), ('long', 50000)):
        t = [x for x in out if x['kind'] == kind and x['views'] >= floor and x['subs'] < 1000000]
        t.sort(key=lambda x: -x['outlier']); top[kind] = t[:60]
        for n in range(0, len(top[kind]), 20):
            chunk = top[kind][n:n + 20]; tw, th = 480, 360 if kind == 'short' else 270
            sheet = Image.new('RGB', (tw * 4, (th + 44) * 5), 'white'); d = ImageDraw.Draw(sheet)
            for k, x in enumerate(chunk):
                r = requests.get(f"https://i.ytimg.com/vi/{x['id']}/hqdefault.jpg", timeout=20)
                if r.status_code != 200: continue
                p = f"{OUT}/thumbs/{x['id']}.jpg"; open(p, 'wb').write(r.content)
                im = Image.open(p).convert('RGB').resize((tw, th)); X, Y = (k % 4) * tw, (k // 4) * (th + 44); sheet.paste(im, (X, Y))
                d.text((X + 3, Y + th + 2), f"#{n + k + 1} {x['views']:,} v | {x['subs']:,} subs | {x['secs']}s | ch {x['channel_age_days']}d", fill='black', font=F)
                d.text((X + 3, Y + th + 22), x['title'][:48], fill='black', font=F)
            sheet.save(f"{OUT}/sheet_{kind}_{n // 20 + 1}.jpg", quality=82)
    json.dump(top, open(OUT + '/top.json', 'w'), indent=1, ensure_ascii=False)
    # deep look (script + opening seconds) for the top 25 of each kind; YouTube may refuse datacenter IPs, then we log it
    for kind in top:
        for x in top[kind][:25]:
            u = 'https://www.youtube.com/watch?v=' + x['id']; base = f"{OUT}/deep/{x['id']}"
            r = subprocess.run(['yt-dlp', '--skip-download', '--write-auto-subs', '--write-subs', '--sub-langs', 'en.*,en', '--sub-format', 'vtt',
                                '-o', base + '.%(ext)s', u], capture_output=True, text=True, timeout=120)
            if r.returncode: open(base + '.err', 'w').write(r.stderr[-800:]); print('deep blocked', x['id'], r.stderr[-160:].strip()); continue
            r = subprocess.run(['yt-dlp', '-f', 'worst[height>=360]/worst', '--download-sections', '*0-8', '-o', base + '.open.%(ext)s', u],
                               capture_output=True, text=True, timeout=180)
            vid = glob.glob(base + '.open.*')
            if vid:
                os.makedirs(base + '_f', exist_ok=True)
                subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', vid[0], '-vf', 'fps=2,scale=-2:320,tile=8x2', '-frames:v', '1', base + '.open.jpg'])
                for f in vid: os.remove(f)
                os.rmdir(base + '_f')
    print('deep files', len(glob.glob(OUT + '/deep/*.vtt')), 'subs,', len(glob.glob(OUT + '/deep/*.open.jpg')), 'opening strips')


if __name__ == '__main__':
    main()
