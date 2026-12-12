"""Our own live commentary, spoken like a TV commentary box (Urdu by default).

Each ball becomes a short "segment": the caller describes the ball with the right energy, and on bigger
moments the expert jumps in. Between balls the two of them chat about the match, so the stream never
goes quiet. Lines are written by Gemini (free tier) from plain facts (bowler, batter, runs, wicket type,
score). If the AI is not available, varied built-in lines are used.

LIVE_LINES=feed (default): each ball is called with the live feed's own lines (ESPN/Cricinfo: "Starc to Smith,
FOUR runs" plus the one-sentence description), translated by the AI when LIVE_LANG is not English. Milestones,
the innings break and the talk between balls still use our own lines. LIVE_LINES=ai: the AI writes every ball.

LIVE_LANG: en (English, default), ur (Urdu), hi (Hindi).
"""
import asyncio
import json
import os
import random
import re
import subprocess
import tempfile
import time

from bot.util import log

LANG = os.environ.get("LIVE_LANG", "en").lower()
VOICES = {
    "ur": ("ur-PK-AsadNeural", "ur-PK-UzmaNeural"),
    "hi": ("hi-IN-MadhurNeural", "hi-IN-SwaraNeural"),
    "en": ("en-GB-RyanNeural", "en-AU-WilliamNeural"),
}
CALLER = os.environ.get("LIVE_VOICE_1") or VOICES.get(LANG, VOICES["ur"])[0]
EXPERT = os.environ.get("LIVE_VOICE_2") or VOICES.get(LANG, VOICES["ur"])[1]
BIG = ("four", "six", "wicket", "fifty", "hundred", "innings_break")

LANG_RULES = {
    "ur": ("Write in natural spoken Urdu, in Urdu script, the way Pakistani TV commentators talk on PTV Sports "
           "and Geo Super at their most exciting: energetic, punchy and passionate, mixing in the common English cricket words people really use "
           "(shot, boundary, over, wicket, run rate, partnership, bowler, cover drive), written in Urdu script. "
           "Everything in Urdu script, including player and team names: never Roman Urdu, never Latin letters."),
    "hi": ("Write in natural spoken Hindi the way Indian TV commentators really talk (Hinglish): Hindi words in "
           "Devanagari, but every player name, team name and English cricket word (over, run rate, boundary, four, six, "
           "wicket, bowler, short ball, yorker, cover drive, mid-on, LBW, partnership...) stays in English, in Latin "
           "letters, exactly as spelled in the facts. Never write names or cricket words in Devanagari. Simple everyday "
           "Hindi, never formal or bookish words."),
    "en": ("Write in natural spoken English, like a top international TV cricket commentator: big voice, high energy, "
           "punchy and colourful phrases, vivid but accurate, the style of the most exciting world-feed broadcasts."),
}

SYSTEM = """You are the commentary box of a live cricket stream: a CALLER (main commentator, describes each ball)
and an EXPERT (former player, adds analysis and context). {lang}
Rules:
- Use only the facts given. Never invent fielders, shot names, distances or numbers that are not in the facts.
- For a wicket, say how he was out exactly as given in "dismissal" (bowled, caught, lbw, run out). If it is not
  given, just say he is out. Never invent edges, catches or fielding positions.
- Most balls get only a few words. Real commentators leave silences and never read out statistics on every ball.
- Copy the score, wickets, overs and targets exactly as written in MATCH and the facts. Never work out a new
  score yourself, never change the number of wickets, and do not repeat the score in every line.
- Sound like an energetic, top TV commentator: lively, punchy spoken phrases with rhythm and colour, building
  tension ball by ball. Connect to what just happened (the RECENT lines) and the match situation.
- Keep the energy up. Dots and singles: still lively and engaged, building pressure. Fours, sixes, wickets, fifties,
  hundreds: big, loud, memorable calls of the moment that lift the viewer. At most two exclamation marks per line.
- Never repeat a phrase from RECENT. Vary how you start every line.
- Write every number as digits (218, 8.05, 2/37), never as words, so they are read out correctly.
- Never start two lines the same way (not every line with the same word like "dekhiye").
- No hashtags, emojis, quotes or stage directions.
Answer only with JSON."""

# Two fan characters instead of a neutral box (LIVE_DUO=0 turns it off): each backs one side, they celebrate,
# groan and tease each other. Viewers come back for people, not for numbers.
DUO = os.environ.get("LIVE_DUO", "1") != "0"
DUO_NAMES = {"hi": ("Sameer", "Neha"), "ur": ("Sameer", "Neha"), "en": ("Jack", "Ollie")}
DUO_TEAMS = []


def set_duo(view):
    """The caller backs the side that batted first, the expert the other side (set once per match)."""
    if DUO and not DUO_TEAMS and view and view.get("bat_team") and view.get("bowl_team"):
        DUO_TEAMS[:] = [view["bat_team"], view["bowl_team"]]


def _system():
    s = SYSTEM.format(lang=LANG_RULES.get(LANG, LANG_RULES["ur"]))
    if DUO and DUO_TEAMS:
        a, b = DUO_NAMES.get(LANG, DUO_NAMES["en"])
        s += f"""
CHARACTERS: the CALLER is {a}, a die-hard {DUO_TEAMS[0]} fan; the EXPERT is {b}, a die-hard {DUO_TEAMS[1]} fan.
{a} wants {DUO_TEAMS[0]} to win and only ever calls {DUO_TEAMS[0]} "us" / "our boys"; {b} wants {DUO_TEAMS[1]} to win
and only ever calls {DUO_TEAMS[1]} "us" / "our boys". They never cheer for the same side.
They are old friends watching together and they never hide who they support: when their side does well they
celebrate loudly and tease the other one, when it goes badly they groan, make jokey excuses or go quiet.
The caller talks to {b} and the expert talks to {a} (never to himself).
Use each other's names now and then ({a}, {b}). Friendly banter only: never insult players, countries,
religions or viewers. The facts must still be exactly right."""
    return s


