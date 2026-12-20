"""Asks the AI (Gemini or Claude) to write the caption, image text and reel script."""
import json
import os
import time
import re

from .util import log

PROMPT = """You run a popular {page_type} Facebook page called "{page}".
Audience: {audience}.
Writing style: {style}.

Write a post about this story. Use your OWN words - never copy sentences from the article.

HEADLINE: {title}
SOURCE: {source}
DETAILS: {summary}
ARTICLE TEXT (may be empty): {article}

Rules:
- Follow the writing style exactly. If it asks for simple English, every line (caption, image text,
  voiceover) must use easy everyday words a non-native reader knows.
- Use ONLY facts and numbers found above. Never invent scores, stats, quotes, names or dates.
- Be SPECIFIC to this story: the score, who starred, the turning point, what it means (table, series,
  title race, next match). No generic filler like "what a match" or "sports is amazing".
- Caption: SHORT (max 45 words). Line 1 starts with ONE tag that fits: "🚨 BREAKING:", "✅ OFFICIAL:",
  "🗣️ QUOTE:", "📊 STATS:", "🤕 INJURY:", "🔥 RECORD:" or "📰 NEWS:", then the key fact in one line.
  Then 1-2 short lines of detail. Last line: ONE easy question for fans (e.g. "Who is your player of the match? 👇").
- Make it spread (viral, but honest):
  * First line = scroll-stopper under 10 words: biggest name + strongest fact or surprise
    (e.g. "🚨 Babar Azam just broke ANOTHER record"). Use ALL CAPS on 1-2 key words only.
  * Use real emotion: shock, pride, rivalry, drama, joy - matching the facts. Never clickbait or lies.
  * Use superstar / club / country names fans search for, written in full once.
  * The question must be easy to answer in 1-2 words and split fans (A or B? Yes or no? Rate 1-10?).
  * Short lines with a blank line between blocks, 2-4 emojis in total.
  * Hashtags: 1-2 big trending ones (#Cricket #PakistanCricket #PSL #IPL #BBL #T20WorldCup) + 2-3 exact
    team/player tags (#BabarAzam #ShaheenAfridi #PAKvIND). No made-up or long hashtags.
- NEVER use engagement bait ("Like if", "Share if", "Tag 3 friends", "React with") - Facebook hides it.
- No hashtags or links inside the caption.
- Respect people. No insults, no hate, no gambling/betting talk.
- If the story is about death, crime, abuse, violence, tragedy or politics, or is too unclear, set "skip": true.
- Also skip MINOR stories global fans don't care about: college/school/local sport, schedules, ticket news,
  lower-league or minor transfers, betting/predictions, listicles, "how to watch" pages.

Reel (only used for big stories): tell THIS story like a sports TV reporter.
- reel_scenes: 4-5 on-screen lines in story order: what happened -> key moment(s) with numbers -> what it means/what's next.
- voiceover: 50-75 words (20-35 seconds). The FIRST sentence is the hook, max 8 words, the most surprising
  fact (e.g. "Babar Azam just broke a huge record."). Then the facts with numbers, then one short question.

importance = a number 1-10: {importance_hint}

Return ONLY valid JSON in exactly this shape:
{{
  "skip": false,
  "importance": 5,
  "template": "news | quote | stat  (quote = the story is mainly what a player/coach SAID: image_headline is the key quote, max 7 words; stat = there is a big impressive number: fill stat; else news)",
  "kicker": "1-2 word label above the headline: BREAKING, INJURY, TRANSFER, OFFICIAL, REPORT, BANNED, RETIRED, RECORD, CONFIRMED...",
  "image_headline": "2-6 EASY words, a COMPLETE punchy phrase (never a cut-off sentence or quote), like a big news page: 'BANNED', 'BABAR IS CAPTAIN AGAIN', 'MOONEY HITS RECORD 100'",
  "highlight": "ONE word from image_headline to put in a colour box (the most exciting word)",
  "image_subline": "one plain sentence in easy words, max 12 words, with the key fact (who, what, when)",
  "stat": {{"value": "ONLY a really impressive number from the facts (goals, points, runs, record, fee), e.g. 45 or 100M. Leave EMPTY if there is none - never things like '2 players' or '1 week'", "label": "max 4 words, e.g. POINTS IN THE GAME"}},
  "caption": "the Facebook caption",
  "hashtags": ["3 to 5 hashtags, specific ones first (team/player/competition)"],
  "reel_scenes": ["4-5 lines, max 9 words each"],
  "voiceover": "the spoken script",
  "people": ["full names of the 1-3 main PLAYERS in this story (most important first), then the team, e.g. Babar Azam, Pakistan national cricket team"],
  "photo_search": "4-8 words to find the BEST news photo for this exact story on Google/Bing Images: player full name + what/where, e.g. 'Beth Mooney century WBBL 2026' or 'South Africa v Bangladesh Test Gqeberha 2026'",
  "event_photo_search": "words to find photos of THIS match/event on Wikimedia Commons, e.g. Pakistan v England 2025 Lahore",
  "photo_keywords": "3-4 English words for general stock photos, e.g. football stadium night",
  "team_colors": ["main colour of the main team/athlete/country as hex, e.g. #6CABDD for Manchester City", "second colour"],
  "image_prompt": "a background scene in English. NO people, NO faces, NO logos, NO text."
}}"""

