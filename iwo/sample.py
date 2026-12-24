"""Chapter 2 sample with our own animation (24 Dec 2026): 3D shots from reels3/iwolong + real footage with our graphics on top.
python3 iwo/sample.py timing  VOICE_DIR          -> reels3/iwolong/src/timing.js (shot starts from the chapter's timeline.json)
python3 iwo/sample.py film    WORK               -> WORK/film_<i>.mp4: HD footage + the engine's transparent graphics layer
python3 iwo/sample.py join    WORK VOICE_DIR     -> WORK/sample.mp4 (engine base video with film shots swapped in, music + voice)"""
import json, os, subprocess, sys
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ENG = os.path.join(REPO, 'reels3/iwolong')
LEAD, TAIL = 0.6, 2.2
SHOT_LINES = [None, 'l2', 'l3', 'l4', 'l5', 'l6', 'l7', 'l8', 'l9', 'l10', 'l11', 'l12']   # shot i starts at this line (shot 0 at 0)
FILM = {1: 1110.6, 3: 412.6, 6: 933.0, 10: 780.0}                                               # shot -> HD scan time
def tl(vd): return json.load(open(os.path.join(vd, 'timeline.json')))
def starts(vd):
    L = {l['id']: l for l in tl(vd)['lines']}
    st = [0.0] + [round(L[k]['start'] + LEAD - 0.25, 3) for k in SHOT_LINES[1:]]
    return st, round(L['l12']['end'] + LEAD + TAIL, 3)
HITWORDS = dict(miles=('l1', 'miles'), airfields=('l2', 'airfields.'), sent=('l3', 'sent'), beaches=('l4', 'beaches.'), shore=('l5', 'shore.'), night=('l5', 'night.'),
                thousand=('l6', 'thousand'), underground=('l6', 'underground.'), sulphur=('l7', 'sulphur'), eleven=('l8', 'eleven'), eight=('l9', 'eight'),
                fourteen=('l9', 'fourteen'), exits=('l9', 'exits.'), seven=('l10', 'seven'), hidden=('l11', 'hidden.'), fire=('l11', 'fire'), vow=('l12', 'vow.'),
                kill=('l12', 'kill'), ten=('l12', 'ten'), enemy=('l12', 'enemy.'))
def hits_of(vd):   # key words -> video time (s), so numbers, cuts and sound hits land on the word
    L = {l['id']: l for l in tl(vd)['lines']}; out = {}
    for k, (lid, w) in HITWORDS.items():
        ws = [x for x in L[lid]['words'] if x['w'].lower().strip(',') == w.lower().strip(',')]
        if ws: out[k] = round(ws[0]['s'] + LEAD, 3)
    return out
def run(*a): subprocess.run(a, check=True)
cmd = sys.argv[1]
if cmd == 'timing':
    st, dur = starts(sys.argv[2]); hits = hits_of(sys.argv[2])
    KINDS = [['map'], ['film', 'airfield'], ['photo'], ['film', 'beach'], ['shore'], ['men'], ['film', 'dig'], ['tunnels'], ['tunnel'], ['suribachi'], ['film', 'arcs'], ['vow']]
    plan = [[st[i], st[i + 1] if i + 1 < len(st) else dur, *KINDS[i]] for i in range(len(st))]
    open(os.path.join(ENG, 'src/timing.js'), 'w').write(f'export const STARTS = {json.dumps(st)};\nexport const PLAN_T = {json.dumps(plan)};\nexport const DUR = {dur};\nexport const HITS = {json.dumps(hits)};\n'); print(st, dur, hits)
