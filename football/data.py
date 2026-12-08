"""Free football match data from ESPN's public feed (no key): teams, line-ups, live clock, every match event with
its spot on the pitch, and team stats. Only facts are used (type, minute, team, player, position on the pitch);
ESPN's own commentary text is never shown or read out."""
import re
import time

from live.espn import _get

BASE = "https://site.api.espn.com/apis/site/v2/sports/soccer/{}/"

# play type (lower case) -> our kind
KINDS = [
    ("own goal", "own_goal"), ("penalty - scored", "penalty_goal"), ("penalty - missed", "penalty_miss"),
    ("penalty - saved", "penalty_miss"), ("goal", "goal"), ("shot on target", "save"), ("shot off target", "chance"),
    ("shot blocked", "blocked"), ("hit woodwork", "post"), ("woodwork", "post"), ("corner", "corner"),
    ("red card", "red"), ("second yellow", "red"), ("yellow card", "yellow"), ("substitution", "sub"),
    ("offside", "offside"), ("foul", "foul"), ("penalty", "penalty_won"), ("var", "var"), ("kickoff", "kickoff"),
    ("hand ball", "foul"),
]
NO_TYPE = [  # entries without a play type: classified by a few words only
    ("first half ends", "half_time"), ("second half begins", "second_half"), ("second half ends", "end_regular"),
    ("match ends", "full_time"), ("added time", "added_time"), ("var", "var"), ("delay", "delay"),
    ("extra time", "extra_time"), ("penalty shootout", "shootout"),
]
SCORE_RE = re.compile(r"([^.!,]+?) (\d+), ([^.!,]+?) (\d+)")


def _hex(c, default):
    c = (c or "").strip("#")
    try:
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    except Exception:
        return default


def _depth(pos):
    p = (pos or "").upper()
    base = p.split("-")[0]
    table = {"G": 0, "GK": 0, "LB": 1, "RB": 1, "CD": 1, "CB": 1, "D": 1, "SW": 0.8, "LWB": 1.6, "RWB": 1.6,
             "WB": 1.6, "DM": 2, "CDM": 2, "CM": 2.5, "LM": 2.5, "RM": 2.5, "M": 2.5, "AM": 3, "CAM": 3,
             "LW": 3.5, "RW": 3.5, "CF": 3.8, "SS": 3.8, "F": 4, "ST": 4, "FW": 4}
    return table.get(base, 2.5)


def _side(pos):
    """-2 wide left, -1 left of centre, 0 centre, 1 right of centre, 2 wide right."""
    p = (pos or "").upper()
    if p.endswith("-L"):
        return -1
    if p.endswith("-R"):
        return 1
    if p[:1] == "L" and len(p) > 1:
        return -2
    if p[:1] == "R" and len(p) > 1:
        return 2
    return 0


def shape(starters, formation):
    """Starters -> [(player dict, depth 0..1, width -1..1)] in the team's formation (own goal at depth 0)."""
    try:
        lines = [int(x) for x in (formation or "").split("-") if x.strip()]
    except ValueError:
        lines = []
    gk = [p for p in starters if _depth(p["pos"]) == 0][:1]
    rest = [p for p in starters if p not in gk]
    if sum(lines) != len(rest):
        lines = [4, 3, 3] if len(rest) == 10 else [len(rest)]
    rest.sort(key=lambda p: (_depth(p["pos"]), _side(p["pos"])))
    out = [(p, 0.04, 0.0) for p in gk]
    i = 0
    n = len(lines)
    for li, k in enumerate(lines):
        row = sorted(rest[i:i + k], key=lambda p: (_side(p["pos"]), p.get("place", 0)))
        i += k
        d = 0.2 + 0.72 * (li / max(1, n - 1)) if n > 1 else 0.5
        for j, p in enumerate(row):
            spread = {1: 0, 2: 0.36, 3: 0.56, 4: 0.76}.get(k, 0.86)
            w = 0.0 if k == 1 else -spread + 2 * spread * j / (k - 1)
            out.append((p, d, w))
    return out


