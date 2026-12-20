"""TRELLIS.2 image -> textured GLB (MIT). args: OUT tag image.png"""
import sys, os
from common import *
out, tag, img = sys.argv[1:4]
if img.startswith('zimage:'):
    z = client('Tongyi-MAI/Z-Image-Turbo')
    r = timed(z.predict, img[7:].replace('_', ' '), '1024x1024 ( 1:1 )', 42, 8, 3.0, False, [], api_name='/generate')
    g = r[0]; item = g[0] if isinstance(g, list) else g
    if isinstance(item, dict) and 'image' in item: item = item['image']
    img = save(item, os.path.join(out, f'trellis-in-{tag}.png'))
c = client('microsoft/TRELLIS.2'); api_dump(c, out, 'trellis')
p = timed(c.predict, handle_file(img), api_name='/preprocess_image')
src = p if p else img
timed(c.predict, False, 0, api_name='/start_generation')
r = timed(c.predict, handle_file(src) if isinstance(src, str) else src, 0, '512', 7.5, 0.7, 12, 5.0, 7.5, 0.5, 12, 3.0, 1.0, 0.0, 12, 3.0, 200000, 1024, api_name='/generate_glb')
if r: save(r if isinstance(r, str) else r, os.path.join(out, f'trellis-{tag}.glb'))
