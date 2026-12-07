"""Sample: the YouTube thumbnail for a match, with its current score and the in-form player of each side."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from live import espn, thumb
from bot import players as PL

STATS = ("runs", "wickets", "ballsFaced", "batted", "notouts", "conceded")


def match_stats(p):
    tot = {}
    for per in p.get("linescores") or []:
        for ls in per.get("linescores") or []:
            for c in ((ls.get("statistics") or {}).get("categories") or []):
                for s in c.get("stats") or []:
                    if s.get("name") in STATS:
                        tot[s["name"]] = tot.get(s["name"], 0) + (s.get("value") or 0)
    return tot


def impact(st):
    """How much a player has done in this match: runs, wickets worth 20 each, a bonus for still batting."""
    return st.get("runs", 0) + 20 * st.get("wickets", 0) + (8 if st.get("batted") and st.get("notouts") else 0)


def tag(st):
    r, w = int(st.get("runs", 0)), int(st.get("wickets", 0))
    if w >= 2 and 20 * w >= r:
        return f"{w} WICKETS"
    if st.get("batted"):
        return f"{r}{'*' if st.get('notouts') else ''} RUNS"
    return ""


def photo_ok(name, team):
    """A real photo, in coloured (ODI / T20) kit of his own team, as far as the photo check can tell."""
    path, _ = PL.get(name, team, fetch=False)
    if not path:
        return False
    e = PL._index().get(PL.slug(name)) or {}
    if re.search(r"white kit|other kit", e.get("check", "")):
        return False
    wh, km = PL.saved_check(path, team)             # the photo itself: white shirt or someone else's colours?
    return wh <= 0.3 and not (km and km[0] >= 0.15 and km[1] < 0.2)


def stars(summary):
    out = []
    for r in summary.get("rosters") or []:
        team = (r.get("team") or {}).get("displayName", "")
        ro = [(impact(match_stats(p)), (p.get("athlete") or {}).get("displayName", ""), match_stats(p))
              for p in r.get("roster") or []]
        ro = [x for x in ro if x[1]]
        ro.sort(key=lambda x: -x[0])
        pick = next((x for x in ro[:3] if x[0] >= 25 and photo_ok(x[1], team)), None) \
            or next((x for x in ro if PL.get(x[1], team, fetch=False)[0]), None)
        if pick:
            out.append((pick[1], team, tag(pick[2])))
            print("star", team, pick[1], pick[0], tag(pick[2]), "top3:", [(x[1], x[0]) for x in ro[:3]])
    return out


def short(t):
    sc = t["score"]
    ov = re.search(r"\((\d+(?:\.\d)?)/\d+ ov", sc)
    sc = re.sub(r"\s*\(.*?\)", "", sc).strip()
    return f"{t['abbr']} {sc}" + (f" ({ov.group(1)} OV)" if ov else "")


if __name__ == "__main__":
    lg, ev, out = sys.argv[1], sys.argv[2], sys.argv[3]
    j = espn._get(espn.SUMMARY.format(league=lg), event=ev)
    info = espn.Match(lg, ev).load_info()
    PL.register_ids(info.get("roster_ids"))
    st = stars(j)
    names = [t["name"] for t in info["teams"]]
    st.sort(key=lambda s: names.index(s[1]) if s[1] in names else 9)
    score = "  |  ".join(short(t) for t in info["teams"] if t.get("score"))
    label = (info.get("description") or info.get("format") or "").split(",")[0].split("(")[0].strip()
    print("stars", st, "score", score, "label", label)
    thumb.make(info, score, st, out, label=label)
