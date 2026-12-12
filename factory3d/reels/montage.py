"""Montage editor (v2): fast, full-screen 9:16 cooking Reels.

A plan lists hand-picked SHOTS (1-3 s close-ups from anywhere in the source) and NARRATION
lines in the Page's own voice, each starting on a given shot. The editor:
  * crops every shot full-screen 9:16 on the food (focus_x), with a smooth slow zoom,
    a light food grade and sharpening, and keeps its real sizzle sound;
  * voices the narration with free Microsoft voices (edge-tts) and syncs captions word by word;
  * puts a big hook on screen in the first second, an end question, and a small credit,
    all inside Instagram/Facebook safe zones (text between y=220 and y=1500);
  * ducks the original sound under the voice, adds music only if you supplied real tracks.
"""
import asyncio
import json
import re
import subprocess
from pathlib import Path

from . import fonts, sounds

FPS = 30
W, H = 1080, 1920
FONT_DIR = Path("assets/fonts")


def _run(cmd, cwd=None):
    subprocess.run(cmd, check=True, cwd=cwd)


def _dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True)
    return float(json.loads(out.stdout)["format"]["duration"])


def _ts(t):
    t = max(t, 0)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


# ---------------------------------------------------------------- voice

def tts(text, voice, out_path, rate="+8%"):
    """Speak text; returns word timings [(start, end, word)] in seconds."""
    import edge_tts

    async def go():
        words, audio = [], bytearray()
        com = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                audio.extend(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = chunk["offset"] / 1e7
                words.append((s, s + chunk["duration"] / 1e7, chunk["text"]))
        Path(out_path).write_bytes(bytes(audio))
        return words
    return asyncio.run(go())


def estimate_words(text, duration):
    """Fallback timing when the voice service gives no word boundaries."""
    ws = text.split()
    total = sum(len(w) + 2 for w in ws)
    t, out = 0.0, []
    for w in ws:
        d = duration * (len(w) + 2) / total
        out.append((t, t + d * 0.9, w))
        t += d
    return out


# ---------------------------------------------------------------- shots

def speech_gate(shot, speech, ramp=0.12, pad=0.06):
    """Volume expression that silences the creator's voice inside a shot but keeps the
    cooking sounds (sizzle, chopping) in the gaps between her words, with soft ramps."""
    a0, d = float(shot["in"]), float(shot["dur"])
    parts = []
    for s, e in speech:
        if e + pad < a0 - ramp or s - pad > a0 + d + ramp:
            continue
        a, b = s - pad - a0, e + pad - a0
        parts.append(f"clip(max(max({a:.3f}-t,t-{b:.3f}),0)/{ramp},0,1)")
    return "*".join(parts) if parts else "1"


def _has_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                        "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return bool(r.stdout.strip())


def render_shot(src, shot, k, work, speech=None, creator_voice="mute"):
    """One full-screen 9:16 shot with a smooth zoom, light grade and its own sound."""
    d = float(shot["dur"])
    n = max(int(round(d * FPS)), 1)
    fx = min(max(float(shot.get("focus_x", 0.5)), 0.0), 1.0)
    fy = min(max(float(shot.get("focus_y", 0.5)), 0.0), 1.0)
    amt = float(shot.get("zoom_amount", 0.08))
    z = {"in": f"1+{amt}*on/{n}", "out": f"1+{amt}-{amt}*on/{n}"}.get(shot.get("zoom", "in"), "1")
    tight = float(shot.get("tight", 1.0))       # >1 crops tighter on the subject
    sp = min(max(float(shot.get("speed", 1.0)), 0.5), 4.0)   # >1 = fast-forward (sandblasting, grinding)
    flash = (f",fade=t=in:st=0:d=0.18:color=white" if shot.get("flash") else "")
    vf = (f"setpts=PTS/{sp},fps={FPS},"
          f"crop='ih*9/16/{tight}':'ih/{tight}':'(iw-ow)*{fx}':'(ih-oh)*{fy}',"
          f"scale=1620:2880:flags=lanczos,"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
          f"eq=saturation=1.12:contrast=1.04:brightness=0.01,unsharp=5:5:0.5{flash},format=yuv420p")
    if creator_voice == "off" or shot.get("mute"):
        gate = "0"
    elif creator_voice == "mute" and speech:
        gate = speech_gate(shot, speech)
    else:
        gate = "1"
    tempo = ",".join(["atempo=2.0"] * int(sp >= 2) + [f"atempo={sp / (2.0 if sp >= 2 else 1.0):.4f}"])
    af = (f"aresample=48000,{tempo},volume='{gate}':eval=frame,"
          f"afade=t=in:d=0.03,afade=t=out:st={max(d - 0.04, 0):.2f}:d=0.04")
    out = work / f"shot_{k:02d}.mp4"
    inp = ["-ss", f"{shot['in']:.3f}", "-t", f"{d * sp + 0.1:.3f}", "-i", str(Path(src).resolve())]
    if not _has_audio(src):   # silent stock clips: add a silent track so every shot has audio
        inp += ["-f", "lavfi", "-t", f"{d * sp + 0.1:.3f}", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v", "-map", "1:a"]
    _run(["ffmpeg", "-y", "-v", "error", *inp,
          "-vf", vf, "-af", af, "-frames:v", str(n),
          "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-r", str(FPS),
          "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(out)])
    return out


# ---------------------------------------------------------------- text

def _clean(w):
    w = w.lower().replace("’", "'")
    return re.sub(r"[^\w'°%/+-]", "", w)


def restore_punctuation(words, text):
    """Voice services return bare words; copy punctuation back from the script text."""
    toks = text.split()
    out, k = [], 0
    for s, e, w in words:
        cw = _clean(w)
        j = k
        while j < len(toks) and _clean(toks[j]) != cw:
            j += 1
        if j < len(toks):
            out.append((s, e, toks[j]))
            k = j + 1
        else:
            out.append((s, e, w))
    return out


def caption_groups(words, maxw=3, maxc=18):
    """Short TikTok-style groups (1-3 words), broken at punctuation."""
    groups, cur = [], []
    for s, e, w in words:
        cw = _clean(w)
        if not cw:
            continue
        if cur and (len(cur) >= maxw or len(" ".join(x[2] for x in cur + [(s, e, cw)])) > maxc):
            groups.append(cur)
            cur = []
        cur.append((s, e, cw))
        if re.search(r"[.,!?;:]$", w):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    return groups


STYLE = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},84,&H00FFFFFF,&H000000FF,&H00101010,&H70000000,0,0,0,0,100,100,0,0,1,5,4,2,110,110,560,1
Style: HookA,{font},76,&H00FFFFFF,&H000000FF,&H00101010,&H70000000,0,0,0,0,100,100,0,0,1,5,4,8,110,110,300,1
Style: HookB,{font},112,&H0000D5FF,&H000000FF,&H00101010,&H70000000,0,0,0,0,100,100,0,0,1,7,5,8,120,120,390,1
Style: Credit,{font},34,&H40FFFFFF,&H000000FF,&H00101010,&H90000000,0,0,0,0,100,100,1,0,1,2,2,2,110,110,440,1
"""
EV = "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
POP = r"{\fad(80,150)\fscx80\fscy80\t(0,160,\fscx104\fscy104)\t(160,260,\fscx100\fscy100)}"
GREY = "&H00B4B4B4&"


def _esc(t):
    return t.replace("{", "(").replace("}", ")").replace("\\", "")


def title_events(lines, start, end):
    """lines like ['the secret to', '*crispy tempura*']: *starred* line is the big yellow one."""
    ev = []
    plain = [l for l in lines if not l.startswith("*")]
    big = [l.strip("*") for l in lines if l.startswith("*")]
    if plain:
        ev.append(f"Dialogue: 3,{_ts(start)},{_ts(end)},HookA,,0,0,0,,{POP}{_esc(' '.join(plain).upper())}")
    if big:
        ev.append(f"Dialogue: 3,{_ts(start + 0.12)},{_ts(end)},HookB,,0,0,{390 if plain else 300},,"
                  f"{POP}{_esc(chr(92) + 'N'.join(big).upper())}")
    return ev


def build_ass(cap_lines, hook, hook_end, end_lines, end_start, total, credit, font):
    ev = title_events(hook, 0.0, hook_end) + title_events(end_lines, end_start, total)
    ev.append(f"Dialogue: 0,{_ts(0)},{_ts(total)},Credit,,0,0,0,,{_esc(credit.lower())}")
    groups = [g for line in cap_lines for g in caption_groups(line)]   # never across narration lines
    for g in groups:
        g_end = g[-1][1] + 0.3
        for j, (s, e, w) in enumerate(g):
            nxt = g[j + 1][0] if j + 1 < len(g) else g_end
            txt = " ".join(x[2] if i <= j else "{\\c" + GREY + "}" + x[2] + "{\\c&H00FFFFFF&}"
                           for i, x in enumerate(g))
            fx = POP if j == 0 else ""
            ev.append(f"Dialogue: 1,{_ts(s)},{_ts(max(nxt, e))},Cap,,0,0,0,,{fx}{txt}")
    # never show two caption groups at once: clip each event at the next one's start
    caps = [x for x in ev if ",Cap," in x]
    rest = [x for x in ev if ",Cap," not in x]
    fixed = []
    for i, x in enumerate(caps):
        if i + 1 < len(caps):
            nxt_start = caps[i + 1].split(",")[1]
            parts = x.split(",", 3)
            if parts[2] > nxt_start:
                parts[2] = nxt_start
            x = ",".join(parts)
        fixed.append(x)
    return STYLE.format(font=font) + EV + "\n".join(rest + fixed) + "\n"


# ---------------------------------------------------------------- main

def render(source, plan, cfg, work_dir, credit, source_words=None):
    work = Path(work_dir)
    work.mkdir(parents=True, exist_ok=True)
    shots = plan["shots"]
    voice = plan.get("voice") or cfg["edit"]["voice"]
    font = cfg["edit"].get("montage_font") or fonts.ensure_static_font()

    starts, t = [], 0.0
    for s in shots:
        starts.append(t)
        t += float(s["dur"])
    total = t

    # narration lines, each starting on its shot
    vos, cap_lines, busy = [], [], 0.0
    for i, line in enumerate(plan["narration"]):
        p = work / f"vo_{i:02d}.mp3"
        try:
            words = tts(line["text"], voice, p, rate=plan.get("voice_rate", "+8%"))
            ln = _dur(p)
        except Exception as err:
            print(f"  voice line {i} failed: {err}")
            continue
        words = restore_punctuation(words, line["text"]) if words else estimate_words(line["text"], ln)
        at = max(starts[min(line.get("shot", 0), len(shots) - 1)] + float(line.get("offset", 0.15)), busy + 0.12)
        busy = at + ln
        vos.append((at, at + ln, p))
        cap_lines.append([(at + s, at + e, w) for s, e, w in words])
    if vos and vos[-1][1] > total - 0.3:
        print(f"  note: narration runs {vos[-1][1] - total + 0.3:.1f}s past the shots; last shot is held")
        total = vos[-1][1] + 0.3

    print(f"  rendering {len(shots)} shots...")
    speech = [(w["start"], w["end"]) for w in (source_words or [])]
    cv = plan.get("creator_voice", cfg.get("sound", {}).get("creator_voice", "mute"))
    files = [render_shot(s.get("src") or source, s, k, work, speech, cv) for k, s in enumerate(shots)]
    (work / "list.txt").write_text("".join(f"file '{f.name}'\n" for f in files))
    _run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "list.txt", "-c", "copy", "montage.mp4"], work)

    hook_end = (float(plan["hook_end"]) if plan.get("hook_end")
                else max(starts[1] if len(starts) > 1 else 2.0, 2.2) + 0.6)
    end_start = max(total - float(shots[-1]["dur"]), total - 2.6)
    ass = build_ass(cap_lines, plan["hook"], hook_end, plan.get("end_text", []), end_start, total, credit, font)
    (work / "subs.ass").write_text(ass, encoding="utf-8")

    import os   # relative path: avoids Windows drive-letter colons inside the filter string
    fontsdir = os.path.relpath(FONT_DIR.resolve(), work.resolve()).replace("\\", "/")
    video = f"[0:v]tpad=stop_mode=clone:stop_duration=5,trim=0:{total:.3f},ass=subs.ass:fontsdir='{fontsdir}'[v]"

    inputs, graph, n = ["montage.mp4"], [], 1
    duck = "+".join(f"between(t,{a - 0.1:.2f},{b + 0.2:.2f})" for a, b, _ in vos) or "0"
    base = float(plan.get("ambient_volume", cfg.get("sound", {}).get("ambient_volume", 0.7)))
    graph.append(f"[0:a]apad,atrim=0:{total:.3f},volume='if({duck},{base * 0.35:.3f},{base})':eval=frame[amb]")
    mix = ["[amb]"]
    for a, _, p in vos:
        ms = int(a * 1000)
        inputs += [str(p.resolve())]
        graph.append(f"[{n}:a]aresample=48000,volume=1.5,adelay={ms}|{ms}[v{n}]")
        mix.append(f"[v{n}]")
        n += 1
    music = sounds.pick_music(allow_pad=False, name=plan.get("music"))
    (work / "music.txt").write_text(sounds.music_credit(music) if music else "", encoding="utf-8")
    if music and cfg.get("sound", {}).get("music", True):
        inputs += ["-stream_loop", "-1", str(Path(music).resolve())]
        mv = float(plan.get("music_volume", cfg["sound"].get("music_volume", 0.18)))
        graph.append(f"[{n}:a]aresample=48000,atrim=0:{total:.3f},volume='if({duck},{mv * 0.45:.3f},{mv})':eval=frame,"
                     f"afade=t=in:d=0.5,afade=t=out:st={max(total - 1.5, 0):.2f}:d=1.5[mus]")
        mix.append("[mus]")
        n += 1
    sfx = sounds.sfx_files()
    events = [("whoosh", max(hook_end - 0.35, 0), 0.35), ("pop", 0.05, 0.5)]
    for k, s in enumerate(shots):           # per-shot sounds: "sfx": "impact" | "swish" | "whoosh" | "riser"
        if s.get("sfx") in sfx:
            lead = {"whoosh": 0.22, "swish": 0.12, "riser": 0.85}.get(s["sfx"], 0.0)
            events.append((s["sfx"], max(starts[k] - lead, 0), float(s.get("sfx_vol", 0.5))))
    for name, at, vol in events:
        ms = int(at * 1000)
        inputs += [str(sfx[name].resolve())]
        graph.append(f"[{n}:a]aresample=48000,volume={vol},adelay={ms}|{ms}[fx{n}]")
        mix.append(f"[fx{n}]")
        n += 1
    graph.append(f"{''.join(mix)}amix=inputs={len(mix)}:duration=first:normalize=0,"
                 f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")

    cmd = ["ffmpeg", "-y", "-v", "error"]
    i = 0
    while i < len(inputs):
        if inputs[i] == "-stream_loop":
            cmd += inputs[i:i + 2] + ["-i", inputs[i + 2]]
            i += 3
        else:
            cmd += ["-i", inputs[i]]
            i += 1
    cmd += ["-filter_complex", video + ";" + ";".join(graph), "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-g", str(FPS * 2), "-keyint_min", str(FPS * 2), "-sc_threshold", "0",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", "reel.mp4"]
    _run(cmd, work)
    for f in files + [work / "montage.mp4"]:
        f.unlink(missing_ok=True)
    return work / "reel.mp4"


def contact_sheet(video, out, n=12):
    """Frames with the safe zone marked, for checking."""
    d = _dur(video)
    _run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf",
          f"fps={n}/{d:.2f},drawbox=y=220:w=iw:h=1280:color=red@0.6:t=4,scale=270:-1,tile={min(n, 6)}x{(n + 5) // 6}",
          "-frames:v", "1", str(out)])
