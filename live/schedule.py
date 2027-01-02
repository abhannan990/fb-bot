"""Schedules YouTube live videos ahead of time for the next matches, so they show on the channel as 'Upcoming'
(people can set a reminder and find them in search before the start). When the match starts, the stream goes
into that same video.

python -m live.schedule     -> every match the automatic check would stream in the next SCHEDULE_HOURS (24)
"""
import os
import tempfile
import time

from bot import players as PL
from bot.util import log
from live import auto, espn, thumb, ytlive

HOURS = int(os.environ.get("SCHEDULE_HOURS", "24"))
MAX_NEW = int(os.environ.get("SCHEDULE_MAX", "20"))
RETHUMB = os.environ.get("RETHUMB") == "1"     # also redo the thumbnail of videos already scheduled


def test_day_title(title, n):
    """'Australia vs New Zealand Live | AUS vs NZ 1st Test 2026 | Live Score & Commentary' -> ... 1st Test 2026 Day 2 ..."""
    parts = title.split(" | ")
    i = 1 if len(parts) > 1 else 0
    parts[i] = f"{parts[i]} Day {n}"
    t = " | ".join(parts)
    return t if len(t) <= 100 else " | ".join(parts[:2])[:100]


def main():
    if not ytlive.enabled():
        log("YouTube API keys not set: nothing scheduled")
        return
    from live.stream import live_text
    raw = os.environ.get("LIVE_TEAM", "").strip()
    words = None if raw.lower() in ("", "auto", "all") else [w.strip() for w in raw.split(",") if w.strip()]
    now = time.time()
    todo = []
    allm = espn.matches(extra=True, keep=lambda name, lname: words is not None or auto.priority(name, lname) is not None)
    log(f"ESPN lists {len(allm)} matches")
    for league, event, state, name, start in allm:
        lname = espn.LEAGUE_NAMES.get(league, "")
        log(f"  {state:4} {start:22} {name} [{lname[:40]}] priority={auto.priority(name, lname)}")
        if words:
            if not any(w.lower() in (name + " " + lname).lower() for w in words):
                continue
        elif auto.priority(name, lname) is None:
            continue
        st = espn.start_time(start)
        if not st or state not in ("pre", "in"):
            continue
        # a Test is five days: each day's play starts at about the same time as day 1
        day = next((d for d in range(5) if now < st + d * 86400 <= now + HOURS * 3600), None)
        if day is None or (state == "in" and day == 0):
            continue
        todo.append((st + day * 86400, league, event, name, start, day))
    todo.sort()
    if not words:   # only as many Upcoming videos at one time as can really go live (no empty scheduled videos)
        keep = []
        for item in sorted(todo, key=lambda x: (auto.priority(x[3], espn.LEAGUE_NAMES.get(x[1], "")), x[0])):
            if sum(1 for k in keep if abs(k[0] - item[0]) < 4 * 3600) < auto.MAX:
                keep.append(item)
            else:
                log(f"  skipped (already {auto.MAX} bigger matches at that time): {item[3]}")
        todo = sorted(keep)
    log(f"{len(todo)} matches to schedule in the next {HOURS} hours")
    for st, league, event, name, start, day in todo[:MAX_NEW]:
        try:
            info = espn.Match(league, event).load_info()
            if day and not auto.multi_day(info):
                continue
            title, desc = live_text(info)
            if auto.multi_day(info):     # Tests: one upcoming video per day (the first session goes into it)
                title = test_day_title(title, day + 1)
            iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(st))
            from live import seo
            bid, new = ytlive.schedule(title, desc, iso, event, seo.tags(info))
            if bid and not new:
                log(f"Already scheduled: {name}")
            if bid and (new or RETHUMB):
                PL.register_ids(info.get("roster_ids"))
                tp = os.path.join(tempfile.gettempdir(), f"thumb-{event}.jpg")
                ytlive.set_thumbnail(bid, thumb.for_match(league, event, info, tp, fetch=True))
                if new:
                    log(f"Scheduled: {name} at {iso}")
        except Exception as e:
            log(f"Could not schedule {name}: {e}")


if __name__ == "__main__":
    main()
