"""Live scores: notices the moment a match ends, so a FULL TIME card can be posted at once.

Uses ESPN's public scoreboards (no key). Football, NBA, NFL, UFC, F1...
"""
import datetime as dt
import time
from concurrent.futures import ThreadPoolExecutor

import requests

from .util import log

BASE = "https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard"
MAX_AGE_H = {"soccer": 4, "basketball": 4.5, "football": 6, "mma": 10, "racing": 5}


def _get(sport, league, date=None):
    try:
        r = requests.get(BASE.format(sport=sport, league=league), timeout=15, params={"dates": date} if date else None,
                         headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        return sport, league, r.json(), None
    except Exception as e:
        return sport, league, None, str(e)[:80]


def _ts(s):
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except Exception:
        return 0


def _side(c):
    team = c.get("team") or {}
    ath = c.get("athlete") or {}
    name = team.get("displayName") or ath.get("displayName") or "?"
    color = team.get("color") or ""
    alt = team.get("alternateColor") or ""
    star, star_line = "", ""
    for cat in c.get("leaders") or []:  # NBA/NFL: top performer of each team
        if cat.get("name") in ("points", "rating", "passingYards") and cat.get("leaders"):
            top = cat["leaders"][0]
            star = (top.get("athlete") or {}).get("displayName", "")
            star_line = f"{star} {top.get('displayValue', '')} {cat.get('abbreviation', '').upper()}".strip()
            break
    return {
        "star": star, "star_line": star_line,
        "name": name,
        "short": team.get("shortDisplayName") or ath.get("shortName") or name,
        "abbr": team.get("abbreviation") or "",
        "score": str(c.get("score", "")).strip(),
        "winner": bool(c.get("winner")),
        "color": f"#{color}" if color else "",
        "alt": f"#{alt}" if alt else "",
        "home": c.get("homeAway") == "home",
    }


def _details(comp, sides):
    """Goal scorers etc. e.g. 'Saka 23' (ARS)'"""
    ids = {}
    for c in comp.get("competitors", []):
        ids[str((c.get("team") or {}).get("id"))] = (c.get("team") or {}).get("abbreviation", "")
    out = []
    for d in comp.get("details", [])[:12]:
        kind = (d.get("type") or {}).get("text", "")
        if not any(k in kind.lower() for k in ("goal", "penalty")) or "miss" in kind.lower():
            continue
        who = ", ".join(a.get("displayName", "") for a in d.get("athletesInvolved", [])[:1])
        clock = (d.get("clock") or {}).get("displayValue", "")
        extra = " (pen)" if "penalty" in kind.lower() else (" (OG)" if "own" in kind.lower() else "")
        out.append(f"{who} {clock}{extra} ({ids.get(str((d.get('team') or {}).get('id')), '')})".strip())
    return out


def fetch_results(cfg, state, lookback_days=0):
    """Return matches that JUST finished and were not posted yet. (lookback_days is only for testing)"""
    rc = cfg.get("results") or {}
    if not rc.get("enabled"):
        return []
    dates = [None] + [time.strftime("%Y%m%d", time.gmtime(time.time() - 86400 * d)) for d in range(1, lookback_days + 1)]
    jobs = [(s, lg, d) for s, leagues in (rc.get("leagues") or {}).items() for lg in leagues for d in dates]
    with ThreadPoolExecutor(max_workers=12) as pool:
        boards = list(pool.map(lambda j: _get(*j), jobs))

    seen = set(state.setdefault("results_seen", []))
    first_time = not state.get("results_init")
    now = time.time()
    found = []
    for sport, league, data, err in boards:
        if err or not data:
            continue
        lg = (data.get("leagues") or [{}])[0]
        league_name = lg.get("name") or lg.get("abbreviation") or league
        for ev in data.get("events", []):
            comps = ev.get("competitions", [])
            if sport == "mma" and comps:
                comps = [max(comps, key=lambda c: c.get("date", ""))]  # main event = last fight of the night
            if sport == "racing":
                comps = [c for c in comps if (c.get("type") or {}).get("abbreviation", "").lower() == "race"]
            for comp in comps:
                st = (comp.get("status") or {}).get("type") or {}
                if not st.get("completed"):
                    continue
                rid = f"{league}-{comp.get('id') or ev.get('id')}"
                if rid in seen:
                    continue
                start = _ts(comp.get("date") or ev.get("date", ""))
                if now - start > MAX_AGE_H.get(sport, 5) * 3600 + lookback_days * 86400:
                    seen.add(rid)  # too old: never post it
                    continue
                competitors = comp.get("competitors", [])
                if sport == "racing":
                    order = sorted(competitors, key=lambda c: c.get("order", 99))[:3]
                    sides = [_side(c) for c in order]
                    kind = "race"
                elif len(competitors) == 2:
                    kind = "fight" if sport == "mma" else "match"
                    sides = [_side(c) for c in competitors]
                    if kind == "fight":
                        sides.sort(key=lambda x: not x["winner"])  # winner first: "A def. B"
                        if not any(x["winner"] for x in sides):
                            continue
                    else:
                        sides.sort(key=lambda x: not x["home"])  # home team first
                else:
                    continue
                notes = " ".join(n.get("headline", "") for n in comp.get("notes", []))
                headline = ((comp.get("headlines") or [{}])[0]).get("description", "")
                found.append({
                    "id": rid, "sport": sport, "league": league, "league_name": league_name,
                    "event_name": ev.get("name", ""), "kind": kind, "sides": sides,
                    "status": st.get("shortDetail") or st.get("detail") or "Final",
                    "details": _details(comp, sides) if sport == "soccer" else [],
                    "notes": notes, "espn_headline": headline, "start": start,
                })
                seen.add(rid)
    state["results_seen"] = list(seen)[-3000:]
    if first_time:
        state["results_init"] = True
        log(f"Live results: first run, {len(found)} finished matches marked as already done")
        return []
    bad = [f"{s}/{lg}" for s, lg, d, e in boards if e]
    if bad:
        log(f"Scoreboards not reachable: {', '.join(bad)}")
    return found


def is_big(result, cfg):
    big = [b.lower() for b in (cfg.get("results") or {}).get("big_teams", [])]
    names = " ".join(s["name"].lower() for s in result["sides"])
    text = (result["notes"] + " " + result["league_name"]).lower()
    return (any(b in names for b in big) or "final" in text or result["kind"] in ("race",)
            or (result["kind"] == "fight"))


def result_story(r):
    """Turn a result into a 'story' (same shape as a news story) for captions/photos."""
    s = r["sides"]
    if r["kind"] == "race":
        title = f"{s[0]['name']} wins the {r['event_name']}"
    elif r["kind"] == "fight":
        w = next((x for x in s if x["winner"]), s[0])
        lose = next(x for x in s if x is not w)
        title = f"{w['name']} defeats {lose['name']} ({r['status']})"
    else:
        title = f"{s[0]['name']} {s[0]['score']}-{s[1]['score']} {s[1]['name']} ({r['league_name']})"
    lines = [f"Competition: {r['league_name']}", f"Event: {r['event_name']}", f"Status: {r['status']}"]
    for x in s:
        lines.append(f"{x['name']}: {x['score']}{' (winner)' if x['winner'] else ''}")
    if r["details"]:
        lines.append("Scorers: " + "; ".join(r["details"]))
    stars = [f"{x['star_line']} (for {x['name']})" for x in s if x.get("star_line")]
    if stars:
        lines.append("Top performers: " + "; ".join(stars))
    if r["notes"]:
        lines.append(f"Note: {r['notes']}")
    if r["espn_headline"]:
        lines.append(f"Report: {r['espn_headline']}")
    return {"id": "res-" + r["id"], "title": title, "summary": "\n".join(lines), "url": "",
            "source": "Full time", "sport": {"soccer": "football", "basketball": "basketball", "racing": "f1",
                                            "mma": "ufc", "football": "american-football"}.get(r["sport"], r["sport"]),
            "result": r, "breaking": True, "label": "FULL TIME" if r["kind"] == "match" else "RESULT"}