IMPORTANCE_NEWS = "10 = huge global story (World Cup final, superstar transfer), 5 = normal league news, 2 = minor."
IMPORTANCE_RESULT = "finals, derbies, giants losing = 8-10; normal league game = 5."

RESULT_PROMPT = """You run a popular {page_type} Facebook page called "{page}".
A match has JUST finished. Write the result post fans will see within a minute of the end.
Audience: {audience}. Style: {style}.

RESULT DATA (true facts, use only these):
{summary}

Rules:
- First line: the result with emojis, e.g. "🏏 PAKISTAN WIN by 5 wickets!" or "FULL TIME 🔥 Arsenal 2-1 Chelsea".
  Then both teams' scores / who starred (from the data only), what it means if obvious from the data
  (e.g. series win, a final win = trophy), then ONE easy question that splits fans
  (e.g. "Player of the match: Babar or Shaheen? 👇"). Short lines, 2-4 emojis, 1-2 CAPS words for emotion.
- Easy everyday English words only (readers are not native speakers).
- Never invent facts, minutes, assists, table positions or quotes. Only use details from the data, and
  always say which team a player plays for correctly. Max 60 words. No hashtags or links in the caption.
- No engagement bait ("Like if", "Share if", "Tag").

importance = a number 1-10: {result_importance_hint}

Return ONLY valid JSON:
{{
  "skip": false,
  "importance": 5,
  "image_headline": "max 5 words, e.g. PAKISTAN WIN THE SERIES",
  "highlight": "one word from image_headline",
  "image_subline": "max 10 words, e.g. Babar's century seals it in Lahore",
  "caption": "the caption",
  "hashtags": ["3-5 hashtags: teams, competition"],
  "reel_scenes": ["4 lines telling the result story, max 9 words each"],
  "voiceover": "30-45 words like a TV reporter. First sentence = the result in max 8 words (e.g. 'Pakistan win by six wickets!'), then key moments, then one short question",
  "people": ["Wikipedia names of the star player(s) from the data (scorers/winner), then the winning team, e.g. Bukayo Saka, Arsenal F.C."],
  "photo_search": "4-8 words to find the best news photo of the WINNING team / star player in this match on Google/Bing Images, e.g. 'Pakistan cricket team celebrate win Sri Lanka 2026'",
  "event_photo_search": "words to find photos of this fixture on Wikimedia Commons, e.g. Pakistan v England Gaddafi Stadium",
  "photo_keywords": "3-4 words for stock photos, e.g. cricket stadium celebration",
  "team_colors": ["winning team's main colour hex", "second colour hex"],
  "image_prompt": "background scene, NO people, NO text"
}}"""


