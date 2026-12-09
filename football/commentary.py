"""Football commentary box: a CALLER and an EXPERT, written by AI from plain match facts (never copied from anyone),
spoken with the same voices as the cricket streams (live.commentary.say). Built-in lines when no AI is available."""
import json
import os
import random
import re
import time

from bot.util import log

SYSTEM = """You are the commentary box of a live football stream: a CALLER (lead commentator) and an EXPERT
(former player, co-commentator). Write in natural spoken English like a top Premier League TV commentary team:
big energy, colourful, punchy, vivid but accurate.
Rules:
- Use only the facts given. Never invent players, passes, distances, saves or numbers that are not in the facts.
- Copy the score, the minute and the statistics exactly as written. Never work out a new score yourself.
- A goal is a huge moment: a loud, memorable call (name the scorer, the team and the new score), then the expert
  says what it means for the match. Cards, big chances, penalties: real excitement. Throw-ins, fouls, free kicks: short.
- Connect to what just happened (RECENT) and the state of the match. Never repeat a phrase from RECENT.
- Vary how every line starts. At most two exclamation marks per line. Digits for numbers (2, 67, 58%).
- No hashtags, emojis, quotes or stage directions.
Answer only with JSON."""

EVENT_ASK = """EVENT: {facts}
MATCH: {match}
RECENT: {recent}
Write the commentary for this moment as JSON: {{"caller": "...", "expert": "..."}}
caller: {caller_len}. expert: {expert_len}."""

CHAT_ASK = """MATCH: {match}
RECENT (already said, do not repeat): {recent}
A quiet spell in play. TOPIC: {topic}
Write a natural exchange as JSON: {{"lines": [{{"who": "expert", "text": "..."}}, {{"who": "caller", "text": "..."}}]}}
1 or 2 lines, 8-22 words each, relaxed like a real commentary box: an opinion, an observation, not a list of numbers.
Use at most one number, and only one that is in MATCH."""

ELSE_ASK = """MATCH WE ARE COMMENTATING: {match}
NEWS FROM ANOTHER GROUND (real, just happened): {news}
RECENT (already said, do not repeat): {recent}
Write as JSON: {{"caller": "...", "expert": "..."}}
caller: one lively sentence, 8-18 words, giving viewers the news. expert: empty string, or one sentence on what it
means for the table or for the teams in our match, using only the facts given."""

VIEWER_TOPIC = ("read out and answer these comments from viewers in the live chat, greeting each by first name, "
                "warmly and briefly; ignore anything rude or off-topic: {comments}")

PRE_ASK = """MATCH COMING UP: {match}
RECENT (already said): {recent}
We are on air before kick-off. TOPIC: {topic}
Write a natural exchange as JSON: {{"lines": [{{"who": "caller", "text": "..."}}, {{"who": "expert", "text": "..."}}]}}
2 or 3 lines, 12-25 words each. Use only what is given (teams, competition, venue, line-ups, form): invent nothing."""

PRE_TOPICS = [
    "welcome the viewers watching from around the world, and introduce the match, the competition and the venue",
    "the line-ups and formations, and one or two players to watch, only from the given line-ups",
    "ask viewers to predict the score in the comments, then give your own predictions",
    "the recent form of both teams, only from what is given",
    "ask viewers to like the stream and subscribe so they never miss a live match",
]
CHAT_TOPICS = [
    "who is on top right now and why, using possession and shots",
    "what the team that is behind (or drawing) must change",
    "a player who has been involved a lot so far (from RECENT or the events)",
    "the tactics and the formations",
    "ask the viewers for their score prediction or man of the match in the comments, then give your own",
    "the discipline: fouls and cards so far",
    "how the next goal would change this match",
    "the league table as it stands right now (if given) and what this result would mean for both clubs",
    "the scores in the other matches right now (if given) and how they affect our two teams",
    "the recent form of both teams (last results, if given) compared with today",
]

BIG = {"goal", "own_goal", "penalty_goal", "penalty_miss", "red", "half_time", "full_time", "kickoff", "var"}
MID = {"chance", "save", "yellow", "post", "penalty_won"}

