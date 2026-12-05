"""Automatic start: is there a match to stream now (or within the next half hour)?

python -m live.auto  -> prints league, event, seconds to wait, name (or nothing) and writes them to $GITHUB_OUTPUT.
Only needs `requests`, so the check every 10 minutes is quick.
Picks every men's international between the top nations and the top T20 leagues by itself
(or only LIVE_TEAM's teams/tournaments when that variable is set).
Goes on air LIVE_LEAD minutes (default 10) before the start. Multi-day matches (Tests, first-class) are skipped.
"""
import os
import time

from live import espn

LEAD = int(os.environ.get("LIVE_LEAD", "10"))          # minutes before the start
WINDOW = int(os.environ.get("LIVE_WINDOW", "40"))      # look this far ahead (the check runs every 10 minutes)
SKIP = ("test", "first-class", "first class", "4-day", "5-day", "four-day", "multi-day")

# What goes on air by itself (no list needed): every men's international between the top cricket nations,
# and the top T20 leagues. Lower number = more important when two matches clash.
NATIONS = ["Pakistan", "India", "Australia", "England", "South Africa", "New Zealand", "Sri Lanka",
           "Bangladesh", "Afghanistan", "West Indies", "Ireland", "Zimbabwe"]
LEAGUES = [("Pakistan Super League", 2), ("Indian Premier League", 2), ("International League T20", 3),
           ("ILT20", 3), ("Big Bash League", 3), ("SA20", 3), ("Caribbean Premier League", 3),
           ("The Hundred", 3), ("Major League Cricket", 3), ("Bangladesh Premier League", 3),
           ("Lanka Premier League", 3)]
NOT_SENIOR = ("under-19", "under 19", "u19", "u-19", "women", " a ", " a)", "xi", "emerging", "academy", "legends")


def priority(name, league_name):
    """0 Pakistan international, 1 other international, 2 PSL/IPL, 3 other top leagues, None = not ours."""
    text = f" {name} {league_name} ".lower()
    if any(x in text for x in NOT_SENIOR):
        return None
    sides = [x.strip() for x in name.replace(" vs ", " v ").split(" v ")]
    if len(sides) == 2 and all(any(sd.lower() == n.lower() for n in NATIONS) for sd in sides):
        return 0 if any(sd.lower() == "pakistan" for sd in sides) else 1
    for lg, pr in LEAGUES:
        if lg.lower() in league_name.lower():
            return pr
    return None


def pick(team_words=None):
    """team_words: only matches naming one of these (teams or tournaments). None = automatic choice."""
    now = time.time()
    best = None
    for league, event, state, name, start in espn.matches():
        lname = espn.LEAGUE_NAMES.get(league, "")
        if team_words:
            text = (name + " " + lname).lower()
            if not any(w.lower() in text for w in team_words):
                continue
            prio = 0
        else:
            prio = priority(name, lname)
            if prio is None:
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
        cand = (prio, wait, league, event, name)
        if best is None or cand < best:
            best = cand
    return best[1:] if best else None


def main():
    raw = os.environ.get("LIVE_TEAM", "").strip()
    words = None if raw.lower() in ("", "auto", "all") else [w.strip() for w in raw.split(",") if w.strip()]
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
