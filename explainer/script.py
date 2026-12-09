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
- Build to a twist that flips the first impression (for example, the economy or density tells the opposite story).
- The last scene is "outro": one question that gets comments, then "Follow for more."
- 5 to 7 scenes, no scene type more than twice. Each scene has "say" (1 to 3 sentences matching its visual):
{json.dumps(SCENES, indent=1)}
Also return "title" (a YouTube title under 70 characters, curiosity-driven, no clickbait lies), "headline" (on-screen
hook, 2 to 6 words, CAPITALS ok) and "tags" (8 to 12 search keywords).
Answer only with JSON: {{"title": "...", "headline": "...", "tags": [...], "scenes": [{{"type": "...", "say": "...", ...}}]}}"""


def _gemini(prompt):
    key = os.environ.get("GEMINI_EXPLAINER_KEY") or os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    models = [m.strip() for m in os.environ.get("EXPLAINER_GEMINI_MODELS", "gemini-flash-latest,gemini-flash-lite-latest").split(",") if m.strip()]
    for model in models:
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                              params={"key": key}, timeout=200, json={
                                  "systemInstruction": {"parts": [{"text": SYSTEM}]},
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
            return txt
        except Exception as e:
            log(f"Gemini {model} failed: {str(e)[:120]}")
    return None


def _cloudflare(prompt):
    """Kimi K2.5 (open weights, among the best open models for writing) on Cloudflare Workers AI's free daily
    allowance: about 30 scripts a day at no cost."""
    acct, tok = os.environ.get("CF_ACCOUNT_ID"), os.environ.get("CF_API_TOKEN")
    if not (acct and tok):
        return None
    for model in [m.strip() for m in os.environ.get("EXPLAINER_CF_MODELS", "@cf/moonshotai/kimi-k2.5,@cf/openai/gpt-oss-120b").split(",") if m.strip()]:
        try:
            r = requests.post(f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/v1/chat/completions",
                              headers={"Authorization": f"Bearer {tok}"}, timeout=180,
                              json={"model": model, "temperature": 0.9, "max_tokens": 1500,
                                    "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]})
            if r.status_code == 429 or "daily free allocation" in r.text.lower():
                log(f"Cloudflare {model}: free limit reached")
                continue
            r.raise_for_status()
            txt = r.json()["choices"][0]["message"]["content"] or ""
            log(f"Script written by Cloudflare {model}")
            return txt
        except Exception as e:
            log(f"Cloudflare {model} failed: {str(e)[:120]}")
    return None


def _openrouter(prompt):
    """OpenRouter's free models (50 requests a day on a free key)."""
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        return None
    for model in [m.strip() for m in os.environ.get("EXPLAINER_OR_MODELS", "openai/gpt-oss-120b:free").split(",") if m.strip()]:
        try:
            r = requests.post("https://openrouter.ai/api/v1/chat/completions", timeout=180,
                              headers={"Authorization": f"Bearer {key}"},
                              json={"model": model, "temperature": 0.9,
                                    "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]})
            if r.status_code == 429:
                log(f"OpenRouter {model}: free limit reached")
                continue
            r.raise_for_status()
            log(f"Script written by OpenRouter {model}")
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            log(f"OpenRouter {model} failed: {str(e)[:120]}")
    return None


def _groq(prompt):
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        return None
    for model in ("openai/gpt-oss-120b", "openai/gpt-oss-20b"):
        try:
            body = {"model": model, "temperature": 0.9, "response_format": {"type": "json_object"},
                    "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]}
            r = requests.post("https://api.groq.com/openai/v1/chat/completions", json=body, timeout=60,
                              headers={"Authorization": f"Bearer {key}"})
            if r.status_code == 429:
                log(f"Groq {model}: free limit reached")
                continue
            r.raise_for_status()
            log(f"Script written by Groq {model}")
            return r.json()["choices"][0]["message"]["content"]
        except Exception as e:
            log(f"Groq {model} failed: {str(e)[:120]}")
    return None


NUM = re.compile(r"\d[\d,.]*")


def _allowed_numbers(facts):
    blob = json.dumps(facts)
    return {n.replace(",", "").rstrip(".") for n in NUM.findall(blob)}


def check(script, facts, A, B):
    """Keep only a script the renderer can draw and whose numbers all come from the facts."""
    if not isinstance(script, dict) or not isinstance(script.get("scenes"), list):
        return None
    ok_nums = _allowed_numbers(facts) | {"1", "2", "3", "4", "5", "10", "100"}
    names = {A["name"]: A, B["name"]: B}
    out = []
    for s in script["scenes"]:
        if not isinstance(s, dict) or s.get("type") not in SCENES or not str(s.get("say", "")).strip():
            continue
        bad = [n for n in NUM.findall(s["say"]) if n.replace(",", "").rstrip(".") not in ok_nums]
        if bad:
            log(f"Script: dropped a scene with numbers not in the facts {bad}: {s['say']}")
            continue
        if s["type"] in ("compare", "fact"):
            m = s.get("metric")
            if s["type"] == "compare" and not (A.get(m) and B.get(m)):
                log(f"Script: dropped a compare scene with metric {m!r}")
                continue
            if s["type"] == "fact":
                c = names.get(s.get("country"))
                if not c or not c.get(m):
                    log(f"Script: dropped a fact scene ({s.get('country')!r}, {m!r})")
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
        {"type": "title", "say": f"Everyone thinks they know how big {big} is, but have you ever seen it next to {small}?"},
        {"type": "overlay", "say": f"So let's pick up {small} and drop it right on top of {big}, at true scale, and watch how much ground is left uncovered."},
        {"type": "fit", "say": f"In fact {big} is {x} times bigger, which means you could fit {small} inside it more than {int(float(x))} times over."},
    ]
    if A.get("population") and B.get("population"):
        scenes.append({"type": "compare", "metric": "population",
                       "say": f"And the people follow the land, with {nb.get('population', '')} in {big} against {ns.get('population', '')} in {small}."})
    if A.get("gdp") and B.get("gdp"):
        scenes.append({"type": "compare", "metric": "gdp",
                       "say": f"But here's the twist, because the economy tells the opposite story: {na['gdp']} for {A['name']}, and {nbm['gdp']} for {B['name']}."})
    scenes.append({"type": "outro", "say": "So which two countries should we compare next? Tell me in the comments, and follow for more."})
    return {"title": f"How Big Is {big} Compared to {small}? (True Size)", "headline": f"{big.upper()} vs {small.upper()}",
            "tags": [big, small, f"{big} vs {small}", "true size", "country comparison", "geography", "maps", "shorts"],
            "scenes": scenes, "writer": "built-in"}


def write(facts, A, B):
    prompt = "FACTS:\n" + json.dumps(facts, indent=1) + f"\nWrite the Short comparing {A['name']} and {B['name']}."
    for attempt in range(2):
        for fn in (_cloudflare, _openrouter, _gemini, _groq):
            txt = fn(prompt if attempt == 0 else prompt + "\nKeep strictly to the rules: only numbers from FACTS, 105-135 words, flowing speech.")
            if not txt:
                continue
            try:
                j = json.loads(txt[txt.find("{"):txt.rfind("}") + 1])
            except Exception:
                log("Script: the model did not return JSON")
                continue
            j = check(j, facts, A, B)
            if j:
                j["writer"] = fn.__name__.strip("_")
                return j
        time.sleep(2)
    log("Script: using the built-in script")
    return builtin(facts, A, B)
