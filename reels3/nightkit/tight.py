"""shorten long silences in the narration -> <story>/voice.flac + voice.json.  python3 tight.py STORY KEEP_SECONDS"""
import json, os, sys, subprocess, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); N, keep = sys.argv[1], float(sys.argv[2]); D = f'{H}/../../previews/witness/{N}/v31'; SR = 48000
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{D}/voice.flac', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32); h = SR // 100
e = np.array([np.sqrt((a[i * h:(i + 1) * h] ** 2).mean()) for i in range(len(a) // h)]); q = e < max(.004, np.percentile(e, 90) * .06); cuts = []; i = 0
while i < len(q):
    j = i
    while j < len(q) and q[j]: j += 1
    if i > 0 and j < len(q) and (j - i) / 100 > keep: ex = (j - i) / 100 - keep; m = (i + j) / 200; cuts.append((m - ex / 2, m + ex / 2))
    i = j + 1
out = []; p = 0; f = int(.008 * SR)
for x, y in cuts:
    s = a[p:int(x * SR)].copy(); s[-f:] *= np.linspace(1, 0, f); out.append(s); p = int(y * SR)
out.append(a[p:]); o = np.concatenate(out); mp = lambda t: round(t - sum(max(0, min(t, y) - x) for x, y in cuts), 3)
W = [[[mp(w['s']), mp(w['e']), w['w']] for w in l['words']] for l in json.load(open(f'{D}/timeline.json'))['lines']]
json.dump(W, open(f'{H}/{N}/voice.json', 'w')); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', f'{H}/{N}/voice.flac'], input=o.astype(np.float32).tobytes(), check=True); print(len(cuts), 'pauses, saved', round(sum(y - x for x, y in cuts), 2), 's; now', round(len(o) / SR, 2), [round(y - x, 2) for x, y in cuts])