BUILT_IN = {
    "goal": ["GOAL! {p} scores for {t}! It's {score}!", "It's in! {p} with the finish! {score}!",
             "GOAL for {t}! {p} gets it! {score}!"],
    "own_goal": ["Oh no, an own goal! {t} are gifted one. {score}."],
    "penalty_goal": ["Penalty scored! {p} sends the keeper the wrong way! {score}!"],
    "penalty_miss": ["Penalty missed! {p} can't believe it!"],
    "penalty_won": ["Penalty! {t} have a huge chance here!"],
    "red": ["Red card! {p} is off, {t} down to ten men!"],
    "yellow": ["A yellow card for {p}.", "{p} goes into the book."],
    "save": ["Good save! {t} denied.", "Stopped! The keeper keeps it out.", "{p} forces a save!",
             "On target from {p}, but the keeper is equal to it.", "Big hands from the goalkeeper, {p} can't believe it."],
    "chance": ["Chance for {t}! {p} goes close.", "{p} tries his luck, not far away!", "Shot from {p}, but it's off target.",
               "{p} lets fly, wide of the post!", "Over the bar from {p}!", "{t} so close! {p} can't keep it down."],
    "post": ["Off the woodwork! So close for {t}!"],
    "corner": ["Corner to {t}.", "{t} win a corner.", "Another set piece for {t}, bodies forward.",
               "It's behind for a corner, {t} to deliver.", "Corner kick, {t} can cause problems here."],
    "foul": ["Free kick, {p} brought down.", "Foul, the referee stops play.", "{p} goes in a bit late there, free kick.",
             "The whistle goes, a foul by {p}.", "That's a free kick, {t} will be annoyed with that one.",
             "Referee blows up, {p} penalised."],
    "offside": ["The flag is up, offside.", "Offside! {p} timed that run a fraction early.",
                "The assistant's flag goes up, {t} caught offside.", "Offside, and the move breaks down."],
    "sub": ["A change for {t}: {p} comes on.", "Fresh legs for {t}, {p} on.", "{t} make a switch, {p} enters the game."],
    "half_time": ["Half-time! {score}. A big 45 minutes to come."],
    "full_time": ["Full-time! It finishes {score}. Thank you for watching, see you at the next match!"],
    "kickoff": ["And we're under way! {score_names}."],
    "second_half": ["The second half is under way!"],
    "var": ["VAR is checking this one."],
    "added_time": ["The board goes up: {n} minutes of added time.", "{n} more minutes to play here."],
    "other": ["Play goes on.", "Here we go again.", "{t} keep it moving.", "Back underway."],
    "pre": ["Welcome to the live stream! Kick-off is very soon, stay with us.",
            "Who wins today? Write your score prediction in the comments!",
            "Like the stream and subscribe so you never miss a live match."],
    "viewer": ["Great to have you with us, {n}! Keep the comments coming.", "Thanks for the message, {n}, enjoy the match!",
               "A big hello to {n} in the live chat!"],
    "elsewhere": ["News from elsewhere: {news}!", "Goal elsewhere! {news}."],
    "chat": ["{a} {sa}, {b} {sb}, and the minutes are ticking away.", "Possession {pa} to {pb}. Who takes control now?",
             "Tell us your man of the match so far in the comments!"],
}


FEED_TEXT = os.environ.get("FOOTBALL_FEED_TEXT", "1") != "0"


def spoken(text):
    """The feed's written line, smoothed for reading aloud: no '(Team)' brackets or 'Attempt saved.' labels."""
    t = re.sub(r"\s*\([^)]*\)", "", text or "")
    t = re.sub(r"^Attempt (saved|missed|blocked)\.\s*", "", t, flags=re.I)
    t = t.replace("right footed", "right-footed").replace("left footed", "left-footed")
    t = re.sub(r"\s+", " ", t).strip()
    return t[:400]


