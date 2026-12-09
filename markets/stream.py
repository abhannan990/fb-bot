"""The 24/7 markets live stream: free live prices + headlines -> our own moving graphics + AI news reader -> YouTube.

A sample written to a file (nothing goes live):
    python -m markets.stream --sample --seconds 45 --out sample.mp4
Live on YouTube (one 6-hour block; the workflow starts the next one, so every block is saved as a video):
    python -m markets.stream --seconds 21000
Offline screen test with made-up prices (never streamed):
    python -m markets.stream --fake --seconds 20 --out test.mp4
"""
import argparse
import os
import queue
import threading
import time

os.environ.setdefault("LIVE_LANG", "en")
os.environ.setdefault("LIVE_TTS", os.environ.get("MARKETS_TTS", "edge"))
os.environ.setdefault("LIVE_VOICE_1", os.environ.get("MARKETS_VOICE", "en-US-AndrewNeural"))
os.environ.setdefault("LIVE_VOICE_2", os.environ.get("MARKETS_VOICE_2", "en-US-AvaNeural"))
os.environ.setdefault("LIVE_TEMPO", "1.0")

from bot.util import log
from markets import screen as S
from markets.brain import Brain
from markets.look import BRAND
from markets.sound import Mixer, sting

FPS = 25
BTC_ALERT = float(os.environ.get("MARKETS_BTC_ALERT", "1.0"))     # % in 5 minutes
COIN_ALERT = float(os.environ.get("MARKETS_COIN_ALERT", "4.0"))   # % in 15 minutes, top 20 coins
COOLDOWN = 1200


def facts(feed, name, macro=None):
    """Plain facts for the AI about what a scene shows."""
    f = feed
    if name in S.GLOBAL:
        from markets.facts import world_facts
        return world_facts(feed, macro, name)
    cs = f.coins
    if name == "btc":
        hi = max((c[2] for c in f.btc_5m[-288:]), default=None)
        lo = min((c[3] for c in f.btc_5m[-288:]), default=None)
        return {"coin": "Bitcoin", "price": round(f.px("BTC") or 0), "change_24h_pct": _r(f.ch24("BTC")),
                "high_24h": round(hi) if hi else None, "low_24h": round(lo) if lo else None,
                "change_last_5_min_pct": _r(f.move("BTC", 300))}
    if name in ("heat", "mood"):
        top = cs[:30 if name == "heat" else 50]
        up = sum(1 for c in top if (f.ch24(c["sym"]) or 0) >= 0)
        out = {"coins": len(top), "up": up, "down": len(top) - up,
               "biggest": [{"name": c["name"], "change_24h_pct": _r(f.ch24(c["sym"]))} for c in top[:5]]}
        if name == "mood" and f.fng:
            out.update(fear_greed=f.fng[0], label=f.fng[1])
        return out
    if name == "movers":
        xs = sorted([c for c in cs[:60] if f.ch24(c["sym"]) is not None], key=lambda c: -f.ch24(c["sym"]))
        row = lambda c: {"name": c["name"], "symbol": c["sym"], "change_24h_pct": _r(f.ch24(c["sym"]))}
        return {"gainers": [row(c) for c in xs[:3]], "losers": [row(c) for c in xs[-3:][::-1]]}
    if name == "gold":
        return {"gold_token": "PAX Gold (PAXG), 1 token = 1 troy ounce", "gold_price": round(f.px("PAXG") or 0, 2),
                "gold_24h_pct": _r(f.ch24("PAXG")), "btc_price": round(f.px("BTC") or 0), "btc_24h_pct": _r(f.ch24("BTC"))}
    if name == "spot":
        xs = [c for c in cs[:30] if c.get("ch1h") is not None]
        if not xs:
            return {}
        c = max(xs, key=lambda c: abs(c["ch1h"]))
        return {"name": c["name"], "symbol": c["sym"], "price": c["price"], "change_1h_pct": _r(c["ch1h"]),
                "change_24h_pct": _r(f.ch24(c["sym"])), "change_7d_pct": _r(c.get("ch7d")), "rank": c.get("rank")}
    return {}


def _r(x):
    return None if x is None else round(x, 2)


class Talker:
    """Writes and voices lines in the background, so the picture never waits for the AI or the voice."""

    def __init__(self, brain):
        from live.commentary import speak_lines
        self.say = speak_lines
        self.brain = brain
        self.jobs = queue.Queue()
        self.out = queue.Queue()
        self.busy = threading.Event()
        threading.Thread(target=self._run, daemon=True).start()

    def ask(self, kind, *args, tag=None):
        self.jobs.put((kind, args, tag))

    def _run(self):
        while True:
            kind, args, tag = self.jobs.get()
            self.busy.set()
            try:
                lines = args[0] if kind == "lines" else getattr(self.brain, kind)(*args)
                if kind == "news":
                    _, lines = lines
                excited = kind == "alert"
                pcm = self.say([(ln, False, excited) for ln in lines if ln]) if lines else None
                self.out.put((kind, tag, pcm, lines))
            except Exception as e:
                log(f"talker {kind}: {str(e)[:160]}")
            finally:
                self.busy.clear()


