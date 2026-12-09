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
    "title": "both country shapes side by side with VS. Use for the opening hook only.",
    "overlay": "the smaller country slides on top of the bigger one at TRUE scale. The key visual: use it once, early.",
    "fit": "the smaller country's shape repeated to show how many fit inside the bigger one (uses times_bigger).",
    "compare": "two growing columns for one metric. Needs \"metric\": one of area, population, density, gdp, gdp_per_person, life_expectancy, highest_m (only metrics that have numbers for BOTH countries).",
    "fact": "one country's shape with one big number. Needs \"country\" (exact name), \"metric\" (as above) and a 1-3 word \"headline\".",
    "outro": "a question for the comments. Use for the last scene only.",
}

SYSTEM = f"""You write narration for YouTube Shorts / Facebook Reels that compare two countries with maps and charts.
Audience: international, curious, scrolling fast. Tone: punchy, surprising, friendly, like a top geography Shorts creator.
Rules:
- Use ONLY the facts given. Say numbers exactly as written in the facts (you may drop the word "about" or "people").
  Never invent a number, date, ranking or claim. No politics, no borders or disputes, no religion, no insults.
- 80 to 100 words in total (the Short must stay under 60 seconds). Short spoken sentences (4 to 16 words). Plain English, no emojis or hashtags.
- Scene 1 is "title": a hook that makes people stay, under 12 words, often a question.
- The last scene is "outro": one question that gets comments, then "Follow for more."
- 5 or 6 scenes. Each scene type from this list, each with "say" (1 to 3 sentences that match the visual):
{json.dumps(SCENES, indent=1)}
Make it feel like a story, not a list: hook, the big visual surprise, then a twist that flips the first impression
(for example "but the economy tells the opposite story"), then the comment question. Talk to the viewer ("you").
Example of the style (different countries, made-up numbers, do NOT reuse): "Japan looks tiny on the map. But is it?
Drop Japan onto Germany, at true scale. It stretches way past Germany's borders. Japan is 1 point 1 times bigger.
And it packs in 125 million people. Germany? 84 million. But here's the twist..."
Also return "title" (a YouTube title under 70 characters, curiosity-driven, no clickbait lies), "headline" (on-screen
title, 2 to 6 words, CAPITALS allowed) and "tags" (8 to 12 search keywords).
Answer only with JSON: {{"title": "...", "headline": "...", "tags": [...], "scenes": [{{"type": "...", "say": "...", ...}}]}}"""


def _gemini(prompt):
    key = os.environ.get("GEMINI_API_KEY")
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


def _groq(prompt):
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        return None
    for model in ("openai/gpt-oss-120b", "llama-3.3-70b-versatile", "openai/gpt-oss-20b"):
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
                continue
            if s["type"] == "fact":
                c = names.get(s.get("country"))
                if not c or not c.get(m):
                    continue
        out.append(s)
    if len(out) < 4 or out[0]["type"] != "title" or not any(s["type"] == "overlay" for s in out):
        return None
    words = sum(len(s["say"].split()) for s in out)
    if not 65 <= words <= 112:
        log(f"Script: {words} words, not used")
        return None
    script["scenes"] = out
    return script


def builtin(facts, A, B):
    big, small, x = facts["bigger"], facts["smaller"], facts["times_bigger"]
    nb, ns = facts["numbers"][big], facts["numbers"][small]
    scenes = [
        {"type": "title", "say": f"How big is {big} really, next to {small}?"},
        {"type": "overlay", "say": f"Drop {small} on top of {big}, at true scale. It covers only a small part."},
        {"type": "fit", "say": f"{big} is {x} times bigger. That many {small}s fit inside it."},
    ]
    if A.get("population") and B.get("population"):
        scenes.append({"type": "compare", "metric": "population",
                       "say": f"{big} has {nb.get('population', '')}. {small} has {ns.get('population', '')}."})
    if A.get("gdp") and B.get("gdp"):
        scenes.append({"type": "compare", "metric": "gdp",
                       "say": f"But the economy tells a different story. {facts['numbers'][A['name']]['gdp']} against {facts['numbers'][B['name']]['gdp']}."})
    scenes.append({"type": "outro", "say": f"Which two countries should we compare next? Follow for more."})
    return {"title": f"How Big Is {big} Compared to {small}? (True Size)", "headline": f"{big.upper()} vs {small.upper()}",
            "tags": [big, small, f"{big} vs {small}", "true size", "country comparison", "geography", "maps", "shorts"],
            "scenes": scenes, "writer": "built-in"}


def write(facts, A, B):
    prompt = "FACTS:\n" + json.dumps(facts, indent=1) + f"\nWrite the Short comparing {A['name']} and {B['name']}."
    for attempt in range(2):
        for fn in (_gemini, _groq):
            txt = fn(prompt if attempt == 0 else prompt + "\nKeep strictly to the rules: only numbers from FACTS, 80-100 words.")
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
