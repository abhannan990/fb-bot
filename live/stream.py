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
import subprocess
import tempfile
import threading
import time

import numpy as np
from PIL import Image, ImageDraw

from bot.util import log
from bot import players as PL
from live import espn
from live.commentary import Writer, speak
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


class Mixer:
    """Voice clips over a crowd bed, with a crowd swell for big moments. Produces one frame of audio at a time."""

    def __init__(self):
        self.bed = _crowd_bed()
        self.pos = 0
        self.clips = []          # [array float32 (n,2), offset]
        self.swell = 0.0

    def add_voice(self, pcm):
        if pcm:
            a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32).reshape(-1, 2)
            self.clips.append([a, 0])
            return len(a) / SR
        return 0.0

    def cheer(self, strength=1.0):
        self.swell = max(self.swell, strength)

    def busy(self):
        return bool(self.clips)

    def frame(self):
        n = SPF
        idx = (np.arange(n) + self.pos) % len(self.bed)
        self.pos = (self.pos + n) % len(self.bed)
        lvl = 0.35 + 2.2 * self.swell
        out = self.bed[idx] * lvl
        self.swell *= 0.965
        voice = np.zeros((n, 2), np.float32)
        keep = []
        for c in self.clips:
            a, o = c
            part = a[o:o + n]
            voice[:len(part)] += part
            c[1] += n
            if c[1] < len(a):
                keep.append(c)
        self.clips = keep
        if keep:
            out *= 0.55  # duck the crowd under the voice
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
    out.append("Commentary is AI-generated from live score data")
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
            line = self.writer.line(main, v)
            excited = main.kind in BIG
            pop = self.screen.popup(main.kind, main, v) if main.kind in BIG else None
            ups.append(Update(base, v, main.kind, main, line, speak(line, excited=excited), pop, ticker_facts(v)))
        if any(e.kind == "over_end" for e in evs):
            self.overs_since_stat += 1
            if self.overs_since_stat >= 2 and not (main and main.kind in BIG):
                self.overs_since_stat = 0
                s = self.writer.stat_line(v)
                if s:
                    ups.append(Update(base, v, "stat", None, s, speak(s, expert=True), None, ticker_facts(v)))
        if not ups:
            ups.append(Update(base, v, facts=ticker_facts(v)))
        return ups


def prefetch_photos(items, stop=None):
    """Find real photos for everyone in the match, in the background (never blocks the stream)."""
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
                PL.get(nm, c.title() if c else None)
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
        d.text((W - 230, 984), "AI commentary", font=IM(16), fill=MUTED)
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
    log(f"{match.info['title']} · {match.info['venue']}")
    items = match.load_all()
    log(f"{len(items)} balls so far")
    if args.replay and not items:
        log("No balls to replay")
        return 1
    stop = threading.Event()
    threading.Thread(target=prefetch_photos, args=(list(reversed(items)), stop), daemon=True).start()

    screen = Screen(fetch_photos=False)
    writer = Writer()
    prod = Producer(match, screen, writer)
    rtmp = []
    yk = args.youtube_key or os.environ.get("YOUTUBE_STREAM_KEY")
    fk = args.facebook_key or os.environ.get("FACEBOOK_STREAM_KEY")
    if yk:
        rtmp.append(YOUTUBE + yk)
    if fk:
        rtmp.append(FACEBOOK + fk)
    if not rtmp and not args.out:
        log("Nothing to send to: give --out FILE or a stream key")
        return 1
    out = Output(args.out, rtmp, args.record, FPS)
    mix, ren = Mixer(), Renderer()

    if args.replay:
        start = args.from_ball if args.from_ball >= 0 else max(0, len(items) + args.from_ball)
        prod.warm(items[:start])
        todo = items[start:]
        source = None
    else:
        prod.warm(items[:-1])
        todo = items[-1:]
        source = queue.Queue()
        finished = threading.Event()

        def poller():
            k = 0
            while not stop.is_set():
                time.sleep(args.poll)
                k += 1
                try:
                    for it in match.poll():
                        source.put(it)
                    if k % 8 == 0 and match.load_info()["status"].get("state") == "post":
                        log("Match finished")
                        finished.set()
                        return
                except Exception as e:
                    log(f"poll failed: {e}")
        threading.Thread(target=poller, daemon=True).start()

    finished_at = None
    last_ball = 0.0
    pending = []                      # updates waiting to go on screen
    for it in todo[:1]:
        pending += prod.ball(it)
    todo = todo[1:]
    next_due = 0.0
    quiet_since = 0.0
    n = 0
    t0 = time.time()
    frame_bytes = None
    total = args.seconds * FPS if args.seconds else None
    try:
        while total is None or n < total:
            t = n / FPS
            # put the next update on screen when it's due and the voice has finished
            if pending and t >= next_due and not mix.busy():
                up = pending.pop(0)
                ren.set(up, t)
                dur = mix.add_voice(up.pcm)
                if up.kind in ("six", "wicket", "hundred"):
                    mix.cheer(1.0)
                elif up.kind in ("four", "fifty"):
                    mix.cheer(0.6)
                gap = args.gap * (1.6 if up.kind in BIG else 1.0)
                next_due = t + max(gap, dur + 0.8)
                quiet_since = t
            # get more balls
            if not pending:
                if args.replay:
                    if todo and t >= next_due - 1.0:
                        pending += prod.ball(todo.pop(0))
                    elif not todo and t >= next_due + 3 and not args.seconds:
                        break
                else:
                    try:
                        while True:
                            pending += prod.ball(source.get_nowait())
                            last_ball = t
                    except queue.Empty:
                        pass
                    if t - last_ball > args.idle_end * 60 and not pending:
                        log(f"No ball for {args.idle_end} minutes (break, rain or stumps): ending this stream")
                        break
                    if finished.is_set() and finished_at is None:
                        finished_at = t
                        s = f"That's the end of the match. Thanks for watching with us, see you next time!"
                        pending.append(Update(ren.cur.base, ren.cur.view, "stat", None, s, speak(s), None, ren.cur.facts))
                    if finished_at is not None and t - finished_at > args.end_after:
                        break
                    if not pending and t - quiet_since > 50 and not mix.busy() and ren.cur:
                        s = writer.stat_line(ren.cur.view)
                        if s:
                            pending.append(Update(ren.cur.base, ren.cur.view, "stat", None, s, speak(s, expert=True),
                                                  None, ren.cur.facts))
                        quiet_since = t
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
    log("Stream ended")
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
    ap.add_argument("--idle-end", type=int, default=25, help="minutes without a ball before the stream ends")
    ap.add_argument("--end-after", type=int, default=90, help="seconds to stay on air after the match ends")
    a = ap.parse_args()
    if a.wait:
        watch(a)
    else:
        raise SystemExit(run(a))


if __name__ == "__main__":
    main()
