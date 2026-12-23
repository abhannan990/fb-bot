"""Edit the Iwo Jima flame-tank real-footage Short (sample, 23 Dec 2026): 1945 public-domain film + Blender studio Sherman + voice 22.
Needs: footage clips (branch media-pd-footage out/clips -> CLIPS), previews/zippo3d/{swap,xray}.mp4, previews/witness/zippo/{voice.flac,timeline.json},
witness/zippo/shots.json (beats). python3 zippo/edit.py [OUT_DIR]  -> zippo.mp4 (video only, captions + labels burned in)."""
import json, os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPS = os.environ.get('CLIPS', '/tmp/media/out/clips'); D3 = os.environ.get('D3', os.path.join(R, 'previews/zippo3d'))
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/zippo'; os.makedirs(OUT, exist_ok=True)
FONT = os.path.join(R, 'assets/fonts/Anton-Regular.ttf'); FONT2 = os.path.join(R, 'assets/fonts/Inter-Black.otf')
B = [(b['start'], b['dur']) for b in json.load(open(os.path.join(R, 'witness/zippo/shots.json')))['beats']]
END = B[-1][0] + B[-1][1]
# (beat, kind, source, in-point s, length s or None = fill to beat end, speed)
PLAN = [
    (0, 'film', 'iwo_flame2', 101.0, 1.75, 1.0),    # Marines duck, a jet of fire crosses the frame
    (0, 'film', 'iwo_flame2', 77.0, None, 1.0),     # diagonal flame jet
    (1, 'film', 'iwo_globe_map', 5.0, 2.1, 1.0),    # 1945 globe of the Pacific
    (1, 'film', 'iwo_globe_map', 33.0, 2.0, 1.0),   # relief model of the island
    (1, 'film', 'iwo_globe_map', 37.0, None, 1.0),  # cut-away model of the tunnels
    (2, 'film', 'iwo_tankfire', 2.0, 1.5, 1.0),     # rockets fire
    (2, 'film', 'iwo_tankfire', 10.0, None, 1.0),   # barrage hits the rock
    (3, '3d', 'swap', 0.0, None, None),          # cannon out, flamethrower in (4 s render played at 2/3 speed)
    (4, '3d', 'xray', 0.35, 1.9, 0.55),              # hull turns to glass, fuel tanks glow
    (4, 'film', 'iwo_flame2', 81.0, None, 1.0),     # fire into the cave mouth
    (5, 'film', 'iwo_tanks1', 14.0, None, 1.0),     # Sherman rolls forward with Marines beside it
    (6, 'film', 'iwo_flame1', 18.0, 2.4, 1.0),      # wall of fire
    (6, 'film', 'iwo_flame2', 133.0, 2.5, 1.0) if False else (6, 'film', 'iwo_flame2', 93.0, 2.6, 1.0),   # burning ridge, smoke columns
    (6, 'film', 'iwo_flame2', 101.0, None, 1.0),    # end hold = the opening shot (loop)
]
# labels: (from, to, text, y, colour) on the voice-22 cut; LABEL_SHIFT moves each to the same place in its beat for another voice
OLDB = [0.0, 3.6667, 10.5833, 13.5833, 19.5833, 23.1667, 27.0833]
LABELS = [(0.15, 3.6, 'NO CANNON.  JUST FIRE.', 230, 'white'),
          (3.9, 6.6, 'IWO JIMA, 1945', 230, 'white'), (7.9, 10.5, '11 MILES OF TUNNELS', 230, '0xffd24a'),
          (13.8, 16.4, 'CANNON OUT', 230, 'white'), (16.6, 19.5, 'FLAMETHROWER IN', 230, '0x6fe3ff'),
          (19.9, 21.4, 'FUEL TANKS', 230, '0xffa040'), (21.6, 23.1, '400 FEET OF FIRE', 230, '0xffd24a'),
          (27.2, 32.0, '"MORE THAN ANY', 160, 'white'), (27.2, 32.0, 'OTHER WEAPON"', 270, 'white')]
def mv(x):
    i = max(k for k in range(len(OLDB)) if OLDB[k] <= x + 1e-6); return round(B[i][0] + (x - OLDB[i]) * (B[i][1] / OB[i]), 3)
