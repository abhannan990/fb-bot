"""which frames this machine draws: job.json {"n": 36, "pc": 100, "spp": 16, "shots": {"A": 168}, "stills": ["s5"]} -> shell lines"""
import json, sys
j = json.load(open('job.json')); p = int(sys.argv[1]); st = j.get('stills', []); m = j['n']-len(st)
if p >= m and st[p-m][0] == "k": print(f"python thriller.py {st[p-m]} /tmp/fr/{st[p-m]}.jpg 100 {j.get('spp', 24)}")
elif p >= m: print(f"OUT=/tmp/fr python still.py {st[p-m]} hd")
else:
    F = [(s, f) for s, r in j.get('shots', {}).items() for f in (range(r) if isinstance(r, int) else range(*r))][p::m]
    for s in dict.fromkeys(a for a, _ in F): print(f"python {j.get('script', 'film.py')} {s} {','.join(str(f) for a, f in F if a == s)} /tmp/fr {j.get('pc', 100)} {j.get('spp', 16)}")
