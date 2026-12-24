"""Picture edit of "The Tank With No Cannon" (Iwo Jima flame tanks, 16:9 long video, 24 Dec 2026).
python3 iwo/edit.py WORK   (needs WORK/master.json from iwo/master.py)  -> WORK/video.mp4 (1920x1080, 30 fps, no sound)
Env: FULL=/tmp/iwo/full (whole films from pd-footage.yml "full:" lines), D3=previews/iwo3d (studio Sherman renders).
Footage (all US government work, public domain): "To the Shores of Iwo Jima" (1945, US Navy/Marine Corps/Coast Guard cameramen,
archive.org ToTheShoresOfIwoJima), National Archives reels NPC-11028, NPC-8552, NPC-8553, NPC-8614, NPC-8549 (archive.org).
PLAN rows: (anchor, source, t_in, opts). anchor 'iwo03.l4' = line start, 'iwo03.l4:6' = word 6 of that line, '+0.8' added seconds,
'0' = video start. A shot lasts until the next row. opts: sp (speed, <1 slow), z (zoom from, to), cx/cy (zoom centre 0..1)."""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from plan import PLAN, LABELS
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = sys.argv[1]; M = json.load(open(os.path.join(W, 'master.json'))); LINES = {l['id']: l for l in M['lines']}; END = M['end']
FULL = os.environ.get('FULL', '/tmp/iwo/full'); D3 = os.environ.get('D3', os.path.join(REPO, 'previews/iwo3d'))
SRC = dict(S=f'{FULL}/shores.mp4', N28=f'{FULL}/npc11028.mp4', N52=f'{FULL}/npc8552.mp4', N53=f'{FULL}/npc8553.mp4',
           N14=f'{FULL}/npc8614.mp4', N49=f'{FULL}/npc8549.mp4', N22=f'{FULL}/npc11022.mp4',
           SWAP=f'{D3}/swap.mp4', XRAY=f'{D3}/xray.mp4', ORBIT=f'{D3}/orbit.mp4')
BW = {'IMG', 'N28', 'N52', 'N53', 'N14', 'N49', 'N22'}; WIDE = {'SWAP', 'XRAY', 'ORBIT'}
FPS = 30
# SHD=1 (24 Dec, abdul: "quality is like 240p"): S comes from the National Archives' 720p scan (980x718 picture, cropped from 1280x720)
# instead of the 544x444 copy. Plan times stay in the old copy's clock; SHDMAP (old time -> scan time, matched frame by frame) converts them.
SHD = os.environ.get('SHD') == '1'
if SHD:
    SRC['S'] = os.environ.get('SHDSRC', f'{FULL}/shoreshd.mp4')
    SHDMAP = {float(k): v for k, v in json.load(open(os.environ.get('SHDMAP', '/tmp/iwo/shdmap.json'))).items()}
IDX = {k: json.load(open(f'/tmp/iwo/idx/{v}.json')) for k, v in dict(S='shoreshd' if SHD else 'shores', N28='npc11028', N52='npc8552', N53='npc8553', N14='npc8614', N49='npc8549', N22='npc11022').items() if os.path.exists(f'/tmp/iwo/idx/{v}.json')}

def at(a):
    if isinstance(a, (int, float)): return float(a)
    off = 0.0
    if '+' in a: a, o = a.split('+'); off = float(o)
    elif '-' in a.split(':')[-1] and a.count('-') == 1 and not a.startswith('-'): a, o = a.split('-'); off = -float(o)
    if a in ('', '0'): return off
    lid, _, w = a.partition(':'); l = LINES[lid]
    return (l['words'][int(w)]['s'] if w else l['start'] - 0.12) + off

ASP = {}
def aspect(path):
    if path not in ASP:
        r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,sample_aspect_ratio', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.split(',')
        sar = r[2].strip() if len(r) > 2 and ':' in r[2] else '1:1'; a, b = sar.split(':'); a, b = (int(a), int(b)) if int(b) else (1, 1)
        ASP[path] = int(r[0]) * a / b / int(r[1])
    return ASP[path]