BALL_ASK = """BALL FACTS: {facts}
MATCH: {match}
RECENT: {recent}
Write the commentary for this ball as JSON: {{"caller": "...", "expert": "..."}}
caller: {caller_len}. expert: {expert_len}."""

CHAT_ASK = """MATCH: {match}
RECENT (already said, do not repeat these facts or openings): {recent}
There is a pause before the next ball. TOPIC for this exchange: {topic}
Write a natural exchange between the two about that topic, as JSON:
{{"lines": [{{"who": "expert", "text": "..."}}, {{"who": "caller", "text": "..."}}]}}
1 or 2 lines, each 8-20 words, the way a real commentary box chats: relaxed, an opinion or an observation,
not a list of numbers. Use at most one number in the whole exchange, and only if it is in MATCH.
Never mention the run rate or the score unless the topic is about them."""

PRE_ASK = """MATCH COMING UP: {match}
RECENT (already said): {recent}
The stream is on air before the first ball. TOPIC: {topic}
Write a natural exchange between the two as JSON:
{{"lines": [{{"who": "caller", "text": "..."}}, {{"who": "expert", "text": "..."}}]}}
3 lines, each 12-25 words. Do not invent players, records, the toss or the pitch report: talk only about what is given,
the excitement, and the viewers."""

PRE_TOPICS = [
    "welcome the viewers to the stream and introduce the match, the teams, the format and the venue",
    "ask viewers who will win and to write their prediction in the comments",
    "what each team will want from this match, in general terms, and how long until the start",
    "ask viewers to like the stream and subscribe so they never miss a live match",
]

CHAT_TOPICS = [
    "the current bowler's spell: is he building pressure, what should he bowl next",
    "the batter on strike: his innings so far and what he should do now",
    "the partnership: how the two batters are going together",
    "the chase or the innings plan: the run rate and what the next few overs need",
    "the last wicket and how it changed the match",
    "ask the viewers a question about who will win and invite them to comment, then answer it yourselves",
    "the fielding side's captaincy: field and bowling changes they might try",
    "friendly banter: each of you says why your own team is going to win from here and teases the other",
    "the chat prediction league: remind viewers to type FOUR, SIX or OUT in the chat before every over to score points",
]

