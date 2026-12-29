"""Wan 2.2 image-to-video (Apache-2.0) via public ZeroGPU Spaces. args: OUT tag image 'prompt' [secs] -> OUT/wan-<tag>.mp4"""
import sys, os
from common import *
out, tag, img, prompt = sys.argv[1:5]; prompt = prompt.replace('_', ' '); secs = float(sys.argv[5]) if len(sys.argv) > 5 else 2
for sp in ['zerogpu-aoti/wan2-2-fp8da-aoti-faster', 'r3gm/wan2-2-fp8da-aoti-preview', 'Wan-AI/Wan-2.2-5B']:
    try: c = client(sp)
    except Exception as e: print('connect fail', sp, e); continue
    api_dump(c, out, sp.split('/')[0])
    info = c.view_api(return_format='dict', print_info=False)
    for name, ep in info.get('named_endpoints', {}).items():
        ps = ep.get('parameters', [])
        if not any('image' in (p.get('parameter_name') or '').lower() or 'image' in str(p.get('type')).lower() and 'filepath' in str(p.get('type')).lower() for p in ps): continue
        kw = {}
        for p in ps:
            n = p.get('parameter_name') or ''; ln = n.lower()
            if 'image' in ln and 'last' not in ln and 'end' not in ln: kw[n] = handle_file(img)
            elif ln in ('prompt', 'input_prompt', 'text', 'prompt_text'): kw[n] = prompt
            elif 'duration' in ln or ln in ('seconds', 'secs'): kw[n] = secs
        print('try', sp, name, list(kw))
        r = timed(c.predict, api_name=name, **kw)
        if r:
            x = r[0] if isinstance(r, (list, tuple)) else r
            save(x, os.path.join(out, f'wan-{tag}.mp4')); sys.exit(0)
