"""Makes a 1080x1920 reel: AI backgrounds with slow zoom, animated text, AI voice and music."""
import asyncio
import glob
import os
import random
import re
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFilter

from .images import (ai_background, dark_gradient, fit_text, logo, prepare_photo, rich_lines,
                     tag_label, template_background, top_shade)
from .util import ASSETS, font, hex_rgb, log, strip_emoji

W, H, FPS = 1080, 1920, 30


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def audio_duration(path):
    out = subprocess.run([ffmpeg(), "-i", path], capture_output=True, text=True).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", out)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0


async def _edge_tts(text, voice, path):
    """Microsoft neural voice + the exact time of every spoken word (for word-by-word captions)."""
    import edge_tts
    try:
        comm = edge_tts.Communicate(text, voice, rate="+8%", boundary="WordBoundary")
    except TypeError:  # older edge-tts: word boundaries are the default
        comm = edge_tts.Communicate(text, voice, rate="+8%")
    words = []
    with open(path, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]))
    return words


def _even_words(text, dur):
    """No timings from the voice: spread the words evenly (by length) over the audio."""
    ws = text.split()
    total = sum(len(w) + 2 for w in ws) or 1
    out, t = [], 0.0
    for w in ws:
        d = dur * (len(w) + 2) / total
        out.append((t, t + d, w))
        t += d
    return out


def make_voice(text, voice, path):
    """Free AI voice. Tries Microsoft neural voices (edge-tts) first, then Google's voice (gTTS).
    Returns (path, words) where words = [(start_s, end_s, word), ...] for the captions."""
    for v in dict.fromkeys([voice, "en-GB-RyanNeural", "en-US-GuyNeural"]):
        try:
            words = asyncio.run(_edge_tts(text, v, path))
            if os.path.getsize(path) > 1000:
                return path, words or _even_words(text, audio_duration(path))
        except Exception as e:
            log(f"Voice {v} failed: {str(e)[:120]}")
    try:
        from gtts import gTTS
        raw = path.replace(".mp3", "-g.mp3")
        gTTS(text, lang="en", tld="co.uk").save(raw)
        # Google's voice is a bit slow: speed it up 15% and boost it
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", raw, "-filter:a", "atempo=1.15,volume=1.4", path],
                       check=True)
        log("Using Google voice (backup)")
        return path, _even_words(text, audio_duration(path))
    except Exception as e:
        log(f"Voiceover failed (reel will have music only): {e}")
        return None, []


def _caption_chunks(words, delay):
    """Group spoken words into short on-screen chunks (max 3 words / 18 letters), like TikTok captions."""
    chunks, cur = [], []
    for st, en, w in words:
        w = strip_emoji(w).strip()
        if not w:
            continue
        if cur and (len(cur) >= 3 or sum(len(x[2]) + 1 for x in cur) + len(w) > 18 or cur[-1][2][-1:] in ".!?,"):
            chunks.append(cur)
            cur = []
        cur.append((st + delay, en + delay, w))
    if cur:
        chunks.append(cur)
    return chunks


def _draw_caption(frame, chunks, t, accent):
    """Big centred caption; the word being spoken right now is yellow and a bit bigger."""
    cur = None
    for i, c in enumerate(chunks):
        nxt = chunks[i + 1][0][0] if i + 1 < len(chunks) else c[-1][1] + 0.6
        if c[0][0] <= t < nxt:
            cur = c
            break
    if not cur:
        return
    d = ImageDraw.Draw(frame)
    f = font("anton", 104)
    words = [w.upper() for _, _, w in cur]
    space = d.textlength(" ", font=f)
    total = sum(d.textlength(w, font=f) for w in words) + space * (len(words) - 1)
    while total > W - 120 and f.size > 60:
        f = font("anton", f.size - 6)
        space = d.textlength(" ", font=f)
        total = sum(d.textlength(w, font=f) for w in words) + space * (len(words) - 1)
    x, y = (W - total) / 2, int(H * 0.80)
    for (st, en, _), w in zip(cur, words):
        on = st <= t < max(en, st + 0.12)
        col = (255, 210, 0) if on else (255, 255, 255)
        for dx, dy in ((-5, 0), (5, 0), (0, -5), (0, 5), (-4, -4), (4, 4), (-4, 4), (4, -4), (0, 8)):
            d.text((x + dx, y + dy), w, font=f, fill=(0, 0, 0), anchor="lm")  # thick black outline
        d.text((x, y), w, font=f, fill=col, anchor="lm")
        x += d.textlength(w, font=f) + space


