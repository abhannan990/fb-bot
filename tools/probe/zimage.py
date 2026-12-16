"""Z-Image Turbo stills (Apache-2.0). args: OUT tag 'prompt' [res] [seed]  -> OUT/zimg-<tag>.png"""
import sys, os
from common import *
out, tag, prompt = sys.argv[1:4]; prompt = prompt.replace('_', ' '); res = sys.argv[4] if len(sys.argv) > 4 else 'portrait'; res = {'portrait': '720x1280 ( 9:16 )', 'wide': '1280x720 ( 16:9 )'}.get(res, res.replace('_', ' '))   # no ( ) in req lines: they break the shell
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 42
if 'anon' in sys.argv[6:]: os.environ['HF_ANON'] = '1'   # own runner IP = own anonymous ZeroGPU quota (account quota shared by all threads)
for sp in ['Tongyi-MAI/Z-Image-Turbo', 'mrfakename/Z-Image-Turbo']:
    try: c = client(sp)
    except Exception as e: print('connect fail', sp, e); continue
    api_dump(c, out, sp.split('/')[0])
    r = timed(c.predict, prompt, res, seed, 8, 3.0, False, [], api_name='/generate')
    if r:
        g = r[0]; item = g[0] if isinstance(g, list) else g
        if isinstance(item, (list, tuple)): item = item[0]
        if isinstance(item, dict) and 'image' in item: item = item['image']
        save(item, os.path.join(out, f'zimg-{tag}.png')); break
