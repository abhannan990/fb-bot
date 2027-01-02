"""The live stream: free ESPN ball-by-ball -> our own AI commentary + voice -> the 16:9 screen -> YouTube / Facebook.

Live (on the server):
    python -m live.stream --team Pakistan --youtube-key KEY [--facebook-key KEY] [--record out.mp4]
Test with a finished match, written to a video file (no stream key needed):
    python -m live.stream --replay --league 24895 --event 1564324 --from-ball -60 --seconds 240 --out test.mp4

Keys can also come from env: YOUTUBE_STREAM_KEY, FACEBOOK_STREAM_KEY.
"""
import argparse
import os
import queue
import random
import re
import subprocess
import tempfile
import threading
import time

import numpy as np
from PIL import Image, ImageDraw

from bot.util import log
from bot import players as PL
from live import auto, espn, ytlive
from live.commentary import Writer, speak_lines, caption
from live.screen import Screen, W, H, IB, IK, IM, LIME, WHITE, MUTED, GOLD, CARD, country
from live.state import MatchState, _name

FPS = 25
SR = 48000
SPF = SR // FPS                       # audio samples per frame
POP_SECONDS = 4.6
PRIORITY = ["hundred", "fifty", "wicket", "six", "four", "innings_break", "extra", "run", "dot"]
BIG = {"hundred", "fifty", "wicket", "six", "four"}
YOUTUBE = "rtmp://a.rtmp.youtube.com/live2/"
FACEBOOK = "rtmps://live-api-s.facebook.com:443/rtmp/"


# ---------------- sound ----------------

def _crowd_bed(seconds=12):
    """A soft, looping stadium murmur (filtered noise), made here so no audio is borrowed."""
    rnd = np.random.default_rng(7)
    n = SR * seconds
    x = rnd.standard_normal(n)
    out = np.zeros(n)
    a = 0.0
    for i in range(0, n, 4096):  # brown-ish noise, block by block
        blk = x[i:i + 4096]
        c = np.cumsum(blk) * 0.02 + a
        c -= np.linspace(0, c[-1] - a, len(c)) * 0.5
        a = c[-1] * 0.98
        out[i:i + len(blk)] = c
    out -= out.mean()
    out /= np.abs(out).max() + 1e-9
    fade = np.linspace(0, 1, SR // 2)
    out[:len(fade)] = out[:len(fade)] * fade + out[-len(fade):] * (1 - fade)  # loop seam
    st = np.stack([out, np.roll(out, 1500)], axis=1)
    return (st * 2200).astype(np.float32)


CROWD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "crowd")
CROWD_BED = ["360703-eguobyte-large-crowd-medium-distance-stereo.ogg", "211146-unfa-another-crowd.ogg"]
CROWD_GAIN = 10 ** (float(os.environ.get("LIVE_CROWD_DB", "-7")) / 20)   # crowd level vs before (dB); voice stays the same
CROWD_FX = {   # big moment -> [(file, start s, length s, level dBFS)]
    "six": [("arrowhead-stadium-crowd-noise.ogg", 0, 6, -15), ("f1-race-crowd-applause-air-horns.ogg", 8.5, 6.5, -19)],
    "wicket": [("arrowhead-stadium-crowd-noise.ogg", 4, 6, -15), ("applause-at-a12-sep-9-2023-12-56-51.ogg", 0, 6, -24)],
    "four": [("arrowhead-stadium-crowd-noise.ogg", 7, 4.5, -18), ("thomas-bresson-applaudissements.ogg", 0, 6, -23)],
    "fifty": [("thomas-bresson-applaudissements.ogg", 10, 9, -19), ("in-the-crowd.ogg", 0, 9, -24)],
    "hundred": [("thomas-bresson-applaudissements.ogg", 20, 12, -17), ("f1-race-crowd-applause-air-horns.ogg", 8.5, 7, -19)],
}


