"""The narration, written by the free Gemini / Groq models from the facts only, with a built-in script when the
free limits are used up. One call per video, so the free daily limits go a long way.

The script is a list of scenes; each scene names one visual that the renderer knows how to draw.
"""
import json
import os
import re
import time

import requests

from bot.util import log

SCENES = {
    "title": "HOOK. A spinning 3D Earth flies to the two countries. Use for the opening line only: the most surprising question or claim.",
    "overlay": "the smaller country is lifted and dropped on top of the bigger one at TRUE scale, real satellite terrain. The key visual: use it once, early.",
    "fit": "copies of the smaller country pop up one by one to show how many fit inside the bigger one (uses times_bigger).",
    "compare": "two growing columns for one metric. Needs \"metric\": one of area, population, density, gdp, gdp_per_person, life_expectancy, highest_m (only metrics that have numbers for BOTH countries).",
    "fact": "one country's satellite shape with one big counting number. Needs \"country\" (exact name), \"metric\" (as above) and a 1-3 word \"headline\".",
    "locate": "the globe turns from one country to the other with an arc between them (uses distance_km).",
    "outro": "the globe spins slowly with both countries lit; one question for the comments. Last scene only.",
}

SYSTEM = f"""You write the voice-over for a YouTube Short / Facebook Reel that compares two countries with a 3D globe,
satellite maps and animated charts. Audience: international, curious, scrolling fast. Style: a top geography Shorts
narrator: confident, warm, surprising, ONE continuous story that flows from line to line.
Rules:
- Use ONLY the facts given. Say numbers exactly as written in the facts (you may drop the word "about" or "people").
  Never invent a number, date, ranking or claim. No politics, no borders or disputes, no religion, no insults.
- 105 to 135 words in total (it must stay under 55 seconds when read).
- FLOW: this is read in one take, so it must sound like natural speech, not a list. Link ideas with words like
  "and", "but", "so", "which means", "now", "here's the thing". Mix sentence lengths (6 to 24 words). Never two
  short choppy sentences in a row. No sentence fragments like "Pakistan. Huge." Each scene's text continues from the
  previous one.
- Scene 1 is "title": a hook that makes people stay, under 14 words (a bold question or a surprising claim).
  When the facts include "on_usual_map", that illusion IS the hook: open with how the usual map fools people.
- Retell the facts in your own spoken words; never copy a fact sentence. Say "the average income" or "the
  economy", never "GDP". Round big numbers the way people speak ("about 57 thousand people").
- Build to a twist that flips the first impression (for example, the economy or density tells the opposite story).
- The last scene is "outro": one question that gets comments, then "Follow for more."
- 5 to 7 scenes, no scene type more than twice. Each scene has "say" (1 to 3 sentences matching its visual):
{json.dumps(SCENES, indent=1)}
STYLE EXAMPLE (a different pair; never copy its numbers or sentences, only the rhythm and the way it flows):
title: "Canada looks like a giant on every map you've seen, but is it really that big?"
overlay: "So let's take India and lay it right on top of Canada at true scale, and suddenly the giant doesn't look so lonely."
fit: "Canada is still about three times bigger, which means you could squeeze India inside it three times over."
compare: "But here's where it flips, because India packs in about 1.4 billion people while Canada has around 40 million, so the bigger country is almost empty."
outro: "So which one would you rather live in, the giant or the crowd? Tell me in the comments, and follow for more."
Also return "title" (a YouTube title under 70 characters, curiosity-driven, no clickbait lies), "headline" (on-screen
hook, 2 to 6 words, CAPITALS ok) and "tags" (8 to 12 search keywords).
Answer only with JSON: {{"title": "...", "headline": "...", "tags": [...], "scenes": [{{"type": "...", "say": "...", ...}}]}}"""


def _gemini(prompt, system=None):
    key = os.environ.get("GEMINI_EXPLAINER_KEY") or os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    models = [m.strip() for m in os.environ.get("EXPLAINER_GEMINI_MODELS", "gemini-flash-latest,gemini-flash-lite-latest").split(",") if m.strip()]
    for model in models:
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                              params={"key": key}, timeout=200, json={
                                  "systemInstruction": {"parts": [{"text": system or SYSTEM}]},
                                  "contents": [{"parts": [{"text": prompt}]}],
                                  "generationConfig": {"temperature": 0.9, "responseMimeType": "application/json"}})
            if r.status_code >= 500:      # busy: one more try after a pause
                time.sleep(15)
                r = requests.post(r.url, timeout=200, json=json.loads(r.request.body))
            if r.status_code == 429:
                log(f"Gemini {model}: free limit reached")
                continue
            r.raise_for_status()
            txt = "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"])
            log(f"Script written by {model}")
            _gemini.last_model = model
            return txt
        except Exception as e:
            log(f"Gemini {model} failed: {str(e)[:120]}")
    return None


