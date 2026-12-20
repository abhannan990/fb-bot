"""What the AI news reader says, written from live facts by the free Groq / Gemini models, with built-in lines
when the free limits run out.

It reports, it never advises: no buy/sell, no targets, no predictions (YouTube demonetizes an AI "expert" giving
financial advice, and it would be wrong). Every line goes through a filter, and a line that fails it is dropped.
"""
import json
import os
import random
import re
import time

from bot.util import log
from markets.look import pct

SYSTEM = """You are the AI news reader on a 24/7 live crypto, gold and global markets stream for viewers in the US and UK.
You REPORT what prices and headlines show, like a calm, lively financial TV presenter. You are an AI, not a human expert.
Rules:
- Use only the facts given. Never invent prices, numbers, names or reasons.
- Never give advice or opinions on what to do: no buy, sell, hold, entry, target, prediction, "should", "will reach",
  "good time to", "opportunity", "moon", "dip to buy", "guaranteed". Do not forecast where prices go next.
- Say numbers the way a presenter reads them: "ninety-one thousand two hundred dollars" is fine as digits: 91,200 dollars.
  Percentages as "2.4 percent". Round prices sensibly (Bitcoin to the nearest 10 dollars).
- Short spoken sentences, 8 to 22 words each. Vary how you start. No emojis, hashtags or stage directions.
- Never repeat a sentence from RECENT.
Answer only with JSON."""

BANNED = re.compile(r"\b(you should|you must|should (buy|sell|hold)|(buy|sell) (now|it|the dip)|buy the dip|time to (buy|sell)|"
                    r"good time to|price target|targets? of|entry point|will (reach|hit|rise to|fall to|go to)|"
                    r"predict\w*|forecast\w*|to the moon|moon\b|guarantee\w*|opportunit\w*|load up|don't miss|"
                    r"accumulate|financial advice)", re.I)


def clean(line):
    line = " ".join((line or "").replace("*", "").split())
    if not line or BANNED.search(line) and "not financial advice" not in line.lower():
        return None
    return line


def money(p):
    if p is None:
        return ""
    if p >= 1000:
        return f"{p:,.0f} dollars"
    if p >= 1:
        return f"{p:,.2f} dollars"
    return f"{p:.4g} dollars"


