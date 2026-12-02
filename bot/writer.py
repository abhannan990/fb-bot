"""Asks the AI (Gemini or Claude) to write the caption, image text and reel script."""
import json
import os
import re

from .util import log

PROMPT = """You run a popular Facebook page called "{page}".
Audience: {audience}.
Writing style: {style}.

Write a post about this news story. Write it in your OWN words - never copy sentences from the article.

HEADLINE: {title}
SOURCE: {source}
SUMMARY: {summary}
ARTICLE TEXT (may be empty): {article}

Rules:
- Use ONLY facts and numbers found above. Never invent scores, stats, quotes or dates.
  You may add widely known career facts only if you are 100% sure they are correct.
- Hook in the first line with 1-2 emojis. Then 1-3 short lines with key facts/stats.
- Give a short bold opinion, then ask the fans a question to make them comment (e.g. "Comment below 👇").
- NEVER use engagement bait like "Like if...", "Share if...", "Tag 3 friends", "React with..." -
  Facebook hides pages that do this. A real question is fine.
- Caption max 70 words. No hashtags and no links inside the caption.
- Respect people. No insults, no hate, no gambling or betting talk.
- If the story is about death, crime, abuse, violence, tragedy or politics, or is too unclear, set "skip": true.

Return ONLY JSON in exactly this shape:
{{
  "skip": false,
  "image_headline": "max 6 words, punchy, for the picture",
  "image_subline": "max 12 words with the key fact or stat",
  "caption": "the Facebook caption",
  "hashtags": ["3 to 5 hashtags, specific ones first"],
  "reel_scenes": ["4 short on-screen lines, max 8 words each, telling the story"],
  "voiceover": "spoken script for a 20-30 second reel, 50-70 words, ends with a question to the viewers",
  "highlight": "ONE word from image_headline to colour (the most exciting word)",
  "stat": {{"value": "the single most impressive number from the facts, e.g. 112 or 3-1 (or empty)", "label": "max 4 words, e.g. RUNS OFF 98 BALLS"}},
  "people": ["exact English Wikipedia page names of the 1-3 main players/coaches/teams, most important first, e.g. Babar Azam"],
  "photo_keywords": "3-4 English words to search free stock photos, e.g. cricket batsman stadium",
  "image_prompt": "a background scene for this story in English. NO people, NO faces, NO logos, NO text. e.g. an empty cricket stadium at sunset"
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


def _ask_gemini(cfg, prompt):
    from google import genai
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY secret is missing")
    client = genai.Client(api_key=key)
    resp = client.models.generate_content(
        model=cfg["gemini_model"], contents=prompt,
        config={"response_mime_type": "application/json", "temperature": 0.9})
    return resp.text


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
    return json.loads(m.group(0))


def write_post(cfg, story, article, prompt=None):
    n = cfg["n"]
    prompt = prompt or PROMPT.format(page=cfg["page_name"], audience=n["audience"], style=n["style"],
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
    data.setdefault("photo_keywords", cfg["niche"])
    if not isinstance(data.get("stat"), dict) or not str(data["stat"].get("value", "")).strip():
        data["stat"] = None
    tags = [t if t.startswith("#") else "#" + t for t in data.get("hashtags", [])]
    for t in n.get("hashtags", []):
        if t.lower() not in [x.lower() for x in tags]:
            tags.append(t)
    data["hashtags"] = [t.replace(" ", "") for t in tags][:7]
    return data


def debate_prompt(cfg, titles):
    n = cfg["n"]
    return DEBATE_PROMPT.format(page=cfg["page_name"], audience=n["audience"],
                                stories="\n".join(f"- {t}" for t in titles) or "- (none)")


def final_caption(cfg, story, data, kind):
    parts = [data["caption"].strip(), " ".join(data["hashtags"])]
    if story.get("url"):
        parts.append(f"📰 Source: {story['source']}")
        if not cfg.get("source_link_in_comment"):
            parts[-1] += f" - {story['url']}"
    credits = data.get("photo_credits") or []
    if credits:
        parts.append("📷 Photo: " + " · ".join(dict.fromkeys(credits)) + f" (edited by {cfg['page_name']})")
    label = cfg.get("ai_label")
    if label and kind == "reel" and data.get("used_ai_voice"):
        parts.append("🤖 AI voiceover" + (" and AI images" if data.get("used_ai_image") else ""))
    elif label and data.get("used_ai_image"):
        parts.append(label)
    return "\n\n".join(parts)