def _cloudflare(prompt, system=None):
    """Kimi K2.5 (open weights, among the best open models for writing) on Cloudflare Workers AI's free daily
    allowance: about 30 scripts a day at no cost."""
    acct, tok = os.environ.get("CF_ACCOUNT_ID"), os.environ.get("CF_API_TOKEN")
    if not (acct and tok):
        return None
    models = [m.strip() for m in os.environ.get("EXPLAINER_CF_MODELS", "@cf/openai/gpt-oss-120b,@cf/qwen/qwen3.8-27b,@cf/zai-org/glm-4.7-flash").split(",") if m.strip()]
    start = _cloudflare.turn % len(models)        # each call starts at the next model, so drafts differ
    _cloudflare.turn += 1
    for model in models[start:] + models[:start]:
        try:
            r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/v1/chat/completions",
                              headers={"Authorization": f"Bearer {tok}"}, timeout=240,
                              json={"model": model, "temperature": 0.9, "max_tokens": 6000,
                                    "messages": [{"role": "system", "content": system or SYSTEM}, {"role": "user", "content": prompt}]})
            if r.status_code == 429 or "daily free allocation" in r.text.lower():
                log(f"Cloudflare {model}: free limit reached")
                continue
            r.raise_for_status()
            ch = r.json()["choices"][0]
            txt = (ch.get("message") or {}).get("content") or ""
            if "{" not in txt:      # thinking models can spend every token on thinking and return no answer
                log(f"Cloudflare {model}: no script in the answer (finish {ch.get('finish_reason')}, {len(txt)} chars)")
                continue
            log(f"Script written by Cloudflare {model}")
            _cloudflare.last_model = model
            return txt
        except Exception as e:
            log(f"Cloudflare {model} failed: {str(e)[:160]}")
    return None


_cloudflare.turn = 0


def _openrouter(prompt, system=None):
    """OpenRouter's free models (50 requests a day on a free key)."""
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        return None
    for model in [m.strip() for m in os.environ.get("EXPLAINER_OR_MODELS", "openai/gpt-oss-120b:free").split(",") if m.strip()]:
        try:
            r = requests.post("https://openrouter.ai/api/v1/chat/completions", timeout=180,
                              headers={"Authorization": f"Bearer {key}"},
                              json={"model": model, "temperature": 0.9,
                                    "messages": [{"role": "system", "content": system or SYSTEM}, {"role": "user", "content": prompt}]})
            if r.status_code == 429:
                log(f"OpenRouter {model}: free limit reached")
                continue
            r.raise_for_status()
            log(f"Script written by OpenRouter {model}")
            _openrouter.last_model = model
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            log(f"OpenRouter {model} failed: {str(e)[:120]}")
    return None


def _groq(prompt, system=None):
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        return None
    for model in ("openai/gpt-oss-120b", "openai/gpt-oss-20b"):
        try:
            body = {"model": model, "temperature": 0.9, "response_format": {"type": "json_object"},
                    "messages": [{"role": "system", "content": system or SYSTEM}, {"role": "user", "content": prompt}]}
            r = requests.post("https://api.groq.com/openai/v1/chat/completions", json=body, timeout=60,
                              headers={"Authorization": f"Bearer {key}"})
            if r.status_code == 429:
                log(f"Groq {model}: free limit reached")
                continue
            r.raise_for_status()
            log(f"Script written by Groq {model}")
            _groq.last_model = model
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            log(f"Groq {model} failed: {str(e)[:120]}")
    return None


NUM = re.compile(r"\d[\d,.]*")


def _near(n, ok):
    """A number is fine when it is in the facts, or is a fact ROUNDED the way people speak (24,800 or 25,000 for
    24,817; 57 for 57,000 said as "57 thousand"). Never a different number (240 for 230)."""
    if n in ok:
        return True
    try:
        v = float(n)
    except ValueError:
        return False
    for o in ok:
        try:
            f = float(o)
        except ValueError:
            continue
        if not f:
            continue
        for k in (1, 1e3, 1e6, 1e9, 1e12):
            x = v * k
            if abs(x - f) / f > 0.04:
                continue
            for d in range(0, 13):                      # x must be f rounded to some power of ten
                step = 10 ** d
                if abs(round(f / step) * step - x) < 1e-6 * max(1, x):
                    return True
            if abs(round(f, 1) - x) < 1e-9 or abs(round(f) - x) < 1e-9:
                return True
    return False


def _allowed_numbers(facts):
    blob = json.dumps(facts)
    return {n.replace(",", "").rstrip(".") for n in NUM.findall(blob)}


