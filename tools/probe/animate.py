"""Wan2.2-Animate (Apache-2.0) on ZeroGPU: our render = motion/scene driver, a photo still = identity.
args: OUT tag driver.mp4 ref.png|zimage:'prompt' [mode=Character Swap|Pose Retarget] [secs]"""
import sys, os
from common import *
out, tag, drv, ref = sys.argv[1:5]
mode = (sys.argv[5] if len(sys.argv) > 5 else 'swap'); mode = 'Pose Retarget' if mode.startswith('pose') else 'Character Swap'
secs = int(sys.argv[6]) if len(sys.argv) > 6 else 3
if ref.startswith('zimage:'):
    c = client('Tongyi-MAI/Z-Image-Turbo')
    r = timed(c.predict, ref[7:].replace('_', ' '), '720x1280 ( 9:16 )', 42, 8, 3.0, False, [], api_name='/generate')
    g = r[0]; item = g[0] if isinstance(g, list) else g
    if isinstance(item, dict) and 'image' in item: item = item['image']
    ref = save(item, os.path.join(out, f'ref-{tag}.png'))
for sp in ['alexnasa/Wan2.2-Animate-ZEROGPU']:
    c = client(sp); api_dump(c, out, 'animate')
    r = timed(c.predict, {"video": handle_file(drv)}, secs, handle_file(ref), mode, (sys.argv[7] if len(sys.argv) > 7 else 'Low Res').replace('_', ' '), api_name='/animate_scene')
    if r:
        names = ['out', 'pose', 'bg', 'mask', 'face']
        for n, v in zip(names, r):
            try: save(v, os.path.join(out, f'anim-{tag}-{n}.mp4'))
            except Exception as e: print('skip', n, e)