# ---------- built-in lines (used when the AI is not available) ----------
T = {
    "ur": {
        "four": ["چوکا۔ {b} کا خوبصورت شاٹ، گیند باؤنڈری کے پار۔",
                 "یہ لگا چوکا! {b} نے گیپ ڈھونڈ لیا، فیلڈر کے پاس کوئی موقع نہیں تھا۔",
                 "شاندار ٹائمنگ! {b} کے بلے سے چار رنز اور آ گئے۔"],
        "six": ["چھکا! {b} نے گیند اسٹینڈز میں پہنچا دی۔",
                "بہت عمدہ شاٹ {b} کا، گیند تماشائیوں میں۔",
                "بہت بڑا چھکا! {b} نے لینتھ پہلے ہی پڑھ لی تھی۔"],
        "wicket": ["آؤٹ! {bw} نے وکٹ لے لی، {b} کو واپس جانا ہوگا!",
                   "یہ گئے {b}! {bw} کو بہت بڑی کامیابی ملی ہے۔",
                   "وکٹ! {b} پویلین لوٹ رہے ہیں، {bw} نے کمال کر دیا۔"],
        "fifty": ["ففٹی مکمل! {b} نے بلا اٹھایا، بہت عمدہ اننگز ہے۔",
                  "{b} کی نصف سنچری، کیا شاندار بیٹنگ ہو رہی ہے!"],
        "hundred": ["سنچری! {b} نے سو رنز مکمل کر لیے، کیا اننگز ہے!",
                    "سو رنز! {b}، پورا اسٹیڈیم کھڑا ہو کر داد دے رہا ہے!"],
        "dot": ["اچھی گیند {bw} کی، کوئی رن نہیں۔", "ڈیفینڈ کر دیا {b} نے۔",
                "{bw} دباؤ بڑھا رہے ہیں، ایک اور ڈاٹ بال۔", "سیدھی فیلڈر کے پاس، رن کا کوئی موقع نہیں۔",
                "بیٹ کو چکمہ دے گئی گیند! بہت قریب سے نکلی۔"],
        "run": ["{b} نے گیند کو پش کیا اور رن لے لیا۔", "آسانی سے رن، اسکور بورڈ چلتا رہے گا۔",
                "ہلکے ہاتھوں سے کھیلا اور دوڑ کر رن مکمل۔", "{b} نے اسٹرائیک بدل دی۔"],
        "extra": ["ایکسٹرا رن! {bw} اپنی لائن سے ہٹ گئے۔", "یہ ایکسٹرا ملا ہے بیٹنگ ٹیم کو، {bw} خوش نہیں ہوں گے۔"],
        "innings_break": ["اننگز ختم! اب دوسری اننگز میں زبردست مقابلہ ہوگا۔"],
        "partnership": "یہ شراکت اب {pr} رنز کی ہو چکی ہے، صرف {pb} گیندوں پر۔",
        "best_bowler": "اب تک کے بہترین بولر {n}، {w} وکٹیں {r} رنز دے کر۔",
        "rates": "مطلوبہ رن ریٹ {rrr} ہے، اور اس وقت رن ریٹ {crr} چل رہا ہے۔",
        "top_bat": "ٹاپ اسکورر {n}، {r} رنز {bl} گیندوں پر۔",
        "end": "میچ ختم ہو گیا۔ ہمارے ساتھ میچ دیکھنے کا بہت شکریہ، پھر ملیں گے!",
        "pre": ["السلام علیکم اور خوش آمدید! میچ کچھ ہی دیر میں شروع ہونے والا ہے، ہمارے ساتھ رہیے۔",
                "آپ کے خیال میں آج کون جیتے گا؟ کمنٹس میں اپنی پیشگوئی ضرور لکھیں۔",
                "لائیو اسٹریم کو لائیک کریں اور چینل کو سبسکرائب کریں تاکہ کوئی میچ مس نہ ہو۔"],
    },
    "en": {
        "four": ["Four. {b} finds the gap, and that runs away to the rope.", "Lovely timing from {b}, four more."],
        "six": ["Six. {b} has sent that into the crowd.", "That is a big hit from {b}, clean over the rope."],
        "wicket": ["Wicket. {b} has to go, and that is a big moment for {bw}.", "Gone. {bw} strikes, and {b} walks back."],
        "fifty": ["Fifty for {b}! A fine knock!"], "hundred": ["A hundred for {b}. What an innings this has been."],
        "dot": ["Good ball from {bw}, no run.", "Tight line, defended.", "{bw} keeps it quiet."],
        "run": ["{b} works it away for a run.", "Pushed into the gap, they take one.", "{b} rotates the strike."],
        "extra": ["An extra, {bw} will want that back."], "innings_break": ["That's the end of the innings!"],
        "partnership": "This partnership is now worth {pr} from {pb} balls.",
        "best_bowler": "Best bowler so far: {n}, {w} for {r}.",
        "rates": "The required rate is {rrr}, the current rate {crr}.",
        "top_bat": "Top scorer so far: {n} with {r} off {bl}.",
        "end": "That's the end of the match. Thanks for watching with us, see you next time!",
        "pre": ["Welcome! The match starts very soon, stay with us.",
                "Who do you think will win today? Write your prediction in the comments.",
                "Like the stream and subscribe so you never miss a live match."],
    },
}
# Hindi when the AI is out of its free limit: hand-written Hinglish, the way Indian TV commentators talk
# (names and cricket words in English, so the voice says them properly). Never machine-translated.
T["hi"] = {
    "four": ["FOUR! {b} ने gap ढूंढ लिया, गेंद सीधी boundary के पार!", "क्या timing है {b} की, चार रन और!",
             "शानदार shot! {b} का एक और boundary!", "{bw} की गेंद पर {b} का करारा जवाब, FOUR!"],
    "six": ["SIX! {b} ने गेंद को stands में भेज दिया!", "बहुत बड़ा shot! {b}, सीधा rope के पार, छक्का!",
            "{bw} की गेंद, और {b} ने उसे हवा में उड़ा दिया, SIX!"],
    "wicket": ["OUT! {b} को वापस जाना होगा, {bw} को बड़ी सफलता!", "Wicket! {bw} ने {b} का खेल खत्म कर दिया!",
               "गया! {b} out, और match में यह बहुत बड़ा moment है!"],
    "fifty": ["Fifty! {b} की शानदार पारी, पचास रन पूरे!", "{b} का fifty पूरा, बेहतरीन batting!"],
    "hundred": ["Century! {b} के सौ रन पूरे, क्या पारी है!", "शतक! {b} ने कमाल कर दिया!"],
    "dot": ["{bw} की अच्छी गेंद, कोई रन नहीं।", "Tight line, {b} ने रोक दिया।", "{bw} pressure बना रहे हैं, dot ball।",
            "कोई रन नहीं, बढ़िया bowling।", "{b} ने defend किया, कोई रन नहीं।"],
    "run": ["{b} ने एक रन लिया।", "Gap में खेला, single मिल गया।", "{b} strike बदलते हैं।", "आसानी से एक रन।",
            "{b} ने गेंद को धकेला, रन पूरा।"],
    "extra": ["Extra रन मिला, {bw} इससे खुश नहीं होंगे।", "{bw} से गलती, extra रन।"],
    "innings_break": ["और innings यहीं खत्म होती है!"],
    "partnership": "यह partnership अब {pb} गेंदों में {pr} रन की हो गई है।",
    "best_bowler": "अब तक के best bowler: {n}, {r} रन देकर {w} wicket।",
    "rates": "Required rate {rrr} है, और current rate {crr}।",
    "top_bat": "अब तक top scorer: {n}, {bl} गेंदों में {r} रन।",
    "end": "Match यहीं खत्म होता है। हमारे साथ देखने के लिए शुक्रिया, अगले match में फिर मिलेंगे!",
    "pre": ["नमस्कार! Match बस शुरू होने वाला है, हमारे साथ बने रहिए।",
            "आज कौन जीतेगा? Comments में अपनी prediction लिखिए।",
            "Stream को like कीजिए और channel subscribe कीजिए, ताकि कोई live match छूटे नहीं।"],
}


def _script_ok(j):
    """True when the text is mostly in the language's own script (digits and punctuation don't count)."""
    if LANG == "en":
        return True
    text = json.dumps(j, ensure_ascii=False)
    text = re.sub(r'"(caller|expert|lines|who|text)"|caller|expert', "", text)
    latin = len(re.findall(r"[A-Za-z]", text))
    own = len(re.findall(r"[\u0600-\u06FF]" if LANG == "ur" else r"[\u0900-\u097F]", text))
    if LANG == "hi":                          # Hinglish: names and cricket words stay in English
        return own > 0 and own >= 0.35 * (latin + own)
    return own > 0 and latin <= 0.15 * (latin + own)


def _surname(n):
    return (n or "").split()[-1] if n else ""


def _tl():
    return T.get(LANG, T["ur"])


def match_summary(v):
    s = {"batting": v.get("bat_team"), "bowling": v.get("bowl_team"), "score": v.get("score"),
         "overs": v.get("overs"), "run rate": round(v.get("crr") or 0, 2)}
    if v.get("target"):
        s["target"] = v["target"]
        s["need"] = v.get("need")
        if v.get("limit"):
            left = max(0, v["limit"] - v.get("balls", 0))
            s["balls left"] = left
            s["overs left"] = f"{left // 6}.{left % 6}"
        if v.get("rrr"):
            s["required run rate"] = round(v["rrr"], 2)
    if v.get("crease"):
        s["at the crease"] = [f"{b['name']} {b['runs']} ({b['balls']})" for b in v["crease"]]
    if v.get("bowler"):
        b = v["bowler"]
        s["bowler"] = f"{b.get('name')} {b.get('overs')}-{b.get('maidens')}-{b.get('runs')}-{b.get('wkts')}"
    pr, pb, _ = v.get("partnership") or (0, 0, [])
    if pb:
        s["partnership"] = f"{pr} off {pb} balls"
    if v.get("fow"):
        w, r, nm, sc = v["fow"][-1]
        s["last wicket"] = f"{nm} {sc} at {r}/{w}"
    return s