def run(args):
    if args.fake:
        if not args.out:
            raise SystemExit("--fake only writes a file (made-up prices are never streamed)")
        from markets.fake import FakeFeed
        feed = FakeFeed()
    else:
        from markets.feed import Feed
        feed = Feed()
    feed.load()
    feed.start()
    if args.fake:
        from markets.fake import FakeMacro
        macro = FakeMacro()
    else:
        from markets.macro import Macro
        macro = Macro()
    if os.environ.get("MARKETS_GLOBAL", "1") != "0":
        def _go():
            macro.load()            # in the background: the picture starts at once, global scenes join when loaded
            macro.start()
        if args.fake:
            _go()
        else:
            threading.Thread(target=_go, daemon=True).start()
    else:
        macro = None
    if args.sample:
        S.SCENE = args.scene or 11
    elif args.scene:
        S.SCENE = args.scene
    scr = S.Screen(feed, macro)
    brain = Brain()
    talk = Talker(brain)
    mix = Mixer()

    # news summaries for the screen: written ahead for the headlines that will show
    def summaries():
        done = set()
        while True:
            for h in list(feed.headlines[:2 if args.sample else 8]):
                if h["title"] in done:
                    continue
                done.add(h["title"])
                try:
                    s, lines = brain.news(h)
                    if s:
                        scr.summary[h["title"]] = s
                    scr.news_lines = getattr(scr, "news_lines", {})
                    scr.news_lines[h["title"]] = lines
                except Exception as e:
                    log(f"summary: {e}")
            if args.sample:
                return
            time.sleep(120)
    if args.sample:
        summaries()            # the sample waits for them, so the news scene shows one
    else:
        threading.Thread(target=summaries, daemon=True).start()

    rtmp, yt_id = [], None
    if not args.out or args.youtube:
        from live import ytlive
        title, desc, tags = meta(feed)
        if ytlive.enabled():
            reused, event = False, None
            if VIDEO_HOURS > 6 and not os.environ.get("LIVE_RESUME"):
                event = f"{VIDEO_ID}-{int(time.time())}"         # a new video gets its own id under VIDEO_ID
                try:
                    bid = ytlive.find_active(VIDEO_ID)[0]           # the last block left its video open
                    if bid and keep_open(bid, args.seconds, quiet=True):
                        reused, event = True, VIDEO_ID
                    elif bid:
                        ytlive.end(bid)                             # too old to fit another block: close it
                except Exception as e:
                    log(f"(open video check: {str(e)[:120]})")
            yt_id, url = ytlive.start(title, desc, event, tags)
            if reused:
                log(f"Carrying on in the open live video https://youtu.be/{yt_id}")
            if yt_id and not os.environ.get("LIVE_RESUME") and not reused:
                try:
                    from markets import thumb
                    import tempfile
                    tp = os.path.join(tempfile.gettempdir(), "mthumb.jpg")
                    ytlive.set_thumbnail(yt_id, thumb.make(feed, tp))
                except Exception as e:
                    log(f"thumbnail: {e}")
            if url:
                rtmp.append(url)
        if os.environ.get("YOUTUBE_STREAM_KEY") and not yt_id:
            rtmp.append("rtmp://a.rtmp.youtube.com/live2/" + os.environ["YOUTUBE_STREAM_KEY"])
        if not rtmp and not args.out:
            log("Nothing to send to: set the YouTube secrets or give --out FILE")
            return 1
    from live.stream import Output
    out = Output(args.out, rtmp, None, FPS)

    if not os.environ.get("LIVE_RESUME"):
        talk.ask("welcome", {"channel": BRAND, "btc": round(feed.px("BTC") or 0), "btc_24h": _r(feed.ch24("BTC"))}, tag="welcome")
    total = int(args.seconds * FPS) if args.seconds else None
    n, last_k, voice_end = 0, -1, 0.0
    cooldown = {}
    last_check = 0.0
    last_btc_k = None
    sample_alert = args.sample
    held = []
    frame = None
    t0 = time.time()
    upd = Updater() if (rtmp and yt_id) else None
    handover = None
    try:
        while total is None or n < total:
            if upd and upd.ready.is_set():
                handover = rtmp[0]
                break
            t = n / FPS
            k, name, st = scr.scene_at(t)
            if k != last_k:
                last_k = k
                try:
                    _scene_talk(scr, talk, feed, k, name, macro)
                except Exception as e:
                    log(f"scene talk: {str(e)[:160]}")
            # voiced lines ready
            try:
                while True:
                    it = talk.out.get_nowait()
                    if it[0] == "alert":
                        held.insert(0, it)          # an alert jumps the queue
                    else:
                        held.append(it)
            except queue.Empty:
                pass
            if held and t >= voice_end and not mix.busy():
                kind, tag, pcm, lines = held.pop(0)
                stale = kind in ("scene", "news", "lines") and tag != k
                if pcm and not stale:
                    voice_end = t + mix.add_voice(pcm) + 1.2
            # alerts
            try:
                last_check, sample_alert, last_btc_k = _alerts(args, feed, scr, mix, talk, cooldown, t, last_check,
                                                               sample_alert, last_btc_k)
            except Exception as e:                   # an alert problem never stops the stream
                log(f"alerts: {str(e)[:160]}")
                last_check = time.time()
            behind = (rtmp or args.sample) and (time.time() - t0) > t + 0.2
            if frame is None or not behind:
                try:
                    frame = scr.frame(t).tobytes()
                except Exception as e:               # keep the last picture rather than stop the stream
                    if n % (FPS * 10) == 0 or frame is None:
                        log(f"frame: {str(e)[:160]}")
                    if frame is None:
                        raise
            out.write(frame, mix.frame())
            n += 1
            if rtmp or args.sample:          # live pace (the sample too, so the voice keeps up like it will live)
                wait = t0 + n / FPS - time.time()
                if wait > 0:
                    time.sleep(wait)
            if n % (FPS * 30) == 0:
                log(f"{n / FPS:.0f}s ({(time.time() - t0) / (n / FPS):.2f}x real time)")
    except KeyboardInterrupt:
        pass
    finally:
        feed.stop.set()
        if macro:
            macro.stop.set()
        out.close()
        if handover:                 # new code on main: restart into the same YouTube video (it stays live)
            hand_over(yt_id, handover, time.time() - t0)
        if yt_id and not keep_open(yt_id, 20700):
            from live import ytlive
            ytlive.end(yt_id)
    log("Stream ended")
    return 0


