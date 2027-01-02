"""Automatic start: is there a match to stream now (or within the next half hour)?

python -m live.auto                 -> picks up to LIVE_MAX matches (default 10) and writes them to $GITHUB_OUTPUT
                                       as a JSON list, so two matches that overlap get two streams.
python -m live.auto --one LEAGUE EVENT -> checks one match again right before its stream starts (wait, go).
Only needs `requests`, so the check every 10 minutes is quick.
Picks every men's international between the top nations and the top T20 leagues by itself
(or only LIVE_TEAM's teams/tournaments when that variable is set).
Goes on air LIVE_LEAD minutes (default 10) before the start.
Tests and other multi-day matches go on air session by session: only while play is on (not at stumps, lunch,
tea, rain or bad light). The stream ends at each break and a new live video starts when play resumes.
"""
import json
import sys
import os
import time

from live import espn

LEAD = int(os.environ.get("LIVE_LEAD", "10"))          # minutes before the start
WINDOW = int(os.environ.get("LIVE_WINDOW", "40"))      # look this far ahead (the check runs every 10 minutes)
MAX = int(os.environ.get("LIVE_MAX", "2"))            # streams at the same time (few big matches beat many small ones)
MULTI_DAY = ("test", "first-class", "first class", "4-day", "5-day", "four-day", "multi-day")
BREAK = ("stumps", "lunch", "tea", "dinner", "innings break", "rain", "bad light", "delay", "interrupted",
         "wet outfield", "abandoned", "no play", "end of day")


def multi_day(info):
    fmt = (info.get("format") or "").lower() + " " + (info.get("description") or "").lower()
    return any(x in fmt for x in MULTI_DAY)


DAY_OVER = ("stumps", "close of play", "end of day", "day over", "abandoned", "no play")


def day_over(info):
    """Stumps or no more play today (not lunch, tea or a short rain delay)."""
    st = info.get("status") or {}
    text = " ".join(str(st.get(k) or "") for k in ("detail", "shortDetail", "description", "name")).lower()
    return any(x in text for x in DAY_OVER)


def on_break(info):
    st = info.get("status") or {}
    text = " ".join(str(st.get(k) or "") for k in ("detail", "shortDetail", "description", "name")).lower()
    return any(x in text for x in BREAK)

# What goes on air by itself (no list needed): every men's international between the top cricket nations,
# and the top T20 leagues. Lower number = more important when two matches clash.
NATIONS = ["Pakistan", "India", "Australia", "England", "South Africa", "New Zealand", "Sri Lanka",
           "Bangladesh", "Afghanistan", "West Indies", "Ireland", "Zimbabwe"]
LEAGUES = [("Pakistan Super League", 2), ("Indian Premier League", 2), ("International League T20", 3),
           ("ILT20", 3), ("Big Bash League", 3), ("SA20", 3)]
# 12 Dec 2026 views check: lives without Pakistan/India (except ILT20/BBL) got 0-20 views, so other
# internationals only go on air when both sides are big draws, and never as Tests.
BIG = ["Australia", "England"]
U19 = ("under-19", "under 19", "u19", "u-19")
U19_TEAMS = [t.strip() for t in os.environ.get("LIVE_U19_TEAMS", "").split(",") if t.strip()]   # off: 0-60 views
WOMEN = os.environ.get("LIVE_WOMEN", "0") == "1"   # Pakistan / India women's internationals (off: few views)
NOT_SENIOR = ("under-19", "under 19", "u19", "u-19", "women", " a ", " a)", "xi", "emerging", "academy", "legends")


