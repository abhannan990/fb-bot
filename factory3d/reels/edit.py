"""Step 2: turn the chosen moment into an original 1080x1920 Reel.

Pass 1 cuts the moment out of the source and shortens long dead pauses.
Pass 2 builds the vertical frame (blurred background, punch-in zooms), burns in the hook,
recipe callouts, word-by-word captions, end card and credit, and mixes in three
voiceovers in the Page's voice with the original audio ducked underneath.
"""
import asyncio
import json
import subprocess
from pathlib import Path

from . import sounds

FPS = 30


# ---------- helpers ----------

def _ts(t):
    t = max(t, 0)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _esc(text):
    return text.replace("\\", "").replace("{", "(").replace("}", ")").replace("\n", " ").strip()


def probe_duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "json", str(path)], capture_output=True, text=True, check=True)
    return float(json.loads(out.stdout)["format"]["duration"])


def has_audio(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                          "stream=index", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return bool(out.stdout.strip())


def make_voiceover(text, voice, out_path):
    import edge_tts
    asyncio.run(edge_tts.Communicate(text, voice, rate="+6%").save(str(out_path)))
    return out_path


def _run(cmd, cwd):
    subprocess.run(cmd, check=True, cwd=cwd)


# ---------- pass 1: cut and tighten ----------

def keep_ranges(words, start, end, max_pause):
    """Ranges (relative to start) to keep: everything, except long silent gaps get shortened."""
    length = end - start
    ws = [(w["start"] - start, w["end"] - start) for w in words if start <= w["start"] and w["end"] <= end]
    if not ws or not max_pause:
        return [(0.0, length)]
    ranges, cur_s = [], 0.0
    prev_end = 0.0
    for s, e in ws:
        gap = s - prev_end
        if gap > max_pause:
            # keep the first part of the pause (often the visual payoff), drop the rest
            ranges.append((cur_s, prev_end + max_pause * 0.6))
            cur_s = s - max_pause * 0.4
        prev_end = max(prev_end, e)
    ranges.append((cur_s, length))
    return [(max(0.0, a), min(length, b)) for a, b in ranges if b - a > 0.2]


def remapper(ranges):
    def remap(t):
        acc = 0.0
        for a, b in ranges:
            if t < a:
                return acc
            if t <= b:
                return acc + (t - a)
            acc += b - a
        return acc
    return remap


def cut(source, start, end, ranges, work):
    sel = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in ranges)
    _run(["ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-to", f"{end:.3f}",
          "-i", str(Path(source).resolve()),
          "-vf", f"fps={FPS},select='{sel}',setpts=N/{FPS}/TB",
          "-af", f"aselect='{sel}',asetpts=N/SR/TB,aresample=48000",
          "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
          "-c:a", "aac", "-b:a", "256k", "cut.mp4"], work)
    return work / "cut.mp4"


# ---------- subtitles ----------

STYLES = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},92,{cap},&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,7,3,2,60,60,560,1
Style: VoCap,{font},80,{hi},&H000000FF,&H00000000,&H80000000,-1,-1,0,0,100,100,0,0,1,7,3,2,70,70,560,1
Style: Hook,{font},84,&H00000000,&H000000FF,&H00FFFFFF,&H00FFFFFF,-1,0,0,0,100,100,0,0,3,26,0,8,70,70,260,1
Style: Callout,{font},66,&H00000000,&H000000FF,{hi},{hi},-1,0,0,0,100,100,0,0,3,20,0,8,90,90,420,1
Style: End,{font},84,&H00FFFFFF,&H000000FF,&H00000000,&HB0000000,-1,0,0,0,100,100,0,0,3,30,0,8,80,80,380,1
Style: Credit,Arial,38,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,3,1,8,40,40,120,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

POP = r"{\fad(120,120)\t(0,140,\fscx112\fscy112)\t(140,260,\fscx100\fscy100)}"


def _dlg(style, s, e, text, layer=0):
    return f"Dialogue: {layer},{_ts(s)},{_ts(e)},{style},,0,0,0,,{text}"