LINES = os.environ.get("LIVE_LINES", "feed").lower()   # feed = read the live feed's own ball lines; ai = AI writes them

FEED_ASK = """These are the live feed's lines for one ball: {lines}
MATCH: {match}
Turn them into what the commentary box says, as JSON: {{"caller": "...", "expert": "..."}}
caller: the first line, translated faithfully. expert: the second line translated, or "" if there is none.
Keep the meaning and every name and number exactly; only make it flow as spoken commentary. Do not add anything."""


def _clean(t):
    t = re.sub(r"<[^>]+>", " ", t or "")
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"\s+([,.!?;:])", r"\1", t)
    return t[:1].upper() + t[1:]


def _shout(short, kind):
    """'Starc to Smith, FOUR runs' -> 'Starc to Smith... FOUR!'"""
    s = _clean(short).rstrip(".")
    if kind in ("four", "six"):
        s = re.sub(r",\s*(FOUR|SIX)(\s+runs?)?$", lambda m: "... " + m.group(1) + "!", s, flags=re.I)
    elif kind == "wicket":
        s = re.sub(r",\s*OUT\b", "... OUT!", s, flags=re.I)
    return s if s.endswith(("!", "?")) else s + "."


# Hindi commentators say these in English. Translated, they come out as bookish Hindi or garbled Devanagari
# that the voice mispronounces, so they (and every name) are kept in English when we translate.
CRICKET_WORDS = sorted({w.strip() for w in """over, overs, maiden, run rate, required rate, boundary, boundaries, four, fours,
six, sixes, wicket, wickets, bowler, bowlers, batter, batters, batsman, short ball, yorker, bouncer, full toss, good length,
length ball, off stump, middle stump, leg stump, stumps, off side, leg side, extra cover, cover drive, straight drive,
cover, covers, backward point, point, gully, slip, slips, first slip, second slip, mid-on, mid-off, midwicket,
mid-wicket, square leg, fine leg, third man, long-on, long-off, deep square, keeper, wicketkeeper, inside edge,
outside edge, pull shot, reverse sweep, sweep, flick, LBW, run out, stumped, single, singles, partnership, inswinger,
outswinger, spinner, pacer, seamer, no ball, no-ball, wide, free hit, DRS, review, innings, target, powerplay, fifty,
half-century, hundred, century, non-striker, crease, umpire, captain, economy, Test, ODI, T20I, T20, back foot,
front foot, bouncer, googly, doosra, leg-break, off-break, full, short""".replace("\n", " ").split(",")}, key=len, reverse=True)
NAMES = set()                                  # player and team names of the match (filled by the Writer)


def _extra_hi(view):
    """The plain match lines of stat(), written in Hinglish (no translation)."""
    x = []
    if view.get("bat_team") and view.get("score"):
        x.append(f"{view['bat_team']} का score {view['score']}, {view.get('overs')} overs के बाद।")
    for c in view.get("crease") or []:
        if c.get("name"):
            x.append(f"{c['name']} {c.get('balls', 0)} गेंदों में {c.get('runs', 0)} रन पर खेल रहे हैं।")
    bw = view.get("bowler") or {}
    if bw.get("name"):
        x.append(f"{bw['name']} के figures अब तक {bw.get('runs', 0)} रन देकर {bw.get('wkts', 0)} wicket।")
    if view.get("crr") and not view.get("target"):
        x.append(f"Run rate {view['crr']:.2f} का चल रहा है।")
    if view.get("projected"):
        x.append(f"इसी रफ़्तार से {view['bat_team']} करीब {view['projected']} तक पहुँच सकते हैं।")
    fow = view.get("fow") or []
    if fow and len(fow[-1]) >= 3 and fow[-1][2]:
        x.append(f"आखिरी wicket {fow[-1][2]} का गिरा था, score तब {fow[-1][1]} था।")
    if view.get("venue"):
        x.append(f"हम live हैं {view['venue']} से।")
    x.append("Comments में बताइए, आज कौन जीतेगा? और मज़ा आ रहा है तो like ज़रूर कीजिए।")
    return x


def learn_names(view):
    """Remember this match's player and team names, so translation keeps them in English."""
    try:
        names = [view.get("bat_team"), view.get("bowl_team"), (view.get("bowler") or {}).get("name")]
        names += [b.get("name") for b in view.get("crease") or []]
        names += [f[2] for f in view.get("fow") or [] if len(f) >= 3]
        for n in names:
            if n and isinstance(n, str):
                NAMES.add(n.strip())
                NAMES.update(p for p in n.split() if len(p) > 2 and p[0].isupper())
    except Exception:
        pass


def _protect(text):
    """Swap names and cricket words for tokens the translator leaves alone; returns (text, tokens)."""
    keep = []

    def tok(m):
        keep.append(m.group(0))
        return f"Q{len(keep)}Z"
    words = sorted(NAMES | set(CRICKET_WORDS), key=len, reverse=True)
    words = [w for w in words if w and len(w) > 1]
    if words:
        text = re.sub(r"(?<![A-Za-z])(" + "|".join(re.escape(w) for w in words) + r")(?![A-Za-z])", tok, text,
                      flags=re.I)
    # any other capitalised word inside a sentence is a name too (fielders, umpires, grounds)
    text = re.sub(r"(?<=[a-z,;] )([A-Z][a-z'\-]+(?: [A-Z][a-z'\-]+)*)", tok, text)
    return text, keep


