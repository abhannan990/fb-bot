"""Makes the YouTube live videos for the next football matches ahead of time, so they show on the football channel as
'Upcoming' (people set reminders; search finds them before kick-off). The stream later goes into that same video.

python -m football.schedule   -> every match the automatic pick would stream in the next FOOTBALL_SCHEDULE_HOURS (24)
"""
import os
import tempfile
import time

from bot.util import log
from football import pick, seo, thumb
from football.data import Match

HOURS = int(os.environ.get("FOOTBALL_SCHEDULE_HOURS", "24"))
MAX_NEW = int(os.environ.get("FOOTBALL_SCHEDULE_MAX", "2"))


def plan(now=None):
    """The matches we will stream in the next HOURS: never more than FOOTBALL_MAX at the same time,
    the most important first (same rule as the live pick)."""
    now = now or time.time()
    words = pick.words_from_env()
    cand = []
    for lg, ev, state, name, start in pick.matches(days_ahead=2):
        pr = pick._wanted(words, lg, name)
        st = pick.start_time(start)
        if pr is None or state != "pre" or not st or not (now < st <= now + HOURS * 3600):
            continue
        cand.append((pr, st, lg, ev, name, start))
    cand.sort(key=lambda c: (c[0], -pick.fame(c[4]), c[1]))      # bigger clubs win a tie, as in the live pick
    chosen = []
    for c in cand:
        clash = [x for x in chosen if abs(x[1] - c[1]) < 2 * 3600]
        if len(clash) < pick.MAX:
            chosen.append(c)
    chosen.sort(key=lambda c: c[1])
    return chosen


def main():
    from live import ytlive
    if not ytlive.enabled():
        log("YouTube keys for the football channel not set: nothing scheduled")
        return
    todo = plan()
    log(f"{len(todo)} football matches to schedule in the next {HOURS} hours")
    for pr, st, lg, ev, name, start in todo[:MAX_NEW]:
        try:
            m = Match(lg, ev)
            m.load()
            info = m.info
            title = seo.title(info)
            desc = seo.description(info, thumb.kickoff_utc(start))
            iso = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(st))
            bid, new = ytlive.schedule(title, desc, iso, ev, seo.tags(info))
            if bid and new:
                tp = os.path.join(tempfile.gettempdir(), f"fthumb-{ev}.jpg")
                ytlive.set_thumbnail(bid, thumb.make(info, tp))
                log(f"Scheduled: {name} at {iso}")
            elif bid:
                log(f"Already scheduled: {name}")
        except Exception as e:
            log(f"Could not schedule {name}: {e}")


if __name__ == "__main__":
    main()