class Brain:
    def __init__(self):
        self.recent = []
        self.groq_key = os.environ.get("GROQ_API_KEY")
        # models the cricket and football streams do not lean on, so the shared free limits last longer
        self.groq_models = [m.strip() for m in os.environ.get(
            "MARKETS_GROQ_MODELS", "llama-3.3-70b-versatile,openai/gpt-oss-20b,llama-3.1-8b-instant,openai/gpt-oss-120b"
        ).split(",") if m.strip()]
        self.groq_off = {}
        self.gemini = None
        key = os.environ.get("GEMINI_API_KEY")
        if key:
            try:
                from google import genai
                self.gemini = genai.Client(api_key=key, http_options={"api_version": "v1beta", "timeout": 15000})
            except Exception as e:
                log(f"Gemini not available ({e})")

    # ---------- AI ----------
    def _groq(self, prompt):
        import requests
        for model in list(self.groq_models):
            if self.groq_off.get(model, 0) > time.time():
                continue
            try:
                body = {"model": model, "temperature": 0.8, "max_tokens": 700, "response_format": {"type": "json_object"},
                        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]}
                if "gpt-oss" in model:
                    body["reasoning_effort"] = "low"
                r = requests.post("https://api.groq.com/openai/v1/chat/completions", timeout=20, json=body,
                                  headers={"Authorization": f"Bearer {self.groq_key}"})
                if r.status_code in (400, 404) and "model" in r.text.lower():
                    self.groq_models.remove(model)       # retired model: stop asking it
                    continue
                if r.status_code == 429:
                    wait = float(r.headers.get("retry-after") or 60)
                    self.groq_off[model] = time.time() + min(max(wait, 5), 3600)
                    continue
                r.raise_for_status()
                txt = r.json()["choices"][0]["message"]["content"] or ""
                obj, _ = json.JSONDecoder().raw_decode(txt[txt.find("{"):])
                if isinstance(obj, dict):
                    return obj
            except Exception as e:
                log(f"Groq {model} failed: {str(e)[:100]}")
        return None

    def _gem(self, prompt):
        if time.time() < getattr(self, "gem_off", 0):
            return None
        for model in (os.environ.get("GEMINI_MODEL") or "gemini-flash-lite-latest", "gemini-flash-latest"):
            try:
                r = self.gemini.models.generate_content(model=model, contents=prompt, config={
                    "system_instruction": SYSTEM, "temperature": 0.9, "max_output_tokens": 700,
                    "response_mime_type": "application/json", "thinking_config": {"thinking_budget": 0}})
                txt = r.text or ""
                obj, _ = json.JSONDecoder().raw_decode(txt[txt.find("{"):])
                return obj if isinstance(obj, dict) else None
            except Exception as e:
                log(f"Gemini {model} failed: {str(e)[:100]}")
                if "429" in str(e)[:20] or "RESOURCE_EXHAUSTED" in str(e):
                    self.gem_off = time.time() + 600      # free limit used up: rest for 10 minutes
                    return None
        return None

    def ask(self, prompt):
        j = self._groq(prompt) if self.groq_key else None
        wait = float(os.environ.get("LLM_WAIT", "0"))
        if j is None and wait and self.groq_key and self.groq_off:
            time.sleep(min(wait, max(1.0, min(self.groq_off.values()) - time.time())))
            j = self._groq(prompt)
        if j is None and self.gemini is not None:
            j = self._gem(prompt)
        return j

    def _lines(self, prompt, fallback):
        j = self.ask(prompt + f"\nRECENT: {json.dumps(self.recent[-8:])}")
        out = []
        if j:
            for ln in j.get("lines") or []:
                ln = clean(ln if isinstance(ln, str) else (ln or {}).get("text"))
                if ln and ln not in self.recent:
                    out.append(ln)
        if not out:
            out = [ln for ln in (clean(x) for x in fallback) if ln]
        self.recent = (self.recent + out)[-30:]
        log("say: " + " | ".join(out))
        return out

    # ---------- what to say ----------
    def scene(self, name, facts):
        ask = {
            "btc": "Describe Bitcoin's price action right now from FACTS (live price, 24h change, 24h high/low, last 5 minutes).",
            "heat": "Describe the whole crypto market today from FACTS: how many of the top coins are up, the biggest coins' moves.",
            "movers": "Read out today's biggest gainers and losers from FACTS, with their 24h percentages.",
            "gold": "Compare gold (PAX Gold token, one ounce each) and Bitcoin over the last 24 hours from FACTS.",
            "spot": "Introduce the coin of the hour (biggest move in the last hour) from FACTS: its 1h, 24h and 7-day moves.",
            "mood": "Explain the Fear and Greed index reading and market breadth from FACTS, in plain words.",
            "sessions": "Say which stock markets are open now and which opens next, from FACTS (time in GMT).",
            "forex": "Read the main currency pairs from FACTS. Say these are the European Central Bank's daily reference rates.",
            "metals": "Give gold per ounce and per gram, silver per ounce, and the gold to silver ratio from FACTS.",
            "energy": "Read oil and gas prices from FACTS, saying they are the latest daily closing prices and their date.",
            "commod": "Read which commodities rose and fell most over 12 months from FACTS (IMF monthly averages).",
            "rates": "Read US Treasury yields and central bank rates from FACTS, and the gap between 10-year and 2-year yields.",
            "economy": "Read the latest US economic figures from FACTS, naming the month each is for.",
            "world": "Compare economic growth and inflation across the countries in FACTS (World Bank, yearly).",
            "calendar": "Read the upcoming US economic data releases from FACTS, with how many days away each is.",
        }.get(name)
        if not ask:
            return []
        prompt = f"FACTS: {json.dumps(facts)}\nTASK: {ask}\nWrite 2 or 3 sentences as JSON: {{\"lines\": [\"...\", \"...\"]}}"
        return self._lines(prompt, FALLBACK[name](facts))

    def news(self, h):
        """-> (summary for the screen, lines to say)."""
        prompt = (f"HEADLINE ({h['source']}): {h['title']}\nTASK: The headline is all we know. Write a one-sentence "
                  f"plain-English summary for the screen (max 22 words, no facts beyond the headline), and 2 spoken "
                  f"lines that read the news, crediting {h['source']}. JSON: "
                  f"{{\"summary\": \"...\", \"lines\": [\"...\", \"...\"]}}")
        j = self.ask(prompt + f"\nRECENT: {json.dumps(self.recent[-8:])}")
        summ = clean((j or {}).get("summary")) if j else None
        lines = [ln for ln in (clean(x) for x in ((j or {}).get("lines") or []) if isinstance(x, str)) if ln]
        if not lines:
            lines = [f"In the news, from {h['source']}.", h["title"].rstrip(".") + "."]
            lines = [ln for ln in (clean(x) for x in lines) if ln]
        self.recent = (self.recent + lines)[-30:]
        log(f"news: {summ} | " + " | ".join(lines))
        return summ, lines

    def alert(self, a):
        prompt = (f"ALERT: {json.dumps(a)}\nTASK: One or two short, energetic sentences announcing this move, "
                  f"as JSON: {{\"lines\": [\"...\"]}}")
        return self._lines(prompt, [f"Big move! {a['name']} is {'up' if a['pct'] >= 0 else 'down'} "
                                    f"{abs(a['pct']):.1f} percent {a['span']}, now at {money(a.get('price'))}."])

    def welcome(self, facts):
        prompt = (f"FACTS: {json.dumps(facts)}\nTASK: Welcome viewers to the live stream in 2 sentences: say it is a 24/7 "
                  f"AI-read crypto and gold market stream, then give Bitcoin's price. JSON: {{\"lines\": [\"...\"]}}")
        return self._lines(prompt, [f"Welcome to {facts.get('channel', 'the stream')}, live crypto and gold prices around the clock, read by AI.",
                                    f"Bitcoin is at {money(facts.get('btc'))}, {_chg(facts.get('btc_24h'))} on the day."])


