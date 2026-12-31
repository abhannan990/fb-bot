"""Public-domain US Army video from dvidshub.net. query.txt lines:
search: words          -> list of ids, titles, dates, lengths (list.json)
page: ID               -> what the video page offers (addresses, credit, rights)
get: ID [height]       -> the clip itself, up to 1080 lines, no sound (out/ID.mp4) + one contact sheet"""
import re, json, sys, html, subprocess, time, os, requests
from concurrent.futures import ThreadPoolExecutor
S = requests.Session(); S.headers['User-Agent'] = 'Mozilla/5.0 (X11; Linux x86_64) footage-list'; os.makedirs('out', exist_ok=True); L = {}
def page(i):
    t = S.get(f'https://www.dvidshub.net/video/{i}', timeout=60); h = t.text; u = sorted(set(re.findall(r'https?:[^"\'\s<>]+?\.(?:mp4|m3u8)[^"\'\s<>]*', h.replace('\\/', '/')))); g = lambda p: (re.search(p, h, re.S) or [0, ''])[1]
    return dict(id=i, code=t.status_code, title=html.unescape(g(r'property="og:title" content="([^"]*)')), desc=html.unescape(g(r'property="og:description" content="([^"]*)'))[:300], by=re.sub(r'<[^>]+>|\s+', ' ', g(r'(?:Video|Courtesy Video)\s+by(.{0,300}?)</h'))[:160], pd='PUBLIC DOMAIN' in h.upper(), urls=u[:12], size=len(h))
def get(i, hgt='1080', url=None):
    p = dict(id=i, pd=True, urls=[url]) if url else page(i); mp = [u for u in p['urls'] if '.mp4' in u]; ms = [u for u in p['urls'] if 'm3u8' in u]; src = (ms or mp or [None])[0]; r = dict(p)
    if not src or not p['pd']: r['error'] = 'no address or not public domain'; return r
    f = f'out/{i}.mp4'; c = subprocess.run(['yt-dlp', '-q', '-f', f'bv*[height<={hgt}]/b[height<={hgt}]/b', '-o', f'{f}.raw', src], capture_output=True, text=True); r['dl'] = c.stderr[-300:]
    if os.path.exists(f + '.raw'):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f + '.raw', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-vf', f"scale=-2:'min({hgt},ih)'", '-pix_fmt', 'yuv420p', f]); os.remove(f + '.raw')
        r['probe'] = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height,avg_frame_rate:format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.split(); d = float(r['probe'][-1]); n = 40; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', f"fps={n / d:.5f},scale=256:-2,drawtext=text='%{{pts\\:hms}}':fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=8x5", '-frames:v', '1', '-q:v', '4', f'out/{i}.jpg'])
    return r
R = []
def do(l):
    k, v = [x.strip() for x in l.split(':', 1)]
    if k == 'search':
        o = []
        for pg in (1, 2):
            h = S.get('https://www.dvidshub.net/search/', params={'q': v, 'filter[type]': 'video', 'sort': 'relevance', 'page': pg}, timeout=60); t = h.text; o += [(a, html.unescape(re.sub(r'[-_]', ' ', b))) for a, b in dict(re.findall(r'/video/(\d+)/([a-z0-9-]+)', t)).items()]; time.sleep(1)
        return dict(search=v, code=h.status_code, found=o)
    if k == 'url': i, u = v.split(None, 1); return get(i, '1080', u)
    if k == 'near':   # the clips filmed next to a known one, slowly, one after another
        o = []
        for a in v.split():
            x, y = (list(map(int, a.split('-'))) * 2)[:2]
            for i in range(x, y + 1):
                q = page(i); time.sleep(.6)
                if q['code'] == 200: o.append([i, q['title'], q['by'].strip()[:40], q['pd'], q['urls'][:1]])
                elif q['code'] in (202, 403, 429): return dict(near=v, stopped=q['code'], found=o)
        return dict(near=v, found=o)
    return page(v) if k == 'page' else get(*v.split())
with ThreadPoolExecutor(3) as ex:
    for l, f in [(l, ex.submit(do, l)) for l in open(sys.argv[1]).read().splitlines() if ':' in l and l[0] != '#']:
        try: R.append(f.result())
        except Exception as e: R.append(dict(line=l, error=repr(e)[:300]))
json.dump(R, open('out/list.json', 'w'), indent=1); print(json.dumps(R)[:3000])
