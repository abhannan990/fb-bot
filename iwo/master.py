"""Join the 9 voice-25 chapters of the Iwo Jima flame-tank long video into one voice track + one timeline.
python3 iwo/master.py OUT_DIR  -> OUT_DIR/voice.wav (48 kHz mono) + OUT_DIR/master.json {lines:[{id,ch,text,start,end,words}], end}
Gaps between chapters (music breathes, footage carries the story) are in GAP."""
import json, os, subprocess, sys
import numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
CH = os.environ.get('CH', ' '.join(f'iwo0{i}' for i in range(1, 10))).split()
LEAD = 2.6                                   # flame shot + roar before the first word
GAP = {'iwo01': 3.2, 'iwo02': 1.6, 'iwo03': 2.4, 'iwo04': 1.6, 'iwo05': 2.6, 'iwo06': 2.2, 'iwo07': 1.8, 'iwo08': 2.4}
SR = 48000
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)
parts, lines, t = [], [], LEAD
parts.append(np.zeros(int(LEAD * SR), np.float32))
for c in CH:
    d = os.path.join(REPO, 'previews/witness', c, os.environ.get('VDIR', '')); a = load(os.path.join(d, 'voice.flac')); tl = json.load(open(os.path.join(d, 'timeline.json')))
    for l in tl['lines']:
        lines.append(dict(id=f"{c}.{l['id']}", ch=c, text=l['text'], start=round(t + l['start'], 3), end=round(t + l['end'], 3),
                          words=[dict(w=w['w'], s=round(t + w['s'], 3), e=round(t + w['e'], 3)) for w in l.get('words', [])]))
    parts.append(a); t += len(a) / SR
    g = GAP.get(c, 0); parts.append(np.zeros(int(g * SR), np.float32)); t += g
v = np.concatenate(parts); end = t + 2.0
import soundfile as sf
sf.write(os.path.join(OUT, 'voice.wav'), v, SR)
json.dump(dict(lines=lines, end=round(end, 3)), open(os.path.join(OUT, 'master.json'), 'w'), indent=1)
print(len(lines), 'lines, voice ends', round(t, 1), 's, video end', round(end, 1))
