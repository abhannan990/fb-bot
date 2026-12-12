"""The football live stream: free ESPN match data -> our own AI commentary + voice -> our own graphics -> YouTube.

Live (GitHub Actions or a server):
    python -m football.stream --league eng.1 --event 401879215 --seconds 9000
A sample from a finished match, written to a video file (no YouTube):
    python -m football.stream --replay --league eng.1 --event 401879215 --from 77 --seconds 150 --out sample.mp4
"""
import argparse
import os
import queue
import re
import tempfile
import threading
import time

from bot.util import log
from football import photos, pick, seo, sounds
from football import table as standings
from football.commentary import Box, BIG
from football.data import Match
from football.elsewhere import Elsewhere
from football import replay3d
from football.replay3d import spec as r3spec
from football.screen import Screen, W as SW, H as SH
from football.state import Game, GOALS

FPS = 25
QUIET = {"foul": 0, "offside": 0, "corner": 0}     # minor moments: short call only
SPEAK = {"info", "other", "goal", "own_goal", "penalty_goal", "penalty_miss", "penalty_won", "red", "yellow", "sub", "save",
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
                                           "detail", "added", "text") if ev.get(k)}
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

    def chat(self, comments=None):
        lines = self.box.chat(self.game.facts(), comments)
        return Item("chat", None, self.say(lines) if lines else None)

    def elsewhere(self, news):
        lines = self.box.elsewhere(news, self.game.facts())
        return Item("chat", None, self.say(lines) if lines else None)

    def prematch(self):
        lines = self.box.prematch(self.game.match_brief())
        return Item("chat", None, self.say(lines) if lines else None)


_CLK = {}


def clock(info, game):
    """Live clock text from the feed's clock, moving on between polls."""
    if game.mode == "half_time":
        return "HT"
    if game.mode == "full_time" or info.get("state") == "post":
        return "FT"
    if info.get("state") != "in":
        return game.minute_text or ""
    ct = info.get("clock_text") or ""
    if (info.get("status") or "").lower().replace("-", "").replace(" ", "") == "halftime" or ct.upper().startswith("HT"):
        return "HT"
    if "+" in ct:                                   # added time: show the feed's "45'+2'"
        return ct
    # Our own running clock: anchored to the feed's displayed minute ("29'"), counting every second in between.
    # It never jumps back for small differences, so it never looks stuck or reset.
    m = re.match(r"\s*(\d+)", ct)
    shown = (int(m.group(1)) - 1) * 60 if m else int(info.get("clock") or 0)
    now = time.time()
    if "base" not in _CLK:
        _CLK["base"], _CLK["t"] = shown, now
    est = _CLK["base"] + (now - _CLK["t"])
    if abs(shown + 30 - est) > 75:                  # far off (start, new half, long feed delay): jump to the feed
        _CLK["base"], _CLK["t"] = shown, now
        est = shown
    secs = int(min(est, shown + 150))
    per = info.get("period") or 1
    end = 45 * 60 if per == 1 else 90 * 60 if per == 2 else None
    if end and secs >= end:                         # stoppage time: 45+2', 90+4'
        return f"{end // 60}+{(secs - end) // 60 + 1}'"
    return f"{secs // 60:02d}:{secs % 60:02d}"


def replay_clock(base, since):
    """Replay: the clock runs on from the last moment's minute, second by second."""
    if base is None:
        return ""
    secs = base + min(59, int(since))
    return f"{secs // 60:02d}:{secs % 60:02d}"