class Box:
    def __init__(self):
        self.recent = []
        self.calls = []
        self.per_min = int(os.environ.get("LIVE_AI_PER_MIN", "12"))
        self.groq_key = os.environ.get("GROQ_API_KEY")
        self.groq_models = [m.strip() for m in os.environ.get(
            "GROQ_MODELS", "openai/gpt-oss-120b,qwen/qwen3.8-27b,openai/gpt-oss-20b").split(",") if m.strip()]
        self.groq_off = {}
        self.gemini = None
        key = os.environ.get("GEMINI_API_KEY")
        if key:
            try:
                from google import genai
                self.gemini = genai.Client(api_key=key, http_options={"api_version": "v1beta", "timeout": 15000})
            except Exception as e:
                log(f"Gemini not available ({e})")
        self.ti = -1
        self.pi = -1
        self.used = []

    # ----- AI -----
    def _room(self, big):
        now = time.time()
        self.calls = [t for t in self.calls if now - t < 60]
        return len(self.calls) < (self.per_min if big else self.per_min - 3)

    def _groq(self, prompt):
        import requests
        for model in list(self.groq_models):
            if self.groq_off.get(model, 0) > time.time():
                continue
            try:
                body = {"model": model, "temperature": 0.9, "max_tokens": 600, "response_format": {"type": "json_object"},
                        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]}
                if "gpt-oss" in model:
                    body["reasoning_effort"] = "low"
                r = requests.post("https://api.groq.com/openai/v1/chat/completions", timeout=15, json=body,
                                  headers={"Authorization": f"Bearer {self.groq_key}"})
                if r.status_code == 429:
                    wait = float(r.headers.get("retry-after") or 60)
                    self.groq_off[model] = time.time() + min(max(wait, 5), 3600)
                    log(f"Groq {model} busy for {wait:.0f}s")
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
        for model in (os.environ.get("GEMINI_MODEL") or "gemini-flash-lite-latest", "gemini-flash-latest"):
            try:
                r = self.gemini.models.generate_content(model=model, contents=prompt, config={
                    "system_instruction": SYSTEM, "temperature": 1.0, "max_output_tokens": 600,
                    "response_mime_type": "application/json", "thinking_config": {"thinking_budget": 0}})
                txt = r.text or ""
                obj, _ = json.JSONDecoder().raw_decode(txt[txt.find("{"):])
                return obj if isinstance(obj, dict) else None
            except Exception as e:
                log(f"Gemini {model} failed: {str(e)[:100]}")
        return None

    def ask(self, prompt):
        self.calls.append(time.time())
        j = self._groq(prompt) if self.groq_key else None
        wait = float(os.environ.get("LLM_WAIT", "0"))   # samples / replays: wait for the free limit to reset
        if j is None and wait and self.groq_key and self.groq_off:
            time.sleep(min(wait, max(1.0, min(self.groq_off.values()) - time.time())))
            j = self._groq(prompt)
        if j is None and self.gemini is not None:
            j = self._gem(prompt)
        return j

    def ai_on(self):
        return bool(self.groq_key or self.gemini)

    # ----- lines -----
    def _keep(self, out, tag):
        self.recent += [t for t, _, _ in out]
        self.recent = self.recent[-30:]
        log(f"{tag}: " + " | ".join(t for t, _, _ in out))
        return out

    def event(self, ev, match):
        """[(text, is_expert, excited)] for one match event."""
        big, mid = ev["kind"] in BIG, ev["kind"] in MID
        out = []
        if FEED_TEXT and ev.get("text"):           # the live feed's own commentary line, read out
            line = spoken(ev["text"])
            if line:
                return self._keep([(line, False, big)], ev["kind"])
        if self.ai_on() and (big or mid or self._room(False)) and self._room(big):
            facts = {k: v for k, v in ev.items() if k not in ("seq", "id") and v not in (None, "", [])}
            caller_len = ("1 or 2 big sentences, 8-22 words" if big else
                          "one lively sentence, 6-14 words" if mid else "a short call, 4-10 words")
            expert_len = ("one or two sentences of analysis, 12-28 words" if big else
                          "one sentence, 8-18 words, a new angle: momentum, tactics, the player, the pressure" if mid
                          else "empty string, or one short opinion (6-14 words) only if it adds something")
            j = self.ask(EVENT_ASK.format(facts=facts, match=match, recent=self.recent[-10:],
                                          caller_len=caller_len, expert_len=expert_len))
            if j and isinstance(j.get("caller"), str) and j["caller"].strip():
                out.append((j["caller"].strip(), False, big))
                if isinstance(j.get("expert"), str) and len(j["expert"].strip()) > 3:
                    out.append((j["expert"].strip(), True, False))
        if not out:
            k = ev["kind"] if ev["kind"] in BUILT_IN else "other"
            if k == "added_time" and not ev.get("added"):
                k = "other"
            opts = [x for x in BUILT_IN[k] if x not in self.used[-12:]] or BUILT_IN[k]
            pick = random.choice(opts)
            self.used = (self.used + [pick])[-24:]
            line = pick.format(p=ev.get("player") or "the player", t=ev.get("team") or "the team",
                                                     score=match.get("score", ""), score_names=match.get("score", ""),
                                                     n=ev.get("added") or "")
            out.append((line, False, big))
        return self._keep(out, ev["kind"])

    def chat(self, match, comments=None):
        """A quiet spell: the two talk about the match, the table, other grounds, or answer viewers (comments)."""
        if self.ai_on() and self._room(False):
            if comments:
                topic = VIEWER_TOPIC.format(comments=[f"{n}: {t}" for n, t in comments])
            else:
                self.ti = (self.ti + 1) % len(CHAT_TOPICS)
                topic = CHAT_TOPICS[self.ti]
            j = self.ask(CHAT_ASK.format(match=match, recent=self.recent[-10:], topic=topic))
            out = [(l["text"].strip(), l.get("who") != "caller", False) for l in (j or {}).get("lines") or []
                   if isinstance(l, dict) and isinstance(l.get("text"), str) and l["text"].strip()]
            if out:
                return self._keep(out[:3], "chat")
        if comments:
            n = comments[-1][0]
            return self._keep([(random.choice(BUILT_IN["viewer"]).format(n=n), False, False)], "chat")
        return self._keep(self._fallback(match), "chat")

    def _fallback(self, f):
        """No AI right now: a line built from the real facts, never one said in the last few minutes."""
        a, b = f.get("home") or "the home side", f.get("away") or "the visitors"
        sc, mn = f.get("score") or f"{a} v {b}", f.get("minute") or ""

        def pair(k):
            v = str(f.get(k) or "")
            return v.split("-") if "-" in v else None
        cand = []
        sh, ot, co, po = pair("shots"), pair("on target"), pair("corners"), pair("possession")
        cand.append((f"{mn} on the clock here, and it's {sc}.", False))
        cand.append((f"It's {sc}. Who has the next goal in them? Tell us in the chat!", False))
        if po:
            top = a if int(po[0].rstrip("%")) >= int(po[1].rstrip("%")) else b
            cand.append((f"{top} are seeing more of the ball, {po[0]} to {po[1]} in possession.", True))
            cand.append((f"Possession {po[0]} to {po[1]}, but having the ball is one thing, hurting you with it is another.", True))
        if sh:
            cand.append((f"Shots so far: {a} {sh[0]}, {b} {sh[1]}.", True))
            if int(sh[0]) != int(sh[1]):
                more = a if int(sh[0]) > int(sh[1]) else b
                cand.append((f"{more} are the ones asking the questions in front of goal so far.", True))
        if ot:
            cand.append((f"On target it's {ot[0]} for {a} and {ot[1]} for {b}. The keepers have been kept honest.", True))
        if co and (int(co[0]) + int(co[1])):
            cand.append((f"Corners: {co[0]} to {a}, {co[1]} to {b}. Set pieces could decide this one.", True))
        for g in f.get("goals") or []:
            cand.append((f"Remember the goal: {g}.", False))
        for c in (f.get("cards") or [])[-2:]:
            cand.append((f"Discipline note: {c}. He has to be careful now.", True))
        for k, v in f.items():
            if k.endswith("last results") and v:
                cand.append((f"Form guide: {k.replace(' last results', '')} come in with {v.replace(' ', ', ')} from their last games.", True))
        for line in (f.get("other matches now") or [])[:4]:
            cand.append((f"Around the grounds: {line}.", False))
        tab = f.get("league table as it stands")
        if isinstance(tab, list) and tab:
            cand.append((f"The table as it stands: {tab[0]}.", True))
            for r in tab:
                if a in r or b in r:
                    cand.append((f"As it stands: {r}.", True))
        elif isinstance(f.get("table"), dict):
            for k, v in f["table"].items():
                cand.append((f"{k} start the day {v}.", True))
        cand += [("Like the stream and subscribe so you never miss a big match live!", False),
                 ("Drop your score prediction in the live chat, we'll read some out!", False),
                 ("Who's your player of the match so far? Let us know in the comments.", False)]
        fresh = [c for c in cand if c[0] not in self.recent[-24:]] or cand
        text, expert = random.choice(fresh)
        return [(text, expert, False)]

    def elsewhere(self, news, match):
        """A goal in another match: tell the viewers."""
        if self.ai_on() and self._room(False):
            j = self.ask(ELSE_ASK.format(match=match, news=news, recent=self.recent[-10:]))
            if j and isinstance(j.get("caller"), str) and j["caller"].strip():
                out = [(j["caller"].strip(), False, False)]
                if isinstance(j.get("expert"), str) and len(j["expert"].strip()) > 3:
                    out.append((j["expert"].strip(), True, False))
                return self._keep(out, "elsewhere")
        return self._keep([(random.choice(BUILT_IN["elsewhere"]).format(news=news), False, False)], "elsewhere")

    def prematch(self, match):
        self.pi += 1
        if self.ai_on() and self._room(False):
            j = self.ask(PRE_ASK.format(match=match, recent=self.recent[-8:], topic=PRE_TOPICS[self.pi % len(PRE_TOPICS)]))
            out = [(l["text"].strip(), l.get("who") == "expert", False) for l in (j or {}).get("lines") or []
                   if isinstance(l, dict) and isinstance(l.get("text"), str) and l["text"].strip()]
            if out:
                return self._keep(out[:3], "pre")
        pre = BUILT_IN["pre"]
        return self._keep([(pre[self.pi % len(pre)], self.pi % 2 == 1, False)], "pre")
