"""Free live cricket data from ESPN's public feed (no key needed).

- matches(): every current match (live, upcoming, just finished)
- Match(league, event): match info + every ball so far, then only the new balls on each poll
"""
import hashlib
import json
import os
import time

import requests

UA = {"User-Agent": "Mozilla/5.0 (AlfhaLive/1.0)"}
HEADER = "https://site.api.espn.com/apis/v2/scoreboard/header"
SUMMARY = "https://site.api.espn.com/apis/site/v2/sports/cricket/{league}/summary"
PBP = "https://site.web.api.espn.com/apis/site/v2/sports/cricket/{league}/playbyplay"


def _get(url, **params):
    fx = os.environ.get("ESPN_FIXTURE")   # folder: answers are saved there, and read back when offline (tests)
    path = None
    if fx:
        key = hashlib.md5((url + json.dumps(params, sort_keys=True, default=str)).encode()).hexdigest()
        path = os.path.join(fx, key + ".json")
        if os.environ.get("ESPN_OFFLINE") and os.path.exists(path):
            with open(path) as f:
                return json.load(f)
    for i in range(3):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=20)
            r.raise_for_status()
            j = r.json()
            if path:
                os.makedirs(fx, exist_ok=True)
                with open(path, "w") as f:
                    json.dump(j, f)
            return j
        except Exception:
            if i == 2:
                raise
            time.sleep(2 + 3 * i)


LEAGUE_NAMES = {}   # league id -> tournament name, filled by matches()


def matches(extra=False, keep=None):
    """[(league_id, event_id, state, name, start_iso)] for all current cricket matches. state: pre / in / post."""
    out, seen = [], set()
    pages = [{}]
    if extra:   # the plain header leaves out some matches of the next days (e.g. a Test tomorrow): ask per day too
        import datetime as _dt
        today = _dt.datetime.now(_dt.timezone.utc).date()
        pages += [{"dates": f"{today + _dt.timedelta(days=k):%Y%m%d}"} for k in range(3)]
    for i, extra_params in enumerate(pages):
        try:
            j = _get(HEADER, sport="cricket", **extra_params)
        except Exception:
            if i == 0:
                raise
            continue
        for sp in j.get("sports", []):
            for lg in sp.get("leagues", []):
                LEAGUE_NAMES[lg.get("id")] = " ".join(x for x in (lg.get("name"), lg.get("abbreviation"), lg.get("shortName")) if x)
                for ev in lg.get("events", []):
                    if str(ev.get("id")) in seen:
                        continue
                    seen.add(str(ev.get("id")))
                    out.append((lg.get("id"), ev.get("id"), ev.get("status"), ev.get("name") or ev.get("shortName", ""),
                                ev.get("date", "")))
    if extra:   # each tournament's own fixture list too: the header can miss a match later today or tomorrow
        seen = {str(m[1]) for m in out}
        for lg in sorted({str(m[0]) for m in out if m[0] and (keep is None or keep(m[3], LEAGUE_NAMES.get(m[0], "")))}):
            for m in league_events(lg):
                if m[1] not in seen and m[1] != "None":
                    seen.add(m[1])
                    out.append(m)
    return out


SCOREBOARD = "https://site.api.espn.com/apis/site/v2/sports/cricket/{league}/scoreboard"


def league_events(league, days=2):
    """[(league, event, state, name, start)] from one tournament's own fixture list, today and the next days.
    The all-sports header sometimes leaves out a match that is on later today or tomorrow."""
    import datetime as _dt
    today = _dt.datetime.now(_dt.timezone.utc).date()
    out, seen = [], set()
    for k in range(days + 1):           # one day per call: ESPN refuses a date range for cricket
        try:
            j = _get(SCOREBOARD.format(league=league), dates=f"{today + _dt.timedelta(days=k):%Y%m%d}")
        except Exception:
            continue
        for ev in j.get("events") or []:
            if str(ev.get("id")) in seen:
                continue
            seen.add(str(ev.get("id")))
            st = ((ev.get("status") or {}).get("type") or {}).get("state") or ""
            out.append((str(league), str(ev.get("id")), st, ev.get("name") or ev.get("shortName") or "", ev.get("date", "")))
    return out