def translate(text, lang):
    """Free Google Translate (no key) for when the AI is out of its free limit.
    Hindi keeps names and cricket words in English (Hinglish), the way Indian commentators talk."""
    keep = []
    if lang == "hi":
        text, keep = _protect(text)
    try:
        import requests
        r = requests.get("https://translate.googleapis.com/translate_a/single",
                         params={"client": "gtx", "sl": "en", "tl": lang, "dt": "t", "q": text}, timeout=8)
        r.raise_for_status()
        out = "".join(p[0] for p in r.json()[0] if p and p[0]).strip()
    except Exception as e:
        log(f"translate failed: {str(e)[:80]}")
        return ""
    for i, w in reversed(list(enumerate(keep, 1))):
        out = re.sub(rf"Q\s*{i}\s*Z", w, out, flags=re.I)
    if re.search(r"Q\s*\d+\s*Z", out, re.I):     # the translator mangled a token: don't read it out
        out = re.sub(r"Q\s*\d+\s*Z", "", out, flags=re.I)
    return re.sub(r"\s+", " ", out).strip()


def feed_lines(ev):
    """The ball as the live feed calls it: [(text, is_expert, excited)], in English."""
    it = ev.item or {}
    short, text = _clean(it.get("shortText")), _clean(it.get("text"))
    if not short and not text:
        return []
    pre, post = _clean(it.get("preText")), _clean(it.get("postText"))
    big = ev.kind in BIG
    out = []
    if pre:                                   # the commentator's note before the ball (bowling change, field...)
        out.append((_end(pre), True, False))
    if short:
        out.append((_shout(short, ev.kind), False, big))
    if text and text.lower().rstrip(".") not in short.lower():
        out.append((_end(text), True, False))
    if post:                                  # and after it (end-of-over notes, what is happening out there)
        out.append((_end(post), True, False))
    return out


def _end(t):
    return t if t.endswith((".", "!", "?")) else t + "."


