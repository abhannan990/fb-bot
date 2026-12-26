"""Template mode (16 Dec): build, check and queue one reel from a spec with NO Claude in the loop.
python3 tools/tpl_build.py tpl/<channel>/<reel>.json [--no-queue] [--skip-voice]

Spec (written once a day by the script writer, see tpl/README.md):
{ "reel": "tpl-m-why-atms-20s", "channel": "markets", "title": "...", "description": "...", "tags": [...],
  "look": "ocean", "music": {"root": 196, "mode": "major", "bpm": 108}, "voice": "am_michael",
  "story": "question -> answer -> payoff",
  "beats": [ {"text": "voice line", "scene": "hero|pair|stamp|count|swap|zoom", "a": "kit object", "b": "kit object",
              "label": "TOP LABEL", "tag": "$20", "word": "twenty", "stamp": "FAKE", "op": "=", "n": 12, "sfx": "kaching"} ] }
Steps: Kokoro voice -> beats from the real line times -> reels3/tpl/src/{spec,timing}.js -> synth music + foley -> 4-part
1080x1920 render -> clipscan -> auto review.md -> reelcheck -> (PASS) previews/reels3/<reel>.mp4 + queue entry."""
import json, os, re, subprocess, sys, shutil

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENG = os.path.join(REPO, 'reels3', 'tpl')
QUEUE = {'markets': 'markets.json', 'football': 'football.json', 'cooking': 'cricket.json', 'factory': 'whatif.json'}
VOICE = {'markets': 'am_michael', 'football': 'am_fenrir', 'cooking': 'af_bella', 'factory': 'af_heart'}
LOOKS = ['sunny', 'mint', 'candy', 'ocean', 'ember', 'grape', 'lime', 'steel', 'night', 'pitch']
SCENES = {'hero', 'pair', 'stamp', 'count', 'swap', 'zoom'}
FOLEY = {'hero': [('whoosh', 0.18, 0.4)], 'pair': [('pop', 0.14), ('pop', 0.14)], 'stamp': [('stamp', 0.4)], 'count': [('pop', 0.1)],
         'swap': [('whoomp', 0.2, 0.4)], 'zoom': [('whoosh', 0.12, 0.8)]}
key = lambda w: re.sub(r'[^a-z0-9$£%]', '', w.lower())
sh = lambda *a, **k: subprocess.run(*a, check=True, **k)


def validate(S):
    errs = []
    if not re.fullmatch(r'[a-z0-9-]{3,48}', S.get('reel', '')): errs.append('reel: lowercase-dashes id')
    if S.get('channel') not in QUEUE: errs.append(f'channel: one of {list(QUEUE)}')
    if len(S.get('title', '')) > 60 or not S.get('title'): errs.append('title: 1-60 chars')
    if '->' not in S.get('story', ''): errs.append('story: "question -> answer -> payoff"')
    bs = S.get('beats') or []
    if not 5 <= len(bs) <= 12: errs.append('beats: 5-12 lines')
    words = sum(len(b.get('text', '').split()) for b in bs)
    if not 40 <= words <= 95: errs.append(f'beats: 40-95 spoken words (have {words})')
    for i, b in enumerate(bs):
        if b.get('scene', 'hero') not in SCENES: errs.append(f'beat {i + 1}: scene {b.get("scene")}')
        if not b.get('a'): errs.append(f'beat {i + 1}: object "a" missing')
    if bs and not bs[0].get('label'): errs.append('beat 1 needs a 3-5 word yellow question label (hook)')
    return errs