# Which metric a line talks about, most specific first (models often leave "metric" out).
ORDER = ["gdp_per_person", "density", "life_expectancy", "highest_m", "gdp", "population", "area"]


def _infer(s, A, B):
    """Fill in a missing or misspelt "metric" (and "country" for a fact scene) from what the line says."""
    m = str(s.get("metric") or "").strip().lower().replace(" ", "_").replace("-", "_")
    m = {"gdp_per_capita": "gdp_per_person", "per_capita": "gdp_per_person", "life": "life_expectancy",
         "highest_point": "highest_m", "elevation": "highest_m", "people": "population"}.get(m, m)
    if m not in ORDER:
        say = str(s.get("say", ""))
        m = next((k for k in ORDER if re.search(METRIC_WORDS[k], say, re.I)
                  and (s["type"] == "fact" or (A.get(k) and B.get(k)))), None)
    if m:
        s["metric"] = m
    if s["type"] == "fact" and s.get("country") not in (A["name"], B["name"]):
        c = str(s.get("country") or "").lower()
        say = str(s.get("say", "")).lower()
        hit = [x for x in (A, B) if x["name"].lower().removeprefix("the ") in (c or say)]
        if m:
            hit = [x for x in hit if x.get(m)] or hit
        if hit:
            s["country"] = hit[0]["name"]
    if s["type"] == "fact" and not s.get("headline") and m:
        s["headline"] = m.replace("_", " ").replace("highest m", "highest point")


def check(script, facts, A, B):
    """Keep only a script the renderer can draw and whose numbers all come from the facts."""
    if not isinstance(script, dict) or not isinstance(script.get("scenes"), list):
        log(f"Script: wrong shape: {str(script)[:300]}")
        return None
    ok_nums = _allowed_numbers(facts) | {"1", "2", "3", "4", "5", "10", "100"}
    names = {A["name"]: A, B["name"]: B}
    out = []
    for s in script["scenes"]:
        if not isinstance(s, dict) or s.get("type") not in SCENES or not str(s.get("say", "")).strip():
            continue
        bad = [n for n in NUM.findall(s["say"]) if not _near(n.replace(",", "").rstrip("."), ok_nums)]
        if bad:
            log(f"Script: dropped a scene with numbers not in the facts {bad}: {s['say']}")
            continue
        if s["type"] in ("compare", "fact"):
            _infer(s, A, B)
            m = s.get("metric")
            if s["type"] == "compare" and not (A.get(m) and B.get(m)):
                log(f"Script: dropped a compare scene with metric {m!r}: {json.dumps(s)[:240]}")
                continue
            if s["type"] == "fact":
                c = names.get(s.get("country"))
                if not c or not c.get(m):
                    log(f"Script: dropped a fact scene ({s.get('country')!r}, {m!r}): {json.dumps(s)[:240]}")
                    continue
        out.append(s)
    if len(out) < 4 or out[0]["type"] != "title" or not any(s["type"] == "overlay" for s in out):
        log(f"Script: not usable ({len(out)} good scenes, types {[s.get('type') for s in script['scenes']]})")
        return None
    words = sum(len(s["say"].split()) for s in out)
    if not 85 <= words <= 150:
        log(f"Script: {words} words, not used")
        return None
    script["scenes"] = out
    return script


def builtin(facts, A, B):
    big, small, x = facts["bigger"], facts["smaller"], facts["times_bigger"]
    nb, ns = facts["numbers"][big], facts["numbers"][small]
    na, nbm = facts["numbers"][A["name"]], facts["numbers"][B["name"]]
    scenes = [
        {"type": "title", "say": (f"{A['name'][0].upper() + A['name'][1:]} looks huge on most world maps, but how big is it really next to {B['name']}?"
                                  if A["name"] == small else
                                  f"Everyone thinks they know how big {big} is, but have you ever seen it next to {small}?")},
        {"type": "overlay", "say": f"So let's pick up {small} and drop it right on top of {big}, at true scale, and watch how much ground is left uncovered."},
        {"type": "fit", "say": f"In fact {big} is {x} times bigger, which means you could fit {small} inside it more than {int(float(x))} times over."},
    ]
    if A.get("population") and B.get("population"):
        scenes.append({"type": "compare", "metric": "population",
                       "say": f"And the people follow the land, with {nb.get('population', '')} in {big} against {ns.get('population', '')} in {small}."})
    small_c = A if A["name"] == small else B
    big_c = B if small_c is A else A
    twist = next((k for k in ("gdp_per_person", "life_expectancy", "highest_m")
                  if small_c.get(k) and big_c.get(k) and small_c[k] > big_c[k] * 1.05), None)
    if twist:
        what = {"gdp_per_person": "the average person earns more", "life_expectancy": "people live longer",
                "highest_m": "the mountains reach higher"}[twist]
        scenes.append({"type": "compare", "metric": twist,
                       "say": f"But here's the twist, because in {small} {what}: {ns[twist]}, against {nb[twist]} in {big}."})
    elif A.get("gdp") and B.get("gdp"):
        scenes.append({"type": "compare", "metric": "gdp",
                       "say": f"And the economies are worlds apart too, with {na['gdp']} for {A['name']} and {nbm['gdp']} for {B['name']}."})
    scenes.append({"type": "outro", "say": "So which two countries should we compare next? Tell me in the comments, and follow for more."})
    lead = A["name"].removeprefix("the ")
    return {"title": f"How Big Is {lead} Really? {A['name'].removeprefix('the ')} vs {B['name'].removeprefix('the ')} at True Size"[:95],
            "headline": f"{lead.upper()} VS {B['name'].removeprefix('the ').upper()}",
            "tags": [big, small, f"{big} vs {small}", "true size", "country comparison", "geography", "maps", "shorts"],
            "scenes": scenes, "writer": "built-in"}