class Writer:
    def __init__(self, model=None):
        first = model or os.environ.get("GEMINI_MODEL")
        # lite first: it has the biggest free daily quota; the others are fallbacks if Google renames one
        self.models = list(dict.fromkeys([m for m in (first, "gemini-flash-lite-latest", "gemini-flash-latest",
                                                      "gemini-3.5-flash-lite", "gemini-3.5-flash") if m]))
        self.recent = []
        self.no_think = True
        self.calls = []                      # times of AI calls (for the free per-minute limit)
        self.per_min = int(os.environ.get("LIVE_AI_PER_MIN", "12"))
        self.client = None
        # Groq first (free, fast); several models, each with its own free daily allowance
        self.groq_key = os.environ.get("GROQ_API_KEY")
        self.groq_models = [m.strip() for m in os.environ.get(
            "GROQ_MODELS", "openai/gpt-oss-120b,qwen/qwen3.8-27b,openai/gpt-oss-20b").split(",") if m.strip()]
        self.groq_off = {}                   # model -> time it may be tried again
        if self.groq_key:
            self.client = True
        key = os.environ.get("GEMINI_API_KEY")
        if key:
            try:
                from google import genai
                self.client = genai.Client(api_key=key, http_options={"api_version": "v1beta", "timeout": 15000})
            except Exception as e:
                log(f"Gemini not available ({e}), using built-in lines")

    # ---------- AI ----------
    def _room(self, big):
        now = time.time()
        self.calls = [t for t in self.calls if now - t < 60]
        return len(self.calls) < (self.per_min if big else self.per_min - 3)

    def _ask(self, prompt, tries=2):
        """Ask, and make sure the answer is in the right script (Roman Urdu is read badly by the Urdu voice)."""
        if time.time() < getattr(self, "ai_rest", 0):
            return None                       # free limit reached a moment ago: don't wait on it, use our own lines
        for _ in range(tries):
            j = self._ask_once(prompt)
            if j is None:
                self.ai_rest = time.time() + 90
                return None
            if _script_ok(j):
                return j
            log("AI answered in the wrong script, asking again")
            prompt += ("\nIMPORTANT: your last answer had too much English. Write the Hindi words in Devanagari; only names and cricket words stay in English."
                       if LANG == "hi" else "\nIMPORTANT: your last answer used Roman/Latin letters. Write every word, including names and English cricket words, in " + ("Urdu script." if LANG == "ur" else "English."))
        return None

    def _groq(self, prompt):
        import requests
        sysmsg = _system()
        for model in list(self.groq_models):
            if self.groq_off.get(model, 0) > time.time():
                continue
            try:
                body = {"model": model, "temperature": 0.9, "max_tokens": 600,
                        "response_format": {"type": "json_object"},
                        "messages": [{"role": "system", "content": sysmsg}, {"role": "user", "content": prompt}]}
                if "gpt-oss" in model:
                    body["reasoning_effort"] = "low"
                r = requests.post("https://api.groq.com/openai/v1/chat/completions", timeout=15, json=body,
                                  headers={"Authorization": f"Bearer {self.groq_key}"})
                if r.status_code == 429:
                    wait = float(r.headers.get("retry-after") or 60)
                    self.groq_off[model] = time.time() + min(max(wait, 20), 3600)
                    log(f"Groq {model} busy (limit), trying the next one")
                    continue
                if r.status_code in (400, 404) and "model" in r.text.lower():
                    self.groq_models.remove(model)
                    log(f"Groq {model} not available: {r.text[:100]}")
                    continue
                r.raise_for_status()
                txt = r.json()["choices"][0]["message"]["content"] or ""
                i = txt.find("{")
                if i < 0:
                    continue
                obj, _ = json.JSONDecoder().raw_decode(txt[i:])
                if isinstance(obj, dict):
                    return obj
            except Exception as e:
                log(f"Groq {model} failed: {str(e)[:100]}")
        return None

    def _ask_once(self, prompt):
        self.calls.append(time.time())
        if self.groq_key:
            j = self._groq(prompt)
            if j is not None:
                return j
            wait = float(os.environ.get("LLM_WAIT", "0"))   # replays / samples: wait for the free limit to reset
            if wait and self.groq_off:
                time.sleep(min(wait, max(1.0, min(self.groq_off.values()) - time.time())))
                j = self._groq(prompt)
                if j is not None:
                    return j
        if self.client is True:              # no Gemini key: built-in lines
            return None
        for model in list(self.models):
            cfg = {"system_instruction": _system(),
                   "temperature": 1.0, "max_output_tokens": 600, "response_mime_type": "application/json"}
            if self.no_think:
                cfg["thinking_config"] = {"thinking_budget": 0}
            try:
                r = self.client.models.generate_content(model=model, contents=prompt, config=cfg)
                txt = r.text or ""
                i = txt.find("{")
                if i < 0:
                    return None
                obj, _ = json.JSONDecoder().raw_decode(txt[i:])  # first JSON object only
                return obj if isinstance(obj, dict) else None
            except Exception as e:
                msg = str(e)
                log(f"Gemini {model} failed: {msg[:100]}")
                if "400" in msg and self.no_think:
                    self.no_think = False  # this model does not take the "no thinking" setting
                    return self._ask_once(prompt)
                if "404" in msg or "NOT_FOUND" in msg or "not supported" in msg:
                    self.models.remove(model)
                    continue
                if any(c in msg for c in ("429", "503", "UNAVAILABLE", "Extra data", "Expecting")) and model != self.models[-1]:
                    continue
                return None
        return None

    # ---------- per ball ----------
    def ball(self, ev, view):
        """[(text, is_expert, excited)] for this ball."""
        set_duo(view)
        f = ev.facts()
        big = ev.kind in BIG
        out = []
        if LINES == "feed" and ev.kind not in ("fifty", "hundred", "innings_break"):
            out = self._feed(ev, view)
        if not out and self.client and self._room(big):
            facts = {k: v for k, v in f.items() if v not in (None, "")}
            full = os.environ.get("LIVE_TALK", "full") == "full"   # full = the box never goes quiet
            caller_len = ("1 or 2 short sentences, 6-20 words in all: call what happened first" if big
                          else "a short call, 4-12 words, like 'Pushed to cover, no run.'")
            if big:
                expert_len = "one or two sentences of analysis, 10-28 words: how and why it happened and what it means for the match"
            elif full:
                expert_len = ("one sentence of real analysis, 8-20 words, a new angle each time: the pressure, the required "
                              "rate, the batter's innings, the bowler's spell or plan, the partnership, or who is on top now. "
                              "Use only facts from MATCH and BALL FACTS")
            else:
                expert_len = "empty string"
            j = self._ask(BALL_ASK.format(facts=facts, match=match_summary(view), recent=self.recent[-10:],
                                          caller_len=caller_len, expert_len=expert_len))
            if j and isinstance(j.get("caller"), str) and j["caller"].strip():
                out.append((j["caller"].strip(), False, big))
                if isinstance(j.get("expert"), str) and len(j["expert"].strip()) > 3:
                    out.append((j["expert"].strip(), True, False))
        if not out:
            opts = _tl().get(ev.kind) or _tl()["run"]
            out.append((random.choice(opts).format(b=_surname(f["batter"]), bw=_surname(f["bowler"])), False, big))
            if big:
                s = self.stat(view)
                if s:
                    out.append((s, True, False))
        self.recent += [t for t, _, _ in out]
        log("ball: " + " | ".join(t for t, _, _ in out))
        return out

    def _feed(self, ev, view):
        """The feed's own lines for this ball, translated when the stream is not in English."""
        learn_names(view)
        out = feed_lines(ev)
        if not out or LANG == "en":
            return out
        res = []
        if self.client and self._room(ev.kind in BIG) and time.time() > getattr(self, "ai_rest", 0):
            j = self._ask(FEED_ASK.format(lines=[t for t, _, _ in out], match=match_summary(view)))
            if j and isinstance(j.get("caller"), str) and j["caller"].strip():
                res.append((j["caller"].strip(), False, out[0][2]))
                if isinstance(j.get("expert"), str) and len(j["expert"].strip()) > 3:
                    res.append((j["expert"].strip(), True, False))
            else:
                self.ai_rest = time.time() + 120   # AI limit reached: Google Translate for a while
        if not res and LANG == "hi":
            return []                         # no AI: our own Hinglish lines read far better than machine translation
        if not res:
            for t, ex, big in out:
                tr = translate(t, LANG)
                if tr:
                    res.append((tr, ex, big))
        return res

    # ---------- between balls ----------
    def chat(self, view):
        """A short exchange to fill a pause: [(text, is_expert, excited)]."""
        set_duo(view)
        if self.client and self._room(False):
            self.topic = (getattr(self, "topic", -1) + 1) % len(CHAT_TOPICS)
            topic = CHAT_TOPICS[self.topic]
            if "last wicket" in topic and not view.get("fow"):
                topic = CHAT_TOPICS[0]
            j = self._ask(CHAT_ASK.format(match=match_summary(view), recent=self.recent[-10:], topic=topic))
            lines = (j or {}).get("lines") or []
            out = [(l["text"].strip(), l.get("who") != "caller", False) for l in lines
                   if isinstance(l, dict) and isinstance(l.get("text"), str) and l["text"].strip()]
            if out:
                self.recent += [t for t, _, _ in out]
                log("chat: " + " | ".join(t for t, _, _ in out[:4]))
                return out[:4]
        s = self.stat(view)
        return [(s, True, False)] if s else []

    def shout(self, names):
        """Read out the viewers who called the last over right (prediction league)."""
        who = ", ".join(names[:-1]) + (" और " if LANG in ("hi", "ur") else " and ") + names[-1] if len(names) > 1 else names[0]
        if LANG in ("hi", "ur"):
            opts = [f"Prediction League! {who}, आपकी prediction बिल्कुल सही निकली, आपको एक point मिला!",
                    f"वाह {who}! आपने ये over पहले ही पकड़ लिया था। Leaderboard पर point मिल गया!",
                    f"शाबाश {who}! एकदम सही call. अगले over के लिए chat में लिखिए FOUR, SIX या OUT."]
        else:
            opts = [f"Prediction League! {who}, you called that over right, one point to you!",
                    f"Well played {who}! Spot on. Type FOUR, SIX or OUT for the next over."]
        self.shout_i = getattr(self, "shout_i", -1) + 1
        t = opts[self.shout_i % len(opts)]
        self.recent.append(t)
        return [(t, self.shout_i % 2 == 1, True)]

    def prematch(self, info, minutes_left=None):
        """Talk before the first ball: [(text, is_expert, excited)]."""
        self.pre_i = getattr(self, "pre_i", -1) + 1
        if self.client and self._room(False):
            m = {"title": info.get("title"), "teams": [t["name"] for t in info.get("teams", [])],
                 "format": info.get("format"), "venue": info.get("venue"), "series": info.get("description")}
            if minutes_left is not None:
                m["minutes until the start"] = max(0, int(minutes_left))
            j = self._ask(PRE_ASK.format(match=m, recent=self.recent[-8:], topic=PRE_TOPICS[self.pre_i % len(PRE_TOPICS)]))
            lines = (j or {}).get("lines") or []
            out = [(l["text"].strip(), l.get("who") == "expert", False) for l in lines
                   if isinstance(l, dict) and isinstance(l.get("text"), str) and l["text"].strip()]
            if out:
                self.recent += [t for t, _, _ in out]
                log("pre: " + " | ".join(t for t, _, _ in out[:3]))
                return out[:3]
        pre = _tl()["pre"]
        return [(pre[self.pre_i % len(pre)], self.pre_i % 2 == 1, False)]

    def stat(self, view):
        """A line about the match from the numbers. Never empty, so the box never goes quiet."""
        t, opts = _tl(), []
        if view.get("partnership") and view["partnership"][0] >= 20:
            pr, pb, _ = view["partnership"]
            opts.append(t["partnership"].format(pr=pr, pb=pb))
        if view.get("top_bowl"):
            b = view["top_bowl"]
            opts.append(t["best_bowler"].format(n=b["name"], w=b["wkts"], r=b["runs"]))
        if view.get("rrr"):
            opts.append(t["rates"].format(rrr=f"{view['rrr']:.2f}", crr=f"{view['crr']:.2f}"))
        if view.get("top_bat"):
            b = view["top_bat"]
            opts.append(t["top_bat"].format(n=b["name"], r=b["runs"], bl=b["balls"]))
        extra = []                            # more of the match in plain English (translated if needed)
        if view.get("bat_team") and view.get("score"):
            extra.append(f"{view['bat_team']} are {view['score']} after {view.get('overs')} overs.")
        for c in view.get("crease") or []:
            if c.get("name"):
                extra.append(f"{c['name']} is on {c.get('runs', 0)} from {c.get('balls', 0)} balls.")
        bw = view.get("bowler") or {}
        if bw.get("name"):
            extra.append(f"{bw['name']} has figures of {bw.get('wkts', 0)} for {bw.get('runs', 0)} so far.")
        if view.get("target"):
            extra.append(str(view.get("need") or "") + ".")
        elif view.get("crr"):
            extra.append(f"The run rate is {view['crr']:.2f} an over.")
        if view.get("projected"):
            extra.append(f"At this rate {view['bat_team']} are heading for around {view['projected']}.")
        if view.get("other_score"):
            extra.append(f"{view['bowl_team']} made {view['other_score']}.")
        fow = view.get("fow") or []
        if fow and len(fow[-1]) >= 3 and fow[-1][2]:
            extra.append(f"The last wicket to fall was {fow[-1][2]}, with the score on {fow[-1][1]}.")
        ov, balls = view.get("this_over") or (0, [])
        if balls:
            runs = sum(int(d) for b in balls for d in re.findall(r"\d+", str(b)))
            extra.append(f"{runs} from this over so far.")
        if view.get("venue"):
            extra.append(f"We are live from {view['venue']}.")
        extra.append("Tell us in the comments who you think wins this, and hit like if you are enjoying it.")
        if LANG == "hi":
            extra = _extra_hi(view)
        elif LANG != "en":
            learn_names(view)
            extra = [x for x in (translate(e, LANG) for e in extra[:3]) if x]
        opts += [e for e in extra if len(e) > 3]
        fresh = [o for o in opts if o not in self.recent[-8:]]
        s = random.choice(fresh or opts)
        self.recent.append(s)
        return s

    def goodbye(self):
        return [(_tl()["end"], False, False)]