class Match:
    def __init__(self, league, event):
        self.league, self.event = str(league), str(event)
        self.info = {}
        self.events = []          # every event so far, oldest first
        self.raw = None
        self._seen = set()
        self.polled = 0.0

    # ---------- loading ----------
    def load(self):
        j = _get(BASE.format(self.league) + "summary", event=self.event)
        self.raw = j
        self.polled = time.time()
        self.info = self._info(j)
        return j

    def _info(self, j):
        h = j.get("header") or {}
        comp = (h.get("competitions") or [{}])[0]
        teams = []
        for c in sorted(comp.get("competitors") or [], key=lambda c: c.get("homeAway") != "home"):
            t = c.get("team") or {}
            logos = [l.get("href") for l in t.get("logos") or [] if "dark" not in (l.get("rel") or [])]
            teams.append({"id": str(t.get("id")), "name": t.get("displayName") or t.get("name") or "",
                          "short": t.get("shortDisplayName") or t.get("displayName") or "",
                          "abbr": t.get("abbreviation") or (t.get("displayName") or "")[:3].upper(),
                          "color": _hex(t.get("color"), (200, 30, 40)), "alt": _hex(t.get("alternateColor"), (255, 255, 255)),
                          "logo": logos[0] if logos else None, "score": int(c.get("score") or 0),
                          "side": c.get("homeAway") or "home", "form": c.get("form") or ""})
        st = comp.get("status") or {}
        stype = st.get("type") or {}
        lineups = {}
        for r in j.get("rosters") or []:
            side = r.get("homeAway")
            players = []
            for x in r.get("roster") or []:
                a = x.get("athlete") or {}
                players.append({"name": a.get("displayName") or "", "short": a.get("shortName") or a.get("displayName") or "",
                                "last": a.get("lastName") or (a.get("displayName") or "").split(" ")[-1],
                                "id": str(a.get("id") or ""), "no": x.get("jersey") or "",
                                "pos": (x.get("position") or {}).get("abbreviation") or "",
                                "place": int(x.get("formationPlace") or 0), "starter": bool(x.get("starter")),
                                "in": bool(x.get("subbedIn")), "out": bool(x.get("subbedOut"))})
            uni = _hex((r.get("uniform") or {}).get("color"), None)
            lineups[side] = {"formation": r.get("formation") or "", "players": players, "kit": uni}
        stats = {}
        for t in (j.get("boxscore") or {}).get("teams") or []:
            side = t.get("homeAway") or ("home" if not stats else "away")
            stats[side] = {s.get("name"): s.get("displayValue") for s in t.get("statistics") or []}
        gi = j.get("gameInfo") or {}
        v = gi.get("venue") or {}
        league = (h.get("league") or {})
        lname = league.get("abbreviation") or league.get("shortName") or league.get("name") or ""
        if lname.lower() in ("eng.1", "english premier league"):
            lname = "Premier League"
        return {"teams": teams, "league": lname, "league_full": league.get("name") or lname, "league_slug": self.league,
                "venue": v.get("fullName") or "", "city": ((v.get("address") or {}).get("city") or ""),
                "date": comp.get("date") or "", "state": stype.get("state") or "", "detail": stype.get("detail") or "",
                "status": stype.get("description") or "", "clock": float(st.get("clock") or 0),
                "clock_text": st.get("displayClock") or "", "period": int(st.get("period") or 0),
                "lineups": lineups, "stats": stats, "title": " vs ".join(t["name"] for t in teams),
                "season": (h.get("season") or {}).get("name") or "",
                "standings": _standings(j, [t["name"] for t in teams]), "table": _table(j),
                "last5": _last5(j, comp.get("date") or "")}

    def poll(self):
        """Loads again; returns only the new events."""
        j = self.load()
        new = []
        for ev in parse_events(j, self.info):
            if ev["key"] in self._seen:
                continue
            self._seen.add(ev["key"])
            self.events.append(ev)
            new.append(ev)
        return new


def _standings(j, names):
    out = {}
    try:
        for g in (j.get("standings") or {}).get("groups") or []:
            for i, e in enumerate((g.get("standings") or {}).get("entries") or []):
                if e.get("team") in names:
                    st = {s.get("name") or s.get("abbreviation"): s.get("displayValue") for s in e.get("stats") or []}
                    out[e["team"]] = {"pos": st.get("rank") or str(i + 1), "pts": st.get("points"),
                                      "played": st.get("gamesPlayed")}
    except Exception:
        pass
    return out


def _last5(j, before):
    """{team: [(W/D/L, opponent, score, 'vs' or '@')]}, oldest first, only games before this match."""
    out = {}
    for blk in j.get("lastFiveGames") or []:
        name = (blk.get("team") or {}).get("displayName")
        rows = []
        for e in blk.get("events") or []:
            if before and (e.get("gameDate") or "") >= before:
                continue
            rows.append((e.get("gameResult") or "", (e.get("opponent") or {}).get("displayName") or "",
                         e.get("score") or "", e.get("atVs") or ""))
        rows.sort(key=lambda r: 0)
        if name:
            out[name] = rows[-5:]
    return out


def _table(j):
    """The full league table (first group): [{pos, team, id, p, w, d, l, gd, pts}]."""
    out = []
    try:
        g = ((j.get("standings") or {}).get("groups") or [])[0]
        for i, e in enumerate((g.get("standings") or {}).get("entries") or []):
            st = {s.get("name"): s.get("displayValue") for s in e.get("stats") or []}
            out.append({"pos": int(st.get("rank") or i + 1), "team": e.get("team"), "id": str(e.get("id") or ""),
                        "p": st.get("gamesPlayed"), "w": st.get("wins"), "d": st.get("ties"), "l": st.get("losses"),
                        "gd": st.get("pointDifferential"), "pts": st.get("points")})
    except Exception:
        pass
    return out


