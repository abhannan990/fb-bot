"""TRELLIS.2 image -> textured GLB (MIT). args: OUT tag image.png"""
import sys, os
from common import *
out, tag, img = sys.argv[1:4]
c = client('microsoft/TRELLIS.2'); api_dump(c, out, 'trellis')
p = timed(c.predict, handle_file(img), api_name='/preprocess_image')
src = p if p else img
timed(c.predict, False, 0, api_name='/start_generation')
r = timed(c.predict, handle_file(src) if isinstance(src, str) else src, 0, '512', 7.5, 0.7, 12, 5.0, 7.5, 0.5, 12, 3.0, 1.0, 0.0, 12, 3.0, 200000, 1024, api_name='/generate_glb')
if r: save(r if isinstance(r, str) else r, os.path.join(out, f'trellis-{tag}.glb'))