# One live video for up to ~11.75 hours (YouTube saves a live as a video only if it is under 12 hours): a block
# that ends early enough leaves the video open, and the next block (queued by the workflow) carries on in it.
VIDEO_HOURS = float(os.environ.get("MARKETS_VIDEO_HOURS", "11.75"))
VIDEO_ID = os.environ.get("MARKETS_VIDEO_ID", "ah-markets-24-7")


def keep_open(yt_id, block_seconds, quiet=False):
    if VIDEO_HOURS <= 6 or not block_seconds or os.environ.get("MARKETS_KEEP_OPEN", "1") == "0":
        return False
    try:
        import datetime as dt
        from live import ytlive
        b = ytlive._call("GET", f"liveBroadcasts?part=snippet&id={yt_id}", ytlive._token())["items"][0]["snippet"]
        started = dt.datetime.fromisoformat(b["actualStartTime"].replace("Z", "+00:00"))
        age = (dt.datetime.now(dt.timezone.utc) - started).total_seconds() / 3600
        nxt = float(block_seconds or 20700) / 3600
        if age + nxt + 0.25 < VIDEO_HOURS:
            log(f"Live video is {age:.1f} h old: {'carrying on in it' if quiet else 'left open for the next block'}")
            return True
        log(f"Live video is {age:.1f} h old: {'closing it, starting a new one' if quiet else 'closing it'}")
    except Exception as e:
        log(f"(keep-open check failed, closing the video: {str(e)[:120]})")
    return False


UPDATE_EVERY = int(os.environ.get("LIVE_UPDATE_EVERY", "300"))
CODE_PATHS = ("markets/", "live/", "bot/", "assets/", "requirements.txt")


class Updater:
    """On GitHub Actions: checks main for new markets code every 5 minutes (off with LIVE_SELF_UPDATE=0)."""

    def __init__(self):
        self.ready = threading.Event()
        if os.environ.get("GITHUB_ACTIONS") and os.environ.get("LIVE_SELF_UPDATE", "1") != "0":
            threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        import subprocess
        git = lambda *a: subprocess.run(["git", *a], capture_output=True, text=True, timeout=60)
        while not self.ready.is_set():
            time.sleep(UPDATE_EVERY)
            try:
                if git("fetch", "-q", "origin", "main").returncode:
                    continue
                changed = git("diff", "--name-only", "HEAD", "origin/main").stdout.split()
                if any(f.startswith(CODE_PATHS) for f in changed):
                    log("New code on main: handing over")
                    self.ready.set()
            except Exception as e:
                log(f"(update check: {e})")


