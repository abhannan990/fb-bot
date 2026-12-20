#!/usr/bin/env python3
"""Short re-cut of a voiced reel without re-voicing (16 Dec growth rules: explainers 18-25 s, loop ending).
usage: python3 tools/cutvoice.py <story> l1,l2,l5,...  [--gap 0.12] [--tail 0.35]
Keeps previews/witness/<story>/{voice,timeline}_full.* as the source, writes a new voice.flac + timeline.json where
dropped lines have zero length (their beats collapse to 0 s in make.py, so the engine never shows those shots)."""
import json, os, subprocess, sys
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
st = sys.argv[1]; keep = sys.argv[2].split(',')
gap = float(sys.argv[sys.argv.index('--gap') + 1]) if '--gap' in sys.argv else 0.12
tail = float(sys.argv[sys.argv.index('--tail') + 1]) if '--tail' in sys.argv else 0.35
D = os.path.join(REPO, 'previews/witness', st)
for a, b in (('voice.flac', 'voice_full.flac'), ('timeline.json', 'timeline_full.json')):
    if not os.path.exists(os.path.join(D, b)): os.rename(os.path.join(D, a), os.path.join(D, b))
tl = json.load(open(os.path.join(D, 'timeline_full.json')))
cur, segs, out = 0.1, [], []
for l in tl['lines']:
    if l['id'] not in keep:
        out.append(None); continue
    a, b = max(0, l['start'] - 0.04), l['end'] + 0.06
    off = cur + (l['start'] - a) - l['start']; segs.append((a, b))
    out.append({**l, 'start': round(cur, 3), 'end': round(l['end'] + off, 3), 'words': [{**w, 's': round(w['s'] + off, 3), 'e': round(w['e'] + off, 3)} for w in l.get('words', [])]})
    cur = cur + (b - a) + gap + 0.04
last_end = max(x['end'] for x in out if x)
# dropped lines: zero length at the start of the next kept line; trailing ones at the very end
nxt = round(last_end + tail, 3)
for i in range(len(out) - 1, -1, -1):
    if out[i] is None: out[i] = {**tl['lines'][i], 'start': nxt, 'end': nxt, 'words': [], 'dropped': True}
    else: nxt = out[i]['start']
json.dump({'duration': round(last_end + tail, 3), 'lines': out, 'cut_of': 'timeline_full.json'}, open(os.path.join(D, 'timeline.json'), 'w'), indent=1)
# audio: concat kept segments with silence gaps
fc, ins = [], []
for k, (a, b) in enumerate(segs):
    ins += ['-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', os.path.join(D, 'voice_full.flac')]
parts = ''.join(f'[{k}:a]apad=pad_dur={gap + 0.04 if k < len(segs) - 1 else tail:.3f}[s{k}];' for k in range(len(segs)))
flt = f'anullsrc=r=24000:cl=mono,atrim=0:0.1[h];' + parts + '[h]' + ''.join(f'[s{k}]' for k in range(len(segs))) + f'concat=n={len(segs) + 1}:v=0:a=1[o]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', flt, '-map', '[o]', '-ar', '24000', '-ac', '1', os.path.join(D, 'voice.flac')], check=True)
print(st, 'kept', len(segs), 'lines, voice', round(last_end + tail, 2), 's')