def _already_streamed(ytlive, event):
    """True when the channel already has a finished live video for this match (no restarts or duplicate videos,
    promised to YouTube on 9 Dec). On an API error it says True too: better no stream than a duplicate."""
    try:
        tok = ytlive._token()
        page = ""
        for _ in range(4):
            j = ytlive._call("GET", "liveBroadcasts?part=snippet&broadcastStatus=completed&maxResults=50"
                             + (f"&pageToken={page}" if page else ""), tok)
            if any(ytlive.marker(event) in (b.get("snippet") or {}).get("description", "") for b in j.get("items", [])):
                return True
            page = j.get("nextPageToken")
            if not page:
                return False
        return False
    except Exception as e:
        print(f"(could not check for an earlier video: {str(e)[:200]})")
        return True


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
    # 3D goal replays: rendered on other runners after each real goal, played here when ready
    r3 = replay3d.Replays() if (not args.replay or os.environ.get("FOOTBALL_3D_IN_REPLAY") == "1") else None
    clip = None

    # player photos (free licence, Wikidata) for everyone in the squads, fetched in the background
    names = [p["name"] for L in (info.get("lineups") or {}).values() for p in L.get("players", [])]
    (photos.warm_now if args.replay else photos.warm)(names)

    # the other matches today: ticker scores, GOAL ELSEWHERE, the table as it stands
    others = Elsewhere(info, list(pick.LEAGUES), replay=args.replay)
    try:
        others.load()
    except Exception as e:
        log(f"other matches: {e}")
    if not args.replay:
        others.start_polling(60)
    undo = []
    if args.replay:        # an old match: the table already holds that day's results, take them out first
        a, b = info["teams"][0], info["teams"][1]
        fa, fb = int(a.get("score") or 0), int(b.get("score") or 0)
        undo.append({a["name"]: (fa, fb), b["name"]: (fb, fa)})
        for g in others.games:
            if g.league == info.get("league_slug") and g.state == "post":
                undo.append({g.teams[0]["name"]: (g.final[0], g.final[1]), g.teams[1]["name"]: (g.final[1], g.final[0])})

    rtmp, yt_id, viewers = [], None, None
    if not args.replay:
        from live import ytlive
        from football import thumb
        title = seo.title(info)
        desc = seo.description(info, thumb.kickoff_utc(info.get("date")))
        if ytlive.enabled():
            if _already_streamed(ytlive, args.event):
                print("This match already has a finished video on the channel: not making a second one.")
                return
            yt_id, url = ytlive.start(title, desc, args.event, seo.tags(info))
            if yt_id:
                tp = os.path.join(tempfile.gettempdir(), f"fthumb-{args.event}.jpg")
                ytlive.set_thumbnail(yt_id, thumb.make(info, tp))
            if url:
                rtmp.append(url)
            if yt_id:
                from football.chat import LiveChat
                viewers = LiveChat(yt_id).start()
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
    news_q = []                     # live: goals elsewhere, for the commentators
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
                    said = viewers.take(2) if viewers else []
                    inbox.put(brain.chat(said) if started or said else brain.prematch())
                while news_q:
                    inbox.put(brain.elsewhere(news_q.pop(0)))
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
                before = tuple(game.score)
                game.apply(ev)
                if r3 is not None and r3.on and r3spec.wanted(ev):
                    try:
                        r3.request(r3spec.build(info, ev, before))
                    except Exception as e:
                        log(f"3d replay: {str(e)[:150]}")
                if ev["kind"] == "second_half":
                    screen.clear_break()
                screen.set_state(game.view())
                screen.show(ev, t, line=game.player_line(ev.get("player")) if ev.get("player") else "")
                for w in sounds.blows(ev["kind"]):
                    mix.crowd.append([w, 0])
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
            if r3 is not None and clip is None and idle and n % FPS == 0 and game.mode not in ("full_time",):
                meta = r3.take()
                if meta:
                    try:
                        clip = replay3d.Player(meta, SW, SH, FPS)
                        voice_end = t + meta["dur"] + 0.3
                        last_talk = t
                        chat_slot = None
                        mix.cut_chat()
                        idle = False
                        log(f"playing 3D replay {meta.get('minute')} {meta.get('scorer')}")
                    except Exception as e:
                        log(f"3d replay: {str(e)[:150]}")
            if chat_slot is not None and idle:
                if chat_slot.pcm:
                    mix.add_voice(chat_slot.pcm, chat=True)
                chat_slot = None
                last_talk = t
            quiet = t - max(voice_end, last_talk)
            need_chat = chat_slot is None and idle and quiet >= args.quiet
            if args.replay:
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
            if n % FPS == 0 and viewers:
                screen.set_chat(viewers.shown())
            if n % FPS == 0:
                try:
                    secs = None
                    if args.replay:
                        secs = clock_base + min(59, t - clock_t) if clock_base is not None else max(0, args.start_min - 1) * 60
                    news = _others(screen, game, brain, others, info, secs, undo, t, mix)
                    if args.replay:
                        if news and chat_slot is None:
                            chat_slot = brain.elsewhere(news[-1])
                    else:
                        news_q.extend(news)
                except Exception as e:
                    log(f"other matches: {str(e)[:150]}")
            behind = (not args.replay) and (time.time() - t0) > t + 0.2
            cf = clip.next() if clip is not None else None
            if clip is not None and cf is None:
                clip = None
            if cf is not None:
                frame_bytes = cf
                if clip.n == clip.goal_frame:
                    mix.cheer(1.0, "six")
                    mix.cheer(0.8, "hundred")
            elif frame_bytes is None or not behind:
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
        if clip is not None:
            clip.close()
        out.close()
        if yt_id:
            from live import ytlive
            ytlive.end(yt_id)
    log("Stream ended")
    return 0


def _others(screen, game, brain, others, info, secs, undo, t, mix):
    """Once a second: other scores on the ticker, GOAL ELSEWHERE, and the league table as it stands."""
    rows = others.board(secs)
    board = [(g.teams[0]["short"], g.teams[1]["short"], sc, lab) for g, sc, lab in rows]
    now = {k: v[:2] for k, v in others.same_league_scores(secs).items() if secs is not None or v[2] != "FT"}
    if game.mode != "pre":
        a, b = game.teams[0]["name"], game.teams[1]["name"]
        now[a], now[b] = (game.score[0], game.score[1]), (game.score[1], game.score[0])
    table = standings.as_it_stands(info["table"], now, undo) if info.get("table") and now else None
    screen.set_extra(board=board, table=table)
    extra = {"elsewhere": [f"{a_} {sc[0]}-{sc[1]} {b_} ({lab})" for a_, b_, sc, lab in board if sc][:6]}
    if table:
        mine = {x["name"] for x in game.teams}
        extra["table_now"] = [f"{r['pos']}. {r['team']} {r['pts']} pts" + (" (playing now)" if r["live"] else "")
                              for r in table if r["pos"] <= 6 or r["team"] in mine]
    game.extra = brain.game.extra = extra
    news = []
    for g, sc, who, minute, team in others.new_goals(secs):
        screen.goal_elsewhere(g, sc, who, minute, team, t)
        mix.cheer(0.35)
        news.append(f"{who + ' scores, ' if who else ''}{g.teams[0]['name']} {sc[0]}-{sc[1]} {g.teams[1]['name']}")
    return news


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
    ap.add_argument("--quiet", type=float, default=float(os.environ.get("FOOTBALL_QUIET", "4")),
                    help="seconds of silence before the commentators chat")
    ap.add_argument("--end-after", dest="end_after", type=float, default=90)
    args = ap.parse_args()
    raise SystemExit(run(args))


if __name__ == "__main__":
    main()
