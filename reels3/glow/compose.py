"""Final reel: three.js render (4 parallel parts) + free AI acting clips over their moments + captions on top + music/sfx/voice.
python3 reels3/glow/compose.py OUT.mp4 [PARTS]
AI clips: AI below = [clip, t0, t1, skip] (absolute seconds in the reel; skip = seconds cut from the clip start).
Captions/labels are redrawn over the AI clips from the same page (render.mjs overlay), so they look identical."""
import json, os, re, subprocess, sys, shutil
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
OUT = sys.argv[1]; PARTS = int(sys.argv[2]) if len(sys.argv) > 2 else 4
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; DUR = BEATS[-1][1]
W = lambda w, l, beat, fb=0.0: WORD.get(f'{w}@l{l}', B[beat] + fb)
HF = os.path.join(REPO, 'previews/ai/hf'); D11 = DUR - B[11]
AI = [   # rule 14 Dec: keep a clip only if the face stays the code character's face
    [os.path.join(HF, 'glow_snap.mp4'), 0.0, min(B[1], W('crack', 1, 0, 1.0) - 0.1), 0.0],           # boy at night bends the stick (before the CRACK in the code shot)
    # glow_morning dropped (14 Dec): its grin stretched the face into a different, creepy design -> the code shot's own yawn + smile plays
]
AI = [a for a in AI if os.path.exists(a[0])]
TMP = '/tmp/glow_compose'
REUSE = os.environ.get('REUSE') == '1' and os.path.exists(TMP + '/base.mp4')   # REUSE=1: keep the last base render, only redo the final mix
if not REUSE: shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
env = dict(os.environ, GL=os.environ.get('GL', 'swiftshader'))
FPS = 30
# 1) base render in parallel parts
cuts = [round(DUR * i / PARTS, 3) for i in range(PARTS + 1)]
procs = [] if REUSE else [subprocess.Popen(['node', 'render.mjs', 'video', f'{TMP}/p{i}.mp4', str(FPS), str(cuts[i]), str(cuts[i + 1])], cwd=ROOT, env=env,
                          stdout=subprocess.DEVNULL) for i in range(PARTS)]
# 2) caption overlays for the AI moments
ov = [] if REUSE else [subprocess.Popen(['node', 'render.mjs', 'overlay', f'{TMP}/ov{k}', str(FPS), str(a[1]), str(a[2])], cwd=ROOT, env=env, stdout=subprocess.DEVNULL)
      for k, a in enumerate(AI)]
for p in procs + ov: p.wait()
REUSE or open(f'{TMP}/list.txt', 'w').write(''.join(f"file '{TMP}/p{i}.mp4'\n" for i in range(PARTS)))
REUSE or subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/list.txt', '-c', 'copy', f'{TMP}/base.mp4'], check=True)
# 3) AI clips (16 fps 480x832 from Wan) scaled to cover 720x1280, then the caption PNGs over them
inputs, chain, last = ['-i', f'{TMP}/base.mp4'], [], '0:v'
for k, (clip, t0, t1, skip) in enumerate(AI):
    inputs += ['-i', clip]
    ci = inputs.count('-i') - 1
    chain.append(f"[{ci}:v]trim=start={skip},setpts=PTS-STARTPTS,fps={FPS},scale=720:1280:force_original_aspect_ratio=increase:flags=lanczos,crop=720:1280,"
                 f"tpad=stop_mode=clone:stop_duration=3,setpts=PTS+{t0}/TB[a{k}]")
    chain.append(f"[{last}][a{k}]overlay=enable='between(t,{t0},{t1 - 0.001})'[v{k}a]")
    n0 = round(t0 * FPS)
    inputs += ['-framerate', str(FPS), '-start_number', str(n0), '-i', f'{TMP}/ov{k}/o_%05d.png']
    oi = len([x for x in inputs if x == '-i']) - 1
    chain.append(f"[{oi}:v]setpts=PTS+{n0}/{FPS}/TB[o{k}]")
    chain.append(f"[v{k}a][o{k}]overlay=enable='between(t,{t0},{t1 - 0.001})':eof_action=pass[v{k}]")
    last = f'v{k}'
chain.append(f"[{last}]scale=1080:1920:flags=lanczos,unsharp=5:5:0.4[vout]")
mix = os.path.join(ROOT, 'audio/mix.wav')
inputs += ['-i', mix]; ai = len([x for x in inputs if x == '-i']) - 1
subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(chain), '-map', '[vout]', '-map', f'{ai}:a',
                '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS),
                '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', str(DUR), '-movflags', '+faststart', OUT], check=True)
print('reel', OUT, round(DUR, 2), 's, AI clips:', [os.path.basename(a[0]) for a in AI])