def priority(name, league_name):
    """0 Pakistan or India international, 1 other international (and Pakistan/India women), 2 PSL/IPL, 3 other top leagues, 4 Pakistan/India U19,
    None = not ours."""
    text = f" {name} {league_name} ".lower()
    if U19_TEAMS and any(x in text for x in U19) and "women" not in text:
        sides = [x.strip().lower() for x in name.replace(" vs ", " v ").split(" v ")]
        if any(sd.split()[0:1] and any(sd.startswith(t.lower()) for t in U19_TEAMS) for sd in sides):
            return 4                                  # Pakistan / India under-19s: on air, lowest priority
    sides = [x.strip() for x in name.replace(" vs ", " v ").split(" v ")]
    if WOMEN and "women" in text and not any(x in text for x in NOT_SENIOR if x != "women"):
        # women's internationals: only when Pakistan or India play (big Hindi/Urdu audience)
        clean = [sd.lower().replace("women", "").strip() for sd in sides]
        if len(clean) == 2 and all(any(c == n.lower() for n in NATIONS) for c in clean) and \
                any(c in ("pakistan", "india") for c in clean):
            return 1
    if any(x in text for x in NOT_SENIOR):
        return None
    if len(sides) == 2 and all(any(sd.lower() == n.lower() for n in NATIONS) for sd in sides):
        if any(sd.lower() in ("pakistan", "india") for sd in sides):
            return 0
        if os.environ.get("LIVE_ALL_NATIONS") == "1":
            return 1
        big = all(any(sd.lower() == b.lower() for b in BIG) for sd in sides) or \
            (any(sd.lower() in ("australia", "england") for sd in sides) and not any(x in text for x in MULTI_DAY + ("test",)))
        return 1 if big else None
    for lg, pr in LEAGUES:
        if lg.lower() in league_name.lower():
            return pr
    return None


def check(league, event, state, start, now):
    """Seconds to wait before going on air, or None when this match should not be on air now."""
    st = espn.start_time(start)
    if state == "pre":
        if not st or st - now > WINDOW * 60:
            return None
    elif state != "in":
        return None
    try:
        info = espn.Match(league, event).load_info()
        state = (info.get("status") or {}).get("state") or state
        if state == "post":
            return None
        if multi_day(info):
            # Tests: one live video per session, only while the ball is being bowled
            if state != "in" or on_break(info):
                return None
            return 0
    except Exception:
        pass
    return 0 if state == "in" or not st else max(0, int(st - LEAD * 60 - now))


def pick(team_words=None, limit=None):
    """team_words: only matches naming one of these (teams or tournaments). None = automatic choice.
    Returns up to `limit` (wait, league, event, name), most important first."""
    now = time.time()
    found = []
    keep = (lambda n, ln: True) if team_words else (lambda n, ln: priority(n, ln) is not None)
    for league, event, state, name, start in espn.matches(extra=True, keep=keep):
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
        wait = check(league, event, state, start, now)
        if wait is None:
            continue
        found.append((prio, wait, league, event, name))
    found.sort()
    return [c[1:] for c in found[:limit or MAX]]


def one(league, event):
    for lg, ev, state, name, start in espn.matches() + espn.league_events(league):
        if str(lg) == str(league) and str(ev) == str(event):
            return check(lg, ev, state, start, time.time()), name
    return None, ""


def main():
    out = os.environ.get("GITHUB_OUTPUT")
    if len(sys.argv) == 4 and sys.argv[1] == "--one":
        wait, name = one(sys.argv[2], sys.argv[3])
        if wait is None:
            print(f"Not on air now: {name or sys.argv[3]} (finished, at a break, or already over)")
            from live import ytlive            # a video left open by a hand-over that never came: close it
            ytlive.end_active(sys.argv[3])
            return
        print(f"Stream: {name}, going on air in {wait // 60} min")
        if out:
            with open(out, "a") as f:
                f.write(f"go=1\nwait={wait}\n")
        return
    raw = os.environ.get("LIVE_TEAM", "").strip()
    words = None if raw.lower() in ("", "auto", "all") else [w.strip() for w in raw.split(",") if w.strip()]
    ms = pick(words)
    if not ms:
        print("No match to stream right now")
        return
    for wait, league, event, name in ms:
        print(f"Stream: {name} (league {league}, event {event}), going on air in {wait // 60} min")
    if out:
        todo = [{"league": str(lg), "event": str(ev), "name": n} for _, lg, ev, n in ms]
        with open(out, "a") as f:
            f.write(f"go=1\nmatches={json.dumps(todo)}\n")


if __name__ == "__main__":
    main()