elif cmd == 'film':
    W = sys.argv[2]; os.makedirs(W, exist_ok=True)
    from importlib import util
    txt = open(os.path.join(ENG, 'src/timing.js')).read(); st = json.loads(txt.split('= ')[1].split(';')[0]); dur = float(txt.split('DUR = ')[1].split(';')[0])
    for i, tin in FILM.items():
        a, b = st[i], st[i + 1]; d = b - a; out = os.path.join(W, f'film_{i}.mp4'); fr = os.path.join(W, f'gfx_{i}')
        env = dict(os.environ, WIDE='1', LONG='1', DPR='1.5', GL='swiftshader', LAYER='text')
        subprocess.run(['node', 'render.mjs', 'frames', fr, '30', str(a), str(b)], cwd=ENG, env=env, check=True, capture_output=True)
        grade = "eq=contrast=1.04:saturation=1.06:gamma=1.18:brightness=0.03"
        run('ffmpeg', '-v', 'error', '-y', '-ss', str(tin), '-t', str(d + 0.5), '-i', '/tmp/iwo/full/shoreshd.mp4',
            '-framerate', '30', '-start_number', str(round(a * 30)), '-i', os.path.join(fr, 'f_%05d.png'),
            '-filter_complex', f"[0:v]fps=30,{grade},split[a][b];[a]scale=480:270:force_original_aspect_ratio=increase,crop=480:270,gblur=sigma=12,eq=brightness=-0.16,scale=1920:1080[bg];"
            f"[b]scale=1474:1080:flags=lanczos,zoompan=z='1+0.04*on/{round(d*30)}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:fps=30:s=1474x1080,unsharp=5:5:0.5[fg];[bg][fg]overlay=(W-w)/2:0[v];[v][1:v]overlay=0:0:format=auto,format=yuv420p",
            '-frames:v', str(round(b * 30) - round(a * 30)), '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-r', '30', out)
        print('film', i, round(d, 2))
elif cmd == 'join':
    W, vd = sys.argv[2], sys.argv[3]
    txt = open(os.path.join(ENG, 'src/timing.js')).read(); st = json.loads(txt.split('= ')[1].split(';')[0]); dur = float(txt.split('DUR = ')[1].split(';')[0])
    base = os.path.join(W, 'base.mp4'); parts = []; edges = st + [dur]
    for i in range(len(st)):
        a, b = edges[i], edges[i + 1]; p = os.path.join(W, f'part_{i}.mp4')
        src = os.path.join(W, f'film_{i}.mp4') if i in FILM else base
        ss = 0 if i in FILM else a
        run('ffmpeg', '-v', 'error', '-y', '-ss', f'{ss:.3f}', '-i', src, '-frames:v', str(round(b * 30) - round(a * 30)), '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-r', '30', '-pix_fmt', 'yuv420p', p)
        parts.append(p)
    open(os.path.join(W, 'parts.txt'), 'w').write(''.join(f"file '{p}'\n" for p in parts))
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(W, 'parts.txt'), '-vf', f'fade=t=in:st=0:d=0.4,fade=t=out:st={dur - 1.6}:d=1.6', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', os.path.join(W, 'video.mp4'))
    music = os.path.join(REPO, os.environ.get('MUSIC', 'reels3/sfx_oga/solemnmarch.ogg'))
    fx = os.path.join(W, 'fx.wav'); has_fx = os.path.exists(fx); vow = st[-1]   # sound-design bed from iwo/sample_sound.py (v2)
    dip = f"volume='0.6*(1-0.75*between(t,{vow-0.4:.2f},{vow+1.6:.2f}))':eval=frame" if has_fx else 'volume=0.6'
    fc = (f"[1:a]adelay={int(LEAD*1000)}|{int(LEAD*1000)},apad,aformat=channel_layouts=stereo,asplit=3[v][k][k2];[2:a]{dip},afade=t=out:st={dur-2.2}:d=2.2[m0];"
          f"[m0][k]sidechaincompress=threshold=0.02:ratio=6:attack=5:release=500[md];")
    if has_fx: fc += f"[3:a]volume={os.environ.get('FXV', '0.5')}[f0];[f0][k2]sidechaincompress=threshold=0.03:ratio=3:attack=5:release=300[fd];[v][md][fd]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5[a]"
    else: fc += "[k2]anullsink;[v][md]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a]"
    run('ffmpeg', '-v', 'error', '-y', '-i', os.path.join(W, 'video.mp4'), '-i', os.path.join(vd, 'voice.flac'), '-stream_loop', '-1', '-i', music, *(['-i', fx] if has_fx else []),
        '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-t', str(dur), '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', os.path.join(W, 'sample.mp4'))
    print('sample', os.path.join(W, 'sample.mp4'), dur)
