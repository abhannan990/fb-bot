"""One real goal from the live feed -> the spec the 3D replay is rendered from (facts only: spot, players,
shirt numbers, kits, formation, corner of the goal, score)."""
import hashlib
import re

from football.data import shape
from football.replay3d.choreo import espn_to_m, target_from_text

KINDS = ("goal", "penalty_goal")


def wanted(ev):
    """Which events get a 3D replay: goals (open play, headers, penalties). Own goals do not."""
    return ev.get("kind") in KINDS and ev.get("side") in ("home", "away")


def _dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def _kit(base, alt=None):
    base = tuple(int(v) for v in base)
    dark = sum(base) < 330
    light = sum(base) > 600
    shorts = (245, 245, 245) if not light else (20, 30, 60)
    if alt and _dist(alt, base) > 120:
        shorts = tuple(int(v) for v in alt) if sum(alt) > 600 or sum(alt) < 200 else shorts
    num = (255, 255, 255) if dark or not light else (15, 20, 40)
    return {"shirt": base, "sleeve": base, "shorts": shorts, "socks": base, "num": num}


def _team(info, side):
    t = next(x for x in info["teams"] if x["side"] == side)
    lu = (info.get("lineups") or {}).get(side) or {}
    color = tuple(lu.get("kit") or t.get("color") or (200, 30, 40))
    return t, lu, color


def _players(lu):
    starters = [p for p in lu.get("players", []) if p.get("starter")][:11]
    out = []
    if len(starters) >= 7:
        for p, d, w in shape(starters, lu.get("formation")):
            out.append({"no": str(p.get("no") or ""), "short": p.get("short") or p.get("name") or "", "name": p.get("name", ""),
                        "d": round(d, 3), "w": round(w, 3), "gk": d < 0.1})
    if len(out) < 11:            # no line-up yet: a plain 4-3-3 without numbers
        rows = [(0.04, [0.0])] + [(0.2, [-0.76, -0.25, 0.25, 0.76]), (0.56, [-0.56, 0.0, 0.56]), (0.92, [-0.56, 0.0, 0.56])]
        out = [{"no": "", "short": "", "name": "", "d": d, "w": w, "gk": d < 0.1} for d, ws in rows for w in ws]
    return out


def _no(players, name):
    if not name:
        return ""
    for p in players:
        if p["name"] == name or p["short"] == name:
            return p["no"]
    last = name.split()[-1].lower()
    for p in players:
        if (p["name"] or "").split() and p["name"].split()[-1].lower() == last:
            return p["no"]
    return ""


def _bring_on(players, lu, name, rank):
    """A scorer who came off the bench takes the place of an attacker in the shape (so his number is on a shirt)."""
    if not name or _no(players, name):
        return
    full = [{"no": str(p.get("no") or ""), "short": p.get("short") or "", "name": p.get("name") or ""} for p in lu.get("players", [])]
    no = _no(full, name)
    if not no:
        return
    out = sorted((p for p in players if not p["gk"]), key=lambda p: -p["d"])
    if len(out) > rank:
        p = out[rank]
        p.update({"no": no, "name": name, "short": next((f["short"] for f in full if f["no"] == no), name)})


def facts(text):
    t = (text or "")
    low = t.lower()
    foot = "header" if "header" in low else (re.search(r"(left|right) footed", low).group(1) + " foot") if re.search(r"(left|right) footed", low) else ""
    m = re.search(r"from ((?:the |a |very |long |outside |close |difficult )[^.,]*?)(?= to |,|\.| is )", low)
    where = re.sub(r"^the ", "", m.group(1)) if m else ""
    m = re.search(r"to the ((?:top|bottom|high|low|centre|center|middle)[^.,]*?)(?:\.|,|$)", low)
    corner = m.group(1) if m else ""
    return foot, where, corner


def build(info, ev, before):
    """info: Match.info, ev: the goal event, before: score (home, away) before the goal."""
    att_side = ev["side"]
    def_side = "away" if att_side == "home" else "home"
    ta, la, ca = _team(info, att_side)
    td, ld, cd = _team(info, def_side)
    pa, pd = _players(la), _players(ld)
    _bring_on(pa, la, ev.get("player"), 0)
    _bring_on(pa, la, ev.get("assist"), 1)
    ka = _kit(ca, ta.get("alt"))
    alt = tuple(td.get("alt") or (255, 255, 255))
    kd = _kit(cd if _dist(ca, cd) > 130 else (alt if _dist(alt, ca) > 130 else ((245, 245, 245) if sum(ca) < 400 else (20, 30, 60))))
    foot, where, corner = facts(ev.get("text"))
    header = foot == "header" or ev.get("detail") == "header"
    shot = espn_to_m(ev["x"], ev["y"]) if ev.get("x") is not None and ev.get("y") is not None else None
    after = list(ev.get("score") or [before[0] + (att_side == "home"), before[1] + (att_side == "away")])
    home = next(x for x in info["teams"] if x["side"] == "home")
    away = next(x for x in info["teams"] if x["side"] == "away")
    key = f"{info.get('league_slug')}|{info.get('date')}|{info['title']}|{ev.get('key')}"
    return {
        "id": hashlib.sha1(key.encode()).hexdigest()[:12],
        "kind": ev["kind"], "header": header, "shot": shot, "target": list(target_from_text(corner, header)),
        "foot": foot, "where": where, "corner": corner,
        "minute": ev.get("minute") or "", "scorer": ev.get("player") or "", "assist": ev.get("assist") or "",
        "scorer_no": _no(pa, ev.get("player")), "assist_no": _no(pa, ev.get("assist")),
        "home": {"name": home.get("short") or home["name"], "abbr": home.get("abbr") or home["name"][:3].upper(), "color": list(_team(info, "home")[2])},
        "away": {"name": away.get("short") or away["name"], "abbr": away.get("abbr") or away["name"][:3].upper(), "color": list(_team(info, "away")[2])},
        "att_side": att_side, "league": info.get("league") or "",
        "score_before": list(before), "score_after": after,
        "att": {"abbr": ta.get("abbr") or "", "kit": ka, "players": pa},
        "def": {"abbr": td.get("abbr") or "", "kit": kd, "players": pd},
    }