def caption(ev, view):
    """Short English text for the screen (the voice is in Urdu)."""
    f = ev.facts()
    b, bw = f.get("batter") or "", f.get("bowler") or ""
    k = ev.kind
    if k == "wicket":
        how = ev.extra.get("how") or f.get("dismissal") or "out"
        return f"WICKET! {ev.extra.get('player') or b} {how} · {view['bat_team']} {ev.extra.get('score', view['score'])}"
    if k in ("fifty", "hundred"):
        return f"{ev.extra.get('player') or b} reaches {ev.extra.get('runs')}! {f['batter_score']}"
    if k == "six":
        return f"SIX! {b} {f['batter_score']} off {bw}"
    if k == "four":
        return f"FOUR! {b} {f['batter_score']} off {bw}"
    if k == "innings_break":
        return f"End of the innings: {ev.extra.get('previous', '')}"
    ball = f.get("ball") or ""
    return f"{f.get('over')}  {ball}" if ball else f"{view['score']} after {view['overs']} overs"


# ---------- voice ----------

async def _tts(text, voice, path, rate, pitch, volume):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume).save(path)


TEMPO = float(os.environ.get("LIVE_TEMPO", "1.1"))   # every voice a bit faster, same pitch (energy)
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.06,areverse"
        + (f",atempo={TEMPO}" if abs(TEMPO - 1) > 0.01 else "") + ",loudnorm=I=-14:TP=-1.5:LRA=7")


# Kokoro: a free, natural open voice that runs on this machine (no key, no daily limit). English only.
TTS = (os.environ.get("LIVE_TTS") or ("gemini" if os.environ.get("GEMINI_API_KEY") else "kokoro" if LANG == "en"
                                      else "edge")).lower()
K_CALLER = os.environ.get("KOKORO_CALLER", "bm_george")
K_EXPERT = os.environ.get("KOKORO_EXPERT", "bm_lewis")
_KOKORO = None


