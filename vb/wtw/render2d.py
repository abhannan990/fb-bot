"""render all 2D/map shots of the edit into /tmp/wtw/frames/<shot>/f0001.jpg (30 fps)"""
import os, sys, math
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edit import EDIT
OUT = "/tmp/wtw/frames"
def job(e):
    a, b, src, n, x = e
    import two, maps
    f = getattr(two, n, None) or getattr(maps, n); dur = b - a; N = math.ceil(dur * 30) + 2
    os.makedirs(f"{OUT}/{n}", exist_ok=True)
    for i in range(N):
        p = f"{OUT}/{n}/f{i + 1:04d}.jpg"
        if os.path.exists(p): continue
        f(i / 30, dur).convert("RGB").save(p, quality=92)
    return n
if __name__ == "__main__":
    only = sys.argv[1:]
    todo = [e for e in EDIT if e[2] in "2m" and (not only or e[3] in only)]
    todo.sort(key=lambda e: -(e[1] - e[0]))
    with Pool(4) as p:
        for n in p.imap_unordered(job, todo): print("done", n, flush=True)