def build_ass(words, plan, start, remap, dur, hook_secs, vo_windows, credit, e):
    ev = [_dlg("Hook", 0, hook_secs, POP + _esc(plan.hook.upper()), 2),
          _dlg("Credit", 0, dur, _esc("Video: " + credit))]

    end_card = max(dur - 2.6, hook_secs)
    ev.append(_dlg("End", end_card, dur, POP + _esc(plan.end_text), 2))

    busy_until = hook_secs
    callout_times = []
    for c in sorted(getattr(plan, "callouts", []) or [], key=lambda c: c.at):
        t = max(remap(c.at - start), busy_until + 0.2)
        if t + 2.4 > end_card:
            break
        ev.append(_dlg("Callout", t, t + 2.4, POP + _esc(c.text.upper()), 2))
        callout_times.append(t)
        busy_until = t + 2.4

    def in_vo(t):
        return any(a - 0.1 <= t <= b + 0.1 for a, b, _ in vo_windows)

    for a, b, text in vo_windows:   # the Page's own voice gets its own yellow caption
        ev.append(_dlg("VoCap", a, b, POP + _esc(text), 1))

    clip_words = []
    for w in words:
        if start <= w["start"] and w["end"] <= plan.end and w["word"]:
            s, t_end = remap(w["start"] - start), remap(w["end"] - start)
            if t_end > s and not in_vo(s):
                clip_words.append({"s": s, "e": t_end, "w": w["word"]})
    n = e["caption_words_per_line"]
    i = 0
    while i < len(clip_words):
        group = [clip_words[i]]
        while (len(group) < n and i + len(group) < len(clip_words)
               and clip_words[i + len(group)]["s"] - group[-1]["e"] < 0.6
               and not group[-1]["w"].endswith((".", "?", "!", ","))):
            group.append(clip_words[i + len(group)])
        for j, w in enumerate(group):
            nxt = group[j + 1]["s"] if j + 1 < len(group) else w["e"] + 0.15
            parts = [f"{{\\c{e['highlight_color']}}}{_esc(g['w'].upper())}{{\\c{e['caption_color']}}}"
                     if k == j else _esc(g["w"].upper()) for k, g in enumerate(group)]
            ev.append(_dlg("Cap", w["s"], max(nxt, w["e"]), " ".join(parts)))
        i += len(group)

    hdr = STYLES.format(font=e["font"], cap=e["caption_color"], hi=e["highlight_color"])
    return hdr + "\n".join(ev) + "\n", callout_times, end_card


# ---------- main entry ----------