def _kokoro():
    global _KOKORO, TTS
    if _KOKORO is None:
        try:
            import urllib.request
            from kokoro_onnx import Kokoro
            d = os.path.expanduser("~/.cache/kokoro")
            os.makedirs(d, exist_ok=True)
            base = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
            for f in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
                if not os.path.exists(os.path.join(d, f)):
                    urllib.request.urlretrieve(base + f, os.path.join(d, f))
            _KOKORO = Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))
            log("Voice: Kokoro")
        except Exception as e:
            log(f"Kokoro not available ({e}), using the old voice")
            TTS = "edge"
    return _KOKORO


def _say_kokoro(text, expert, excited, sample_rate):
    k = _kokoro()
    if k is None:
        return None
    import numpy as np
    v = K_EXPERT if expert else K_CALLER
    speed = 1.12 if excited else (1.0 if expert else 1.06)
    try:
        audio, sr = k.create(text, voice=v, speed=speed, lang="en-gb" if v.startswith("b") else "en-us")
    except Exception as e:
        log(f"Kokoro failed: {e}")
        return None
    pcm = (np.clip(np.asarray(audio, dtype=np.float32) * (1.15 if excited else 1.0), -1, 1) * 32767).astype("<i2")
    try:
        return subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-",
                               "-af", TRIM, "-f", "s16le", "-ac", "2", "-ar", str(sample_rate), "-"],
                              input=pcm.tobytes(), capture_output=True, check=True).stdout
    except Exception as e:
        log(f"Voice decode failed: {e}")
        return None


# Gemini TTS: the most human-sounding voice we have (LIVE_TTS=gemini). Kokoro / edge are the fallbacks.
G_MODELS = [m.strip() for m in os.environ.get("GEMINI_TTS_MODELS", "gemini-3.8-flash-tts,gemini-2.5-flash-preview-tts").split(",") if m.strip()]
G_CALLER = os.environ.get("GEMINI_VOICE_CALLER", "Fenrir")     # 'excitable'
G_EXPERT = os.environ.get("GEMINI_VOICE_EXPERT", "Sadachbia")   # 'lively'
_G_OFF = {"until": 0.0}


def _say_gemini(text, expert, excited, sample_rate):
    import base64
    import requests
    key = os.environ.get("GEMINI_API_KEY")
    if not key or time.time() < _G_OFF["until"]:
        return None
    # keep the style short: a long instruction gets read out loud
    if expert:
        style = "Say quickly, with energy and punch, like an animated cricket expert on TV"
    elif excited:
        style = "Shout with huge excitement, like a TV cricket commentator calling a big moment"
    else:
        style = "Say fast and lively, like an energetic TV cricket commentator"
    lang = {"ur": " in Urdu", "hi": " in Hindi"}.get(LANG, "")
    body = {"contents": [{"parts": [{"text": f"{style}{lang}: {text}"}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {
                "prebuiltVoiceConfig": {"voiceName": G_EXPERT if expert else G_CALLER}}}}}
    for model in list(G_MODELS):
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                              params={"key": key}, json=body, timeout=25)
            if r.status_code == 404:
                G_MODELS.remove(model)
                continue
            if r.status_code == 429:
                log(f"Gemini voice {model}: limit reached, using the backup voice for a minute")
                _G_OFF["until"] = time.time() + 60
                return None
            r.raise_for_status()
            part = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
            pcm = base64.b64decode(part["data"])
            rate = int(re.search(r"rate=(\d+)", part.get("mimeType", "")).group(1)) if "rate=" in part.get("mimeType", "") else 24000
            secs = len(pcm) / 2 / rate
            if secs > len(text.split()) * 0.8 + 4:   # it read more than the line (e.g. the instruction): not used
                log(f"Gemini voice {model}: clip too long ({secs:.0f}s for {len(text.split())} words), using the backup voice")
                return None
            return subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", "-",
                                   "-af", TRIM, "-f", "s16le", "-ac", "2", "-ar", str(sample_rate), "-"],
                                  input=pcm, capture_output=True, check=True).stdout
        except Exception as e:
            log(f"Gemini voice {model} failed: {str(e)[:120]}")
    return None


def say(text, expert=False, excited=False, sample_rate=48000):
    """One line -> raw 16-bit stereo PCM, with the silence at both ends cut off (or None)."""
    if LANG != "en" and text and not _script_ok(text):
        # a built-in English line (the AI was out of its free limit): never let the Hindi/Urdu voice read English
        text = translate(text, LANG) or text
    if TTS == "gemini":
        pcm = _say_gemini(text, expert, excited, sample_rate)
        if pcm:
            return pcm
    if TTS == "kokoro" and LANG == "en":   # with Gemini, the backup is the edge voice (more energy than Kokoro)
        pcm = _say_kokoro(text, expert, excited, sample_rate)
        if pcm:
            return pcm
    voice = EXPERT if expert else CALLER
    rate, pitch, volume = ("+14%", "+8Hz", "+10%") if excited else (("+6%", "+2Hz", "+4%") if expert else ("+10%", "+5Hz", "+6%"))
    with tempfile.TemporaryDirectory() as d:
        mp3 = os.path.join(d, "v.mp3")
        try:
            asyncio.run(_tts(text, voice, mp3, rate, pitch, volume))
        except Exception as e:
            log(f"Voice failed: {e}")
            return None
        try:
            return subprocess.run(["ffmpeg", "-loglevel", "error", "-i", mp3, "-af", TRIM, "-f", "s16le", "-ac", "2",
                                   "-ar", str(sample_rate), "-"], capture_output=True, check=True).stdout
        except Exception as e:
            log(f"Voice decode failed: {e}")
            return None


def speak_lines(lines, sample_rate=48000):
    """[(text, is_expert, excited)] -> one PCM clip, the speakers following each other closely like a real box."""
    out = b""
    prev = None
    for text, expert, excited in lines:
        pcm = say(text, expert, excited, sample_rate)
        if not pcm:
            continue
        if out:
            gap = 0.22 if prev != expert else 0.12   # a breath between sentences, a beat when the speaker changes
            out += b"\x00" * (int(sample_rate * gap) * 4)
        out += pcm
        prev = expert
    return out or None


def speak(text, expert=False, excited=False, sample_rate=48000):
    """Kept for older callers."""
    return say(text, expert, excited, sample_rate)
