"""Turns ESPN ball items into (1) the match picture shown on screen and (2) events worth a reaction."""
from collections import OrderedDict


def _name(part):
    a = (part or {}).get("athlete") or {}
    return a.get("displayName") or a.get("name") or ""


def _f(x, default=0.0):
    try:
        return float(x)
    except Exception:
        return default


def overs_str(balls):
    return f"{balls // 6}.{balls % 6}"


def symbol(it):
    if (it.get("dismissal") or {}).get("dismissal"):
        return "W"
    kind = ((it.get("playType") or {}).get("description") or "").lower()
    v = int(it.get("scoreValue") or 0)
    if "wide" in kind:
        return "wd"
    if "no ball" in kind:
        return "nb"
    if kind in ("bye", "leg bye"):
        return f"{v}b" if v else "0"
    return str(v)


class Event:
    def __init__(self, kind, item, **extra):
        self.kind, self.item, self.extra = kind, item, extra

    def facts(self):
        """Plain facts for the commentary writer (never ESPN's own commentary text)."""
        it = self.item or {}
        return {"kind": self.kind, "ball": it.get("shortText", ""), "over": (it.get("over") or {}).get("actual"),
                "batter": _name(it.get("batsman")), "bowler": _name(it.get("bowler")),
                "batter_score": f'{(it.get("batsman") or {}).get("totalRuns", 0)} ({(it.get("batsman") or {}).get("faced", 0)})',
                "dismissal": (it.get("dismissal") or {}).get("type", ""), **self.extra}

    def __repr__(self):
        return f"<Event {self.kind} {self.extra}>"