def find(team_words=("Pakistan",), finished=False):
    """First match whose name has one of the words (e.g. 'Pakistan', 'Lahore Qalandars').
    Live matches first; finished=True picks a finished one (for replay tests)."""
    found = [m for m in matches() if any(w.lower() in m[3].lower() for w in team_words)]
    order = {"post": 0, "in": 1} if finished else {"in": 0, "pre": 1, "post": 2}
    found = [m for m in found if m[2] in order]
    found.sort(key=lambda m: order[m[2]])
    return found[0] if found else None


def start_time(iso):
    """ESPN time like 2026-12-03T04:30Z -> unix seconds (or None)."""
    import datetime as dt
    try:
        return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


class Match:
    def __init__(self, league, event):
        self.league, self.event = str(league), str(event)
        self.info = {}
        self.balls = []          # every ball item so far, oldest first
        self._seen = set()
        self._page_count = 1

    # ---- match header ----
    def load_info(self):
        j = _get(SUMMARY.format(league=self.league), event=self.event)
        h = j["header"]
        comp = h["competitions"][0]
        teams = []
        for c in comp["competitors"]:
            t = c["team"]
            logo = next((l.get("href") for l in t.get("logos") or [] if l.get("href")), "") or t.get("logo", "")
            teams.append({"id": t["id"], "name": t.get("displayName") or t.get("name"), "logo": logo,
                          "color": t.get("color", ""),
                          "abbr": t.get("abbreviation", ""), "location": t.get("location", ""),
                          "score": c.get("score", ""), "home": c.get("homeAway") == "home"})
        venue = ((j.get("gameInfo") or {}).get("venue") or {}).get("shortName", "")
        self.info = {"title": h.get("name", ""), "short": h.get("shortName", ""),
                     "description": h.get("description", ""), "format": comp.get("class", {}).get("eventType", ""),
                     "limited": comp.get("limitedOvers", True), "teams": teams, "venue": venue,
                     "status": comp.get("status", {}).get("type", {}), "start": comp.get("date", ""),
                     "league": (h.get("league") or {}).get("name", ""),
                     "league_logo": next((l.get("href") for l in (h.get("league") or {}).get("logos") or [] if l.get("href")), ""),
                     "rosters": {(r.get("team") or {}).get("displayName", ""): [
                         ((p.get("athlete") or {}).get("displayName") or "") for p in r.get("roster") or []]
                         for r in j.get("rosters") or []},
                     "roster_ids": {(p.get("athlete") or {}).get("displayName", ""): (p.get("athlete") or {}).get("id")
                                    for r in j.get("rosters") or [] for p in r.get("roster") or []}}
        return self.info

    # ---- balls ----
    def _page(self, n):
        j = _get(PBP.format(league=self.league), event=self.event, page=n)
        c = j.get("commentary", {})
        self._page_count = max(1, c.get("pageCount") or 1)
        return c.get("items", [])

    def _add(self, items):
        new = []
        for it in items:
            key = it.get("id") or it.get("sequence")
            if key in self._seen:
                continue
            self._seen.add(key)
            new.append(it)
        new.sort(key=lambda it: it.get("sequence", 0))
        self.balls += new
        self.balls.sort(key=lambda it: it.get("sequence", 0))
        return new

    def load_all(self, max_pages=80):
        """Every ball so far (for the run worm and figures). About one request per 25 balls."""
        first = self._page(1)
        self._add(first)
        for n in range(2, min(self._page_count, max_pages) + 1):
            self._add(self._page(n))
        return self.balls

    def poll(self):
        """Only the balls bowled since the last call."""
        last = self._page(self._page_count)
        new = self._add(last)
        if len(last) >= 25:  # page filled up: a new page may have started
            more = self._page(self._page_count)
            new += self._add(more)
        return new
