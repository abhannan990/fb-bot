"""Automatic start: is there a match to stream now (or within the next half hour)?

python -m live.auto  -> prints league, event, seconds to wait, name (or nothing) and writes them to $GITHUB_OUTPUT.
Only needs `requests`, so the check every 10 minutes is quick.
Goes on air LIVE_LEAD minutes (default 10) before the start. Multi-day matches (Tests, first-class) are skipped.
"""
import os
import time

from live import espn

LEAD = int(os.environ.get("LIVE_LEAD", "10"))          # minutes before the start
WINDOW = int(os.environ.get("LIVE_WINDOW", "40"))      # look this far ahead (the check runs every 10 minutes)
SKIP = ("test", "first-class", "first class", "4-day", "5-day", "four-day", "multi-day")


def pick(team_words):
    now = time.time()
    best = None
    for league, event, state, name, start in espn.matches():
        text = (name + " " + espn.LEAGUE_NAMES.get(league, "")).lower()   # team names or the tournament's name
        if not any(w.lower() in text for w in team_words):
            continue
        if state not in ("pre", "in"):
            continue
        st = espn.start_time(start)
        if state == "pre" and (not st or st - now > WINDOW * 60):
            continue
        try:
            info = espn.Match(league, event).load_info()
            fmt = (info.get("format") or "").lower() + " " + (info.get("description") or "").lower()
            if any(x in fmt for x in SKIP):
                print(f"skip (multi-day): {name}")
                continue
        except Exception:
            pass
        wait = 0 if state == "in" or not st else max(0, int(st - LEAD * 60 - now))
        cand = (wait, league, event, name)
        if best is None or cand < best:
            best = cand
    return best


def main():
    words = [w.strip() for w in os.environ.get("LIVE_TEAM", "Pakistan").split(",") if w.strip()]
    m = pick(words)
    out = os.environ.get("GITHUB_OUTPUT")
    if not m:
        print("No match to stream right now")
        return
    wait, league, event, name = m
    print(f"Stream: {name} (league {league}, event {event}), going on air in {wait // 60} min")
    if out:
        with open(out, "a") as f:
            f.write(f"go=1\nleague={league}\nevent={event}\nwait={wait}\n")


if __name__ == "__main__":
    main()
