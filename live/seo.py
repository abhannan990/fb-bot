"""Search words for every live video: title, description and YouTube tags, for any match.

Covers how people really search: both team names and their short codes in both orders ("SA vs BAN",
"BAN vs SA"), the tournament's full and short name and its other names (ILT20 / DP World ILT20), the format
(T20 / T20I / ODI / Test), the match number ("3rd ODI", "23rd Match"), the year and season, the venue's city.
No "live streaming" or "highlights" claims: the stream is score graphics and commentary, not match footage
(YouTube's misleading-metadata rule).
"""
import datetime
import os
import re

HINDI = os.environ.get("LIVE_LANG", "en").lower() in ("hi", "ur")   # Hindi/Urdu commentary: say so in titles and search words
COMM = "Hindi Commentary" if HINDI else "Commentary"

ALIASES = {
    "ILT20": ["DP World ILT20", "International League T20", "UAE T20 League", "ILT 20"],
    "PSL": ["Pakistan Super League", "HBL PSL"], "IPL": ["Indian Premier League", "TATA IPL"],
    "BBL": ["Big Bash League", "Big Bash", "KFC BBL"], "SA20": ["SA20 League", "Betway SA20"],
    "CPL": ["Caribbean Premier League", "Republic Bank CPL"], "BPL": ["Bangladesh Premier League"],
    "LPL": ["Lanka Premier League"], "MLC": ["Major League Cricket"], "The Hundred": ["Hundred"],
}
SHORTS = {"international league t20": "ILT20", "pakistan super league": "PSL", "indian premier league": "IPL",
          "big bash league": "BBL", "caribbean premier league": "CPL", "bangladesh premier league": "BPL",
          "lanka premier league": "LPL", "major league cricket": "MLC", "sa20": "SA20", "the hundred": "The Hundred"}
COUNTRY = {"south africa": "SA", "bangladesh": "BAN", "pakistan": "PAK", "india": "IND", "australia": "AUS",
           "england": "ENG", "new zealand": "NZ", "sri lanka": "SL", "afghanistan": "AFG", "west indies": "WI",
           "ireland": "IRE", "zimbabwe": "ZIM", "netherlands": "NED", "scotland": "SCO", "nepal": "NEP",
           "united arab emirates": "UAE", "oman": "OMA", "usa": "USA", "united states of america": "USA"}


def _teams(info):
    out = []
    for t in (info.get("teams") or [])[:2]:
        nm = t.get("name") or ""
        ab = COUNTRY.get(nm.lower()) or (t.get("abbr") or "").upper() or \
            "".join(w[0] for w in nm.split() if w[:1].isalnum()).upper()
        out.append((nm, ab))
    return out


def _league(info):
    league = info.get("league") or info.get("title") or ""
    clean = re.sub(r"\s*\([^)]*\)", "", re.sub(r"\b(19|20)\d\d(/\d+)?\b", "", league)).strip(" -,")
    m = re.search(r"\(([^)]+)\)", league)
    short = m.group(1) if m else next((v for k, v in SHORTS.items() if k in clean.lower()), "")
    season = re.search(r"\b(20\d\d(?:/\d\d)?)\b", league)
    return clean, short, season.group(1).replace("/", "-") if season else str(datetime.date.today().year)


def _fmt(info):
    text = f"{info.get('format') or ''} {info.get('description') or ''}".lower()
    if "test" in text:
        return "Test"
    if "odi" in text or "one-day" in text:
        return "ODI"
    if "t20i" in text:
        return "T20I"
    if "t10" in text:
        return "T10"
    return "T20"


def _match_no(info):
    d = info.get("description") or ""
    m = re.search(r"\b(\d+(?:st|nd|rd|th) (?:ODI|T20I|Test|Match|T20)|Final|Qualifier \d|Eliminator|Semi-?final)\b", d, re.I)
    return m.group(1) if m else ""


def _bilateral(info):
    return all(nm.lower() in COUNTRY for nm, _ in _teams(info))


def title(info):
    (a, aa), (b, bb) = (_teams(info) + [("", ""), ("", "")])[:2]
    full, short, season = _league(info)
    fmt, no = _fmt(info), _match_no(info)
    year = season[:4]
    comp = f"{no or fmt} {year}" if _bilateral(info) else f"{short or full} {year}" + (f" {no}" if no else "")
    inn = (info.get("innings_label") or "").upper()  # e.g. "SECOND INNINGS" when each innings gets its own video
    head = f"🔴 LIVE {a} vs {b}" + (f" {inn}" if inn else "") if a and b else (info.get("title") or "Live Cricket")
    parts = [head, f"{aa} vs {bb} {comp}".strip() if aa else comp, f"Live Score & {COMM}"]
    t = " | ".join(p for p in parts if p)
    if len(t) > 100:
        t = " | ".join(p for p in parts[:2] if p)
    if len(t) > 100:
        t = f"🔴 LIVE {aa} vs {bb}{' ' + inn if inn else ''} | {comp}"[:100]
    return t.replace("<", "").replace(">", "")


