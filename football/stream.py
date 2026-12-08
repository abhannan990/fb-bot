"""The football live stream: free ESPN match data -> our own AI commentary + voice -> our own graphics -> YouTube.

Live (GitHub Actions or a server):
    python -m football.stream --league eng.1 --event 401879215 --seconds 9000
A sample from a finished match, written to a video file (no YouTube):
    python -m football.stream --replay --league eng.1 --event 401879215 --from 77 --seconds 150 --out sample.mp4
"""
import argparse
import os
import queue
import tempfile
import threading
import time

from bot.util import log
from football import seo
from football.commentary import Box, BIG
from football.data import Match
from football.screen import Screen
from football.state import Game, GOALS

FPS = 25
QUIET = {"foul": 0, "offside": 0, "corner": 0}     # minor moments: short call only
SPEAK = {"goal", "own_goal", "penalty_goal", "penalty_miss", "penalty_won", "red", "yellow", "sub", "save",
         "chance", "blocked", "post", "corner", "offside", "foul", "kickoff", "half_time", "second_half",
         "full_time", "var", "added_time"}


class Item:
    def __init__(self, kind, ev=None, pcm=None):
        self.kind, self.ev, self.pcm = kind, ev, pcm


class Brain:
    """Writes and voices each moment (in order), and the chat in between. Keeps its own copy of the match state,
    so the commentators know the score after the moment they call."""

    def __init__(self, info):
        from live.commentary import speak_lines
        self.say = speak_lines
        self.box = Box()
        self.game = Game(info)
        self.game.set_live(info)

    def event(self, ev):
        self.game.apply(ev)
        if ev["kind"] not in SPEAK:
            return Item("event", ev, None)
        f = self.game.facts()
        facts_ev = {k: ev.get(k) for k in ("kind", "minute", "team", "player", "assist", "on", "off", "fouled",
                                           "detail", "added") if ev.get(k)}
        facts_ev["what"] = facts_ev.pop("kind").replace("_", " ")
        if ev["kind"] == "save":
            facts_ev["what"] = "shot on target, saved by the goalkeeper"
        elif ev["kind"] == "chance":
            facts_ev["what"] = "shot off target"
        elif ev["kind"] == "blocked":
            facts_ev["what"] = "shot blocked by a defender"
        if ev["kind"] in GOALS:
            facts_ev["new score"] = f["score"]
        lines = self.box.event(dict(facts_ev, kind=ev["kind"]), f)
        return Item("event", ev, self.say(lines))

    def chat(self):
        lines = self.box.chat(self.game.facts())
        return Item("chat", None, self.say(lines) if lines else None)

    def prematch(self):
        lines = self.box.prematch(self.game.match_brief())
        return Item("chat", None, self.say(lines) if lines else None)


def clock(info, game):
    """Live clock text from the feed's clock, moving on between polls."""
    if game.mode == "half_time":
        return "HT"
    if game.mode == "full_time" or info.get("state") == "post":
        return "FT"
    if info.get("state") != "in":
        return game.minute_text or ""
    if "+" in (info.get("clock_text") or ""):      # added time: the feed's clock stops at 45:00 / 90:00
        return info["clock_text"]
    secs = int((info.get("clock") or 0) + (time.time() - (info.get("_polled") or time.time())))
    per = info.get("period") or 1
    secs = min(secs, 45 * 60 if per == 1 else 90 * 60 if per == 2 else secs)
    return f"{secs // 60:02d}:{secs % 60:02d}"


def replay_clock(base, since):
    """Replay: the clock runs on from the last moment's minute, second by second."""
    if base is None:
        return ""
    secs = base + min(59, int(since))
    return f"{secs // 60:02d}:{secs % 60:02d}"