DEBATE_PROMPT = """You run a popular Facebook page called "{page}".
Audience: {audience}.
Today's top stories on the page were:
{stories}

Create ONE fan debate post for tonight that will get lots of comments: a fun, fair question fans love
to argue about (e.g. "Who is the best captain in world cricket right now?"). Base it on the stories
above if possible. Respectful, no politics, no religion, no betting, no engagement bait like "Like if".

Return ONLY JSON:
{{
  "skip": false,
  "image_headline": "the question, max 9 words",
  "image_subline": "max 10 words, e.g. 'Drop your answer in the comments'",
  "caption": "2-4 short lines with emojis that set up the debate and ask fans to comment their answer and reason",
  "hashtags": ["2-4 hashtags"],
  "reel_scenes": ["3 short lines"],
  "voiceover": "40-word spoken version",
  "highlight": "one word of image_headline to colour",
  "people": ["Wikipedia page names of 1-2 players or teams in the question, if any"],
  "photo_keywords": "3-4 words to search free stock photos",
  "image_prompt": "background scene, NO people, NO faces, NO text"
}}"""


def _ask_gemini(cfg, prompt, first=None):
    from google import genai
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY secret is missing")
    try:  # fail fast (45s) instead of the SDK's long hidden retries, then try the next model
        client = genai.Client(api_key=key, http_options={"api_version": "v1beta", "timeout": 45000, "retry_options": {"attempts": 1}})
    except Exception:
        client = genai.Client(api_key=key, http_options={"api_version": "v1beta", "timeout": 45000})
    last = None
    models = ([first] if first else []) + [cfg["gemini_model"], "gemini-flash-latest", "gemini-3.5-flash",
              "gemini-flash-lite-latest", "gemini-3.5-flash-lite"]
    try:  # also try any other Flash model this key can use, newest first
        names = [m.name.split("/")[-1] for m in client.models.list()]
        models += sorted((n for n in names if "flash" in n and not any(x in n for x in ("image", "tts", "audio", "live", "embed", "preview-0"))), reverse=True)
    except Exception:
        pass
    for model in list(dict.fromkeys(models))[:8]:
        t0 = time.time()
        try:
            resp = client.models.generate_content(
                model=model, contents=prompt,
                config={"response_mime_type": "application/json", "temperature": 0.9})
            log(f"AI: {model} answered in {time.time() - t0:.0f}s")
            return resp.text
        except Exception as e:  # model retired / not found / busy / slow: try the next one
            last = e
            log(f"AI: {model} failed after {time.time() - t0:.0f}s: {str(e)[:120]}")
            if not any(x in str(e).lower() for x in ("404", "not_found", "no longer available", "503", "429", "500", "timeout", "timed out", "unavailable", "overloaded")):
                raise
    raise last


def _ask_claude(cfg, prompt):
    import anthropic
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise RuntimeError("ANTHROPIC_API_KEY secret is missing")
    client = anthropic.Anthropic()
    msg = client.messages.create(model=cfg["claude_model"], max_tokens=1500,
                                 messages=[{"role": "user", "content": prompt}])
    return "".join(b.text for b in msg.content if b.type == "text")


def _parse(text):
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise ValueError("AI did not return JSON")
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        from json_repair import repair_json  # fixes small mistakes like a missing comma
        return json.loads(repair_json(m.group(0)))