def _load_crowd(name, start=0.0, length=None, db=-26.0):
    """A free-licensed crowd recording (assets/crowd, see CREDITS.md) -> float32 (n,2) at SR, scaled to a set loudness."""
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start)] + (["-t", str(length)] if length else []) + \
          ["-i", os.path.join(CROWD, name), "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"]
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    if not len(a):
        raise ValueError(f"empty {name}")
    a *= (10 ** (db / 20)) / (np.sqrt(np.mean(a ** 2)) + 1e-9) * 32767
    f = min(len(a) // 4, int(SR * 0.4))
    a[:f] *= np.linspace(0, 1, f)[:, None]
    a[-f * 3:] *= np.linspace(1, 0, f * 3)[:, None]
    return a


def _real_bed():
    """Two long crowd recordings looped at different lengths, so the mix never repeats exactly."""
    beds = []
    for name, db in zip(CROWD_BED, (-27, -29)):
        a = _load_crowd(name, db=db)
        x = SR * 2   # crossfade the loop seam
        a[:x] = a[:x] * np.linspace(0, 1, x)[:, None] + a[-x:] * np.linspace(1, 0, x)[:, None]
        beds.append(a[:-x])
    return beds


class Mixer:
    """Voice clips over a nonstop crowd, with real crowd roars for big moments. Produces one frame of audio at a time."""

    def __init__(self):
        try:
            self.beds = _real_bed()
            self.fx = {k: [_load_crowd(f, s, l, db) for f, s, l, db in v] for k, v in CROWD_FX.items()}
            log("Crowd: real recordings")
        except Exception as e:
            log(f"Crowd recordings not available ({e}), using the made-up murmur")
            self.beds, self.fx = [_crowd_bed()], {}
        self.bpos = [0] * len(self.beds)
        self.clips = []          # [array float32 (n,2), offset, is_chat]
        self.crowd = []          # crowd reaction clips [array, offset]
        self.swell = 0.0

    def add_voice(self, pcm, chat=False):
        if pcm:
            a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32).reshape(-1, 2)
            self.clips.append([a, 0, chat])
            return len(a) / SR
        return 0.0

    def cut_chat(self):
        """A new ball interrupts the chat: fade it out quickly."""
        for c in self.clips:
            if c[2]:
                a, o = c[0], c[1]
                n = min(len(a) - o, SR // 6)
                if n > 0:
                    a = a[:o + n].copy()
                    a[o:o + n] *= np.linspace(1, 0, n)[:, None]
                    c[0] = a

    def cheer(self, strength=1.0, kind=None):
        self.swell = max(self.swell, strength)
        for a in self.fx.get(kind, []):
            self.crowd.append([a, 0])

    def busy(self):
        return bool(self.clips)

    def frame(self):
        n = SPF
        out = np.zeros((n, 2), np.float32)
        for k, bed in enumerate(self.beds):
            idx = (np.arange(n) + self.bpos[k]) % len(bed)
            self.bpos[k] = (self.bpos[k] + n) % len(bed)
            out += bed[idx]
        out *= ((1.0 + 0.6 * self.swell) if self.fx else (0.35 + 2.2 * self.swell)) * CROWD_GAIN
        self.swell *= 0.985 if self.fx else 0.965
        keepc = []
        for c in self.crowd:
            part = c[0][c[1]:c[1] + n]
            out[:len(part)] += part * CROWD_GAIN
            c[1] += n
            if c[1] < len(c[0]):
                keepc.append(c)
        self.crowd = keepc
        voice = np.zeros((n, 2), np.float32)
        keep = []
        for c in self.clips:
            a, o = c[0], c[1]
            part = a[o:o + n]
            voice[:len(part)] += part
            c[1] += n
            if c[1] < len(a):
                keep.append(c)
        self.clips = keep
        if keep:
            out *= 0.4   # duck the crowd under the voice
        out += voice
        return np.clip(out, -32767, 32767).astype(np.int16).tobytes()


# ---------------- output ----------------

class Output:
    """ffmpeg fed with raw RGB frames on stdin and raw audio through a named pipe."""

    def __init__(self, out_file=None, rtmp=(), record=None, fps=FPS, bitrate=None, height=None, preset=None):
        height = int(height or os.environ.get("LIVE_HEIGHT", "1080"))
        bitrate = bitrate or os.environ.get("LIVE_BITRATE", "4500k" if height >= 1080 else "2800k")
        preset = preset or os.environ.get("LIVE_PRESET", "veryfast")
        self.tmp = tempfile.mkdtemp()
        self.fifo = os.path.join(self.tmp, "audio")
        os.mkfifo(self.fifo)
        cmd = ["ffmpeg", "-loglevel", "warning", "-y",
               "-thread_queue_size", "64", "-probesize", "32", "-analyzeduration", "0", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
               "-thread_queue_size", "1024", "-probesize", "32", "-analyzeduration", "0", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", self.fifo,
               "-map", "0:v", "-map", "1:a",
               *(["-vf", f"scale=-2:{height}"] if height != H else []),
               "-c:v", "libx264", "-preset", preset, "-pix_fmt", "yuv420p", "-g", str(fps * 2),
               "-b:v", bitrate, "-maxrate", bitrate, "-bufsize", str(int(bitrate.rstrip("k")) * 2) + "k",
               "-c:a", "aac", "-b:a", "128k", "-ar", str(SR)]
        targets = [f"[f=flv:onfail=ignore]{u}" for u in rtmp]
        if record:
            targets.append(f"[f=mp4:movflags=+faststart]{record}")
        if out_file:
            targets.append(f"[f=mp4:movflags=+faststart]{out_file}")
        if len(targets) == 1 and out_file:
            cmd += ["-movflags", "+faststart", out_file]
        else:
            cmd += ["-flags", "+global_header", "-f", "tee", "|".join(targets)]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        # video and audio are written by their own threads, so ffmpeg can read them in any order
        self.aq = queue.Queue(maxsize=FPS * 20)
        self.vq = queue.Queue(maxsize=8)
        self.at = threading.Thread(target=self._pump, args=(self.aq, None), daemon=True)
        self.vt = threading.Thread(target=self._pump, args=(self.vq, self.p.stdin), daemon=True)
        self.at.start(); self.vt.start()

    def _pump(self, q, f):
        f = f or open(self.fifo, "wb")
        try:
            while True:
                b = q.get()
                if b is None:
                    break
                f.write(b)
        except BrokenPipeError:
            log("ffmpeg stopped reading")
        finally:
            try:
                f.close()
            except Exception:
                pass

    def write(self, rgb_bytes, pcm):
        if self.p.poll() is not None:
            raise RuntimeError("ffmpeg exited")
        self.aq.put(pcm)
        self.vq.put(rgb_bytes)

    def close(self):
        self.aq.put(None)
        self.vq.put(None)
        self.vt.join(timeout=30)
        self.at.join(timeout=30)
        self.p.wait()


# ---------------- Facebook: start the live video with the page token (no key, no button) ----------------

FB_GRAPH = "https://graph.facebook.com/" + os.environ.get("FB_GRAPH_VERSION", "v27.0")


_PAGE_TOKEN = {}


def fb_share(title, yt_id):
    """Tell the Facebook page's followers the YouTube live has started (one post with the link).
    Off with FB_SHARE=0. Never stops the stream."""
    page, token = os.environ.get("FB_PAGE_ID"), os.environ.get("FB_PAGE_TOKEN")
    if os.environ.get("FB_SHARE", "1") == "0" or not page or not token:
        return
    try:
        import requests
        link = f"https://youtu.be/{yt_id}"
        name = re.sub(r"\s*\|.*$", "", re.sub(r"^\W*LIVE\s*", "", title)).strip()
        msg = (f"🔴 LIVE NOW: {name}\n\nLive score, ball-by-ball commentary and the prediction game. "
               f"Join the chat and call the next ball!\n{link}")
        r = requests.post(f"{FB_GRAPH}/{page}/feed", timeout=30,
                          data={"message": msg, "link": link, "access_token": fb_page_token(page, token)})
        log(f"Facebook share: {r.status_code} {r.text[:150]}")
    except Exception as e:
        log(f"(Facebook share failed: {str(e)[:150]})")


def fb_page_token(page, token):
    """The page's own token. FB_PAGE_TOKEN may be a system-user (or user) token: then ask Facebook for the
    page token with it (it never expires when the system-user token doesn't)."""
    import requests
    if (page, token) in _PAGE_TOKEN:
        return _PAGE_TOKEN[(page, token)]
    out = token
    try:
        j = requests.get(f"{FB_GRAPH}/{page}", timeout=30, params={"fields": "access_token", "access_token": token}).json()
        if j.get("access_token"):
            out = j["access_token"]
    except Exception as e:
        log(f"page token lookup failed: {e}")
    _PAGE_TOKEN[(page, token)] = out
    return out


# ---------------- live video title, description and tags (search keywords) ----------------
def live_text(info):
    """Title and description for the live video, packed with the words people search for (see live/seo.py)."""
    from live import seo
    return seo.title(info), seo.description(info)


def fb_start(title, description):
    """Creates a live video on the page that goes live as soon as our stream arrives. Returns (id, rtmps url)."""
    import requests
    page, token = os.environ.get("FB_PAGE_ID"), os.environ.get("FB_PAGE_TOKEN")
    if not (page and token):
        return None, None
    token = fb_page_token(page, token)
    try:
        r = requests.post(f"{FB_GRAPH}/{page}/live_videos", timeout=30, data={
            "status": "LIVE_NOW", "title": title[:250], "description": description, "access_token": token})
        j = r.json()
        if "error" in j:
            log(f"Facebook live not started: {j['error'].get('message')}")
            return None, None
        url = j.get("secure_stream_url") or j.get("stream_url")
        log(f"Facebook live video created ({j.get('id')})")
        return j.get("id"), url
    except Exception as e:
        log(f"Facebook live not started: {e}")
        return None, None


def fb_end(video_id):
    import requests
    if not video_id:
        return
    try:
        requests.post(f"{FB_GRAPH}/{video_id}", timeout=30,
                      data={"end_live_video": "true",
                            "access_token": fb_page_token(os.environ.get("FB_PAGE_ID"), os.environ.get("FB_PAGE_TOKEN"))})
        log("Facebook live video ended")
    except Exception as e:
        log(f"Facebook end failed: {e}")


# ---------------- what happens on each ball ----------------

class Update:
    def __init__(self, base, view, kind=None, ev=None, line=None, pcm=None, popup=None, facts=None):
        self.base, self.view, self.kind, self.ev = base, view, kind, ev
        self.line, self.pcm, self.popup, self.facts = line, pcm, popup, facts or []


def ticker_facts(v):
    out = []
    if v.get("need"):
        out.append(v["need"])
    if v.get("top_bat"):
        t = v["top_bat"]
        out.append(f"Top score: {t['name']} {t['runs']} off {t['balls']} ({t['fours']}x4, {t['sixes']}x6)")
    if v.get("top_bowl"):
        t = v["top_bowl"]
        out.append(f"Best bowling: {t['name']} {t['wkts']}/{t['runs']} in {t['overs']} overs")
    pr, pb, _ = v.get("partnership") or (0, 0, [])
    if pb:
        out.append(f"Partnership: {pr} runs from {pb} balls")
    if v.get("projected"):
        out.append(f"Projected score at this rate: {v['projected']}")
    if v.get("fow"):
        w, r, nm, sc = v["fow"][-1]
        out.append(f"Last wicket: {nm} {sc}, fell at {r}/{w}")
    out.append(f"Run rate {v['crr']:.2f}" + (f"  ·  Required {v['rrr']:.2f}" if v.get("rrr") else ""))
    return out


class Producer:
    """Turns new balls into screen updates with a spoken line. Same code for live and replay."""

    def __init__(self, match, screen, writer):
        self.m, self.screen, self.writer = match, screen, writer
        self.state = MatchState(match.info)
        self.overs_since_stat = 0

    def warm(self, items):
        """Feed old balls silently (so figures, worm and partnership are right)."""
        for it in items:
            self.state.add(it)

    def ball(self, it):
        evs = self.state.add(it)
        v = self.state.view()
        base = self.screen.base(v).copy()
        ups = []
        main = min(evs, key=lambda e: PRIORITY.index(e.kind) if e.kind in PRIORITY else 99) if evs else None
        if main:
            if any(e.kind == "over_end" for e in evs):
                main.extra["end_of_over"] = True
            lines = self.writer.ball(main, v)
            pop = self.screen.popup(main.kind, main, v) if main.kind in BIG else None
            ups.append(Update(base, v, main.kind, main, caption(main, v), speak_lines(lines), pop, ticker_facts(v)))
        # graphics after the call: who is coming in, and the over in one card
        for e in evs:
            if e.kind == "new_batter" and len(self.state.items) > 1:
                ups.append(Update(base, v, "card", None, f"New batter: {e.extra['player']}", None,
                                  self.screen.card_new_batter(e.extra["player"], e.extra.get("team") or v["bat_team"], v),
                                  ticker_facts(v)))
        ov = next((e for e in evs if e.kind == "over_end"), None)
        if ov and not (main and main.kind in BIG):
            on = ov.extra.get("over", 0)
            balls = self.state.overs.get((v["innings"], on), [])
            ups.append(Update(base, v, "card", None, f"End of over {on}: {ov.extra.get('over_runs', 0)} runs", None,
                              self.screen.card_over(on, balls, ov.extra.get("over_runs", 0), v), ticker_facts(v)))
        if not ups:
            ups.append(Update(base, v, facts=ticker_facts(v)))
        return ups


    def chat(self, cur):
        """Commentators talk between balls (same screen, no pop-up). Prediction winners are read out first."""
        from live import ytstats
        won = ytstats.LIVE.take_shout() if ytstats.LIVE else None
        lines = self.writer.shout(won) if won else self.writer.chat(cur.view)
        pcm = speak_lines(lines) if lines else None
        return Update(cur.base, cur.view, "chat", None, None, pcm, None, cur.facts) if pcm else None

    def prematch(self):
        st = espn.start_time(self.m.info.get("start", "")) if self.m.info.get("start") else None
        when = ""
        if st:
            import datetime as dt
            pk = dt.datetime.fromtimestamp(st, dt.timezone(dt.timedelta(hours=5)))
            when = "Match starts at " + pk.strftime("%I:%M %p").lstrip("0") + " Pakistan time"
        info = self.m.info
        base = self.screen.prematch(info, when).copy()
        facts = [x for x in (info.get("title"), info.get("format"), info.get("venue"), info.get("description"),
                             "Write your prediction in the comments") if x]
        up = Update(base, {"prematch": True}, "prematch", None, "Starting soon. Stay with us!", None, None, facts)
        up.start = st
        return up

    def prematch_chat(self):
        st = espn.start_time(self.m.info.get("start", "")) if self.m.info.get("start") else None
        mins = (st - time.time()) / 60 if st else None
        lines = self.writer.prematch(self.m.info, mins)
        pcm = speak_lines(lines) if lines else None
        return Update(None, None, "chat", None, None, pcm, None, None) if pcm else None

    def goodbye(self, cur):
        return Update(cur.base, cur.view, "chat", None, "Thanks for watching!", speak_lines(self.writer.goodbye()),
                      None, cur.facts)


def prefetch_photos(items, stop=None, ctx=None):
    """Find real photos for everyone in the match, in the background (never blocks the stream).
    ctx: the tournament (e.g. ILT20) or format, so the search finds photos in this season's kit first."""
    seen = set()
    for it in items:
        for part in (it.get("batsman"), it.get("otherBatsman"), it.get("bowler")):
            nm = _name(part)
            if not nm or nm in seen:
                continue
            seen.add(nm)
            team = ((part or {}).get("team") or {}).get("displayName") or ((it.get("team") or {}).get("displayName"))
            c = country(team)
            try:
                path, _ = PL.get(nm, c.title() if c else team, ctx=ctx)
                log(f"photo {'ready' if path else 'not found'}: {nm}")
                if path and os.environ.get("LIVE_STYLE", "t5") in ("t3", "t4", "t5"):
                    from bot import cutout
                    cutout.get(nm, path, make_now=True)       # the player without the photo background
            except Exception as e:
                log(f"photo search failed for {nm}: {e}")
            if stop and stop.is_set():
                return


# ---------------- the frame loop ----------------

class Renderer:
    def __init__(self):
        self.cur = None
        self.base_bytes = None
        self.line, self.line_t = "", 0.0
        self.pop, self.pop_t, self.pop_kind = None, -99.0, None
        self.ticker, self.tick_w = None, 1
        self.flash_t = -99.0

    def set(self, up, t):
        self.cur = up
        if up.line:
            self.line, self.line_t = up.line, t
        if up.popup is not None:
            self.pop, self.pop_t, self.pop_kind = up.popup, t, up.kind
        if up.kind == "wicket":
            self.flash_t = t
        if up.facts:
            self._make_ticker(up.facts)

    def _make_ticker(self, facts):
        f = IB(22)
        text = "      ●      ".join(facts) + "      ●      "
        d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        w = int(d.textlength(text, font=f)) + 4
        im = Image.new("RGB", (w, 30), CARD)
        ImageDraw.Draw(im).text((0, 2), text, font=f, fill=WHITE)
        self.ticker, self.tick_w = im, w

    def frame(self, t):
        if self.cur is None:
            return None
        img = self.cur.base.copy()
        d = ImageDraw.Draw(img)
        # commentary (typewriter)
        x0 = 52 + int(d.textlength("LIVE COMMENTARY", font=IK(20))) + 56 + 24
        shown = self.line[: int((t - self.line_t) * 38) + 1]
        f = IB(30)
        while d.textlength(self.line, font=f) > W - 70 - x0 - 210 and f.size > 18:
            f = IB(f.size - 2)
        d.text((x0, 950), shown, font=f, fill=WHITE)
        # countdown before the first ball
        st = getattr(self.cur, "start", None)
        if self.cur.kind == "prematch" and st:
            left = int(st - time.time())
            txt = f"STARTS IN {left // 60:02d}:{left % 60:02d}" if left > 0 else "STARTING NOW"
            f2 = IK(64)
            w2 = d.textlength(txt, font=f2)
            d.rounded_rectangle((W / 2 - w2 / 2 - 40, 735, W / 2 + w2 / 2 + 40, 820), radius=24, fill=(14, 52, 36))
            d.text((W / 2 - w2 / 2, 743), txt, font=f2, fill=GOLD)
        # ticker
        if self.ticker is not None:
            vis = W - 60 - 280
            off = int(t * 90) % self.tick_w
            strip = Image.new("RGB", (vis, 30), CARD)
            strip.paste(self.ticker, (-off, 0))
            if self.tick_w - off < vis:
                strip.paste(self.ticker, (self.tick_w - off, 0))
            img.paste(strip, (280, 1033))
        # pop-up
        age = t - self.pop_t
        if self.pop is not None and 0 <= age < POP_SECONDS:
            s = 1.0
            if age < 0.3:
                k = age / 0.3
                s = 0.55 + 0.45 * (1 - (1 - k) ** 3) + 0.06 * np.sin(k * np.pi)
            alpha = 1.0 if age < POP_SECONDS - 0.4 else max(0.0, (POP_SECONDS - age) / 0.4)
            pw, ph = int(self.pop.width * s * 1.25), int(self.pop.height * s * 1.25)
            p = self.pop.resize((pw, ph), Image.BILINEAR)
            if alpha < 1:
                p.putalpha(p.getchannel("A").point(lambda a: int(a * alpha)))
            dim = Image.new("RGBA", img.size, (0, 0, 0, int(110 * alpha)))
            img = img.convert("RGBA")
            img.alpha_composite(dim)
            img.alpha_composite(p, (W // 2 - pw // 2, 430 - ph // 2))
            img = img.convert("RGB")
        if 0 <= t - self.flash_t < 0.5:
            a = int(90 * (1 - (t - self.flash_t) / 0.5))
            red = Image.new("RGB", img.size, (200, 20, 20))
            img = Image.blend(img, red, a / 255)
        return img.tobytes()


UPDATE_EVERY = int(os.environ.get("LIVE_UPDATE_EVERY", "300"))   # seconds between checks for new code on main
CODE_PATHS = ("live/", "bot/", "assets/", "requirements.txt", "config.yaml")


def new_code():
    """On GitHub Actions: has main got new stream code since this job started?"""
    if not os.environ.get("GITHUB_ACTIONS") or os.environ.get("LIVE_SELF_UPDATE", "1") == "0":
        return False
    try:
        git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, timeout=60)
        if git("fetch", "-q", "origin", "main").returncode:
            return False
        changed = git("diff", "--name-only", "HEAD", "origin/main").stdout.split()
        return any(f.startswith(CODE_PATHS) for f in changed)
    except Exception as e:
        log(f"(update check: {e})")
        return False


def hand_over(yt_id, url, used):
    """Switch this job to main's code and restart the stream into the same YouTube video."""
    import sys
    subprocess.run(["git", "reset", "-q", "--hard", "origin/main"], timeout=60)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"], timeout=600)
    argv = list(sys.argv)
    if "--seconds" in argv:
        i = argv.index("--seconds")
        argv[i + 1] = str(max(60, int(float(argv[i + 1]) - used)))
    os.environ["LIVE_RESUME"] = f"{yt_id}|{url}"
    log("Restarting on the new code")
    os.execv(sys.executable, [sys.executable, "-m", "live.stream", *argv[1:]])


def run(args):
    if args.league and args.event:
        league, event = args.league, args.event
    else:
        m = espn.find(tuple(w.strip() for w in args.team.split(",")), finished=args.replay)
        if not m:
            log(f"No match found for {args.team}")
            return 1
        league, event = m[0], m[1]
        log(f"Match: {m[3]} ({m[2]})")
    match = espn.Match(league, event)
    match.load_info()
    PL.register_ids(match.info.get("roster_ids"))   # find each player's photo by his Cricinfo id, not only his name
    log(f"{match.info['title']} · {match.info['venue']}")
    items = match.load_all()
    log(f"{len(items)} balls so far")
    if args.replay and not items:
        log("No balls to replay")
        return 1
    stop = threading.Event()
    roster_items = [{"batsman": {"athlete": {"displayName": nm}, "team": {"displayName": team}}}
                    for team, names in (match.info.get("rosters") or {}).items() for nm in names if nm]
    # players on the field now first, then everyone who has played, then the full squads
    from live import seo
    full, short_lg, _ = seo._league(match.info)
    ctx = seo._fmt(match.info) if seo._bilateral(match.info) else (short_lg or full)
    if args.replay and os.environ.get("LIVE_PREFETCH_WAIT"):   # samples: every photo / cut-out ready before rendering
        prefetch_photos(list(reversed(items)) + roster_items, None, ctx)
    else:
        threading.Thread(target=prefetch_photos, args=(list(reversed(items)) + roster_items, stop, ctx), daemon=True).start()

    screen = Screen(fetch_photos=False)
    screen.set_match(match.info)
    writer = Writer()
    prod = Producer(match, screen, writer)
    rtmp = []
    yk = args.youtube_key or os.environ.get("YOUTUBE_STREAM_KEY")
    fk = args.facebook_key or os.environ.get("FACEBOOK_STREAM_KEY")
    title, desc = live_text(match.info)
    yt_id = None
    if not args.replay and ytlive.enabled():   # YouTube goes live by itself, a new live video per match
        from live import seo
        yt_id, url = ytlive.start(title, desc, event, seo.tags(match.info))
        if yt_id:   # a clickable thumbnail: in-form players, flags, live score
            from live import thumb
            tp = os.path.join(tempfile.gettempdir(), f"thumb-{event}.jpg")
            ytlive.set_thumbnail(yt_id, thumb.for_match(league, event, match.info, tp))
            fb_share(title, yt_id)
        if url:
            rtmp.append(url)
        if yt_id:   # viewer comments for the screen (template 4)
            from live import ytstats
            ytstats.Stats(yt_id).start()
    if args.replay and os.environ.get("LIVE_DEMO_CHAT") == "1":   # samples: example chat + prediction votes
        from live import ytstats
        ytstats.demo()
    if yk and not yt_id:                        # fallback: the fixed stream key
        rtmp.append(YOUTUBE + yk)
    fb_id = None
    fb_on = os.environ.get("FB_LIVE", "0") == "1"   # Facebook live is off until FB_LIVE=1 (YouTube first)
    if not fb_on:
        fk = None
    use_api = (not args.replay and fb_on
               and os.environ.get("FB_PAGE_ID") and os.environ.get("FB_PAGE_TOKEN"))
    if use_api:   # Facebook goes live by itself (no Go live button); the stream key is only the fallback
        fb_id, url = fb_start(title, desc)
        if url:
            rtmp.append(url)
    if fk and not fb_id:
        rtmp.append(FACEBOOK + fk)
    if not rtmp and not args.out:
        log("Nothing to send to: give --out FILE or a stream key")
        return 1
    out = Output(args.out, rtmp, args.record, FPS)
    mix = Mixer()
    style = os.environ.get("LIVE_STYLE") or "t5"
    if style == "classic":
        ren = Renderer()
    elif style == "tv":
        from live.tv import TV
        ren = TV(screen, match.info)
    elif style == "t5":               # template 5: fan-first, big faces, drama line, chat, full-screen moments
        from live.t5 import T5
        ren = T5(screen, match.info)
    elif style == "t4":               # template 4: bright data wall, everything on screen, viewer comments
        from live.t4 import T4
        ren = T4(screen, match.info)
    elif style == "t3":               # template 3: TV-style, player cut-outs, light score bar, more motion
        from live.t3 import T3
        ren = T3(screen, match.info)
    elif style == "t2":               # template 2: player hero + broadcast score bug
        from live.t2 import T2
        ren = T2(screen, match.info)
    else:                             # template 1: night broadcast with real-data motion graphics
        from live.t1 import T1
        ren = T1(screen, match.info)

    inbox = queue.Queue()             # lists of updates made by the brain thread (live) or inline (replay)
    want_chat = threading.Event()
    finished = threading.Event()
    update_ready = threading.Event()
    if args.replay:
        start = args.from_ball if args.from_ball >= 0 else max(0, len(items) + args.from_ball)
        prod.warm(items[:start])
        todo = items[start:]
        inbox.put(prod.ball(todo.pop(0)))
    else:
        prod.warm(items[:-1])

        def brain():
            """Polls the score, writes and voices each ball, and fills pauses with chat. Never blocks the frames."""
            started = bool(items)
            inbox.put(prod.ball(items[-1]) if started else [prod.prematch()])
            k, last_poll, last_ball, last_check = 0, 0.0, time.time(), time.time()
            while not stop.is_set():
                time.sleep(0.5)
                if time.time() - last_poll >= args.poll:
                    last_poll = time.time()
                    k += 1
                    try:
                        new = match.poll()
                        if new and not started:  # first ball: from the starting-soon screen to the match
                            started = True
                            prod.warm(new[:-1])
                            new = new[-1:]
                            log("First ball, the match is on")
                        for it in new:
                            inbox.put(prod.ball(it))
                        if new:
                            last_ball = time.time()
                        info = match.load_info() if k % 8 == 0 else None
                        if info and info["status"].get("state") == "post":
                            log("Match finished")
                            inbox.put([prod.goodbye(ren.cur)] if ren.cur else [])
                            finished.set()
                            return
                        # Tests stay on air through lunch, tea and drinks (break screen and talk) and end
                        # only at stumps; the 10-minute check starts the next day's video.
                        if info:
                            on_break = started and auto.multi_day(info) and auto.on_break(info)
                            if on_break and auto.day_over(info) and time.time() - last_ball > 180:
                                log(f"Stumps ({info['status'].get('detail') or 'end of play'}): ending this stream")
                                inbox.put([prod.goodbye(ren.cur)] if ren.cur else [])
                                finished.set()
                                return
                            if on_break and not getattr(prod, "on_break", False):
                                log(f"Break ({info['status'].get('detail') or 'break'}): staying on air")
                            prod.on_break = on_break
                    except Exception as e:
                        log(f"poll failed: {e}")
                    idle = args.break_max if getattr(prod, "on_break", False) else args.idle_end
                    if started and time.time() - last_ball > idle * 60:
                        log(f"No ball for {idle} minutes (long break, rain or stumps): ending this stream")
                        finished.set()
                        return
                if not started and time.time() - last_ball > args.pre_max * 60:
                    log(f"No ball after {args.pre_max} minutes on air: ending")
                    finished.set()
                    return
                if time.time() - last_check >= UPDATE_EVERY:
                    last_check = time.time()
                    if new_code():
                        log("New code on main: handing over to it in the same live video")
                        update_ready.set()
                        return
                if want_chat.is_set() and ren.cur:
                    want_chat.clear()
                    c = prod.chat(ren.cur) if started else prod.prematch_chat()
                    if c:
                        inbox.put([c])
        threading.Thread(target=brain, daemon=True).start()

    pending = []                      # ball updates waiting for the current ball's voice to finish
    ball_voice_end = 0.0              # a ball's call is never cut; chat is
    next_due = 0.0                    # replay: when the next ball is bowled
    chats = 0
    last_chat_t = -1e9
    chat_slot = None
    finished_at = None
    n = 0
    t0 = time.time()
    frame_bytes = None
    total = args.seconds * FPS if args.seconds else None
    try:
        while total is None or n < total:
            t = n / FPS
            # collect what the brain made
            try:
                while True:
                    for up in inbox.get_nowait():
                        if up.kind == "chat":
                            chat_slot = up       # ready and waiting for the next quiet moment
                        else:
                            pending.append(up)
            except queue.Empty:
                pass
            # a new ball goes on screen as soon as the last ball's call is done (chat is faded out for it)
            if pending and t >= ball_voice_end:
                up = pending.pop(0)
                mix.cut_chat()
                ren.set(up, t)
                dur = mix.add_voice(up.pcm)
                ball_voice_end = t + dur + 0.15
                if up.popup is not None:   # let every graphic stay on screen long enough to read
                    ball_voice_end = max(ball_voice_end, t + POP_SECONDS - 0.2)
                if up.kind in ("six", "wicket", "hundred"):
                    mix.cheer(1.0, up.kind)
                elif up.kind in ("four", "fifty"):
                    mix.cheer(0.6, up.kind)
                if up.ev is not None:
                    chats, chat_slot = 0, None   # a new ball: old chat is stale
                    if args.replay:
                        next_due = t + max(args.gap * (1.4 if up.kind in BIG else 1.0), dur + 1.0)
            idle = not pending and not mix.busy() and t >= ball_voice_end + 0.25
            quiet_for = t - max(ball_voice_end, last_chat_t)
            if chat_slot is not None and idle:
                if chat_slot.pcm:
                    mix.add_voice(chat_slot.pcm, chat=True)
                chat_slot = None
            # ask for the next chat early, so it is ready the moment the voice stops (no silent gaps)
            if ren.cur is not None and ren.cur.kind == "prematch" and chats >= args.chats and idle \
                    and t - ball_voice_end > 10:
                chats, ball_voice_end = 0, t     # before the match: a few lines, a short pause, a few more
            # Real commentators leave silences: talk between balls only after a long quiet spell
            # (before the match, the welcome talk keeps going as before)
            pre = ren.cur is not None and ren.cur.kind == "prematch"
            need_chat = (chat_slot is None and chats < args.chats and ren.cur is not None
                         and (pre or (quiet_for >= args.quiet and t - last_chat_t >= args.chat_every)))
            if args.replay:
                if not pending and todo and t >= next_due and inbox.empty():
                    inbox.put(prod.ball(todo.pop(0)))
                elif need_chat and not pending:
                    chats += 1
                    last_chat_t = t
                    c = prod.chat(ren.cur)   # replay: inline is fine, the clock waits for us
                    if c:
                        inbox.put([c])
                elif not todo and not pending and idle and t > next_due and not args.seconds:
                    break
            else:
                if need_chat and not want_chat.is_set() and not pending:
                    chats += 1
                    last_chat_t = t
                    want_chat.set()
                if update_ready.is_set() and not pending:
                    break
                if finished.is_set():
                    finished_at = finished_at if finished_at is not None else t
                    if t - finished_at > args.end_after or (not pending and idle and t - finished_at > 15):
                        break
            # draw (live: skip drawing when behind, to keep real time)
            behind = (not args.replay) and (time.time() - t0) > t + 0.2
            if frame_bytes is None or not behind:
                fb = ren.frame(t)
                if fb is not None:
                    frame_bytes = fb
            if frame_bytes is not None:
                out.write(frame_bytes, mix.frame())
            n += 1
            if not args.replay:
                wait = t0 + n / FPS - time.time()
                if wait > 0:
                    time.sleep(wait)
            if n % (FPS * 30) == 0:
                log(f"{n / FPS:.0f}s streamed")
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        out.close()
        fb_end(fb_id)
        capped = total is not None and n >= total and not args.replay
        if update_ready.is_set():
            pass                      # the new code carries on in this video
        elif capped and not finished.is_set():
            log("Time limit of this server: the next one carries on in the same live video")
        else:
            ytlive.end(yt_id)
    log("Stream ended")
    if update_ready.is_set() and yt_id and rtmp:
        return ("update", yt_id, next((u for u in rtmp if "youtube" in u), rtmp[0]), time.time() - t0)
    return 0


def watch(args):
    """Server mode: wait for the team's next live match, stream it, then wait again."""
    while True:
        try:
            m = espn.find(tuple(w.strip() for w in args.team.split(",")))
        except Exception as e:
            log(f"match search failed: {e}")
            m = None
        if m and m[2] == "in":
            log(f"Going live: {m[3]}")
            a = argparse.Namespace(**vars(args))
            a.league, a.event = m[0], m[1]
            try:
                run(a)
            except Exception as e:
                log(f"stream stopped: {e}")
            time.sleep(args.idle_end * 60)  # after a break, check again later
        else:
            time.sleep(args.wait_every)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", default=os.environ.get("LIVE_TEAM", "Pakistan"), help="comma separated words to find the match")
    ap.add_argument("--league"); ap.add_argument("--event")
    ap.add_argument("--replay", action="store_true", help="replay a match's balls (for tests)")
    ap.add_argument("--from-ball", type=int, default=-60, help="replay start; negative counts from the end")
    ap.add_argument("--gap", type=float, default=5.0, help="seconds between balls in a replay")
    ap.add_argument("--seconds", type=int, default=0, help="stop after this many seconds (0 = until the end)")
    ap.add_argument("--poll", type=float, default=8.0, help="live: seconds between score checks")
    ap.add_argument("--out", help="write a video file instead of (or as well as) streaming")
    ap.add_argument("--record", help="also save the live stream to this file")
    ap.add_argument("--youtube-key"); ap.add_argument("--facebook-key")
    ap.add_argument("--wait", action="store_true", help="server mode: wait for each live match and stream it")
    ap.add_argument("--wait-every", type=int, default=300, help="seconds between checks while waiting")
    ap.add_argument("--chats", type=int, default=int(os.environ.get("LIVE_CHATS", "30")), help="chat exchanges allowed between two balls")
    ap.add_argument("--quiet", type=float, default=float(os.environ.get("LIVE_QUIET", "1.5")), help="seconds of silence before the box talks between balls")
    ap.add_argument("--chat-every", type=float, default=float(os.environ.get("LIVE_CHAT_EVERY", "0")), help="at most one between-ball exchange this often (seconds)")
    ap.add_argument("--pre-max", type=int, default=90, help="minutes to wait on air for the first ball")
    ap.add_argument("--idle-end", type=int, default=25, help="minutes without a ball before the stream ends")
    ap.add_argument("--break-max", type=int, default=int(os.environ.get("LIVE_BREAK_MAX", "75")),
                    help="Tests: minutes on air during a lunch/tea/rain break before the stream ends")
    ap.add_argument("--end-after", type=int, default=90, help="seconds to stay on air after the match ends")
    a = ap.parse_args()
    if a.wait:
        watch(a)
    else:
        rc = run(a)
        if isinstance(rc, tuple) and rc[0] == "update":
            hand_over(*rc[1:])
        raise SystemExit(rc)


if __name__ == "__main__":
    main()