def pick_music(dur, path):
    """Random track from assets/music/ (add your own royalty-free mp3s), else a simple generated beat."""
    tracks = glob.glob(os.path.join(ASSETS, "music", "*.mp3"))
    if tracks:
        return random.choice(tracks)
    root = random.choice([110, 98, 123.47, 130.81])
    expr = (f"0.30*sin(2*PI*{root / 2}*t)*exp(-9*mod(t,0.5))"
            f"+0.05*sin(2*PI*{root * 2}*t)*(0.6+0.4*sin(2*PI*0.25*t))"
            f"+0.035*sin(2*PI*{root * 2.52}*t)+0.035*sin(2*PI*{root * 3}*t)"
            f"+0.02*sin(2*PI*{root * 4}*t)*exp(-14*mod(t+0.25,0.5))")
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-f", "lavfi",
                    "-i", f"aevalsrc='{expr}':s=44100:d={dur + 1}", "-ac", "2", path], check=True)
    return path


XF = 8  # crossfade frames between scenes


def _shade(img, dark):
    img = img.convert("RGBA")
    img.alpha_composite(top_shade(img.width, img.height, 0.18, 170))
    img.alpha_composite(dark_gradient(img.width, img.height, 0.35, 240, tuple(int(c * 0.35) for c in dark)))
    return img.convert("RGB")


def _scene_backgrounds(cfg, data, photos, count):
    """One background per scene: real photos first (cycled), AI/template only if none."""
    dark = hex_rgb(cfg["n"]["colors"][0])
    big = (int(W * 1.16), int(H * 1.16))
    bgs, credits = [], []
    if photos:
        for i in range(count):
            p = photos[i % len(photos)]
            img = prepare_photo(p.img, *big, focus=0.2)
            if i >= len(photos):  # reused photo: mirror it so it looks different
                img = img.transpose(Image.FLIP_LEFT_RIGHT)
            bgs.append(_shade(img, dark))
            credits.append(p.credit)
        return bgs, credits, False
    ai = ai_background(data["image_prompt"], cfg["n"]["image_style"], *big)
    base = ai or template_background(cfg["n"]["colors"], *big)
    for i in range(count):
        bgs.append(_shade(base if i % 2 == 0 else base.transpose(Image.FLIP_LEFT_RIGHT), dark))
        credits.append("AI-generated image" if ai else "")
    return bgs, credits, bool(ai)


def _layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def _hook_layer(cfg, data, story, captions=False):
    """Scene 1: big headline, like a magazine cover."""
    layer, accent = _layer(), hex_rgb(cfg["n"]["colors"][1])
    d = ImageDraw.Draw(layer)
    text = strip_emoji(data["image_headline"]).upper()
    f, lines, size = fit_text(d, text, "black", W - 140, 560, 150, 70, 1.0)
    y = int(H * (0.66 if captions else 0.70)) - int(len(lines) * size * 1.0)
    d.rectangle((70, y - 44, 230, y - 30), fill=accent)
    y = rich_lines(d, lines, f, 70, y, size, data.get("highlight"), accent, 1.0)
    sub = "" if captions else strip_emoji(data.get("image_subline", ""))
    if sub:
        sf, sl, ss = fit_text(d, sub, "medium", W - 140, 160, 46, 32, 1.25)
        y += 20
        for line in sl:
            d.text((70, y), line, font=sf, fill=(235, 235, 235))
            y += int(ss * 1.25)
    return layer


def _score_layer(cfg, data, story):
    """Results: league, headline and a big scoreboard in the middle of the screen."""
    from .images import draw_scoreboard, league_pill
    layer, accent = _layer(), hex_rgb(cfg["n"]["colors"][1])
    d = ImageDraw.Draw(layer)
    r = story["result"]
    y = int(H * 0.30)
    league_pill(d, 70, y, r["league_name"], accent, 34)
    y += 80
    f, lines, size = fit_text(d, strip_emoji(data["image_headline"]).upper(), "black", W - 140, 260, 110, 60, 1.0)
    y = rich_lines(d, lines, f, 70, y, size, data.get("highlight"), accent, 1.0)
    draw_scoreboard(layer, r, y + 50, accent, W)
    return layer


