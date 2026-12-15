"""Qwen-Image-Edit 2511 Fast (Apache-2.0, 4-8 steps): restyle one of our renders. args: OUT tag image.png 'prompt'"""
import sys, os
from common import *
out, tag, img, prompt = sys.argv[1:5]; prompt = prompt.replace('_', ' ')
tries = [('linoyts/Qwen-Image-Edit-2511-Fast', lambda c: c.predict([{"image": handle_file(img), "caption": None}], prompt, 42, False, 1.0, 4, None, None, False, 1, api_name='/infer')),
         ('multimodalart/Qwen-Image-Edit-Fast', lambda c: c.predict(handle_file(img), prompt, 42, False, 1.0, 8, False, api_name='/infer'))]
for sp, call in tries:
    try: c = client(sp)
    except Exception as e: print('connect fail', sp, e); continue
    api_dump(c, out, sp.split('/')[0]); r = timed(call, c)
    if r:
        x = r[0]
        if isinstance(x, list): x = x[0]
        if isinstance(x, dict) and 'image' in x: x = x['image']
        save(x, os.path.join(out, f'qedit-{tag}.png')); break
