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
k, n = [int(x) for x in os.environ.get('SHARD', '0/1').split('/')]
lines = [l.strip() for l in open(reqs) if l.strip() and not l.strip().startswith('#')]
lines = [l for l in lines if not os.path.exists(os.path.join(out, l.split('|')[0].strip() + '.bvh'))]   # only missing moves get sharded
for i, line in enumerate(lines):
    if i % n != k: continue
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
