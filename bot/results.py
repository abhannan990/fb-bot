"""Live scores: notices the moment a match ends, so a FULL TIME card can be posted at once.

Uses ESPN's public scoreboards (no key). Cricket (all current matches in one call), plus optional
football, NBA, NFL, UFC, F1 leagues.
"""
import datetime as dt
import re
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


# ---------------------------------------------------------------- cricket

CRICKET_URL = "https://site.api.espn.com/apis/v2/scoreboard/header"
# ESPN often has no colour for cricket teams: national colours so the card is not grey
CRICKET_COLORS = {
    "pakistan": ("#01411C", "#FFFFFF"), "india": ("#1C4FA1", "#FF9933"), "australia": ("#FFCD00", "#00843D"),
    "england": ("#002E5D", "#E30613"), "south africa": ("#007A4D", "#FFB612"), "new zealand": ("#111111", "#FFFFFF"),
    "sri lanka": ("#0B2D7A", "#FFBE29"), "bangladesh": ("#006A4E", "#F42A41"), "afghanistan": ("#0066B3", "#D32011"),
    "west indies": ("#7B0041", "#FFC72C"), "ireland": ("#169B62", "#FFFFFF"), "zimbabwe": ("#D40000", "#FCE300"),
    "lahore qalandars": ("#00A651", "#E31B23"), "karachi kings": ("#0072CE", "#FFFFFF"),
    "islamabad united": ("#E4002B", "#000000"), "peshawar zalmi": ("#FFD200", "#000000"),
    "quetta gladiators": ("#5C2D91", "#FFD200"), "multan sultans": ("#5DB648", "#003B71"),
}


def _cricket_side(c):
    name = c.get("displayName") or c.get("name") or "?"
    score = re.sub(r",?\s*target \d+", "", str(c.get("score") or "")).replace("()", "").strip()
    score = re.sub(r"/\d+ ov\)", " ov)", score)  # "(47.4/50 ov)" -> "(47.4 ov)"
    col = c.get("color") or ""
    key = re.sub(r"\s+(women|under-19s|a)$", "", name.lower())
    fallback = CRICKET_COLORS.get(key, ("", ""))
    return {"star": "", "star_line": "", "name": name,
            "short": name if len(name) <= 14 else (c.get("abbreviation") or c.get("name") or name),
            "abbr": c.get("abbreviation") or "", "score": score, "winner": bool(c.get("winner")),
            "color": (col if col.startswith("#") else f"#{col}") if col else fallback[0], "alt": fallback[1],
            "home": c.get("homeAway") == "home"}


def cricket_wanted(league_name, event, sides, cc):
    """Pakistan-first filter: Pakistan teams always; men's internationals; big leagues (PSL, IPL, BBL...)."""
    names = " ".join(x["name"].lower() for x in sides)
    lg = league_name.lower()
    for t in cc.get("always_teams", ["Pakistan"]):  # "Pakistan", "Pakistan A", "Pakistan Shaheens", "Pakistan Women"...
        pat = rf"{re.escape(t.lower())}( a| shaheens| women| under-19s| u19| under-19s women| women under-19s)?"
        if any(re.fullmatch(pat, x["name"].lower().strip()) for x in sides):
            return True
    youth_or_women = any(w in names or w in lg for w in ("women", "under-19", "u19", "under 19"))
    if youth_or_women:
        return False
    if str((event.get("class") or {}).get("internationalClassId", "0")) not in ("", "0"):
        return True  # Test / ODI / T20I
    return any(k.lower() in lg for k in cc.get("leagues", []))


