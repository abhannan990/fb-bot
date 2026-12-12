"""Get every upcoming match ready before it starts: both teams' logos and every player's photo, saved in the
repo for good, plus a report of anything still missing.

    python -m live.prepare            # matches live now or starting in the next 48 hours
    python -m live.prepare --hours 72

Squads: ESPN lists the players of a match once the teams are named. Every squad we see is remembered in
data/squads.json, so later matches of the same team are covered even before the teams are named.
"""
import argparse
import json
import os
import time

from bot import players as PL
from bot.util import log
from live import auto, espn, logos as LG

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQUADS = os.path.join(ROOT, "data", "squads.json")
REPORT = os.path.join(ROOT, "previews", "photo-report.md")
OWN_LOGOS = os.path.join(ROOT, "assets", "logos")


def _load_squads():
    try:
        with open(SQUADS) as f:
            return json.load(f)
    except Exception:
        return {}


def _save_squads(sq):
    os.makedirs(os.path.dirname(SQUADS), exist_ok=True)
    with open(SQUADS, "w") as f:
        json.dump(sq, f, indent=1, sort_keys=True, ensure_ascii=False)


def logo(url, name):
    """Find the logo and keep it in assets/logos (so streams never depend on a website being up)."""
    own = os.path.join(OWN_LOGOS, LG._slug(name) + ".png")
    if os.path.exists(own):
        return True
    im = LG.get(url, name)
    if im is None:
        return False
    os.makedirs(OWN_LOGOS, exist_ok=True)
    im = im.copy()
    im.thumbnail((600, 600))
    im.save(own, optimize=True)
    log(f"logo saved: {name}")
    return True


CTX = {}   # team -> tournament short name or format (photo search: "name ILT20" finds this season's kit)


def photo(name, team):
    """Make sure this player has a photo. Old free-licence photos are upgraded once to a newer web photo."""
    idx = PL._index()
    e = idx.get(PL.slug(name)) or {}
    has = e.get("file") and os.path.exists(os.path.join(PL.LIB_DIR, e["file"]))
    if PL._own_photo(name):
        return True
    if has and e.get("source") == "web":
        if PL.CRICINFO_IDS.get(PL.slug(name)) and not e.get("espn_none"):
            try:   # upgrade to ESPN's studio headshot once when ESPN has one
                PL.get(name, team, refresh=False, ctx=e.get("ctx"))
            except Exception:
                pass
        return True
    try:
        path, _ = PL.get(name, team, refresh=True, ctx=CTX.get(team))
    except Exception as ex:
        log(f"photo search failed for {name}: {ex}")
        path = None
    time.sleep(1)
    if not path and has:   # keep the photo we had
        return True
    return bool(path)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=48)
    ap.add_argument("--minutes", type=float, default=45, help="stop searching after this long (the rest waits for the next run)")
    a = ap.parse_args(argv)
    now = time.time()
    squads = _load_squads()
    todo, seen = [], set()
    for lg, ev, state, name, date in espn.matches(extra=True, keep=lambda n, ln: auto.priority(n, ln) is not None):
        st = espn.start_time(date) if date else None
        soon = state == "in" or (state == "pre" and st and st - now < a.hours * 3600)
        learn = state == "post"   # finished matches: just learn the squads
        if not (soon or learn) or (lg, ev) in seen:
            continue
        if auto.priority(name, espn.LEAGUE_NAMES.get(lg, "")) is None:   # only matches we stream
            continue
        seen.add((lg, ev))
        try:
            m = espn.Match(lg, ev)
            info = m.load_info()
            PL.register_ids(info.get("roster_ids"))   # ESPN studio headshot by Cricinfo id: the surest photo
        except Exception as e:
            log(f"could not load {name}: {e}")
            continue
        for team, names in (info.get("rosters") or {}).items():
            if team and names:
                squads[team] = sorted(set(squads.get(team, [])) | {n for n in names if n})
        if soon:
            todo.append((name, date, info))
            from live import seo
            full, short, _ = seo._league(info)
            for t in info.get("teams", []):
                CTX[t["name"]] = seo._fmt(info) if seo._bilateral(info) else (short or full)
    _save_squads(squads)
    todo.sort(key=lambda x: (x[2].get("status", {}).get("state") != "in", x[1]))   # live first, then soonest
    log(f"{len(todo)} matches to prepare")
    deadline = now + a.minutes * 60

    lines = ["# Photos and logos for upcoming matches", "",
             f"Checked {time.strftime('%Y-%m-%d %H:%M', time.gmtime(now))} UTC. "
             "To fix a missing photo, put a picture named after the player (e.g. `finn-allen.jpg`) in "
             "`assets/players/`. To fix a missing logo, put `team-name.png` in `assets/logos/`.", ""]
    found = {}
    for name, date, info in todo:
        lines += [f"## {name}", f"Starts {date}", ""]
        miss_logo = []
        for t in info.get("teams", []):
            if not logo(t.get("logo"), t["name"]):
                miss_logo.append(t["name"])
        if info.get("league") and not logo(info.get("league_logo"), info["league"]):
            miss_logo.append(info["league"] + " (tournament)")
        lines.append("Logos: all found" if not miss_logo else "Missing logos: " + ", ".join(miss_logo))
        for t in info.get("teams", []):
            team = t["name"]
            names = (info.get("rosters") or {}).get(team) or squads.get(team, [])
            if not names:
                lines.append(f"- {team}: squad not named yet")
                continue
            missing = []
            for n in names:
                if n not in found and time.time() > deadline:
                    e = PL._index().get(PL.slug(n)) or {}
                    if PL._own_photo(n) or (e.get("file") and os.path.exists(os.path.join(PL.LIB_DIR, e["file"]))):
                        found[n] = True   # out of time, but he already has a photo
                    else:
                        missing.append(n + " (not searched yet)")
                        continue
                if n not in found:
                    log(f"Player: {n} ({team})")
                    found[n] = photo(n, team)
                if not found[n]:
                    missing.append(n)
            got = len(names) - len(missing)
            lines.append(f"- {team}: {got}/{len(names)} photos" + (f". Missing: {', '.join(missing)}" if missing else ""))
            _write(lines)
        lines.append("")
    _write(lines)
    print("\n".join(lines))


def _write(lines):
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    with open(REPORT, "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