class MatchState:
    def __init__(self, info):
        self.info = info
        self.items = []
        self.batters = OrderedDict()     # name -> stats, current innings
        self.out = set()
        self.bowlers = OrderedDict()
        self.fow = []                    # (wickets, runs, name, score)
        self.worm = {}                   # innings -> [runs at end of each over]
        self.overs = {}                  # (innings, over) -> [symbols]
        self.innings_runs = {}
        self.partner_start = (0, 0)
        self.partner_runs = {}
        self.last = None

    # ---------- feed ----------
    def add(self, it):
        """Add one ball. Returns the events it caused."""
        ev = []
        inn = it.get("innings") or {}
        n = inn.get("number", 1)
        prev = self.last
        if prev and (prev.get("innings") or {}).get("number", 1) != n:
            self.batters.clear(); self.out.clear(); self.bowlers.clear(); self.fow = []
            self.partner_start = (0, 0); self.partner_runs = {}
            ev.append(Event("innings_break", it, previous=self.score_text(prev)))
        self.items.append(it)
        self.last = it
        b, ob, bw = it.get("batsman") or {}, it.get("otherBatsman") or {}, it.get("bowler") or {}
        for part, striker in ((b, True), (ob, False)):
            nm = _name(part)
            if not nm:
                continue
            if nm not in self.batters and nm not in self.out:
                ev.append(Event("new_batter", it, player=nm,
                                team=(part.get("team") or {}).get("displayName", "") or (it.get("team") or {}).get("displayName", "")))
            before = self.batters.get(nm, {}).get("runs", 0)
            self.batters[nm] = {"name": nm, "runs": int(part.get("totalRuns") or 0), "balls": int(part.get("faced") or 0),
                                "fours": int(part.get("fours") or 0), "sixes": int(part.get("sixes") or 0),
                                "team": (part.get("team") or {}).get("displayName", "")}
            now = self.batters[nm]["runs"]
            for m, kind in ((100, "hundred"), (50, "fifty")):
                if before < m <= now:
                    ev.append(Event(kind, it, player=nm, runs=now))
                    break
        bnm = _name(bw)
        if bnm:
            st = self.bowlers.get(bnm, {"dots": 0})
            st.update({"name": bnm, "overs": _f(bw.get("overs")), "runs": int(bw.get("conceded") or 0),
                       "wkts": int(bw.get("wickets") or 0), "maidens": int(bw.get("maidens") or 0),
                       "team": (bw.get("team") or {}).get("displayName", "")})
            sym = symbol(it)
            if sym == "0":
                st["dots"] = st.get("dots", 0) + 1
            self.bowlers[bnm] = st
        ov = it.get("over") or {}
        key = (n, int(ov.get("number") or 0))
        self.overs.setdefault(key, []).append(symbol(it))
        runs = int(inn.get("runs") or 0)
        self.innings_runs[n] = runs
        striker_name = _name(b)
        self.partner_runs[striker_name] = self.partner_runs.get(striker_name, 0) + max(0, int(it.get("scoreValue") or 0)) \
            if "wide" not in self.kind(it) and "bye" not in self.kind(it) else self.partner_runs.get(striker_name, 0)
        d = it.get("dismissal") or {}
        if d.get("dismissal"):
            who = _name(d.get("batsman")) or striker_name
            self.out.add(who)
            sc = self.batters.get(who, {})
            self.fow.append((int(inn.get("wickets") or len(self.fow) + 1), runs, who,
                             f'{sc.get("runs", 0)} ({sc.get("balls", 0)})'))
            pr = runs - self.partner_start[0]
            ev.append(Event("wicket", it, player=who, how=d.get("type", ""), score=self.score_text(it),
                            partnership=pr, bowler=bnm))
            self.partner_start = (runs, self.balls_in(it)); self.partner_runs = {}
        else:
            sym = symbol(it)
            ev.append(Event({"4": "four", "6": "six", "0": "dot"}.get(sym, "extra" if sym in ("wd", "nb") else "run"), it))
        done = ov.get("complete") if "complete" in ov else \
            (int(ov.get("ball") or 0) >= 6 and "wide" not in self.kind(it) and "no ball" not in self.kind(it))
        if done:   # the feed marks the over's last legal ball (an over with extras has 7+ entries)
            self.worm.setdefault(n, []).append(runs)
            ev.append(Event("over_end", it, over=key[1], over_runs=int(ov.get("runs") or 0), score=self.score_text(it)))
        return ev

    @staticmethod
    def kind(it):
        return ((it.get("playType") or {}).get("description") or "").lower()

    @staticmethod
    def balls_in(it):
        inn = it.get("innings") or {}
        return int(inn.get("balls") or 0)

    @staticmethod
    def score_text(it):
        inn = (it or {}).get("innings") or {}
        return f'{inn.get("runs", 0)}/{inn.get("wickets", 0)}'

    # ---------- what the screen shows ----------
    def view(self):
        it = self.last or {}
        inn = it.get("innings") or {}
        teams = self.info.get("teams") or []
        bat_team = (it.get("team") or {}).get("displayName", teams[0]["name"] if teams else "")
        bowl_team = next((t["name"] for t in teams if t["name"] != bat_team), "")
        balls = int(inn.get("balls") or 0)
        runs, wk = int(inn.get("runs") or 0), int(inn.get("wickets") or 0)
        target = int(inn.get("target") or 0)
        limit = int(inn.get("ballLimit") or 0)
        crr = runs * 6 / balls if balls else 0.0
        v = {"title": self.info.get("title", ""), "venue": self.info.get("venue", ""),
             "description": self.info.get("description", ""), "format": self.info.get("format", ""),
             "bat_team": bat_team, "bowl_team": bowl_team, "innings": inn.get("number", 1),
             "score": f"{runs}/{wk}", "runs": runs, "wkts": wk, "overs": overs_str(balls), "balls": balls,
             "target": target, "crr": crr, "limit": limit}
        other = [t for t in teams if t["name"] == bowl_team]
        # the other side's total only once they have batted (in the first innings they haven't)
        v["other_score"] = other[0]["score"] if other and v["innings"] > 1 else ""
        if target and limit:
            left_b, left_r = max(0, limit - balls), max(0, target - runs)
            v["need"] = f"{bat_team} need {left_r} runs from {left_b} balls" if left_r else f"{bat_team} have won"
            v["rrr"] = left_r * 6 / left_b if left_b else 0.0
            v["projected"] = None
        elif target:
            v["need"] = f"{bat_team} need {max(0, target - runs)} runs to win"
            v["rrr"] = None
            v["projected"] = None
        else:
            v["need"] = f"Run rate {crr:.2f}" + (f"  ·  {limit // 6} overs innings" if limit else "")
            v["rrr"] = None
            v["projected"] = int(crr * limit / 6) if limit and balls >= 30 else None
        b, ob = it.get("batsman") or {}, it.get("otherBatsman") or {}
        crease = []
        for part, strike in ((b, True), (ob, False)):
            nm = _name(part)
            if nm and nm not in self.out and nm in self.batters:
                crease.append(dict(self.batters[nm], striker=strike))
        if not crease and self.batters:  # just after a wicket: show who is left
            crease = [dict(x, striker=False) for x in self.batters.values() if x["name"] not in self.out][-2:]
        v["crease"] = crease
        v["bowler"] = self.bowlers.get(_name(it.get("bowler"))) or {}
        v["bowlers"] = sorted(self.bowlers.values(), key=lambda x: (-x["wkts"], x["runs"]))[:4]
        n = inn.get("number", 1)
        ov_no = int((it.get("over") or {}).get("number") or 0)
        v["this_over"] = (ov_no, self.overs.get((n, ov_no), []))
        v["last_over"] = (ov_no - 1, self.overs.get((n, ov_no - 1), []))
        v["fow"] = self.fow[-4:]
        pr = runs - self.partner_start[0]
        pb = balls - self.partner_start[1]
        v["partnership"] = (pr, pb, [(nm, r) for nm, r in self.partner_runs.items() if nm][:2])
        v["worm"] = dict(self.worm)
        bats = sorted(self.batters.values(), key=lambda x: -x["runs"])
        v["top_bat"] = bats[0] if bats else None
        v["top_bowl"] = v["bowlers"][0] if v["bowlers"] else None
        v["win"] = self.win_chance(v)
        return v

    @staticmethod
    def win_chance(v):
        """Simple model: batting side's chance in a chase (None when not chasing)."""
        if not (v["target"] and v["limit"]):
            return None
        need = v["target"] - v["runs"]
        left = v["limit"] - v["balls"]
        if need <= 0:
            return 100
        if left <= 0 or v["wkts"] >= 10:
            return 0
        rrr = need * 6 / left
        par = 6.0 if v["limit"] <= 120 else 5.0
        score = (par + 1.5 - rrr) * 0.55 - (v["wkts"] - 3) * 0.35
        import math
        return int(round(100 / (1 + math.exp(-score))))