def fetch_cricket(cfg, state, raw=False, lookback_days=0):
    """Finished cricket matches (one ESPN call covers every series). raw=True: every finished match, no filter."""
    cc = (cfg.get("results") or {}).get("cricket") or {}
    try:
        r = requests.get(CRICKET_URL, params={"sport": "cricket", "lang": "en", "region": "pk"}, timeout=15,
                         headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        log(f"Cricket scores not reachable: {str(e)[:80]}")
        return [], 0
    seen = set(state.setdefault("results_seen", []))
    now, found, total = time.time(), [], 0
    for lg in (data.get("sports") or [{}])[0].get("leagues", []):
        abbr, lname = lg.get("abbreviation") or "", lg.get("name") or ""
        league_name = abbr if abbr and len(abbr) <= 24 else lname
        for ev in lg.get("events", []):
            total += 1
            fs = ev.get("fullStatus") or {}
            if ev.get("status") != "post" and (fs.get("type") or {}).get("state") != "post":
                continue
            summary = fs.get("longSummary") or fs.get("summary") or ev.get("summary") or ""
            if re.search(r"abandon|no result|cancel|postpone|called off", summary, re.I):
                continue
            rid = f"cricket-{ev.get('id')}"
            if rid in seen and not raw:
                continue
            sides = [_cricket_side(c) for c in ev.get("competitors", [])]
            if len(sides) != 2:
                continue
            if not raw and not cricket_wanted(lname, ev, sides, cc):
                seen.add(rid)
                continue
            fmt = (ev.get("class") or {}).get("eventType") or ev.get("eventType") or ""
            start = _ts(ev.get("date", ""))
            max_h = {"T20": 10, "ODI": 16}.get(fmt, 6 * 24)  # Tests / first-class run for days
            if now - start > max_h * 3600 + lookback_days * 86400 and not raw:
                seen.add(rid)
                continue
            sides.sort(key=lambda x: not x["home"])
            found.append({
                "id": rid, "sport": "cricket", "league": lg.get("id", ""), "league_name": league_name,
                "series": lname, "event_name": ev.get("name", ""), "kind": "cricket", "sides": sides,
                "status": summary or "Result", "summary_line": summary, "format": fmt,
                "match_title": ev.get("title", ""), "venue": ev.get("location", ""),
                "international": str((ev.get("class") or {}).get("internationalClassId", "0")) not in ("", "0"),
                "details": [], "notes": ev.get("description", ""),
                "espn_headline": "", "start": start,
            })
            seen.add(rid)
    state["results_seen"] = list(seen)[-3000:]
    return found, total


def fetch_results(cfg, state, lookback_days=0):
    """Return matches that JUST finished and were not posted yet. (lookback_days is only for testing)"""
    rc = cfg.get("results") or {}
    if not rc.get("enabled"):
        return []
    cricket = []
    if (rc.get("cricket") or {}).get("enabled"):
        first = not state.get("cricket_init")
        cricket, _ = fetch_cricket(cfg, state, lookback_days=lookback_days)
        if lookback_days and not cricket:  # demo / test: nothing big finished lately, show any real result
            cricket, _ = fetch_cricket(cfg, state, raw=True)
        if first and not lookback_days:
            state["cricket_init"] = True
            log(f"Cricket results: first run, {len(cricket)} finished matches marked as already done")
            cricket = []
    if not rc.get("leagues"):
        return cricket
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
        return cricket
    bad = [f"{s}/{lg}" for s, lg, d, e in boards if e]
    if bad:
        log(f"Scoreboards not reachable: {', '.join(bad)}")
    return cricket + found


def is_big(result, cfg):
    big = [b.lower() for b in (cfg.get("results") or {}).get("big_teams", [])]
    names = " ".join(s["name"].lower() for s in result["sides"])
    text = (result["notes"] + " " + result["league_name"]).lower()
    if result["kind"] == "cricket":
        return any(b in names for b in big) or bool(re.search(r"\bfinal\b", text)) or "world cup" in text
    return (any(b in names for b in big) or "final" in text or result["kind"] in ("race",)
            or (result["kind"] == "fight"))


def result_story(r):
    """Turn a result into a 'story' (same shape as a news story) for captions/photos."""
    s = r["sides"]
    if r["kind"] == "cricket":
        title = r["summary_line"] or f"{s[0]['name']} v {s[1]['name']}"
    elif r["kind"] == "race":
        title = f"{s[0]['name']} wins the {r['event_name']}"
    elif r["kind"] == "fight":
        w = next((x for x in s if x["winner"]), s[0])
        lose = next(x for x in s if x is not w)
        title = f"{w['name']} defeats {lose['name']} ({r['status']})"
    else:
        title = f"{s[0]['name']} {s[0]['score']}-{s[1]['score']} {s[1]['name']} ({r['league_name']})"
    lines = [f"Competition: {r.get('series') or r['league_name']}", f"Event: {r['event_name']}", f"Status: {r['status']}"]
    if r["kind"] == "cricket":
        lines += [f"Match: {r['match_title']} ({r['format']})", f"Venue: {r['venue']}"]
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
            "source": "Result" if r["kind"] == "cricket" else "Full time", "sport": {"soccer": "football", "basketball": "basketball", "racing": "f1",
                                            "mma": "ufc", "football": "american-football"}.get(r["sport"], r["sport"]),
            "result": r, "breaking": True, "label": "FULL TIME" if r["kind"] == "match" else "RESULT"}

