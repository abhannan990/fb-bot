"""Running match state built from the events (score, counted stats, key moments, attack momentum), so a replay of a
finished match shows the numbers as they were at that minute. Possession comes from the live team stats."""
GOALS = ("goal", "own_goal", "penalty_goal")
KEY = GOALS + ("yellow", "red", "sub", "penalty_miss")
WEIGHT = {"goal": 6, "own_goal": 4, "penalty_goal": 6, "save": 3, "chance": 2, "blocked": 2, "post": 4,
          "corner": 1.5, "penalty_won": 4, "penalty_miss": 3, "offside": 0.5}
PERIOD = {1: "1ST HALF", 2: "2ND HALF", 3: "EXTRA TIME", 4: "EXTRA TIME", 5: "PENALTIES"}


class Game:
    def __init__(self, info):
        self.info = info
        self.teams = info["teams"]
        self.score = [0, 0]
        self.count = {k: [0, 0] for k in ("shots", "on_target", "corners", "fouls", "yellow", "red", "offsides")}
        self.key = []
        self.shots = []
        self.pstats = {}           # player -> this match: shots, on target, goals, assists, fouls, cards
        self.extra = {}            # other scores, table as it stands (set by the stream)
        self.momentum = {}
        self.minute = None
        self.minute_text = ""
        self.period = 0
        self.mode = "pre"          # pre / live / half_time / full_time
        self.possession = None

    def side_i(self, ev):
        return 0 if ev.get("side") == "home" else 1

    def apply(self, ev):
        k = ev["kind"]
        i = self.side_i(ev)
        if ev.get("period"):
            self.period = ev["period"]
        if ev.get("min") is not None:
            # first-half added time stays on the 45th minute of the graph (the second half starts at 45 again)
            self.minute = min(ev["min"], 45) if self.period == 1 else ev["min"]
            self.minute_text = ev.get("minute") or ""
        if k in GOALS:
            if ev.get("score") and None not in ev["score"]:
                self.score = list(ev["score"])
            else:
                self.score[i] += 1
        elif ev.get("score") and None not in ev["score"]:
            self.score = list(ev["score"])
        if k in GOALS + ("save", "chance", "blocked", "post", "penalty_miss") and k != "own_goal":
            self.count["shots"][i] += 1
            if k in ("goal", "penalty_goal", "save"):
                self.count["on_target"][i] += 1
        who = ev.get("player")
        if who and k != "sub":
            ps = self.pstats.setdefault(who, {"team": ev.get("team"), "shots": 0, "on target": 0, "goals": 0,
                                              "assists": 0, "fouls": 0, "yellow": 0, "red": 0})
            if k in ("goal", "penalty_goal", "save", "chance", "blocked", "post", "penalty_miss"):
                ps["shots"] += 1
            if k in ("goal", "penalty_goal", "save"):
                ps["on target"] += 1
            if k in ("goal", "penalty_goal"):
                ps["goals"] += 1
            if k == "foul":
                ps["fouls"] += 1
            if k in ("yellow", "red"):
                ps[k] += 1
        if ev.get("assist"):
            ps = self.pstats.setdefault(ev["assist"], {"team": ev.get("team"), "shots": 0, "on target": 0, "goals": 0,
                                                       "assists": 0, "fouls": 0, "yellow": 0, "red": 0})
            ps["assists"] += 1
        if k in GOALS + ("save", "chance", "blocked", "post", "penalty_miss") and ev.get("x") is not None:
            self.shots.append(ev)
        if k == "corner":
            self.count["corners"][i] += 1
        if k == "foul":
            self.count["fouls"][i] += 1
        if k == "offside":
            self.count["offsides"][i] += 1
        if k == "yellow":
            self.count["yellow"][i] += 1
        if k == "red":
            self.count["red"][i] += 1
        if k in KEY:
            self.key.append(ev)
        if k in WEIGHT and ev.get("side") and self.minute is not None:
            b = min(self.minute, 120) // 3 * 3
            h, a = self.momentum.get(b, (0, 0))
            w = WEIGHT[k]
            self.momentum[b] = (h + w, a) if i == 0 else (h, a + w)
        if k in ("kickoff", "second_half") or (self.mode == "pre" and ev.get("min") is not None):
            self.mode = "live"
        if k == "second_half":
            self.period = 2
        if k == "half_time":
            self.mode = "half_time"
        if k == "full_time":
            self.mode = "full_time"

    def set_live(self, info):
        """Live team stats from the feed: possession."""
        st = info.get("stats") or {}
        try:
            h = float(st["home"]["possessionPct"])
            a = float(st["away"]["possessionPct"])
            if h + a > 0:
                self.possession = [round(h * 100 / (h + a)), 100 - round(h * 100 / (h + a))]
        except Exception:
            pass
        # the feed's own status wins when it says half-time / full-time (events can arrive late)
        desc = (info.get("status") or "").lower()
        ht = desc.replace("-", "").replace(" ", "") == "halftime"
        if ht and info.get("state") == "in":
            self.mode = "half_time"
        elif info.get("state") == "post":
            self.mode = "full_time"
        elif info.get("state") == "in" and self.mode in ("pre", "half_time") and not ht:
            self.mode = "live"

    def view(self):
        stats = dict(self.count)
        if self.possession:
            stats["possession"] = self.possession
        return {"score": self.score, "stats": stats, "key": self.key, "momentum": self.momentum,
                "minute": self.minute, "mode": self.mode, "shots": self.shots, "control": self.control()}

    def control(self):
        """(side index or None, strength 0..1): who has been on top in the last 10 minutes, from the momentum."""
        if self.minute is None:
            return None, 0.0
        h = a = 0.0
        for b, (x, y) in self.momentum.items():
            if self.minute - 10 <= b <= self.minute:
                h += x
                a += y
        if h + a < 1.5:
            return None, 0.0
        side = 0 if h >= a else 1
        return side, min(1.0, abs(h - a) / 8 + 0.35)

    def period_text(self):
        if self.mode == "half_time":
            return "HT"
        if self.mode == "full_time":
            return "FT"
        return PERIOD.get(self.period, "")

    def facts(self):
        """The match situation for the commentators (only facts)."""
        a, b = self.teams[0]["name"], self.teams[1]["name"]
        st = self.view()["stats"]
        f = {"home": a, "away": b, "score": f"{a} {self.score[0]}-{self.score[1]} {b}",
             "minute": self.minute_text or "before kick-off", "competition": self.info.get("league"),
             "shots": f"{st['shots'][0]}-{st['shots'][1]}", "on target": f"{st['on_target'][0]}-{st['on_target'][1]}",
             "corners": f"{st['corners'][0]}-{st['corners'][1]}"}
        if st.get("possession"):
            f["possession"] = f"{st['possession'][0]}%-{st['possession'][1]}%"
        goals = [f"{e.get('player')} {e.get('minute')} ({e.get('team')})" + (" own goal" if e['kind'] == 'own_goal' else "")
                 for e in self.key if e["kind"] in GOALS]
        if goals:
            f["goals"] = goals
        cards = [f"{e.get('player')} {e['kind']} {e.get('minute')}" for e in self.key if e["kind"] in ("yellow", "red")]
        if cards:
            f["cards"] = cards[-4:]
        if self.extra.get("table_now"):
            f["league table as it stands"] = self.extra["table_now"]
        elif self.info.get("standings"):
            f["table"] = {k: f"position {v.get('pos')}, {v.get('pts')} points" for k, v in self.info["standings"].items()}
        if self.extra.get("elsewhere"):
            f["other matches now"] = self.extra["elsewhere"][:6]
        for t in self.teams:
            form = (self.info.get("last5") or {}).get(t["name"])
            if form:
                f[f"{t['name']} last results"] = " ".join(r[0] for r in form)
        return f

    def player_line(self, name):
        """'2 shots, 1 on target' for this player in this match (only what happened)."""
        ps = self.pstats.get(name) or {}
        parts = []
        for k in ("goals", "assists", "shots", "on target", "fouls"):
            v = ps.get(k)
            if v:
                parts.append(f"{v} {k if v != 1 else k.rstrip('s') if k in ('goals', 'assists', 'shots', 'fouls') else k}")
        return ", ".join(parts)

    def match_brief(self):
        """For the pre-match talk."""
        out = {"home": self.teams[0]["name"], "away": self.teams[1]["name"], "competition": self.info.get("league"),
               "venue": self.info.get("venue"), "city": self.info.get("city")}
        for side in ("home", "away"):
            L = (self.info.get("lineups") or {}).get(side) or {}
            xi = [p["name"] for p in L.get("players", []) if p.get("starter")]
            if xi:
                out[f"{side} line-up ({L.get('formation') or ''})"] = xi
        for t in self.teams:
            form = (self.info.get("last5") or {}).get(t["name"])
            if form:
                out[f"{t['name']} last 5 results"] = [f"{r[0]} {r[2]} {'at' if r[3] == '@' else 'vs'} {r[1]}" for r in form]
        if self.info.get("standings"):
            out["table"] = {k: f"position {v.get('pos')}, {v.get('pts')} points" for k, v in self.info["standings"].items()}
        return out
