"""Which football matches go on air: top competitions and big clubs only, the most important first.

python -m football.pick                -> up to FOOTBALL_MAX matches (default 1) for the next stream job ($GITHUB_OUTPUT)
python -m football.pick --one LEAGUE EVENT -> checks one match again right before its stream starts

Every match of the top leagues and European cups (YouTube allows several live streams at once). The domestic cups
and the Club World Cup: only when a big club plays. When more matches than FOOTBALL_MAX overlap, the most
important go on air (competition first, then big clubs).
FOOTBALL_TEAMS (comma separated words) narrows it to those teams / competitions.
"""
import datetime as dt
import json
import os
import sys
import time

from live.espn import _get

BASE = "https://site.api.espn.com/apis/site/v2/sports/soccer/{}/"
# league -> (name, weight, every match?)   lower weight = more important
LEAGUES = {
    "uefa.champions": ("UEFA Champions League", 0, True),
    "eng.1": ("Premier League", 1, True),
    "esp.1": ("La Liga", 2, True),
    "ita.1": ("Serie A", 3, True),
    "ger.1": ("Bundesliga", 3, True),
    "ksa.1": ("Saudi Pro League", 3, True),
    "fra.1": ("Ligue 1", 4, True),
    "uefa.europa": ("UEFA Europa League", 4, True),
    "eng.fa": ("FA Cup", 3, False),
    "eng.league_cup": ("Carabao Cup", 4, False),
    "esp.copa_del_rey": ("Copa del Rey", 4, False),
    "esp.super_cup": ("Spanish Super Cup", 2, False),
    "fifa.world": ("FIFA World Cup", 0, True),
    "fifa.cwc": ("FIFA Club World Cup", 1, False),
}
BIG = ["Real Madrid", "Barcelona", "Atlético Madrid", "Atletico Madrid", "Manchester City", "Manchester United",
       "Liverpool", "Arsenal", "Chelsea", "Tottenham", "Newcastle", "Bayern", "Dortmund", "Paris Saint-Germain",
       "Juventus", "Inter Milan", "Internazionale", "AC Milan", "Napoli", "Al Nassr", "Al-Nassr", "Al Hilal",
       "Al-Hilal", "Al Ittihad", "Al-Ittihad", "Inter Miami"]
LEAD = int(os.environ.get("FOOTBALL_LEAD", "10"))     # on air this many minutes before kick-off
WINDOW = int(os.environ.get("FOOTBALL_WINDOW", "40"))
MAX = int(os.environ.get("FOOTBALL_MAX", "1"))


# How big a club is worldwide (more = bigger). Breaks ties, so with one stream at a time the most watched game wins.
FAME = {"Real Madrid": 10, "Barcelona": 10, "Manchester City": 9, "Manchester United": 9, "Liverpool": 9,
        "Bayern": 9, "Arsenal": 8, "Chelsea": 8, "Paris Saint-Germain": 8, "Juventus": 7, "Internazionale": 7,
        "Inter Milan": 7, "AC Milan": 7, "Atlético Madrid": 6, "Atletico Madrid": 6, "Borussia Dortmund": 6,
        "Tottenham": 6, "Al Nassr": 6, "Al-Nassr": 6, "Inter Miami": 6, "Napoli": 5, "Newcastle": 5, "Al Hilal": 5,
        "Al-Hilal": 5, "Al Ittihad": 4, "Al-Ittihad": 4, "Benfica": 4, "FC Porto": 4, "Ajax": 4, "AS Roma": 4,
        "Bayer Leverkusen": 4, "Aston Villa": 3, "Sevilla": 3, "Atalanta": 3, "Lazio": 3, "Marseille": 3, "Lyon": 3,
        "Galatasaray": 3, "Fenerbahce": 3, "PSV": 3, "Celtic": 3, "Sporting": 3, "Real Betis": 2, "Villarreal": 2,
        "Shakhtar": 2, "Como": 1, "Club Brugge": 2, "RB Leipzig": 2, "Feyenoord": 2, "Monaco": 2}