def _minute(disp):
    m = re.match(r"(\d+)'(?:\+(\d+)')?", disp or "")
    return (int(m.group(1)) + (int(m.group(2)) if m.group(2) else 0)) if m else None


def parse_events(j, info):
    """ESPN commentary -> our events, oldest first (one per play: the 'wins a free kick' twin of a foul is dropped)."""
    teams = info.get("teams") or []
    side_of = {t["name"]: t["side"] for t in teams}
    out, plays, sigs = [], set(), set()
    for c in j.get("commentary") or []:
        p = c.get("play") or {}
        typ = ((p.get("type") or {}).get("text") or "").lower()
        text = c.get("text") or ""
        if p.get("id"):
            if p["id"] in plays:
                continue
            plays.add(p["id"])
        kind = None
        if typ:
            kind = next((k for w, k in KINDS if w in typ), "other")
            if kind == "goal" and "own" in text.lower()[:60]:
                kind = "own_goal"
        else:
            low = text.lower()
            kind = next((k for w, k in NO_TYPE if w in low), None)
        if not kind:
            if not text.strip():
                continue
            kind = "info"             # every other line of the feed's commentary (read out too)
        team = (p.get("team") or {}).get("displayName") or ""
        names = [((x.get("athlete") or {}).get("displayName") or "") for x in p.get("participants") or []]
        disp = (c.get("time") or {}).get("displayValue") or (p.get("clock") or {}).get("displayValue") or ""
        ev = {"key": f"{c.get('sequence')}-{p.get('id') or kind}", "seq": c.get("sequence"), "kind": kind,
              "minute": disp, "min": _minute(disp), "period": (p.get("period") or {}).get("number"),
              "team": team, "side": side_of.get(team), "player": names[0] if names else "",
              "player2": names[1] if len(names) > 1 else "",
              "x": p.get("fieldPositionX"), "y": p.get("fieldPositionY"),
              "x2": p.get("fieldPosition2X"), "y2": p.get("fieldPosition2Y"), "detail": "", "text": text}
        am = re.search(r"announced (\d+) minutes? of added time", text)
        if am:
            ev["added"] = int(am.group(1))
        if "header" in typ:
            ev["detail"] = "header"
        if kind in ("goal", "own_goal", "penalty_goal", "half_time", "full_time", "end_regular", "second_half"):
            m = SCORE_RE.search(text.split(".", 1)[0] if kind not in ("goal", "own_goal", "penalty_goal") else text)
            if m:
                sc = {}
                for name, val in ((m.group(1), m.group(2)), (m.group(3), m.group(4))):
                    for t in teams:
                        if name.strip().endswith(t["name"]):
                            sc[t["name"]] = int(val)
                if len(sc) == 2:
                    ev["score"] = [sc[t["name"]] for t in teams]
        if kind == "sub":   # ESPN: first = coming on, second = going off
            ev["on"], ev["off"] = ev["player"], ev["player2"]
        if kind in ("goal", "penalty_goal") and ev["player2"]:
            ev["assist"] = ev["player2"]
        if kind == "offside":   # the feed lists the passer; the player caught offside is named in the line
            om = re.search(r"([^.]+?) is caught offside", text)
            ev["player"] = om.group(1).strip() if om else ""
        if kind == "foul":   # the player fouled is the second name
            ev["fouled"] = ev["player2"]
        if kind in ("goal", "own_goal", "penalty_goal", "yellow", "red", "sub", "penalty_miss", "var"):
            sig = (kind, ev["player"], ev.get("player2") if kind == "sub" else "", ev["min"])
            if sig in sigs:            # ESPN sometimes posts the same card / goal twice
                continue
            sigs.add(sig)
            ev["key"] = "|".join(str(x) for x in sig)    # stable even when ESPN renumbers its commentary
        out.append(ev)
    return out


def recent_matches(leagues, days=8):
    """Finished matches in our competitions in the last days: [(league, event, name, date, goals)]."""
    import datetime as dt
    today = dt.datetime.now(dt.timezone.utc).date()
    out = []
    for lg in leagues:
        for k in range(days, -1, -1):
            d = today - dt.timedelta(days=k)
            try:
                j = _get(BASE.format(lg) + "scoreboard", dates=f"{d:%Y%m%d}")
            except Exception:
                continue
            for ev in j.get("events") or []:
                st = ((ev.get("status") or {}).get("type") or {}).get("state")
                if st != "post":
                    continue
                g = sum(int(c.get("score") or 0) for c in ev["competitions"][0]["competitors"])
                out.append((lg, str(ev["id"]), ev.get("name") or "", ev.get("date") or "", g))
    return out