def write_post(cfg, story, article, prompt=None):
    n = cfg["n"]
    prompt = prompt or PROMPT.format(page=cfg["page_name"], audience=n["audience"], style=n["style"],
                                     page_type=n.get("page_type", "global sports"),
                                     importance_hint=n.get("importance_hint", IMPORTANCE_NEWS),
                                     title=story["title"], source=story["source"], summary=story["summary"],
                                     article=article or "(not available)")
    order = [_ask_claude] if cfg["ai_provider"] == "claude" else [_ask_gemini, _ask_gemini]
    if cfg["ai_provider"] != "claude" and os.environ.get("ANTHROPIC_API_KEY"):
        order.append(_ask_claude)  # backup when Gemini's free limit runs out
    last = None
    for attempt, ask in enumerate(order):
        try:
            data = _parse(ask(cfg, prompt))
            break
        except Exception as e:
            last = e
            log(f"AI attempt {attempt + 1} ({ask.__name__}) failed: {str(e)[:200]}")
    else:
        raise RuntimeError(f"AI writer failed: {last}")
    if data.get("skip"):
        return data
    for k in ("image_headline", "caption", "voiceover"):
        if not data.get(k):
            raise RuntimeError(f"AI answer is missing '{k}'")
    data.setdefault("image_subline", "")
    data.setdefault("reel_scenes", [data["image_headline"]])
    data.setdefault("image_prompt", n["image_style"])
    data.setdefault("people", [])
    try:
        data["importance"] = int(data.get("importance") or 5)
    except (TypeError, ValueError):
        data["importance"] = 5
    data.setdefault("photo_keywords", cfg["niche"])
    if not isinstance(data.get("stat"), dict) or not str(data["stat"].get("value", "")).strip():
        data["stat"] = None
    tags = [t if t.startswith("#") else "#" + t for t in data.get("hashtags", [])]
    for t in n.get("hashtags", []):
        if t.lower() not in [x.lower() for x in tags]:
            tags.append(t)
    data["hashtags"] = [t.replace(" ", "") for t in tags][:7]
    return data


def result_prompt(cfg, story):
    n = cfg["n"]
    return RESULT_PROMPT.format(page=cfg["page_name"], audience=n["audience"], style=n["style"], summary=story["summary"],
                                page_type=n.get("page_type", "global sports"),
                                result_importance_hint=n.get("result_importance_hint", IMPORTANCE_RESULT))


def fallback_result(story):
    """If the AI is down, still post the result straight away with a simple caption."""
    r = story["result"]
    s = r["sides"]
    winner = next((x for x in s if x["winner"]), None)
    loser = next((x for x in s if x is not winner), s[-1]) if winner else None
    cricket = r["kind"] == "cricket"
    head = f"{winner['short']} WIN" if winner else ("MATCH DRAWN" if cricket else "HONOURS EVEN")
    # star players for the photo: winning team's scorers (football) or top scorer (NBA)
    stars = [g.rsplit(" ", 2)[0] for g in r["details"] if winner and g.endswith(f"({winner['abbr']})")]
    stars = [" ".join(w for w in g.split() if not w[0].isdigit() and not w.startswith("(")) for g in stars]
    stars += [x["star"] for x in ([winner] if winner else []) + s if x.get("star")]  # winner's star first
    scenes = [f"{winner['name']} beat {loser['name']}" if winner else story["title"]]
    if r["details"]:
        scenes.append("Goals: " + ", ".join(d.rsplit(" (", 1)[0] for d in r["details"][:3]))
    scenes += [x["star_line"] for x in s if x.get("star_line")]
    cap = f"🚨 FULL TIME: {story['title']}"
    if cricket:
        cap = f"🏏 RESULT: {story['title']}\n{s[0]['name']} {s[0]['score']} v {s[1]['name']} {s[1]['score']}"
        scenes = [story["title"]] + [f"{x['name']}: {x['score']}" for x in s]
        if winner:
            stars = [winner["name"] + (" national cricket team" if r.get("international") else "")]
    if r["details"]:
        cap += "\n⚽ " + ", ".join(r["details"][:6])
    cap += "\n\nWhat did you make of that? 👇"
    tags = ["#" + "".join(ch for ch in x["short"] if ch.isalnum()) for x in s[:2]]
    return {"skip": False, "importance": 6, "image_headline": head.upper(), "highlight": "",
            "image_subline": r["league_name"], "caption": cap, "hashtags": tags + (["#Cricket"] if cricket else ["#FullTime"]),
            "reel_scenes": scenes[:4], "voiceover": ("" if cricket else "Full time. ") + ". ".join(scenes[:3]) + ". What did you make of that?", "people": list(dict.fromkeys(stars))[:2],
            "event_photo_search": r["event_name"].replace(" v ", " ") if cricket else r["event_name"],
            "photo_keywords": "cricket stadium" if cricket else f"{story['sport'].replace('-', ' ')} game action",
            "team_colors": [x["color"] for x in s if x["winner"] and x["color"]][:1], "image_prompt": "stadium at night", "stat": None}