LINK = re.compile(r"\b(and|but|so|which|now|here's|because|while|yet|that means|in fact|meanwhile)\b", re.I)
TWIST = re.compile(r"\b(but|twist|yet|opposite|flips?|however|surpris)", re.I)
FITS = {"compare": None, "fit": re.compile(r"fit|times", re.I), "locate": re.compile(r"kilomet|away|distance|apart", re.I),
        "overlay": re.compile(r"drop|top|scale|over|cover", re.I)}
METRIC_WORDS = {"population": r"people|population", "gdp": r"gdp|econom|dollars", "gdp_per_person": r"per person|income",
                "density": r"per square|dens|crowd", "life_expectancy": r"live|years|life", "area": r"square kilomet|area|size",
                "highest_m": r"metres|peak|mountain|highest"}


def score(sc):
    """How good a script is likely to sound: right length, flowing sentences, a hook, a twist, and words that match
    what is on screen in each scene."""
    text = " ".join(x["say"] for x in sc["scenes"])
    words = len(text.split())
    sents = [x for x in re.split(r"(?<=[.!?])\s+", text) if x.strip()]
    lens = [len(x.split()) for x in sents]
    pts = 10 - abs(words - 120) / 8
    pts += min(6, len(LINK.findall(text)) * 0.6)
    pts -= sum(1 for n in lens if n < 6) * 1.2
    pts -= sum(1 for n in lens if n > 28) * 1.0
    avg = sum(lens) / max(1, len(lens))
    pts -= abs(avg - 15) / 3
    first = sc["scenes"][0]["say"]
    pts += 2 if first.strip().endswith("?") or re.search(r"\byou\b", first, re.I) else 0
    pts += 2 if TWIST.search(text) else -2
    for x in sc["scenes"]:
        pat = FITS.get(x["type"])
        if x["type"] in ("compare", "fact") and x.get("metric") in METRIC_WORDS:
            pat = re.compile(METRIC_WORDS[x["metric"]], re.I)
        if pat is not None and not pat.search(x["say"]):
            pts -= 1.5          # the words do not match the picture
    types = {x["type"] for x in sc["scenes"]}
    pts += 0.5 * len(types)
    return round(pts, 2)


def write(facts, A, B):
    """Ask every free model that has room today for a draft, keep the drafts that pass the fact check, and use the
    one that scores best."""
    prompt = "FACTS:\n" + json.dumps(facts, indent=1) + f"\nWrite the Short comparing {A['name']} and {B['name']}."
    drafts = []
    want = int(os.environ.get("EXPLAINER_DRAFTS", "3"))
    for attempt in range(3):
        for fn in (_cloudflare, _gemini, _openrouter, _groq):
            if len(drafts) >= want:
                break
            txt = fn(prompt if attempt == 0 else prompt + "\nKeep strictly to the rules: only numbers from FACTS, 105-135 words, flowing speech.")
            if not txt:
                continue
            try:
                j = json.loads(txt[txt.find("{"):txt.rfind("}") + 1])
            except Exception:
                log(f"Script: the model did not return JSON: {txt[:200]!r}")
                continue
            j = check(j, facts, A, B)
            if j:
                j["writer"] = getattr(fn, "last_model", fn.__name__.strip("_"))
                j["score"] = score(j)
                log(f"Draft by {j['writer']}: score {j['score']}")
                drafts.append(j)
        if len(drafts) >= want or (drafts and attempt >= 1):
            break
        time.sleep(2)
    if drafts:
        best = max(drafts, key=lambda d: d["score"])
        log(f"Using the draft by {best['writer']} (score {best['score']} of {[d['score'] for d in drafts]})")
        return best
    log("Script: using the built-in script")
    return builtin(facts, A, B)