def hand_over(yt_id, url, used):
    """Switch this job to main's code and restart into the same YouTube video (auto-stop is off, so it stays live)."""
    import subprocess
    import sys
    subprocess.run(["git", "reset", "-q", "--hard", "origin/main"], timeout=60)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-r", "requirements.txt"], timeout=600)
    argv = list(sys.argv)
    if "--seconds" in argv:
        i = argv.index("--seconds")
        argv[i + 1] = str(max(60, int(float(argv[i + 1]) - used)))
    os.environ["LIVE_RESUME"] = f"{yt_id}|{url}"
    log("Restarting on the new code, same YouTube video")
    os.execv(sys.executable, [sys.executable, "-m", "markets.stream", *argv[1:]])


def _scene_talk(scr, talk, feed, k, name, macro):
    if name == "news":
        h = scr.news_for_scene(k)
        if h:
            ready = getattr(scr, "news_lines", {}).get(h["title"])
            if ready:
                talk.ask("lines", ready, tag=k)
            else:
                talk.ask("news", h, tag=k)
    else:
        talk.ask("scene", name, facts(feed, name, macro), tag=k)


def _alerts(args, feed, scr, mix, talk, cooldown, t, last_check, sample_alert, last_btc_k):
    if time.time() - last_check > 5 or (sample_alert and t >= args.alert_at):
        last_check = time.time()
        a = None
        if sample_alert and t >= args.alert_at:
            sample_alert = False
            a = top_mover(feed)
        elif not args.fake:
            a = check_alerts(feed, cooldown)
            b, last_btc_k = round_number(feed, last_btc_k)
            a = a or b
        if a:
            scr.set_alert(a, t)
            mix.add_fx(sting(a["pct"] >= 0))
            talk.ask("alert", a, tag="alert")
    return last_check, sample_alert, last_btc_k


def check_alerts(feed, cooldown):
    now = time.time()
    names = {c["sym"]: c["name"] for c in feed.coins}
    cands = [("BTC", 300, BTC_ALERT, "in 5 minutes")]
    cands += [(c["sym"], 900, COIN_ALERT, "in 15 minutes") for c in feed.coins[:20] if c["sym"] != "BTC"]
    for sym, secs, lim, span in cands:
        m = feed.move(sym, secs)
        if m is None or abs(m) < lim or now - cooldown.get(sym, 0) < COOLDOWN:
            continue
        cooldown[sym] = now
        nm = names.get(sym, sym)
        return {"sym": sym, "name": nm, "pct": m, "price": feed.px(sym), "span": span, "title": "BIG MOVE",
                "line": f"{nm.upper()} {'+' if m >= 0 else ''}{m:.1f}% {span.upper()}"}
    return None


def round_number(feed, last):
    """Bitcoin crossing a new 1,000-dollar mark."""
    p = feed.px("BTC")
    if not p:
        return None, last
    k = int(p // 1000)
    if last is None or k == last:
        return None, k
    level = max(k, last) * 1000
    up = k > last
    return ({"sym": "BTC", "name": "Bitcoin", "pct": feed.ch24("BTC") or (1 if up else -1), "price": p,
             "span": f"{'above' if up else 'below'} {level:,} dollars", "title": f"BTC {'ABOVE' if up else 'BELOW'} ${level:,}",
             "line": f"BITCOIN {'BREAKS ABOVE' if up else 'SLIPS BELOW'} ${level:,}"}, k)


def top_mover(feed):
    """The sample's alert: today's real biggest mover in the top 30 (labelled as a 24-hour move, which it is)."""
    xs = [c for c in feed.coins[:30] if feed.ch24(c["sym"]) is not None]
    if not xs:
        return None
    c = max(xs, key=lambda c: abs(feed.ch24(c["sym"])))
    m = feed.ch24(c["sym"])
    return {"sym": c["sym"], "name": c["name"], "pct": m, "price": feed.px(c["sym"]), "span": "in 24 hours",
            "title": "TOP MOVER TODAY", "line": f"{c['name'].upper()} {'+' if m >= 0 else ''}{m:.1f}% IN 24 HOURS"}


def meta(feed):
    from markets import seo
    return seo.title(feed), seo.description(feed), seo.tags()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=0)
    ap.add_argument("--out")
    ap.add_argument("--youtube", action="store_true", help="also stream when --out is given")
    ap.add_argument("--sample", action="store_true", help="short scenes, one real 'top mover' alert, waits for the AI")
    ap.add_argument("--alert-at", dest="alert_at", type=float, default=24)
    ap.add_argument("--scene", type=float, default=0, help="seconds per scene")
    ap.add_argument("--fake", action="store_true", help="made-up prices, file only")
    raise SystemExit(run(ap.parse_args()))


if __name__ == "__main__":
    main()