def fallback_news(story):
    """Simple post when the AI is not available: real headline, summary and source."""
    import re as _re
    title = story["title"].strip()
    words = title.split()
    speaker, _, rest = title.partition(":") if ":" in title[:45] else ("", "", title)
    quote = None
    for pat in (r"“(.{6,90}?)”", r'(?:^|\s)"([^"]{6,90})"', r"(?:^|\s)[‘'](.{6,90}?)[’'](?=$|\s|[,.!?])"):
        quote = quote or _re.search(pat, rest)
    qt = quote.group(1).strip() if quote else ""
    if len(qt) > 34:
        qt = qt.split(",")[0] if len(qt.split(",")[0]) <= 34 else ""
    if qt:  # "Langer: ... left 'nowhere to go'"  ->  'NOWHERE TO GO'
        head = f"'{qt}'"
    elif speaker.strip() and len(speaker.split()) <= 7:
        head = speaker.strip()
    else:
        w = (rest or title).split()
        if len(w) <= 7:
            head = " ".join(w).rstrip(",:;")
        else:  # never cut a sentence in half: use the main name(s) instead ("KANE WILLIAMSON")
            who = _re.findall(r"\b[A-Z][a-z]+(?:[ -][A-Z][a-z]+)+\b", title)
            who = [n for n in who if n.split()[0] not in {"The", "In", "After", "On", "At"}]
            head = who[0] if who else " ".join(w[:5]).rstrip(",:;")
    sub = title if head != title else ""
    sub = sub if len(sub) < 110 else sub[:107].rsplit(" ", 1)[0] + "..."
    summ = story.get("summary", "")
    summ = summ if len(summ) < 220 else summ[:217].rsplit(" ", 1)[0] + "..."
    names = _re.findall(r"\b[A-Z][a-z]+(?:[ -][A-Z][a-z]+)+\b", title)  # e.g. "Max Verstappen"
    names = [" ".join(n.split()[:2]) for n in names]
    if speaker.strip():
        sp = speaker.strip().split()
        names = [" ".join(sp) if len(sp) <= 2 else sp[-1]] + names
    return {"skip": False, "importance": 5, "image_headline": head, "highlight": "", "image_subline": sub,
            "kicker": "QUOTE" if qt else "REPORT",
            "stat": None, "caption": f"🚨 {title}\n\n{summ}\n\nWhat do you think? 👇".replace("\n\n\n", "\n\n"),
            "hashtags": [f"#{story.get('sport', 'sports').replace('-', '').title()}"],
            "reel_scenes": [head], "voiceover": title, "people": names[:2] or [title],
            "event_photo_search": title, "photo_keywords": f"{story.get('sport', 'sports').replace('-', ' ')} action",
            "team_colors": [], "image_prompt": "stadium"}


def debate_prompt(cfg, titles):
    n = cfg["n"]
    return DEBATE_PROMPT.format(page=cfg["page_name"], audience=n["audience"],
                                stories="\n".join(f"- {t}" for t in titles) or "- (none)")


def final_caption(cfg, story, data, kind):
    parts = [data["caption"].strip()]
    if cfg.get("follow_line"):
        parts.append(cfg["follow_line"].format(page=cfg["page_name"]))
    parts.append(" ".join(data["hashtags"]))
    if story.get("url") and cfg.get("source_in_caption"):
        parts.append(f"📰 Source: {story['source']}")
    if cfg.get("photo_credit_in_caption") and data.get("photo_credits"):
        parts.append("📷 Photo: " + " · ".join(dict.fromkeys(data["photo_credits"])))
    label = cfg.get("ai_label")
    if label and kind == "reel" and data.get("used_ai_voice"):
        parts.append("🤖 AI voiceover" + (" and AI images" if data.get("used_ai_image") else ""))
    elif label and data.get("used_ai_image"):
        parts.append(label)
    return "\n\n".join(parts)
