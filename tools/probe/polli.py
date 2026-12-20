"""Pollinations free image (no key). args: OUT tag 'prompt_with_underscores' [w] [h] [seed] -> OUT/polli-<tag>.png"""
import sys, os, time, urllib.parse, urllib.request
out, tag, prompt = sys.argv[1:4]; prompt = prompt.replace('_', ' ')
w = sys.argv[4] if len(sys.argv) > 4 else '1920'; h = sys.argv[5] if len(sys.argv) > 5 else '1080'; seed = sys.argv[6] if len(sys.argv) > 6 else '7'
url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?width={w}&height={h}&nologo=true&seed={seed}&model=flux"
for a in range(4):
    try:
        t = time.time(); d = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=240).read()
        if len(d) > 20000: open(os.path.join(out, f'polli-{tag}.png'), 'wb').write(d); print('ok', len(d), round(time.time() - t, 1), 's'); break
        print('small', len(d))
    except Exception as e: print('fail', a, e); time.sleep(20)
