"""Batch Kimodo text-to-motion: model + text encoder load ONCE, then every request line -> BVH (CMU names) in reels3/lib/mocap/kimodo/.
usage: python batch.py requests.txt OUTDIR ; line = name | seconds | prompt   (# comments ok)"""
import sys, os, subprocess
import kimodo.scripts.generate as G
reqs, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
cache = {}
_lm = G.load_model
def cached(*a, **k):
    key = repr((a, sorted(k.items())))
    if key not in cache: cache[key] = _lm(*a, **k)
    return cache[key]
G.load_model = cached
here = os.path.dirname(os.path.abspath(__file__))
for line in open(reqs):
    line = line.strip()
    if not line or line.startswith('#'): continue
    name, sec, prompt = [x.strip() for x in line.split('|', 2)]
    dst = os.path.join(out, name + '.bvh')
    if os.path.exists(dst): print('skip (exists)', name); continue
    tmp = f'/tmp/kim_{name}'
    sys.argv = ['kimodo_gen', prompt, '--model', os.environ.get('KIMODO_MODEL', 'Kimodo-SOMA-RP-v1.1'), '--duration', sec,
                '--num_samples', '1', '--bvh', '--bvh_standard_tpose', '--output', tmp]
    try: G.main()
    except Exception as e: print('FAIL', name, repr(e)[:300]); continue
    src = tmp + '.bvh' if os.path.exists(tmp + '.bvh') else os.path.join(tmp, sorted(f for f in os.listdir(tmp) if f.endswith('.bvh'))[0])
    os.replace(src, dst)
    subprocess.check_call([sys.executable, '-I', os.path.join(here, '..', 'mocap', 'rename_bvh.py'), 'soma', dst])
    print('OK', name, flush=True)
