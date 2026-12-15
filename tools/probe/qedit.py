"""Qwen-Image-Edit (Apache-2.0): restyle one of our renders (e.g. 'make this a real photo'). args: OUT tag image.png 'prompt' [steps]"""
import sys, os
from common import *
out, tag, img, prompt = sys.argv[1:5]; steps = int(sys.argv[5]) if len(sys.argv) > 5 else 24
c = client('Qwen/Qwen-Image-Edit'); api_dump(c, out, 'qedit')
r = timed(c.predict, handle_file(img), prompt.replace('_', ' '), 42, False, 4.0, steps, False, api_name='/infer')
if r: save(r[0], os.path.join(out, f'qedit-{tag}.png'))
