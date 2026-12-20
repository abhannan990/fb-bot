"""Who captains a team in this series, when ESPN has not named it yet: asked to an AI model with web search
(Gemini with Google Search), or else Groq from its own knowledge. Answers are kept in data/captains.json."""
import json
import os
import re
import time

import requests

from bot.util import log

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "data", "captains.json")
DAYS = 7          # ask again after a week (captains change between series)


def _load():
    try:
        with open(CACHE) as f:
            return json.load(f)
    except Exception:
        return {}


def _save(c):
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with open(CACHE, "w") as f:
        json.dump(c, f, indent=1, sort_keys=True, ensure_ascii=False)


def _json(txt):
    i = (txt or "").find("{")
    if i < 0:
        return {}
    try:
        obj, _ = json.JSONDecoder().raw_decode(txt[i:])
        return obj if isinstance(obj, dict) else {}
    except Exception:
        return {}


def _gemini(prompt):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return {}
    for model in ("gemini-flash-latest", "gemini-3.5-flash", "gemini-flash-lite-latest"):
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                              params={"key": key}, timeout=60, json={
                                  "contents": [{"parts": [{"text": prompt}]}],
                                  "tools": [{"google_search": {}}]})
            if r.status_code != 200:
                log(f"captain: Gemini {model} {r.status_code} {r.text[:120]}")
                continue
            parts = ((r.json().get("candidates") or [{}])[0].get("content") or {}).get("parts") or []
            j = _json(" ".join(p.get("text", "") for p in parts))
            if j:
                return j
        except Exception as e:
            log(f"captain: Gemini {model} failed: {str(e)[:80]}")
    return {}


def _groq(prompt):
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        return {}
    for model, tools in (("openai/gpt-oss-120b", [{"type": "browser_search"}]), ("openai/gpt-oss-120b", None),
                         ("openai/gpt-oss-20b", None)):
        try:
            body = {"model": model, "temperature": 0, "max_tokens": 2000,
                    "messages": [{"role": "user", "content": prompt}]}
            if tools:
                body["tools"] = tools          # Groq's built-in web search for gpt-oss
            r = requests.post("https://api.groq.com/openai/v1/chat/completions", timeout=60,
                              headers={"Authorization": f"Bearer {key}"}, json=body)
            if r.status_code != 200:
                log(f"captain: Groq {model} {r.status_code} {r.text[:120]}")
                continue
            txt = r.json()["choices"][0]["message"].get("content") or ""
            j = _json(txt)
            log(f"captain: Groq {model}{' + search' if tools else ''}: {txt[:150]!r}")
            if j:
                return j
        except Exception as e:
            log(f"captain: Groq {model} failed: {str(e)[:80]}")
    return {}


WIKI = "https://en.wikipedia.org/w/api.php"
UA = {"User-Agent": "AHCricketBot/1.0 (live score stream)"}


def _wiki(info, teams):
    """Bilateral series: the captains from the tour's Wikipedia infobox (team1_tests_captain = [[Pat Cummins]])."""
    fmt = (info.get("format") or "") + " " + (info.get("description") or "")
    kind = "test" if re.search(r"test", fmt, re.I) else "odi" if re.search(r"odi|one.day", fmt, re.I) else "t20"
    season = re.search(r"(19|20)\d\d", info.get("league", "") + " " + info.get("start", ""))
    q = f"{teams[1]} cricket team in {teams[0]} {season.group(0) if season else ''}"
    try:
        j = requests.get(WIKI, headers=UA, timeout=20, params={"action": "query", "list": "search", "srsearch": q,
                                                              "srlimit": 4, "format": "json"}).json()
        titles = [x["title"] for x in j.get("query", {}).get("search", [])]
    except Exception as e:
        log(f"captain: Wikipedia search failed: {e}")
        return {}
    for title in titles:
        if not all(t.split()[0].lower() in title.lower() for t in teams):
            continue
        try:
            j = requests.get(WIKI, headers=UA, timeout=20, params={"action": "parse", "page": title, "prop": "wikitext",
                                                                  "format": "json", "section": 0}).json()
            wt = j["parse"]["wikitext"]["*"]
        except Exception:
            continue
        fields = dict((k.strip().lower(), v.strip()) for k, v in re.findall(r"\n\s*\|\s*([\w ]+?)\s*=\s*([^\n]*)", wt))
        names = {}
        for n in (1, 2):
            side = fields.get(f"team{n}_name") or fields.get(f"team{n}") or ""
            cap = ""
            for k, v in fields.items():
                if k.startswith(f"team{n}") and "captain" in k and kind in k.replace("twenty20", "t20").replace("t20is", "t20"):
                    cap = v
            cap = cap or next((v for k, v in fields.items() if k.startswith(f"team{n}") and "captain" in k), "")
            m = re.search(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]", cap)
            cap = (m.group(1) if m else re.sub(r"<[^>]+>|\{\{[^}]*\}\}", "", cap)).strip()
            team = next((t for t in teams if t.lower() in side.lower() or
                         (seo_code(t) and re.search(rf"\b{seo_code(t)}\b", side))), None)
            if team and cap:
                names[team] = cap
        log(f"captain: Wikipedia '{title}': {names}")
        if names:
            return names
    return {}


def seo_code(team):
    from live.seo import COUNTRY
    return COUNTRY.get((team or "").lower())


def ask(info):
    """{team name: captain} for both teams of this match ({} for a team the AI does not know)."""
    teams = [t["name"] for t in info.get("teams", [])][:2]
    if len(teams) != 2:
        return {}
    series = re.sub(r"\s+", " ", f"{info.get('league', '')} {info.get('description', '')}").strip()
    key = f"{teams[0]}|{teams[1]}|{info.get('league', '')}"
    cache = _load()
    hit = cache.get(key)
    if hit and time.time() - hit.get("t", 0) < DAYS * 86400:
        return hit.get("captains", {})
    prompt = (f"Cricket match: {teams[0]} vs {teams[1]}, {series}, starting {info.get('start', '')[:10]}.\n"
              "Search the web for the latest news. Who captains each team in THIS match / series (the current "
              "captain, not a former one)? Answer only JSON: "
              f'{{"{teams[0]}": "full name", "{teams[1]}": "full name"}}. Use "" when you are not sure.')
    j, src = _wiki(info, teams), "Wikipedia"
    if not j:
        j, src = _gemini(prompt), "Gemini + Google Search"
    if not any(str(v).strip() for v in (j or {}).values()):
        j, src = _groq(prompt.replace("Search the web for the latest news. ", "")), "Groq"
    out = {t: str(j.get(t) or "").strip() for t in teams if str(j.get(t) or "").strip()}
    # a name we can check against the squad must be in it (no made-up captains)
    for t in list(out):
        squad = (info.get("rosters") or {}).get(t) or []
        if squad and not any(out[t].split()[-1].lower() in n.lower() for n in squad):
            log(f"captain: {out[t]} not in the {t} squad, ignored")
            out.pop(t)
    log(f"captains ({src}): {out}")
    if out:
        cache[key] = {"captains": out, "t": int(time.time()), "source": src}
        _save(cache)
    return out
