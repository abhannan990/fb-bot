"""Cold open for a WITNESS Short: the scariest seconds first, then the story from the start.
python3 witness/shorts/coldopen.py FILM.mp4 CONFIG.json OUT.mp4 OUT_CONFIG.json
CONFIG 'cold': {"from": s, "len": s, "end": film end (s, drops the end card), "texts": [[t0, t1, text, size, rgb, dy], ...] (times inside the cold open)}
Writes OUT.mp4 = film[from:from+len] + film[0:end] and a config with every time shifted by len (vert.py input)."""
import json, subprocess, sys, copy
SRC, CFG, OUT, OCFG = sys.argv[1:5]
c = json.load(open(CFG)); co = c['cold']; L = co['len']; f0 = co['from']; end = co.get('end', 1e9)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-filter_complex',
    f"[0:v]trim={f0}:{f0 + L},setpts=PTS-STARTPTS[v0];[0:a]atrim={f0}:{f0 + L},asetpts=PTS-STARTPTS,afade=t=out:st={L - 0.15}:d=0.15[a0];"
    f"[0:v]trim=0:{end},setpts=PTS-STARTPTS[v1];[0:a]atrim=0:{end},asetpts=PTS-STARTPTS[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]",
    '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-c:a', 'aac', '-b:a', '256k', OUT], check=True)
o = copy.deepcopy(c); o.pop('cold')
for l in o['lines']:
    l['start'] += L; l['end'] += L
    for w in l['words']: w['s'] += L; w['e'] += L
if 'alt' in o: o['alt'] = [[t + L, a] for t, a in o['alt']]
for k in ('relight', 'end_from'):
    if k in o: o[k] += L
o['texts'] = co.get('texts', []) + [[t0 + L, t1 + L] + r for t0, t1, *r in o.get('texts', [])]
json.dump(o, open(OCFG, 'w'), indent=1); print('cold open', f0, L, 'film to', end)
