"""Scores from the other matches (same day, our competitions): for the ticker, "GOAL ELSEWHERE!" flashes and the
league table as it stands. Live: the real scores now. Replay (samples): each other match as it was at that minute."""
import datetime as dt
import threading
import time

from bot.util import log
from football import pick
from live.espn import _get

BASE = "https://site.api.espn.com/apis/site/v2/sports/soccer/{}/scoreboard"


def _start(iso):
    try:
        return dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()
    except Exception:
        return None


class Game:
    def __init__(self, league, ev):
        c = ev["competitions"][0]
        teams = sorted(c.get("competitors") or [], key=lambda x: x.get("homeAway") != "home")
        self.league, self.id = league, str(ev.get("id"))
        self.teams = [{"id": str(t["team"].get("id")), "name": t["team"].get("displayName") or "",
                       "short": t["team"].get("shortDisplayName") or t["team"].get("displayName") or "",
                       "abbr": t["team"].get("abbreviation") or "", "logo": t["team"].get("logo")} for t in teams]
        self.final = [int(t.get("score") or 0) for t in teams]
        st = ev.get("status") or {}
        self.state = (st.get("type") or {}).get("state") or ""
        self.detail = (st.get("type") or {}).get("shortDetail") or ""
        self.clock = st.get("displayClock") or ""
        self.start = _start(ev.get("date") or "")
        self.goals = []          # (seconds into the match, team index, scorer)
        for d in c.get("details") or []:
            if not d.get("scoringPlay"):
                continue
            tid = str((d.get("team") or {}).get("id"))
            ti = 0 if tid == self.teams[0]["id"] else 1
            who = ((d.get("athletesInvolved") or [{}])[0] or {}).get("displayName") or ""
            secs = float((d.get("clock") or {}).get("value") or 0)
            self.goals.append((secs, ti, who, (d.get("clock") or {}).get("displayValue") or ""))
        self.goals.sort()

    def score_at(self, secs):
        s = [0, 0]
        for g in self.goals:
            if g[0] <= secs:
                s[g[1]] += 1
        return s


class Elsewhere:
    def __init__(self, info, leagues, replay=False):
        self.info = info
        self.leagues = leagues
        self.replay = replay
        self.me = {t["name"] for t in info["teams"]}
        self.kick = _start(info.get("date") or "")
        self.games = []
        self.last = {}           # game id -> score shown last time
        self.lock = threading.Lock()

    def load(self):
        day = dt.datetime.fromtimestamp(self.kick or time.time(), dt.timezone.utc).strftime("%Y%m%d")
        out = []
        for lg in self.leagues:
            try:
                j = _get(BASE.format(lg), dates=day)
            except Exception:
                continue
            for ev in j.get("events") or []:
                try:
                    g = Game(lg, ev)
                except Exception:
                    continue
                if {t["name"] for t in g.teams} == self.me:
                    continue
                # our league in full; elsewhere only the matches we would stream (no lower-league cup ties)
                if lg != self.info.get("league_slug") and pick.priority(lg, f"{g.teams[0]['name']} {g.teams[1]['name']}") is None:
                    continue
                out.append(g)
        with self.lock:
            self.games = out
        log(f"Elsewhere: {len(out)} other matches today")
        return out

    def start_polling(self, every=60):
        def run():
            while True:
                time.sleep(every)
                try:
                    self.load()
                except Exception as e:
                    log(f"elsewhere: {e}")
        threading.Thread(target=run, daemon=True).start()

    # ---------- what to show ----------
    def board(self, secs=None):
        """[(game, score, label)] for the ticker: live ones first. secs: replay time into our match."""
        rows = []
        with self.lock:
            games = list(self.games)
        for g in games:
            if self.replay and secs is not None and g.start and self.kick:
                into = secs + (self.kick - g.start)
                if into < 0:
                    rows.append((g, None, "LATER"))
                    continue
                if into > 105 * 60 or not g.goals and g.state == "post" and into > 95 * 60:
                    rows.append((g, g.final, "FT"))
                    continue
                m = int(min(into, 90 * 60) // 60) + 1
                rows.append((g, g.score_at(into), f"{m}'"))
            else:
                if g.state == "pre":
                    t = dt.datetime.fromtimestamp(g.start or 0, dt.timezone.utc).strftime("%H:%M GMT")
                    rows.append((g, None, t))
                else:
                    rows.append((g, g.final, "FT" if g.state == "post" else (g.clock or "LIVE")))
        rank = {"FT": 1, "LATER": 3}
        rows.sort(key=lambda r: (rank.get(r[2], 2 if r[1] is None else 0), r[0].league != self.info.get("league_slug")))
        return rows

    def new_goals(self, secs=None):
        """Goals elsewhere since the last call: [(game, score, scorer, minute)]."""
        out = []
        for g, sc, lab in self.board(secs):
            if sc is None:
                continue
            old = self.last.get(g.id)
            self.last[g.id] = list(sc)
            if old is None or sc == old or lab == "FT":
                continue
            team = 0 if sc[0] > old[0] else 1
            if self.replay and secs is not None and self.kick and g.start:
                into = secs + (self.kick - g.start)
                gl = [x for x in g.goals if x[0] <= into and x[1] == team]
                who, minute = (gl[-1][2], gl[-1][3]) if gl else ("", lab)
            else:
                gl = [x for x in g.goals if x[1] == team]
                who, minute = (gl[-1][2], gl[-1][3]) if gl else ("", lab)
            out.append((g, sc, who, minute, team))
        return out

    def same_league_scores(self, secs=None):
        """{team name: (goals for, goals against)} for the other matches of our league that have started."""
        out = {}
        for g, sc, lab in self.board(secs):
            if sc is None or g.league != self.info.get("league_slug"):
                continue
            a, b = g.teams[0]["name"], g.teams[1]["name"]
            out[a] = (sc[0], sc[1], lab)
            out[b] = (sc[1], sc[0], lab)
        return out