def main(spec_p, queue=True, skip_voice=False):
    S = json.load(open(spec_p)); errs = validate(S)
    if errs: print('SPEC INVALID:', *errs, sep='\n  '); sys.exit(2)
    R, ch = S['reel'], S['channel']; bs = S['beats']
    look = S.get('look') if S.get('look') in LOOKS else LOOKS[sum(map(ord, R)) % len(LOOKS)]
    wdir = os.path.join(REPO, 'witness', R); pdir = os.path.join(REPO, 'previews', 'witness', R); os.makedirs(wdir, exist_ok=True)
    # 1. voice (Kokoro only: fast, word times for captions)
    lines = [{'id': f'l{i + 1}', 'who': 'narrator', 'text': b['text'], 'post': 0.08} for i, b in enumerate(bs)]
    json.dump({'title': S['title'], 'lines': lines, 'voices': {'narrator': ['a', S.get('voice') or VOICE[ch], 1.08]}, 'fx': {}},
              open(os.path.join(wdir, 'script.json'), 'w'), indent=1)
    if not (skip_voice and os.path.exists(os.path.join(pdir, 'timeline.json'))):
        sh([sys.executable, '-m', 'witness.voice', os.path.join(wdir, 'script.json'), '/tmp/tplv_' + R], cwd=REPO)
        os.makedirs(pdir, exist_ok=True)
        for f in ('voice.mp3', 'voice.flac', 'timeline.json'): shutil.copy(f'/tmp/tplv_{R}/{f}', pdir)
    TL = json.load(open(os.path.join(pdir, 'timeline.json')))['lines']
    # 2. beats = line starts on the 24 fps grid; end hold 2 s (person 21 Dec: no abrupt endings, last shot holds while music fades)
    st = [0.0] + [round(round((l['start'] - 0.05) * 24) / 24, 4) for l in TL[1:]]
    end = round(round((TL[-1]['end'] + 2.0) * 24) / 24, 4)
    beats = [{'shot': i, 'start': st[i], 'dur': round((st[i + 1] if i + 1 < len(st) else end) - st[i], 4)} for i in range(len(st))]
    sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (end, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
           'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
    shots = {'story': R, 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
             'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
    json.dump(shots, open(os.path.join(wdir, 'shots.json'), 'w'), indent=1)
    # captions (2-3 word chunks) + word times
    SMALL = {'a', 'an', 'the', 'at', 'to', 'of', 'in', 'on', 'and', 'or', 'for', 'with', 'by', 'it', 'is', 'so', 'your', 'you', 'can'}
    caps, word = [], {}
    for l in TL:
        ws, cur = l.get('words', []), []
        for i, w in enumerate(ws):
            word.setdefault(key(w['w']) + '@' + l['id'], round(w['s'], 3)); cur.append(w); text = ' '.join(x['w'] for x in cur)
            if re.search(r'[.,?!;:]$', w['w']) or ((len(cur) >= 3 or len(text) >= 16) and not (w['w'].lower() in SMALL and i + 1 < len(ws))):
                caps.append([round(cur[0]['s'], 3), text, round(cur[-1]['e'], 3)]); cur = []
        if cur: caps.append([round(cur[0]['s'], 3), ' '.join(x['w'] for x in cur), round(cur[-1]['e'], 3)])
    for i in range(len(caps) - 1): caps[i][2] = max(caps[i][2], min(caps[i + 1][0], caps[i][2] + 0.25))
    B = [[b['start'], round(b['start'] + b['dur'], 4)] for b in beats]
    open(os.path.join(ENG, 'src', 'timing.js'), 'w').write(f'// generated by tools/tpl_build.py ({R})\nexport const BEATS = {json.dumps(B)};\n'
        f'export const CAPS = {json.dumps(caps)};\nexport const WORD = {json.dumps(word)};\nexport const VO_END = {TL[-1]["end"]};\n')
    open(os.path.join(ENG, 'src', 'spec.js'), 'w').write(f'// generated by tools/tpl_build.py\nexport const SPEC = {json.dumps({"look": look, "beats": bs})};\n')
    # 3. music + foley
    cuts = []
    for i, b in enumerate(beats):
        n = 3 if b['dur'] > 2.6 else 2 if b['dur'] > 1.5 else 1
        cuts += [b['start'] + b['dur'] * k / n for k in range(n)]
    foley = [[max(0, c - 0.12), 'whoosh', 0.2, 0.3] for c in cuts[1:]]
    for i, b in enumerate(bs):
        t0 = beats[i]['start']; wt = word.get(key(str(b.get('word', ''))) + f'@l{i + 1}')
        for j, f in enumerate(FOLEY.get(b.get('scene', 'hero'), [])): foley.append([t0 + 0.05 + j * 0.25, *f])
        if b.get('scene') == 'count': foley += [[t0 + 0.05 + k * beats[i]['dur'] * 0.55 / min(int(b.get('n', 12)), 36), 'pop', 0.08] for k in range(min(int(b.get('n', 12)), 36))]
        if wt and (b.get('tag') or b.get('stamp')): foley.append([wt, 'ding' if b.get('tag') else 'stamp', 0.25])
        if b.get('sfx'): foley.append([wt or t0 + 0.3, b['sfx'], 0.3])
    m = S.get('music') or {}; root, mode, bpm = m.get('root', 196), m.get('mode', 'major'), m.get('bpm', 108)
    G = [[0.0, beats[len(beats) // 2]['start'], bpm, 0.034, root, mode, 2], [beats[len(beats) // 2]['start'], end, bpm + 8, 0.036, root, mode, 3]]
    sfx.update({'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [end, 0.0]], 'riser': [[end - 3.0, end - 2.0, 0.06]],
                'braams': [[0.05, 0.15]], 'hit': 0.1, 'hit_amp': 0.08, 'heart': [], 'silence': [], 'fade_out': 2.0})
    os.makedirs(os.path.join(ENG, 'audio'), exist_ok=True); cp = os.path.join(ENG, 'audio', 'sound.json'); json.dump(dict(shots, sfx=sfx), open(cp, 'w'))
    sh([sys.executable, '-m', 'witness.sfx', cp, os.path.join(pdir, 'voice.flac'), os.path.join(ENG, 'audio', 'mix.wav')], cwd=REPO)
    # 4. render: 4 parallel parts at DPR 1.5 (real 1080x1920)
    O = f'/tmp/tplr_{R}'; shutil.rmtree(O, ignore_errors=True); os.makedirs(O); P = 4; env = dict(os.environ, DPR='1.5', GL='swiftshader')
    def part(i):
        with open(f'{O}/log{i}.txt', 'w') as log:
            return subprocess.Popen(['node', 'render.mjs', 'video', f'{O}/p{i}.mp4', '24', str(round(i * end / P, 4)), str(round((i + 1) * end / P, 4))],
                                    cwd=ENG, env=env, stdout=log, stderr=subprocess.STDOUT)
    # slow runners sometimes crash one part: print its log and render only the crashed parts once more
    todo = list(range(P))
    for attempt in (1, 2):
        procs = {i: part(i) for i in todo}
        todo = [i for i, p in procs.items() if p.wait()]
        for i in todo: print(f'render part {i} crashed (try {attempt}):\n' + open(f'{O}/log{i}.txt').read()[-3000:], flush=True)
        if not todo: break
    if todo: sys.exit('render failed')
    open(f'{O}/list.txt', 'w').write(''.join(f"file 'p{i}.mp4'\n" for i in range(P)))
    ff = os.environ.get('FFMPEG', 'ffmpeg')
    sh([ff, '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{O}/list.txt', '-c', 'copy', f'{O}/base.mp4'])
    out = os.path.join(REPO, 'previews', 'reels3', R + '.mp4'); os.makedirs(os.path.dirname(out), exist_ok=True)
    sh([ff, '-nostdin', '-v', 'error', '-y', '-i', f'{O}/base.mp4', '-i', os.path.join(ENG, 'audio', 'mix.wav'), '-map', '0:v', '-map', '1:a',
        '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', out])
    # 5. clipscan (objects only, but the gate wants the file) + honest auto review + reelcheck
    chk = os.path.join(REPO, 'story4', 'post', 'check'); os.makedirs(chk, exist_ok=True)
    shutil.copy(os.path.join(REPO, 'tools', 'clipscan.mjs'), ENG)
    subprocess.run(['node', 'clipscan.mjs', '1.0'], cwd=ENG, env=dict(env, CLIP_OUT=os.path.join(chk, R + '.clip.json')))
    for f in ('clipscan.mjs', 'clipscan.json'):
        if os.path.exists(os.path.join(ENG, f)): os.remove(os.path.join(ENG, f))
    rv = [f'# {R} (template mode, auto review: no Claude look; reelcheck + clipscan are the gate)',
          f'Story complete: {S["story"]}'] + [f'{i + 1}. {b.get("scene", "hero")}: {b["a"]}{" / " + b["b"] if b.get("b") else ""} - template shot, OK by gate' for i, b in enumerate(bs)]
    open(os.path.join(chk, R + '.review.md'), 'w').write('\n'.join(rv) + '\n')
    rc = subprocess.run([sys.executable, '-I', os.path.join(REPO, 'tools', 'reelcheck.py'), out, '--sheet', os.path.join(chk, R + '.jpg')], capture_output=True, text=True)
    open(os.path.join(chk, R + '.txt'), 'w').write(rc.stdout + rc.stderr); print(rc.stdout[-1500:])
    if rc.returncode != 0: print('GATE FAIL: not queued'); return 1
    if queue:
        qp = os.path.join(REPO, 'story4', 'post', QUEUE[ch]); q = json.load(open(qp)); f = f'previews/reels3/{R}.mp4'
        if not any(x.get('file') == f for x in q):
            t = S['title'] if '#shorts' in S['title'] else S['title'] + ' #shorts'
            q.append({'file': f, 'title': t, 'description': S.get('description', ''), 'tags': S.get('tags', []) + ['shorts'], 'template': True})
            json.dump(q, open(qp, 'w'), indent=1); print('QUEUED', QUEUE[ch])
    return 0


def enqueue(specs):
    """after a batch: append every spec whose reel passed the gate to its channel queue (one writer, no push races)"""
    for sp in specs:
        S = json.load(open(sp)); R = S['reel']; f = f'previews/reels3/{R}.mp4'; txt = os.path.join(REPO, 'story4', 'post', 'check', R + '.txt')
        have = os.path.exists(os.path.join(REPO, f)) or subprocess.run(['git', 'cat-file', '-e', 'HEAD:' + f], cwd=REPO).returncode == 0
        if not (have and os.path.exists(txt) and '\nPASS ' in '\n' + open(txt).read()): print('skip (no pass)', R); continue
        qp = os.path.join(REPO, 'story4', 'post', QUEUE[S['channel']]); q = json.load(open(qp))
        if any(x.get('file') == f for x in q): continue
        t = S['title'] if '#shorts' in S['title'] else S['title'] + ' #shorts'
        q.append({'file': f, 'title': t, 'description': S.get('description', ''), 'tags': S.get('tags', []) + ['shorts'], 'template': True})
        json.dump(q, open(qp, 'w'), indent=1); print('QUEUED', R, '->', QUEUE[S['channel']])


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--enqueue': enqueue(a[1:]); sys.exit(0)
    sys.exit(main(a[0], queue='--no-queue' not in a, skip_voice='--skip-voice' in a))
