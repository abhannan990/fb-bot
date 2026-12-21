"""Assemble the Lewis voice takes into one track + beat timeline (src/tl.json). One beat per line."""
import json, subprocess, os
V = '/home/user/cg/voice'; OUT = '/home/user/cg/eng'
TAKES = [('cgax', 0), ('cgax', 1), ('cgax', 2), ('cgbx', 0), ('cgbx', 1), ('cgbx', 2), ('cgcx', 0), ('cgcx', 1), ('cgcx', 2)]
TEXT = [l[1] for p in 'abc' for l in json.load(open(f'/home/user/mn/vb/audio/cg/cg_{p}.json'))]
GAP_BEFORE = [0.9, 0.55, 0.5, 0.75, 0.5, 0.5, 0.7, 0.55, 0.9]   # pause before each line (first = cold-open sound only)
END_HOLD = 3.0
os.makedirs('/tmp/cgv', exist_ok=True); t = 0.0; lines = []; beats = []; parts = []
for i, (v, n) in enumerate(TAKES):
    o = f'/tmp/cgv/l{i}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{V}/v_{v}/l{n}.wav', '-af',
        'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,aresample=48000',
        '-ac', '1', o], check=True)
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', o]))
    beat_start = t; t += GAP_BEFORE[i]; lines.append({'id': f'l{i+1}', 'text': TEXT[i], 'start': round(t, 3), 'end': round(t + d, 3)})
    parts.append((o, t)); t += d
    beats.append(round(beat_start, 3))
# beats start a little before their line (cut lands just before the word), snapped to the 24 fps grid
bs = [0.0] + [round(round((lines[i]['start'] - 0.25) * 24) / 24, 4) for i in range(1, len(lines))]
end = round(round((t + END_HOLD) * 24) / 24, 4)
B = [{'start': bs[i], 'dur': round((bs[i + 1] if i + 1 < len(bs) else end) - bs[i], 4)} for i in range(len(bs))]
inputs = []; flt = []
for j, (o, st) in enumerate(parts): inputs += ['-i', o]; flt.append(f'[{j}]adelay={int(st*1000)}|{int(st*1000)}[a{j}]')
flt.append(''.join(f'[a{j}]' for j in range(len(parts))) + f'amix=inputs={len(parts)}:normalize=0,apad=whole_dur={end}[v]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(flt), '-map', '[v]', '-ar', '48000', '-ac', '1', f'{OUT}/audio_voice.wav'], check=True)
tl = {'lines': lines, 'beats': B, 's3d': {'fps': 24, 'dur': B[2]['dur'], 'xr0': 1.2, 'xr1': 2.2}}
json.dump(tl, open(f'{OUT}/src/tl.json', 'w'), indent=1)
print('end', end); [print(i, b, lines[i]['text'][:50]) for i, b in enumerate(B)]