def keywords(info):
    """Search phrases, most important first."""
    (a, aa), (b, bb) = (_teams(info) + [("", ""), ("", "")])[:2]
    full, short, season = _league(info)
    fmt, no = _fmt(info), _match_no(info)
    year = season[:4]
    S = "" if _bilateral(info) else (short or full)
    city = (info.get("venue") or "").split(",")[-1].strip()
    kw = [f"{a} vs {b}", f"{aa} vs {bb}", f"{bb} vs {aa}", f"{b} vs {a}", f"{a} vs {b} live", f"{aa} vs {bb} live",
          f"{aa} vs {bb} live score", f"{a} vs {b} live score", f"{aa} vs {bb} {no}".strip(), f"{a} vs {b} {fmt}",
          f"{aa} vs {bb} {fmt} live", f"{a} vs {b} {year}", f"{aa} vs {bb} today match"]
    if S:
        kw += [f"{S} live", f"{S} {year}", f"{S} {year} live", f"{S} live score", f"{S} today match", f"{S} {season}",
               f"{S} live match today", f"{full} live" if full and full != S else ""]
        kw += [x for al in ALIASES.get(S, []) for x in (al, f"{al} live")]
    if _bilateral(info):
        kw += [f"{aa} vs {bb} {fmt} series", f"{a} vs {b} {fmt} series {year}", f"{full} live" if full else ""]
    kw += [f"{fmt} live", f"{fmt} cricket live", f"{fmt} match today", "cricket live", "live cricket", "cricket live today",
           "live cricket score", "cricket score", "cricket live match", "cricket match today", "ball by ball commentary", "cricket commentary", "today cricket match",
           f"{a} cricket", f"{b} cricket", a, b, aa, bb, f"cricket {city}" if city else ""]
    if HINDI:
        kw[1:1] = [f"{aa} vs {bb} hindi commentary", f"{a} vs {b} live hindi", f"{aa} vs {bb} aaj ka match"]
        kw += ["hindi commentary", "cricket live hindi", "live cricket hindi commentary", "aaj ka match", "aaj ka match live"]
    seen, out = set(), []
    for k in kw:
        k = re.sub(r"\s+", " ", k or "").strip()
        if k and k.lower() not in seen:
            seen.add(k.lower())
            out.append(k)
    return out


def tags(info, limit=480):
    """YouTube tags (the box under the description in YouTube Studio): fits YouTube's 500-character limit.
    Short, high-value tags first, then the longer phrases."""
    (a, aa), (b, bb) = (_teams(info) + [("", ""), ("", "")])[:2]
    full, short, season = _league(info)
    fmt, no, year = _fmt(info), _match_no(info), season[:4]
    S = "" if _bilateral(info) else (short or full)
    core = [f"{aa} vs {bb}", f"{bb} vs {aa}", f"{a} vs {b}", f"{b} vs {a}", S, *ALIASES.get(S, [])[:2], fmt,
            f"{S} {year}" if S else f"{aa} vs {bb} {fmt}", f"{aa} vs {bb} live", f"{a} vs {b} live", "cricket",
            "cricket live", "live cricket", "cricket live today", "live cricket match", "cricket match",
            "live cricket score", "cricket score", "live score", f"{fmt} cricket", f"{fmt} cricket live", a, b, f"{aa} vs {bb} {no}" if no else "",
            "ball by ball commentary", "today match"]
    if HINDI:
        core[4:4] = [f"{aa} vs {bb} hindi commentary", "hindi commentary", "cricket live hindi"]
    out, n, seen = [], 0, set()
    for k in [c for c in core if c and c.strip()] + keywords(info):
        if k.lower() in seen:
            continue
        seen.add(k.lower())
        k = k.replace(",", " ").replace("<", "").replace(">", "")[:100]
        cost = len(k) + (2 if " " in k else 0) + 1
        if n + cost > limit:
            continue
        out.append(k)
        n += cost
    return out


def _side(x, X, y, Y, S, no, fmt, year):
    """One block of search lines for one team order, the way rival channels list them."""
    v = f"{x} vs {y}"
    return [s for s in [f"{v} live", f"{v} live match today", f"{v} live match", f"{v} live score", f"{v} live score today",
            f"{v} live commentary", f"{v} hindi commentary" if HINDI else "", f"{v} today match", f"{v} {no} live" if no else f"{v} {fmt} live",
            f"{v} playing 11", f"{v} toss today", f"{v} pitch report", f"{v} ball by ball",
            f"{X} vs {Y} live today", f"{v} {S} {year}" if S else f"{v} {fmt} {year}",
            f"{X} cricket live match", f"{v} cricket live"] if s]


def description(info):
    (a, aa), (b, bb) = (_teams(info) + [("", ""), ("", "")])[:2]
    full, short, season = _league(info)
    fmt, no = _fmt(info), _match_no(info)
    S = short or full
    hashtag = lambda x: "#" + re.sub(r"[^A-Za-z0-9]", "", x)
    S = "" if _bilateral(info) else S
    hs = [hashtag(f"{aa}vs{bb}"), hashtag(S) if S else "", hashtag(f"{S}{season[:4]}") if S else "",
          hashtag(f"{fmt}Cricket"), "#CricketLive", "#HindiCommentary" if HINDI else "", "#LiveScore", hashtag(a), hashtag(b)]
    where = f" at {info['venue']}" if info.get("venue") else ""
    year = season[:4]
    lo = lambda x: x.lower()
    blocks = ["\n".join(_side(lo(aa), lo(a), lo(bb), lo(b), lo(S), lo(no), lo(fmt), year)),
              "\n".join(_side(lo(bb), lo(b), lo(aa), lo(a), lo(S), lo(no), lo(fmt), year))]
    return (f"{a} vs {b} live ({aa} vs {bb}){', ' + no if no else ''}{', ' + full if full and not _bilateral(info) else ''}"
            f" {season}{where}.\n"
            f"Live score, ball-by-ball commentary, run rate, partnership and win chance for every ball of this {fmt} match.\n\n"
            "IN THIS LIVE STREAM: live score, playing 11, toss, pitch report, partnerships, run rate and "
            "non-stop " + ("commentary in Hindi" if HINDI else "commentary") + ".\n\n" + "\n\n".join(blocks) + "\n\n"
            + " | ".join(keywords(info)[:20]) + "\n\n" + " ".join(dict.fromkeys(h for h in hs if len(h) > 1))
            + "\n\nSubscribe to AH CRICKET for every top match live.")