def run(args):
    match = Match(args.league, args.event)
    match.load()
    info = match.info
    info["_polled"] = time.time()
    log(f"{info['title']} · {info['league']} · {info['venue']} · {info['state']}")
    events = match.poll()

    screen = Screen(info)
    game = Game(info)               # what is on screen now
    game.set_live(info)
    brain = Brain(info)
    from live.stream import Mixer, Output
    mix = Mixer()

    rtmp, yt_id = [], None
    if not args.replay:
        from live import ytlive
        from football import thumb
        title = seo.title(info)
        desc = seo.description(info, thumb.kickoff_utc(info.get("date")))
        if ytlive.enabled():
            yt_id, url = ytlive.start(title, desc, args.event, seo.tags(info))
            if yt_id:
                tp = os.path.join(tempfile.gettempdir(), f"fthumb-{args.event}.jpg")
                ytlive.set_thumbnail(yt_id, thumb.make(info, tp))
            if url:
                rtmp.append(url)
        key = os.environ.get("YOUTUBE_STREAM_KEY")
        if key and not yt_id:
            rtmp.append("rtmp://a.rtmp.youtube.com/live2/" + key)
        if not rtmp and not args.out:
            log("Nothing to send to: set the YouTube secrets or give --out FILE")
            return 1
    out = Output(args.out, rtmp, args.record, FPS)

    inbox = queue.Queue()
    stop = threading.Event()
    want_chat = threading.Event()
    finished = threading.Event()

    # ---- replay: start at a minute, everything before it is already on the board ----
    todo = []
    if args.replay:
        start = next((i for i, e in enumerate(events) if (e.get("min") or 0) >= args.start_min
                      and e["kind"] not in ("half_time",)), len(events))
        for e in events[:start]:
            game.apply(e)
            brain.game.apply(e)
            if e["kind"] == "sub":
                screen.substitute(e["side"], e.get("on"), e.get("off"))
        todo = [e for e in events[start:] if args.fouls or e["kind"] != "foul"]
        screen.set_state(game.view())
        log(f"Replay from {args.start_min}': {len(todo)} moments")
    else:
        for e in events:
            game.apply(e)
            brain.game.apply(e)
            if e["kind"] == "sub":
                screen.substitute(e["side"], e.get("on"), e.get("off"))
        screen.set_state(game.view())
        if game.mode == "half_time":
            screen.show({"kind": "half_time", "minute": "HT"}, 0)

        def poller():
            started = info["state"] == "in"
            k = 0
            while not stop.is_set():
                time.sleep(args.poll)
                k += 1
                try:
                    new = match.poll()
                    match.info["_polled"] = time.time()
                    info.update(match.info)
                    if not started and info["state"] == "in":
                        started = True
                        if not any(e["kind"] == "kickoff" for e in new):
                            new.insert(0, {"key": "ko", "kind": "kickoff", "minute": "1'", "min": 1, "period": 1})
                    for e in new:
                        inbox.put(brain.event(e))
                    inbox.put(Item("live", None))      # possession / clock refresh
                    if info["state"] == "post" and not new:
                        finished.set()
                        return
                except Exception as e:
                    log(f"poll failed: {str(e)[:200]}")
                if want_chat.is_set():
                    want_chat.clear()
                    inbox.put(brain.chat() if started else brain.prematch())
        threading.Thread(target=poller, daemon=True).start()
        if info["state"] == "pre":
            inbox.put(brain.prematch())

    pending, chat_slot = [], None
    clock_base, clock_t = None, 0.0
    voice_end, last_talk, next_due, n = 0.0, 0.0, 1.0, 0
    finished_at = None
    total = int(args.seconds * FPS) if args.seconds else None
    t0 = time.time()
    frame_bytes = None
    try:
        while total is None or n < total:
            t = n / FPS
            try:
                while True:
                    it = inbox.get_nowait()
                    if it.kind == "chat":
                        chat_slot = it
                    elif it.kind == "live":
                        game.set_live(info)
                        screen.set_state(game.view())
                    else:
                        pending.append(it)
            except queue.Empty:
                pass
            # the next moment goes on screen when the last call is done (chat is faded out for it)
            if pending and t >= voice_end:
                it = pending.pop(0)
                ev = it.ev
                mix.cut_chat()
                game.apply(ev)
                if ev["kind"] == "second_half":
                    screen.clear_break()
                screen.set_state(game.view())
                screen.show(ev, t)
                if ev.get("min"):
                    clock_base, clock_t = (ev["min"] - 1) * 60, t
                dur = mix.add_voice(it.pcm)
                big = ev["kind"] in BIG
                voice_end = t + dur + 0.2
                if ev["kind"] in GOALS:
                    voice_end = max(voice_end, t + 6.0)
                    mix.cheer(1.0, "six")
                    mix.cheer(1.0, "hundred")
                elif ev["kind"] in ("save", "post", "penalty_won", "penalty_miss"):
                    mix.cheer(0.7, "four")
                elif ev["kind"] == "red":
                    mix.cheer(0.8, "wicket")
                elif ev["kind"] in ("chance", "blocked"):
                    mix.cheer(0.45)
                last_talk = t
                chat_slot = None
                if args.replay:
                    gap = args.gap * (1.8 if big else 1.0)
                    next_due = t + max(gap, dur + 0.8)
                    if ev["kind"] in ("half_time", "full_time"):
                        next_due = t + max(dur + 3, 12)
            idle = not pending and not mix.busy() and t >= voice_end
            if chat_slot is not None and idle:
                if chat_slot.pcm:
                    mix.add_voice(chat_slot.pcm, chat=True)
                chat_slot = None
                last_talk = t
            quiet = t - max(voice_end, last_talk)
            need_chat = chat_slot is None and idle and quiet >= args.quiet
            if args.replay:
                if todo and todo[0].get("side"):     # the animation builds towards the next real moment
                    from football.engine import field
                    nx = todo[0]
                    screen.engine.hint(0 if nx["side"] == "home" else 1, field(nx["side"], nx.get("x"), nx.get("y")),
                                       next_due - t)
                if not pending and todo and t >= next_due:
                    pending.append(brain.event(todo.pop(0)))
                elif need_chat and (not todo or next_due - t > 6):
                    chat_slot = brain.chat()
                    last_talk = t
                elif not todo and not pending and idle and t > next_due and not args.seconds:
                    break
            else:
                if need_chat and not want_chat.is_set():
                    want_chat.set()
                    last_talk = t
                if finished.is_set() or game.mode == "full_time":
                    finished_at = finished_at if finished_at is not None else t
                    if t - finished_at > args.end_after and idle:
                        break
            behind = (not args.replay) and (time.time() - t0) > t + 0.2
            if frame_bytes is None or not behind:
                ck = replay_clock(clock_base, t - clock_t) if args.replay else clock(info, game)
                if args.replay and game.mode in ("half_time", "full_time"):
                    ck = "HT" if game.mode == "half_time" else "FT"
                if not args.replay and info.get("state") == "pre":
                    ck = _countdown(info)
                frame_bytes = screen.frame(t, ck, game.period_text() if info.get("state") != "pre" or args.replay else "KICK-OFF")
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
        if yt_id:
            from live import ytlive
            ytlive.end(yt_id)
    log("Stream ended")
    return 0


def _countdown(info):
    from football.pick import start_time
    st = start_time(info.get("date") or "")
    if not st:
        return ""
    left = max(0, int(st - time.time()))
    return f"{left // 60:02d}:{left % 60:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--league", required=True)
    ap.add_argument("--event", required=True)
    ap.add_argument("--replay", action="store_true")
    ap.add_argument("--from", dest="start_min", type=int, default=0, help="replay: start at this minute")
    ap.add_argument("--fouls", action="store_true", help="replay: include fouls")
    ap.add_argument("--gap", type=float, default=7.0, help="replay: seconds between moments")
    ap.add_argument("--seconds", type=float, default=0)
    ap.add_argument("--out")
    ap.add_argument("--record")
    ap.add_argument("--poll", type=float, default=15)
    ap.add_argument("--quiet", type=float, default=float(os.environ.get("FOOTBALL_QUIET", "9")),
                    help="seconds of silence before the commentators chat")
    ap.add_argument("--end-after", dest="end_after", type=float, default=90)
    args = ap.parse_args()
    raise SystemExit(run(args))


if __name__ == "__main__":
    main()
