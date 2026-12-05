"""Writes our own live commentary lines from ball facts, and turns them into voice.

Lines are written by Gemini (free tier) from plain facts (bowler, batter, runs, wicket type, score),
never copied from anyone's commentary. Two voices take turns like a real commentary box:
the main caller for the action, and an expert for stats in quiet moments.
If the AI is not available, varied built-in lines are used.
"""
import asyncio
import os
import random
import re
import subprocess
import tempfile
import time

from bot.util import log

CALLER = os.environ.get("LIVE_VOICE_1", "en-GB-RyanNeural")
EXPERT = os.environ.get("LIVE_VOICE_2", "en-IN-NeerjaNeural")

SYSTEM = """You are a lively TV cricket commentator for a Pakistani fan page's live stream.
Write ONE short spoken line (8-22 words) about the event, in simple, natural English.
Rules: use only the facts given, never invent shots, fielders or numbers that are not in the facts.
Match the energy to the moment: calm for dots and singles, excited for fours, sixes, wickets and milestones.
Use the batter's or bowler's surname. Vary your words: do not repeat phrases from RECENT LINES.
No hashtags, no emojis, no quotes around the line."""

TEMPLATES = {
    "four": ["FOUR! {b} finds the gap and it races away!", "Cracking shot from {b}, that's four more!",
             "{b} times it beautifully, all the way to the rope for four!"],
    "six": ["SIX! {b} sends that miles into the crowd!", "That is huge! {b} clears the rope with ease!",
            "Maximum! {b} picks the length early and launches it!"],
    "wicket": ["WICKET! {b} has to go, big moment for {bw}!", "Gone! {bw} strikes, and {b} walks back!",
               "Out! {bw} gets the breakthrough, {b} departs for {score}."],
    "fifty": ["Fifty for {b}! Raise the bat, a fine knock!", "There it is, a well made half-century for {b}!"],
    "hundred": ["HUNDRED! What an innings from {b}!", "Century for {b}! The crowd is on its feet!"],
    "dot": ["Good ball from {bw}, no run.", "Tight line, defended.", "{bw} keeps it quiet, dot ball.",
            "Beaten! {bw} gets one past the bat.", "Straight to the fielder, no run there.",
            "{b} leaves that one alone.", "Pressure building, another dot from {bw}."],
    "run": ["{b} works it away for {r}.", "Pushed into the gap, {r} taken.", "Quick running, {r} to the total.",
            "Nudged off the pads, {r} more.", "{b} keeps the scoreboard moving.", "Dropped into the off side, they scamper through."],
    "extra": ["Extra conceded, {bw} will want that back.", "That's an extra, loose from {bw}."],
    "over_end": ["End of the over, {total}.", "That's the over done, the score {total}."],
}


def _surname(n):
    return (n or "").split()[-1] if n else "he"


class Writer:
    def __init__(self, model=None):
        first = model or os.environ.get("GEMINI_MODEL")
        # lite first: it has the biggest free daily quota; the others are fallbacks if Google renames one
        self.models = list(dict.fromkeys([m for m in (first, "gemini-flash-lite-latest", "gemini-flash-latest",
                                                      "gemini-3.5-flash-lite", "gemini-3.5-flash") if m]))
        self.recent = []
        self.last_ai = 0.0
        self.no_think = True
        self.client = None
        key = os.environ.get("GEMINI_API_KEY")
        if key:
            try:
                from google import genai
                self.client = genai.Client(api_key=key, http_options={"api_version": "v1beta", "timeout": 12000})
            except Exception as e:
                log(f"Gemini not available ({e}), using built-in lines")

    def line(self, ev, view):
        f = ev.facts()
        f.update({"score_now": view.get("score"), "overs": view.get("overs"), "need": view.get("need"),
                  "batting_team": view.get("bat_team"), "bowling_team": view.get("bowl_team")})
        text = None
        big = ev.kind in ("four", "six", "wicket", "fifty", "hundred", "innings_break")
        # free tier has a per-minute limit: always use the AI for big moments, and for ordinary balls when there is room
        if self.client and (big or time.time() - self.last_ai > float(os.environ.get("LIVE_AI_GAP", "7"))):
            self.last_ai = time.time()
            text = self._ask(f"EVENT FACTS: {f}\nRECENT LINES: {self.recent[-6:]}\nWrite the line now.")
        if not text or len(text) > 200:
            opts = TEMPLATES.get(ev.kind) or TEMPLATES["run"]
            text = random.choice(opts).format(b=_surname(f["batter"]), bw=_surname(f["bowler"]),
                                              r=re.sub(r"\D", "", f["ball"].split(",")[-1]) or "a run",
                                              score=f.get("batter_score", ""), total=f.get("score", view.get("score")))
        self.recent.append(text)
        return text

    def _ask(self, prompt):
        for model in list(self.models):
            cfg = {"system_instruction": SYSTEM, "temperature": 0.9, "max_output_tokens": 400}
            if self.no_think:
                cfg["thinking_config"] = {"thinking_budget": 0}
            try:
                r = self.client.models.generate_content(model=model, contents=prompt, config=cfg)
                text = (r.text or "").strip().strip('"').split("\n")[0].strip()
                if text:
                    return text
            except Exception as e:
                msg = str(e)
                log(f"Gemini {model} failed: {msg[:100]}")
                if "400" in msg and self.no_think:
                    self.no_think = False  # this model does not take the "no thinking" setting
                    return self._ask(prompt)
                if "404" in msg or "NOT_FOUND" in msg or "not supported" in msg:
                    self.models.remove(model)  # retired name: don't try it again
                    continue
                if "429" in msg and model != self.models[-1]:
                    continue  # this model's free quota is used up: try the next one
                return None
        return None

    def stat_line(self, view):
        """Expert voice in quiet moments: a stat from the live numbers."""
        opts = []
        if view.get("partnership") and view["partnership"][0] >= 20:
            pr, pb, _ = view["partnership"]
            opts.append(f"This partnership is now worth {pr} from {pb} balls.")
        if view.get("top_bowl"):
            t = view["top_bowl"]
            opts.append(f"Best bowler so far: {_surname(t['name'])}, {t['wkts']} for {t['runs']}.")
        if view.get("rrr"):
            opts.append(f"The required rate is {view['rrr']:.2f}, current rate {view['crr']:.2f}.")
        if view.get("top_bat"):
            t = view["top_bat"]
            opts.append(f"Top scorer so far: {_surname(t['name'])} with {t['runs']} off {t['balls']}.")
        return random.choice(opts) if opts else None


# ---------- voice ----------

async def _tts(text, voice, path, rate):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate).save(path)


def speak(text, expert=False, excited=False, sample_rate=48000):
    """Text -> raw 16-bit stereo PCM bytes (or None)."""
    voice = EXPERT if expert else CALLER
    rate = "+18%" if excited else "+6%"
    with tempfile.TemporaryDirectory() as d:
        mp3 = os.path.join(d, "v.mp3")
        try:
            asyncio.run(_tts(text, voice, mp3, rate))
        except Exception as e:
            log(f"Voice failed: {e}")
            return None
        try:
            return subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp3, "-f", "s16le", "-ac", "2",
                                   "-ar", str(sample_rate), "-"], capture_output=True, check=True).stdout
        except Exception as e:
            log(f"Voice decode failed: {e}")
            return None