def fame(name):
    n = name.lower()
    return sum(v for k, v in FAME.items() if k.lower() in n)


def big_count(name):
    n = name.lower()
    return sum(1 for b in dict.fromkeys(BIG) if b.lower() in n)


def priority(league, name):
    """Smaller = more important; None = not one of ours."""
    if league not in LEAGUES:
        return None
    _, w, every = LEAGUES[league]
    b = big_count(name)
    if not every and b == 0:
        return None
    return w * 2 - 2 * b


def start_time(iso):
    try:
        return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


def matches(days_back=0, days_ahead=1, leagues=None):
    """[(league, event, state, name, start iso)] for our competitions."""
    today = dt.datetime.now(dt.timezone.utc).date()
    days = [f"{today + dt.timedelta(days=d):%Y%m%d}" for d in range(-days_back, days_ahead + 1)]
    out, seen = [], set()
    for lg in leagues or LEAGUES:
        evs = []
        for day in days:            # one date per call: ESPN answers a date range with 400
            try:
                evs += _get(BASE.format(lg) + "scoreboard", dates=day).get("events") or []
            except Exception:
                continue
        for ev in evs:
            if (lg, str(ev.get("id"))) in seen:
                continue
            seen.add((lg, str(ev.get("id"))))
            st = ((ev.get("status") or {}).get("type") or {}).get("state") or ""
            out.append((lg, str(ev.get("id")), st, ev.get("name") or ev.get("shortName") or "", ev.get("date", "")))
    return out


def _wanted(words, lg, name):
    if words:
        text = f"{name} {LEAGUES.get(lg, ('',))[0]}".lower()
        return 0 if any(w.lower() in text for w in words) else None
    return priority(lg, name)


def check(state, start, now):
    st = start_time(start)
    if state == "pre":
        if not st or st - now > WINDOW * 60:
            return None
        return max(0, int(st - LEAD * 60 - now))
    return 0 if state == "in" else None


def pick(words=None, limit=None):
    now = time.time()
    found = []
    for lg, ev, state, name, start in matches():
        pr = _wanted(words, lg, name)
        if pr is None:
            continue
        wait = check(state, start, now)
        if wait is None:
            continue
        found.append((0 if state == "in" else 1, pr, -fame(name), wait, lg, ev, name))
    found.sort()                # a match already on keeps its place, so a new kick-off never adds a second stream;
    return [f[3:] for f in found[:limit or MAX]]    # on equal rank the bigger clubs win


def one(league, event):
    for lg, ev, state, name, start in matches(leagues=[league]):
        if ev == str(event):
            return check(state, start, time.time()), name
    return None, ""


def words_from_env():
    raw = os.environ.get("FOOTBALL_TEAMS", "").strip()
    return None if raw.lower() in ("", "auto", "all") else [w.strip() for w in raw.split(",") if w.strip()]


def main():
    out = os.environ.get("GITHUB_OUTPUT")
    if len(sys.argv) == 4 and sys.argv[1] == "--one":
        wait, name = one(sys.argv[2], sys.argv[3])
        if wait is None:
            print(f"Not on air now: {name or sys.argv[3]}")
            return
        print(f"Stream: {name}, on air in {wait // 60} min")
        if out:
            with open(out, "a") as f:
                f.write(f"go=1\nwait={wait}\n")
        return
    ms = pick(words_from_env())
    if not ms:
        print("No football match to stream right now")
        return
    for wait, lg, ev, name in ms:
        print(f"Stream: {name} ({lg} {ev}), on air in {wait // 60} min")
    if out:
        todo = [{"league": lg, "event": ev, "name": n} for _, lg, ev, n in ms]
        with open(out, "a") as f:
            f.write(f"go=1\nmatches={json.dumps(todo)}\n")


if __name__ == "__main__":
    main()