def seg(i, t0, t1, src, tin, o):
    out = os.path.join(W, 'seg', f'{i:04d}.mp4'); d = t1 - t0
    key = repr((round(t0, 3), round(t1, 3), src, tin, sorted(o.items())))
    if os.environ.get('REUSE') and os.path.exists(out) and os.path.exists(out + '.key') and open(out + '.key').read() == key: return out, round(d * FPS)
    sp = o.get('sp', 1.0); z0, z1 = o.get('z', (1.0, 1.06))
    if SHD and src not in WIDE: z0, z1 = 1 + (z0 - 1) * 0.5, 1 + (z1 - 1) * 0.5     # half the push-in: zoom blows old film up
    fx, fy = o.get('cx', 0.5), o.get('cy', 0.5)
    n = max(1, round(d * FPS))
    zoom = (f"zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}':d=1:fps={FPS}:s=WxH")
    pre = f"setpts=(PTS-STARTPTS)/{sp},fps={FPS}"
    if src in WIDE:
        vf = f"[0:v]{pre},scale=1920:1080,{zoom.replace('WxH', '1920x1080')},setsar=1[v]"
    else:
        grade = ("eq=contrast=1.04:saturation=1.06:gamma=1.18:brightness=0.03" if SHD and src == 'S' else   # abdul 24 Dec: "make some bright"
                 "deblock=filter=strong:block=8,hqdn3d=1.5:1.5:3:3,eq=contrast=1.22:brightness=0.02:gamma=1.1,curves=all='0/0 0.1/0.07 0.9/0.95 1/1'" if SHD and src in BW else
                 "eq=contrast=1.32:brightness=-0.05:gamma=0.95,curves=all='0/0 0.1/0.06 0.9/0.94 1/1'" if src in BW else
                 "eq=contrast=1.08:saturation=1.12:gamma=0.97,colorbalance=rs=0.03:bs=-0.04:rm=0.02:bm=-0.03")
        crop = o.get('crop', '')      # e.g. "iw:ih*0.92:0:0" cuts a burned-in edge
        cr = f"crop={crop}," if crop else ""
        path = os.path.join(REPO, 'iwo/photos', o['img']) if src == 'IMG' else SRC[src]
        fw = min(1920, int(round(1080 * aspect(path) / 2)) * 2)
        vf = (f"[0:v]{pre},{cr}{grade},split[a][b];"
              f"[a]scale=480:270:force_original_aspect_ratio=increase,crop=480:270,gblur=sigma=12,eq=brightness=-0.16:saturation=0.75,scale=1920:1080,setsar=1[bg];"
              f"[b]scale={fw}:1080:flags=lanczos,setsar=1,{zoom.replace('WxH', f'{fw}x1080')}[fg];"
              f"[bg][fg]overlay=(W-w)/2:0,setsar=1" + (",unsharp=5:5:0.5" if SHD else "") + "[v]")
    inp = (['-loop', '1', '-framerate', str(FPS), '-t', f'{d + 0.5:.3f}', '-i', os.path.join(REPO, 'iwo/photos', o['img'])] if src == 'IMG' else
           ['-ss', f'{tin:.3f}', '-t', f'{d * sp + 0.5:.3f}', '-i', SRC[src]])
    cmd = ['ffmpeg', '-v', 'error', '-y'] + inp + [ '-filter_complex', vf, '-map', '[v]',
           '-frames:v', str(n), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS), out]
    if src != 'IMG' and not os.path.exists(SRC[src]):
        print('MISSING SOURCE (grey stand-in)', src); cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c=0x202020:s=1920x1080:r={FPS}', '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', out]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: print('SEG FAIL', i, src, tin, r.stderr[-400:])
    else: open(out + '.key', 'w').write(key)
    return out, n

def ass_time(t): t = max(0, t); return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"

def labels():
    head = """[Script Info]
PlayResX: 1920
PlayResY: 1080
ScriptType: v4.00+

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Place,Anton,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,1.5,0,1,3,2,1,110,110,90,1
Style: Big,Anton,132,&H0000D7FF,&H0000D7FF,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,5,3,2,80,80,120,1
Style: Quote,Inter Black,62,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,3,2,5,240,240,60,1
Style: Small,Inter Black,40,&H00D8D8D8,&H00D8D8D8,&H00000000,&H90000000,0,0,0,0,100,100,1,0,1,2,1,1,110,110,60,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for a, d, style, text in LABELS:
        if os.environ.get('NOLABELS') or a.split(':')[0].split('+')[0] not in LINES: continue   # NOLABELS: v2 draws all labels in the engine
        t = at(a); ev.append(f"Dialogue: 0,{ass_time(t)},{ass_time(t + d)},{style},,0,0,0,,{{\\fad(250,300)}}{text}")
    open(os.path.join(W, 'labels.ass'), 'w').write(head + '\n'.join(ev) + '\n')

def main():
    os.makedirs(os.path.join(W, 'seg'), exist_ok=True)
    have = lambda a: not isinstance(a, str) or a.split(':')[0].split('+')[0] in LINES or a.split('+')[0] in ('', '0')
    rows = [(at(a), s, SHDMAP[float(t)] if SHD and s == 'S' and not o.get('hd') else t, o) for a, s, t, o in PLAN if have(a)]
    rows.sort(key=lambda r: r[0])
    jobs = []
    # frame-exact cut points so the segments add up to the timeline
    for i, (t0, s, tin, o) in enumerate(rows):
        t1 = rows[i + 1][0] if i + 1 < len(rows) else END
        f0, f1 = round(t0 * FPS), round(t1 * FPS)
        if f1 - f0 < 6: print('SHORT SHOT', i, t0, s, tin)
        d = (f1 - f0) / FPS; o = dict(o)
        cut = next((b for a, b in IDX.get(s, []) if a - 0.05 <= tin < b), None)   # end of the source shot (scene cut)
        if cut is not None and 'sp' not in o and (cut - tin) < d:
            o['sp'] = max(0.5, round((cut - tin - 0.05) / d, 3))
            if (cut - tin) < d * 0.5: print(f'TOO LONG for source shot: row {i} {s}@{tin} needs {d:.1f}s, has {cut - tin:.1f}s')
        jobs.append((i, f0 / FPS, f1 / FPS, s, tin, o))
    with ThreadPoolExecutor(4) as ex: res = list(ex.map(lambda j: seg(*j), jobs))
    open(os.path.join(W, 'segs.txt'), 'w').write(''.join(f"file '{p}'\n" for p, _ in res))
    labels()
    json.dump([dict(t0=j[1], t1=j[2], src=j[3], tin=j[4]) for j in jobs], open(os.path.join(W, 'rows.json'), 'w'))
    fonts = os.path.join(REPO, 'assets/fonts')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(W, 'segs.txt'),
                    '-vf', f"noise=alls=3:allf=t,vignette=PI/{8 if SHD else 6},ass={os.path.join(W, 'labels.ass')}:fontsdir={fonts},fade=t=in:st=0:d=0.4,fade=t=out:st={END - 1.6}:d=1.6",
                    '-c:v', 'libx264', '-preset', os.environ.get('PRESET', 'medium'), '-crf', '21', '-maxrate', '16M', '-bufsize', '32M', '-pix_fmt', 'yuv420p', '-r', str(FPS), os.path.join(W, 'video.mp4')], check=True)
    print('video', os.path.join(W, 'video.mp4'), sum(n for _, n in res) / FPS, 's of', END)
main()