OB = [3.6667, 6.9166, 3.0, 6.0, 3.5834, 3.9166, 6.9584]
LABELS = [(mv(a), mv(b - 0.001), t, y, c) for a, b, t, y, c in LABELS]
LABELS = [(a, min(b, B[4][0] + 1.85) if t == 'FUEL TANKS' else b, t, y, c) if t != '400 FEET OF FIRE' else (B[4][0] + 1.95, b, t, y, c) for a, b, t, y, c in LABELS]   # labels stay on their own shot
def run(*a): subprocess.run(a, check=True)
def esc(t): return t.replace("'", "\u2019").replace(':', '\\:').replace(',', '\\,')
segs = []; t_cursor = {}
for i, (bi, kind, src, a, ln, sp) in enumerate(PLAN):
    bs, bd = B[bi]; start = t_cursor.get(bi, bs)
    nxt = [p for p in PLAN[i + 1:] if p[0] == bi]
    dur = ln if (ln is not None and nxt) else (bs + bd - start)
    t_cursor[bi] = start + dur
    sp = sp if sp is not None else 3.96 / dur
    o = f'{OUT}/s{i:02d}.mp4'; srcdur = dur * sp
    if kind == 'film':
        f = f'{CLIPS}/{src}.mp4'
        vf = (f'[0:v]setpts=(PTS-STARTPTS)/{sp},split[a][b];'
              f'[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:2,eq=brightness=-0.22:saturation=0.8[bg];'
              f'[b]scale=1240:-2:flags=lanczos,crop=1080:ih,unsharp=5:5:0.6,eq=contrast=1.06:saturation=1.1[fg];'
              f'[bg][fg]overlay=0:(1920-h)/2-110,fps=24,format=yuv420p[v]')
        run('ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-t', f'{srcdur + 0.1:.3f}', '-i', f, '-filter_complex', vf, '-map', '[v]', '-t', f'{dur:.4f}', '-an', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', o)
    else:
        f = f'{D3}/{src}.mp4'
        vf = f'setpts=(PTS-STARTPTS)/{sp},fps=24,tpad=stop_mode=clone:stop_duration=3,format=yuv420p'
        run('ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-i', f, '-vf', vf, '-t', f'{dur:.4f}', '-an', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', o)
    segs.append(o); print(f'{i:02d} {src} {start:.2f}-{start + dur:.2f}')
open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{s}'\n" for s in segs))
run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy', f'{OUT}/base.mp4')
# captions: 2-4 word chunks from the voice timeline, big white with black outline, at 66 % height
tl = json.load(open(os.path.join(R, 'previews/witness/zippo/timeline.json')))
def ts(x): h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f'{h}:{m:02d}:{s:05.2f}'
ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', '', '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: C,Inter Black,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,2,8,90,90,1260,1', '', '[Events]',
       'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for l in tl['lines']:
    ws = l['words']; ch = []
    for w in ws:
        ch.append(w)
        if len(ch) >= 3 or w['w'][-1] in '.,?!':
            ass.append(f"Dialogue: 0,{ts(ch[0]['s'])},{ts(max(ch[-1]['e'], ch[0]['s'] + 0.35))},C,,0,0,0,,{' '.join(x['w'] for x in ch).upper()}"); ch = []
    if ch: ass.append(f"Dialogue: 0,{ts(ch[0]['s'])},{ts(ch[-1]['e'])},C,,0,0,0,,{' '.join(x['w'] for x in ch).upper()}")
open(f'{OUT}/cap.ass', 'w').write('\n'.join(ass) + '\n')
dt = ','.join(f"drawtext=fontfile={FONT}:text='{esc(t)}':fontsize=104:fontcolor={c}:borderw=7:bordercolor=black@0.9:x=(w-text_w)/2:y={y}:enable='between(t,{a},{b})'" for a, b, t, y, c in LABELS)
fd = os.path.dirname(FONT2)
run('ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/base.mp4', '-vf', f"{dt},ass={OUT}/cap.ass:fontsdir={fd},noise=alls=5:allf=t", '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', f'{OUT}/zippo_v.mp4')
print('video', END)
