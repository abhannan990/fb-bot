import json, subprocess, sys, os
d, f = sys.argv[1], float(sys.argv[2])   # previews/witness/<reel>, tempo factor
tlp = os.path.join(d, 'timeline.json'); tl = json.load(open(tlp))
if tl.get('tempo'): print('already sped', tl['tempo']); sys.exit()
def sc(o):
    if isinstance(o, dict): return {k: (round(v / f, 4) if k in ('start', 'end', 's', 'e', 'at', 'dur', 'duration') and isinstance(v, (int, float)) else sc(v)) for k, v in o.items()}
    if isinstance(o, list): return [sc(x) for x in o]
    return o
tl = sc(tl); tl['tempo'] = f; json.dump(tl, open(tlp, 'w'))
for n in ('voice.flac', 'voice.mp3'):
    p = os.path.join(d, n); t = p + '.tmp' + os.path.splitext(n)[1]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-filter:a', f'atempo={f}', t], check=True); os.replace(t, p)
print('ok', f)