def render(source, plan, words, credit, cfg, work_dir):
    work = Path(work_dir)
    e = cfg["edit"]
    start, end = plan.start, plan.end
    words = [dict(w) for w in words]
    for fix in getattr(plan, "caption_fixes", None) or []:   # correct misheard words
        near = min(words, key=lambda w: abs(w["start"] - fix.at), default=None)
        if near and abs(near["start"] - fix.at) < 1.0:
            near["word"] = fix.text

    ranges = keep_ranges(words, start, end, e.get("max_pause", 2.0) if e.get("trim_pauses", True) else 0)
    remap = remapper(ranges)
    clip = cut(source, start, end, ranges, work)
    dur = probe_duration(clip)

    # voiceovers: intro, middle tip, closing line
    vos = []  # (start, end, text, path)
    if e.get("voiceover"):
        lines = [("intro", plan.voiceover, 0.25),
                 ("mid", getattr(plan, "voiceover_mid", ""), remap(getattr(plan, "mid_at", 0) - start)),
                 ("end", getattr(plan, "voiceover_end", ""), None)]
        for name, text, at in lines:
            if not text:
                continue
            try:
                p = make_voiceover(text, getattr(plan, "voice", None) or e["voice"], work / f"vo_{name}.mp3")
                ln = probe_duration(p)
            except Exception as err:   # no internet for the voice service: still make the Reel
                print(f"  voiceover '{name}' skipped: {err}")
                continue
            if at is None:
                at = dur - ln - 0.5
            if vos:
                at = max(at, vos[-1][1] + 1.5)
            prev_end = vos[-1][1] if vos else 0
            if at + ln > dur - 0.2:
                at = dur - ln - 0.2
            if vos and at < prev_end + 0.5:
                print(f"  voiceover '{name}' skipped: no room")
                continue
            vos.append((at, at + ln, text, p))
    hook_secs = max(3.0, vos[0][1] + 0.3) if vos and vos[0][0] < 1 else 3.0

    ass, callout_times, end_card = build_ass(words, plan, start, remap, dur, hook_secs, [(a, b, t) for a, b, t, _ in vos], credit, e)
    (work / "subs.ass").write_text(ass, encoding="utf-8")

    fg_aspect = e.get("frame_aspect", 1.3333)   # crop wide videos to 4:3 so the food is bigger on a phone
    zoom = e.get("punch_in_zoom", 1.12)
    every = e.get("punch_in_every", 3.5)
    zw = int(1080 * zoom) // 2 * 2
    video = ("[0:v]split[a][b];"
             "[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:5,eq=brightness=-0.08[bg];"
             f"[b]crop='min(iw,ih*{fg_aspect})':ih,scale=1080:-2[fg];"
             "[bg][fg]overlay=(W-w)/2:(H-h)/2,split[n][z];"
             f"[z]scale={zw}:-2,crop=1080:1920[zz];"
             f"[n][zz]overlay=0:0:enable='mod(floor(t/{every}),2)',ass=subs.ass,format=yuv420p[v]")

    # ---- audio: original (ducked) + voiceovers + music (ducked under speech) + sound effects ----
    snd = cfg.get("sound", {})
    inputs, graph, n = ["cut.mp4"], [], 1
    if not has_audio(clip):   # silent source: give the mixer a silent track to work with
        inputs += ["-f", "lavfi", f"anullsrc=r=48000:cl=stereo:d={dur:.2f}"]
        n = 2
    duck = "+".join(f"between(t,{a - 0.15:.2f},{b + 0.15:.2f})" for a, b, _, _ in vos) or "0"
    orig_in = "[0:a]" if n == 1 else "[1:a]"
    graph.append(f"{orig_in}aresample=48000,volume='if({duck},0.22,1)':eval=frame[orig]")
    speech = ["[orig]"]
    for a, _, _, p in vos:
        ms = int(a * 1000)
        inputs.append(str(p.resolve()))
        graph.append(f"[{n}:a]aresample=48000,volume=1.7,adelay={ms}|{ms}[vo{n}]")
        speech.append(f"[vo{n}]")
        n += 1
    graph.append(f"{''.join(speech)}amix=inputs={len(speech)}:duration=first:normalize=0,asplit=2[sp][sc]")
    final = ["[sp]"]

    if snd.get("music", True):
        inputs += ["-stream_loop", "-1", str(Path(sounds.pick_music()).resolve())]
        mv = snd.get("music_volume", 0.18)
        graph.append(f"[{n}:a]aresample=48000,atrim=0:{dur:.2f},volume={mv},"
                     f"afade=t=in:d=0.8,afade=t=out:st={max(dur - 1.8, 0):.2f}:d=1.8[mus]")
        graph.append("[mus][sc]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=450[mduck]")
        final.append("[mduck]")
        n += 1
    else:
        graph.append("[sc]anullsink")

    if snd.get("sfx", True):
        files = sounds.sfx_files()
        cut_times, acc = [], 0.0
        for a, b in ranges[:-1]:
            acc += b - a
            cut_times.append(acc)
        every_t = [k * every for k in range(1, int(dur / every) + 1) if k * every < end_card - 0.5]
        sv = snd.get("sfx_volume", 0.8)
        for name, t, vol in sounds.sfx_events(0.0, callout_times, cut_times, every_t, end_card):
            ms = int(t * 1000)
            inputs.append(str(files[name].resolve()))
            graph.append(f"[{n}:a]aresample=48000,volume={vol * sv:.2f},adelay={ms}|{ms}[fx{n}]")
            final.append(f"[fx{n}]")
            n += 1

    graph.append(f"{''.join(final)}amix=inputs={len(final)}:duration=first:normalize=0,"
                 "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")
    audio = ";".join(graph)

    cmd = ["ffmpeg", "-y", "-v", "error"]
    i = 0
    while i < len(inputs):
        if inputs[i] in ("-stream_loop", "-f"):
            cmd += inputs[i:i + 2] + ["-i", inputs[i + 2]]
            i += 3
        else:
            cmd += ["-i", inputs[i]]
            i += 1
    cmd += ["-filter_complex", video + ";" + audio, "-map", "[v]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-r", str(FPS), "-g", str(FPS * 2), "-keyint_min", str(FPS * 2), "-sc_threshold", "0",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            "-movflags", "+faststart", "reel.mp4"]
    _run(cmd, work)
    (work / "cut.mp4").unlink(missing_ok=True)
    return work / "reel.mp4"
