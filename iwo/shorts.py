"""Feeder Shorts (9:16) cut from the finished Iwo Jima long video.
python3 iwo/shorts.py WORK NAME   (WORK = long-video work dir with final.mp4, voice.wav, mus.wav, fx.wav, master.json)
Each Short = a few narration lines (start/end ids), 4:3 film area centred on a blurred fill, hook text on top,
3-word captions under the picture, 2 s end hold with the music fading (voice muted in the hold)."""
import json, os, re, subprocess, sys
W, NAME = sys.argv[1], sys.argv[2]
OUT = os.environ.get('OUT', '/tmp/iwo/sh')
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts')
SHORTS = {
    'waited': dict(hook=['WHY DID MARINES', 'STOP AND WAIT?'], lines=[('iwo01.l1', 'iwo01.l8')]),
    'caves': dict(hook=['SHELLS COULD NOT', 'REACH THEM'], lines=[('iwo04.l1', 'iwo04.l3'), ('iwo04.l5', 'iwo04.l5'),
                                                               ('iwo04.l9', 'iwo04.l9'), ('iwo06.l7', 'iwo06.l8')]),
    'planks': dict(hook=['WHY WOOD', 'ON A TANK?'], lines=[('iwo07.l1', 'iwo07.l1'), ('iwo07.l4', 'iwo07.l8')]),
}
S = SHORTS[NAME]; HOLD = 2.0
M = json.load(open(os.path.join(W, 'master.json'))); L = M['lines']; ix = {l['id']: i for i, l in enumerate(L)}
segs = []                                     # (a, b, voice_end) in long-video time
for a_id, b_id in S['lines']:
    i, j = ix[a_id], ix[b_id]
    a = L[i]['start'] - 0.2
    nxt = L[j + 1]['start'] if j + 1 < len(L) else L[j]['end'] + 3
    b = min(L[j]['end'] + 0.35, nxt - 0.05)
    segs.append([a, b, b, i, j])
segs[-1][1] = segs[-1][2] + HOLD                # end hold: picture + bed continue, voice stops
P = json.load(open(os.path.join(W, 'plan_t.json')))
ve = segs[-1][2]; shot_end = next((r['end'] for r in P if r['start'] <= ve - 0.3 < r['end']), ve)
FREEZE = max(0.0, ve + HOLD - shot_end)          # next shot would start inside the hold: freeze the last frame instead
if FREEZE: segs[-1][1] = shot_end - 0.04; segs[-1][2] = min(ve, shot_end - 0.04)
for sg in segs:                                  # don't open on the tail of the previous shot
    cut = [r['start'] for r in P if sg[0] < r['start'] <= L[sg[3]]['start']]
    if cut: sg[0] = max(cut)
# captions on the short's clock
ev, t0 = [], 0.0
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
for a, b, ve, i, j in segs:
    for l in L[i:j + 1]:
        Wd = l['words']; k = 0
        while k < len(Wd):
            ch = Wd[k:k + 3]
            for q, w in enumerate(ch):
                if re.search(r'[.,;:!?]$', w['w']): ch = ch[:q + 1]; break
            s = ch[0]['s']; e = Wd[k + len(ch)]['s'] if k + len(ch) < len(Wd) else ch[-1]['e'] + 0.2
            e = min(e, ve)
            ev.append(f"Dialogue: 1,{ts(s - a + t0)},{ts(e - a + t0)},C,,0,0,0,,{' '.join(w['w'] for w in ch).upper()}")
            k += len(ch)
    t0 += b - a
DUR = t0 + FREEZE
h1, h2 = S['hook']
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: H1,Anton,120,&H0000D4FF,&H0000D4FF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,10,4,8,40,40,250
Style: H2,Anton,120,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,10,4,8,40,40,395
Style: C,Anton,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,8,4,8,60,60,1330

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,{ts(0)},{ts(DUR)},H1,,0,0,0,,{h1}
Dialogue: 0,{ts(0)},{ts(DUR)},H2,,0,0,0,,{h2}
""" + '\n'.join(ev) + '\n'
os.makedirs(OUT, exist_ok=True); ap = os.path.join(OUT, NAME + '.ass'); open(ap, 'w').write(ass)
# picture
n = len(segs); fc = []
vl = []
for k, (a, b, *_ ) in enumerate(segs):
    if k == n - 1 and FREEZE:                    # end hold: the shot's last 1.5 s in slow motion (still moving)
        m = b - 1.5; f = (1.5 + FREEZE) / 1.5
        fc.append(f'[0:v]trim={a:.3f}:{m:.3f},setpts=PTS-STARTPTS[v{k}]')
        fc.append(f'[0:v]trim={m:.3f}:{b:.3f},setpts=(PTS-STARTPTS)*{f:.4f},fps=30[v{k}s]'); vl += [f'v{k}', f'v{k}s']
    else:
        fc.append(f'[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v{k}]'); vl.append(f'v{k}')
fc.append(''.join(f'[{v}]' for v in vl) + f'concat=n={len(vl)}:v=1:a=0,split[x][y]')
fc.append('[x]crop=1440:1080:240:0,scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=10:2,scale=1080:1920,eq=brightness=' + os.environ.get('BGB', '-0.04') + ':saturation=1.2[bg]')
fc.append('[y]scale=1080:608:flags=lanczos,eq=gamma=' + os.environ.get('GAMMA', '1.12') + ':saturation=1.1,unsharp=5:5:0.6[fg]')
fc.append(f"[bg][fg]overlay=0:620,ass={ap}:fontsdir={FONTS}[vo]")
# sound: stems trimmed the same way, voice silent in the hold
for k, (a, b, ve, *_ ) in enumerate(segs):
    fo = 0.04 if k < n - 1 else HOLD
    if k == n - 1: b = b + FREEZE
    fc.append(f'[1:a]atrim={a:.3f}:{ve:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={ve - a - 0.04:.3f}:d=0.04,apad=whole_dur={b - a:.3f}[vv{k}]')
    for s, m in ((2, 'm'), (3, 'f')):
        fc.append(f'[{s}:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={b - a - fo:.3f}:d={fo}[{m}{k}]')
for m, lab in (('vv', 'V'), ('m', 'Mu'), ('f', 'Fx')):
    fc.append(''.join(f'[{m}{k}]' for k in range(n)) + f'concat=n={n}:v=0:a=1[{lab}]')
fc.append('[V]aformat=channel_layouts=stereo,asplit=3[v][vk][vk2];[Mu]volume=1.2,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.01:ratio=6:attack=5:release=500:makeup=1[md];'
          '[Fx]volume=1.1,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=4:attack=5:release=300[fd];'
          '[v]highpass=f=80,acompressor=threshold=0.06:ratio=3:attack=4:release=120:makeup=2.4,equalizer=f=3000:t=q:w=1.5:g=1.5[v2];'
          '[md][fd][v2]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[ao]')
mp4 = os.path.join(OUT, f'iwo-short-{NAME}.mp4')
cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', os.path.join(W, 'final.mp4'), '-i', os.path.join(W, 'voice.wav'),
       '-i', os.path.join(W, 'mus.wav'), '-i', os.path.join(W, 'fx.wav'), '-filter_complex', ';'.join(fc),
       '-map', '[vo]', '-map', '[ao]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
       '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{DUR:.3f}', mp4]
subprocess.run(cmd, check=True); print(mp4, round(DUR, 2))