def _chg(x):
    if x is None:
        return "flat"
    return f"{'up' if x >= 0 else 'down'} {abs(x):.1f} percent"


def _when(n):
    return "today" if n == 0 else "tomorrow" if n == 1 else f"in {n} days"


def _fx_line(p, lead):
    if not p:
        return ""
    a, b = p["pair"].split("/")
    r = p["rate"]
    r = f"{r:,.2f}" if r >= 100 else f"{r:.4f}" if r < 10 else f"{r:.3f}"
    return f"{lead}{a} against {b} is at {r}, {_chg(p['day_change_pct'])} on the day."


def _first(xs):
    return xs[0] if xs else {}


FALLBACK = {
    "sessions": lambda f: [("Stock markets open right now: " + ", ".join(f["open"]) + ".") if f.get("open") else
                           "The major stock exchanges are closed right now, while crypto trades around the clock.",
                           (f"Next to open is {f['next_open']['market']}, in about {f['next_open']['minutes'] // 60} hours "
                            f"and {f['next_open']['minutes'] % 60} minutes.") if f.get("next_open") else ""],
    "forex": lambda f: [_fx_line(f.get("eur_usd"), "On the European Central Bank's reference rates, ") or
                        "Here are the day's currency reference rates.",
                        _fx_line(_first(f.get("pairs")), "The biggest mover: ") if f.get("pairs") else "",
                        "These are official daily reference rates, not live trading quotes."],
    "metals": lambda f: [f"Gold is at {money(f.get('gold_per_oz'))} an ounce, or {money(f.get('gold_per_gram'))} a gram.",
                         f"Silver is at {money(f.get('silver_per_oz'))} an ounce, so one ounce of gold buys about "
                         f"{f.get('gold_silver_ratio')} ounces of silver." if f.get("silver_per_oz") else ""],
    "energy": lambda f: [f"{k} closed at {v['price']} dollars, {_chg(v['change_pct'])}." for k, v in list(
                         (k, v) for k, v in f.items() if isinstance(v, dict))[:2]] or ["Here are the latest oil and gas prices."],
    "commod": lambda f: [f"Over the past year, {_first(f.get('biggest_rises')).get('name', 'commodities')} is "
                         f"{_chg(_first(f.get('biggest_rises')).get('change_12m_pct'))}." if f.get("biggest_rises") else "",
                         f"{_first(f.get('biggest_falls')).get('name')} is {_chg(_first(f.get('biggest_falls')).get('change_12m_pct'))}."
                         if f.get("biggest_falls") else ""],
    "rates": lambda f: [f"The US ten-year Treasury yield is {f['US 10Y yield']['pct']} percent." if f.get("US 10Y yield") else "",
                        f"The Fed's target range is {f['Fed target range']}." if f.get("Fed target range") else ""],
    "economy": lambda f: [f"US inflation is {f['CPI inflation y/y']['pct']} percent over a year." if f.get("CPI inflation y/y") else "",
                          f"Unemployment stands at {f['unemployment rate pct']['value']} percent." if f.get("unemployment rate pct") else ""],
    "world": lambda f: [f"In the World Bank's latest figures, {_first(f.get('countries')).get('country')} grew "
                        f"{_first(f.get('countries')).get('gdp_growth_pct')} percent." if f.get("countries") else "",
                        "Here is how the world's big economies compare on growth and inflation."],
    "calendar": lambda f: [f"Coming up: {_first(f.get('upcoming')).get('release')}, "
                           f"{_when(_first(f.get('upcoming')).get('days_away'))}."
                           if f.get("upcoming") else "", "Here is the economic calendar for the weeks ahead."],
    "btc": lambda f: [f"Bitcoin is trading at {money(f.get('price'))}, {_chg(f.get('change_24h_pct'))} over 24 hours.",
                      f"The 24-hour range runs from {money(f.get('low_24h'))} to {money(f.get('high_24h'))}."],
    "heat": lambda f: [f"Across the top {f.get('coins', 30)} coins, {f.get('up', 0)} are higher today and {f.get('down', 0)} are lower.",
                       random.choice(["Green tiles are gainers, red tiles are losers, sized by market value.",
                                      "Each tile on the heat map is sized by market value."])],
    "movers": lambda f: [f"Top gainer today: {f['gainers'][0]['name']}, {_chg(f['gainers'][0]['change_24h_pct'])}."
                         if f.get("gainers") else "Here are today's biggest movers.",
                         f"Biggest faller: {f['losers'][0]['name']}, {_chg(f['losers'][0]['change_24h_pct'])}."
                         if f.get("losers") else ""],
    "gold": lambda f: [f"Gold, tracked by the PAX Gold token, is {_chg(f.get('gold_24h_pct'))} over 24 hours.",
                       f"Bitcoin is {_chg(f.get('btc_24h_pct'))} over the same time."],
    "spot": lambda f: [f"Coin of the hour: {f.get('name')}, {_chg(f.get('change_1h_pct'))} in the last hour.",
                       f"It now trades at {money(f.get('price'))}."],
    "mood": lambda f: [f"The Fear and Greed index reads {f.get('fear_greed')}, which counts as {f.get('label', '').lower()}.",
                       f"{f.get('up', 0)} of the top {f.get('coins', 50)} coins are up today."],
}
