"""The league table "as it stands": the table before kick-off with the scores of the matches being played now."""


def _pts(gf, ga):
    return 3 if gf > ga else 1 if gf == ga else 0


def _num(v, default=0):
    try:
        return int(str(v).replace("+", ""))
    except Exception:
        return default


def as_it_stands(table, now, undo=()):
    """table: [{pos, team, p, w, d, l, gd, pts}]. now: {team: (goals for, goals against)} for matches being played.
    undo: [{team: (gf, ga)}] results already inside `table` that must be taken out first (replays of old matches).
    Returns new rows sorted by points and goal difference, with 'move' = places gained (+) or lost (-)."""
    rows = [dict(r, p=_num(r.get("p")), w=_num(r.get("w")), d=_num(r.get("d")), l=_num(r.get("l")),
                 gd=_num(r.get("gd")), pts=_num(r.get("pts"))) for r in table]
    by = {r["team"]: r for r in rows}
    for res in undo:
        for team, (gf, ga) in res.items():
            r = by.get(team)
            if not r:
                continue
            r["p"] -= 1
            r["gd"] -= gf - ga
            r["pts"] -= _pts(gf, ga)
            k = "w" if gf > ga else "d" if gf == ga else "l"
            r[k] -= 1
    before = sorted(rows, key=lambda r: (-r["pts"], -r["gd"], r["team"]))
    old_pos = {r["team"]: i + 1 for i, r in enumerate(before)}
    live = set()
    for team, (gf, ga) in now.items():
        r = by.get(team)
        if not r:
            continue
        r["p"] += 1
        r["gd"] += gf - ga
        r["pts"] += _pts(gf, ga)
        k = "w" if gf > ga else "d" if gf == ga else "l"
        r[k] += 1
        live.add(team)
    after = sorted(rows, key=lambda r: (-r["pts"], -r["gd"], r["team"]))
    for i, r in enumerate(after):
        r["pos"] = i + 1
        r["move"] = old_pos.get(r["team"], i + 1) - (i + 1)
        r["live"] = r["team"] in live
        r["gd"] = f"{r['gd']:+d}" if r["gd"] else "0"
    return after