def _box_layer(cfg, text, highlight=None):
    """Story lines in solid boxes (news-reel style), lower third."""
    layer = _layer()
    d = ImageDraw.Draw(layer)
    accent, dark = hex_rgb(cfg["n"]["colors"][1]), hex_rgb(cfg["n"]["colors"][0])
    text = strip_emoji(text).upper()
    f, lines, size = fit_text(d, text, "black", W - 220, 520, 92, 50, 1.3)
    y = int(H * 0.66) - int(len(lines) * size * 1.3) // 2
    hl = re.sub(r"[^A-Z0-9]", "", (highlight or "").upper())
    for i, line in enumerate(lines):
        tw = d.textlength(line, font=f)
        box = accent if i == 0 else dark
        d.rectangle((70, y - 14, 70 + tw + 44, y + size + 8), fill=box + (240,))
        cx = 92
        for word in line.split():
            col = (255, 214, 0) if hl and i > 0 and re.sub(r"[^A-Z0-9]", "", word) == hl else (255, 255, 255)
            d.text((cx, y), word, font=f, fill=col)
            cx += d.textlength(word + " ", font=f)
        y += int(size * 1.3)
    return layer


def _outro_layer(cfg):
    layer = _layer()
    d = ImageDraw.Draw(layer)
    accent = hex_rgb(cfg["n"]["colors"][1])
    lg = logo(cfg, 300)
    layer.alpha_composite(lg, ((W - lg.width) // 2, int(H * 0.30)))
    d.text((W / 2, H * 0.52), cfg["page_name"].upper(), font=font("black", 84), fill="white", anchor="mm")
    d.rounded_rectangle((W / 2 - 250, H * 0.58, W / 2 + 250, H * 0.58 + 110), radius=55, fill=accent)
    d.text((W / 2, H * 0.58 + 57), "FOLLOW FOR MORE", font=font("black", 46), fill="white", anchor="mm")
    return layer


def _static_layer(cfg, label):
    layer = _layer()
    d = ImageDraw.Draw(layer)
    accent = hex_rgb(cfg["n"]["colors"][1])
    lg = logo(cfg, 104)
    layer.alpha_composite(lg, (70, 150))
    d.text((192, 202), cfg["page_name"].upper(), font=font("black", 42), fill="white", anchor="lm")
    tag_label(d, W - 70, 176, label, accent, right=True, size=30)
    return layer


def _credit(frame, text, source):
    d = ImageDraw.Draw(frame)
    f = font("medium", 26)
    y = H - 150
    if source:
        d.text((70, y), f"Source: {source}", font=f, fill=(220, 220, 220))
        y += 36
    if text:
        d.text((70, y), (f"Photo: {text}" if "AI" not in text else text)[:70], font=f, fill=(175, 175, 175))


def _number_parts(value):
    """'112' -> (112, '', '') so it can count up. '3-1' or '8th' stays as text."""
    m = re.fullmatch(r"([^\d]*)(\d{1,6})([^\d]*)", value.strip())
    return (int(m[2]), m[1], m[3]) if m else (None, value, "")


def make_reel(cfg, data, story, out_path, workdir, photos=()):
    accent = hex_rgb(cfg["n"]["colors"][1])
    is_own = not story.get("url") and not story.get("result")
    # ---- scenes ----
    lines = [x for x in data.get("reel_scenes", []) if x.strip()][:4]
    scenes = [("score" if story.get("result") else "hook", None)] + [("line", x) for x in lines[1:] or lines]
    if data.get("stat"):
        scenes.insert(2 if len(scenes) > 1 else 1, ("stat", data["stat"]))
    if not is_own:
        scenes.append(("outro", None))

    voice, words = None, []
    if cfg.get("voiceover", True):
        voice, words = make_voice(data["voiceover"], cfg.get("voice", "en-US-AndrewNeural"),
                                  os.path.join(workdir, "voice.mp3"))
    data["used_ai_voice"] = bool(voice)
    chunks = _caption_chunks(words, 0.3) if voice and cfg.get("reel_captions", True) else []
    dur = (audio_duration(voice) + 1.5) if voice else 3.2 * len(scenes)
    dur = max(10.0, min(dur, float(cfg.get("reel_max_seconds", 45))))
    music = pick_music(dur, os.path.join(workdir, "music.m4a"))

    bgs, credits, used_ai = _scene_backgrounds(cfg, data, list(photos), len(scenes))
    data["used_ai_image"] = used_ai
    data["photo_credits"] = [c for c in dict.fromkeys(credits) if c and "AI" not in c]
    for i, (kind, _) in enumerate(scenes):
        if kind == "outro":
            bgs[i] = bgs[i].filter(ImageFilter.GaussianBlur(18))

    static = _static_layer(cfg, story.get("label") or ("BREAKING" if story.get("breaking") else "LATEST"))
    layers = []
    for kind, val in scenes:
        if kind == "hook":
            layers.append(_hook_layer(cfg, data, story, captions=bool(chunks)))
        elif kind == "score":
            layers.append(_score_layer(cfg, data, story))
        elif kind == "line":  # with word captions the spoken words are on screen already
            layers.append(_layer() if chunks else _box_layer(cfg, val, data.get("highlight")))
        elif kind == "outro":
            layers.append(_outro_layer(cfg))
        else:
            layers.append(None)  # stat is drawn per frame (count-up)

    total = int(dur * FPS)
    # hook and outro get a bit less time, story lines a bit more
    weights = [0.8 if k in ("outro",) else 1.0 for k, _ in scenes]
    bounds, acc = [], 0
    for wgt in weights:
        acc += wgt
        bounds.append(int(total * acc / sum(weights)))
    starts = [0] + bounds[:-1]

    cmd = [ffmpeg(), "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", music]
    if voice:
        cmd += ["-i", voice]
    mv = cfg.get("music_volume", 0.18) if voice else 0.6
    fade = f"afade=t=out:st={dur - 1.5:.2f}:d=1.5"
    if voice:
        filt = (f"[1:a]volume={mv},atrim=0:{dur:.2f},{fade}[m];[2:a]adelay=300|300,volume=1.6[v];"
                f"[m][v]amix=inputs=2:duration=first:normalize=0[a]")
    else:
        filt = f"[1:a]volume={mv},atrim=0:{dur:.2f},{fade}[a]"
    cmd += ["-filter_complex", filt, "-map", "0:v", "-map", "[a]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-t", f"{dur:.2f}", "-movflags", "+faststart", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def bg_frame(si, f):
        bg = bgs[si]
        n = max(1, bounds[si] - starts[si])
        t = min(1.0, max(0.0, (f - starts[si]) / n))
        move = si % 3
        z = 1.0 + 0.14 * (t if move != 1 else 1 - t)  # zoom in / zoom out / pan
        cw, ch = int(W * 1.16 / z), int(H * 1.16 / z)
        cw, ch = min(cw, bg.width), min(ch, bg.height)
        if move == 2:
            x = int((bg.width - cw) * t)
        else:
            x = (bg.width - cw) // 2
        y = int((bg.height - ch) * 0.35)
        return bg.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)

    def text_frame(si, frame, f):
        kind, val = scenes[si]
        local = f - starts[si]
        t_in = min(1.0, local / (0.35 * FPS))
        ease = 1 - (1 - t_in) ** 3
        if kind == "stat":
            d = ImageDraw.Draw(frame)
            num, pre, post = _number_parts(strip_emoji(str(val["value"])))
            count_t = min(1.0, local / (0.9 * FPS))
            shown = f"{pre}{round(num * (1 - (1 - count_t) ** 3)):,}{post}" if num is not None else pre
            vf = font("black", 300 if len(shown) <= 4 else 210)
            cy = H * (0.50 if chunks else 0.56)
            d.text((W / 2 + 6, cy + 8), shown, font=vf, fill=(0, 0, 0), anchor="ms")
            d.text((W / 2, cy), shown, font=vf, fill=accent, anchor="ms")
            lab = strip_emoji(val.get("label", "")).upper()
            lf, ll, ls = fit_text(d, lab, "black", W - 160, 200, 64, 40, 1.15)
            y = cy + 40
            for line in ll:
                d.text((W / 2, y), line, font=lf, fill="white", anchor="ma")
                y += int(ls * 1.15)
            return
        layer = layers[si]
        if ease < 1:
            layer = layer.copy()
            layer.putalpha(layer.getchannel("A").point(lambda v: int(v * ease)))
        frame.alpha_composite(layer, (0, int(70 * (1 - ease))))

    def render(si, f):
        frame = bg_frame(si, f).convert("RGBA")
        if scenes[si][0] != "outro":
            frame.alpha_composite(static)
        text_frame(si, frame, f)
        if chunks and scenes[si][0] != "outro":
            _draw_caption(frame, chunks, f / FPS, accent)
        return frame

    for f in range(total):
        si = next(i for i, b in enumerate(bounds) if f < b) if f < bounds[-1] else len(scenes) - 1
        frame = render(si, f)
        # crossfade into the next scene
        if si + 1 < len(scenes) and f >= bounds[si] - XF:
            a = (f - (bounds[si] - XF)) / XF
            frame = Image.blend(frame, render(si + 1, bounds[si]), a)
        d = ImageDraw.Draw(frame)
        d.rectangle((0, H - 12, int(W * (f + 1) / total), H), fill=accent + (255,))
        proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed to make the reel")
    log(f"Reel ready: {dur:.1f}s, {len(scenes)} scenes, photos={len(photos)}, voice={'yes' if voice else 'no'}")
    return out_path
