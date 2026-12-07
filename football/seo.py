"""Title, description and YouTube tags for a football live video (how people search: both team names and short
names in both orders, the competition and its other names, "live score", "today match", the season).
Never claims match footage: the stream is score graphics and commentary (YouTube's misleading-metadata rule)."""
import datetime
import re

ALIASES = {
    "Premier League": ["EPL", "English Premier League", "PL"],
    "UEFA Champions League": ["Champions League", "UCL"],
    "La Liga": ["LaLiga", "Spanish League"],
    "Serie A": ["Italian Serie A"],
    "Bundesliga": ["German Bundesliga"],
    "Ligue 1": ["French Ligue 1"],
    "Saudi Pro League": ["Roshn Saudi League", "SPL"],
    "UEFA Europa League": ["Europa League", "UEL"],
    "FA Cup": ["Emirates FA Cup"],
    "Carabao Cup": ["EFL Cup", "League Cup"],
    "Copa del Rey": ["Spanish Cup"],
    "FIFA World Cup": ["World Cup"],
}
NICK = {"Manchester United": "Man United", "Manchester City": "Man City", "Tottenham Hotspur": "Tottenham",
        "Paris Saint-Germain": "PSG", "Internazionale": "Inter Milan", "Atlético Madrid": "Atletico Madrid",
        "Bayern Munich": "Bayern", "Borussia Dortmund": "Dortmund", "Newcastle United": "Newcastle",
        "Wolverhampton Wanderers": "Wolves", "Brighton & Hove Albion": "Brighton", "West Ham United": "West Ham"}


def season(info):
    d = datetime.date.today()
    y = d.year if d.month >= 7 else d.year - 1
    return f"{y}/{str(y + 1)[2:]}"


def _t(info):
    out = []
    for t in (info.get("teams") or [])[:2]:
        nm = t.get("name") or ""
        out.append((NICK.get(nm, nm), (t.get("abbr") or nm[:3]).upper(), nm))
    return out + [("", "", "")] * (2 - len(out))


def title(info):
    (a, aa, _), (b, bb, _) = _t(info)
    comp = info.get("league") or ""
    s = season(info)
    parts = [f"{a} vs {b} Live", f"{comp} {s}".strip(), "Live Score & Commentary"]
    t = " | ".join(p for p in parts if p)
    if len(t) > 100:
        t = f"{a} vs {b} Live | {comp} | Live Score"
    if len(t) > 100:
        t = f"{aa} vs {bb} Live | {comp}"
    return t[:100].replace("<", "").replace(">", "")


def keywords(info):
    (a, aa, af), (b, bb, bf) = _t(info)
    comp = info.get("league") or ""
    s = season(info)
    yr = s[:4]
    al = ALIASES.get(comp, [])
    kw = [f"{a} vs {b}", f"{b} vs {a}", f"{a} vs {b} live", f"{aa} vs {bb}", f"{bb} vs {aa}", f"{a} vs {b} live score",
          f"{af} vs {bf}", f"{a} vs {b} today", f"{a} vs {b} {yr}", f"{a} vs {b} live match", f"{aa} vs {bb} live",
          f"{comp} live", f"{comp} live score", f"{comp} {s}", f"{comp} today match", f"{comp} live match today"]
    kw += [x for n in al for x in (n, f"{n} live")]
    kw += ["football live", "live football", "football live score", "live football match today", "football match today",
           "soccer live", "live score", "football commentary", f"{a} live", f"{b} live", a, b, af, bf]
    seen, out = set(), []
    for k in kw:
        k = re.sub(r"\s+", " ", k or "").strip()
        if k and k.lower() not in seen:
            seen.add(k.lower())
            out.append(k)
    return out


def tags(info, limit=480):
    out, n = [], 0
    for k in keywords(info):
        k = k.replace(",", " ").replace("<", "").replace(">", "")[:100]
        cost = len(k) + (2 if " " in k else 0) + 1
        if n + cost > limit:
            continue
        out.append(k)
        n += cost
    return out


def description(info, kickoff_pkt=""):
    (a, aa, af), (b, bb, bf) = _t(info)
    comp = info.get("league") or ""
    tag = lambda x: "#" + re.sub(r"[^A-Za-z0-9]", "", x)
    where = f" at {info['venue']}" if info.get("venue") else ""
    when = f"Kick-off: {kickoff_pkt} (Pakistan time).\n" if kickoff_pkt else ""
    hs = [tag(f"{a}vs{b}"), tag(comp), tag(a), tag(b), "#FootballLive", "#LiveScore"] + [tag(x) for x in ALIASES.get(comp, [])[:1]]
    return (f"{af} vs {bf} live, {comp} {season(info)}{where}.\n{when}"
            "Live score, goals, cards, substitutions, possession and shots, with live commentary for the whole match.\n\n"
            "What you see: our own live score graphics and AI commentary from live match data (no match footage).\n\n"
            + " | ".join(keywords(info)[:25]) + "\n\n" + " ".join(dict.fromkeys(hs)) +
            "\n\nCommentary is AI-generated from live match data.")
