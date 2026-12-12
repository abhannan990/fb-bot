"""Claude chooses the best moment and writes the hook, voiceovers, callouts and caption."""
import anthropic
from pydantic import BaseModel, Field


class Callout(BaseModel):
    at: float = Field(description="Source time in seconds when the callout pops up (inside the clip)")
    text: str = Field(description="2-5 words, e.g. an ingredient, amount, temperature or step name")


class CaptionFix(BaseModel):
    at: float = Field(description="Source time of a misheard word")
    text: str = Field(description="The correct word")


class ClipPlan(BaseModel):
    start: float = Field(description="Clip start in seconds, at the start of a sentence")
    end: float = Field(description="Clip end in seconds, at the end of a sentence")
    why: str = Field(description="One sentence on why this moment works as a Reel")
    hook: str = Field(description="On-screen hook for the first seconds, max 7 words")
    voiceover: str = Field(description="Spoken intro over the first seconds, max 14 words, in the Page's own voice")
    voiceover_mid: str = Field(description="Short spoken tip or context in the Page's voice, max 12 words, adds real information")
    mid_at: float = Field(description="Source time in seconds for voiceover_mid, at a pause near the middle of the clip")
    voiceover_end: str = Field(description="Closing line in the Page's voice, max 12 words: a takeaway or a question to drive comments")
    callouts: list[Callout] = Field(description="2 to 4 on-screen recipe callouts (ingredients, amounts, key steps) timed to when they are said or shown")
    end_text: str = Field(description="End card text, max 6 words, e.g. 'Would you try this?'")
    description: str = Field(description="Facebook caption, 1-3 short sentences in our own words, no hashtags")
    hashtags: list[str] = Field(description="3 to 5 hashtags without the # sign")
    voice: str | None = Field(default=None, description="Leave empty")
    caption_fixes: list[CaptionFix] = Field(default_factory=list, description="Corrections for words the transcript misheard")


SYSTEM = """You are the editor of a Facebook Page about {niche}. You turn long YouTube videos
(used with the creator's written permission) into short vertical Reels.
Facebook demonetizes unedited reposts, so every Reel must add the Page's own value:
- an honest hook that makes people stop scrolling (show, don't oversell),
- three short voiceovers in the Page's own warm, friendly voice: an intro, a useful tip
  or context in the middle, and a closing takeaway or question,
- on-screen recipe callouts (ingredients, amounts, temperatures, key steps),
- a caption written in our own words.
Pick ONE self-contained moment that makes sense without the rest of the video
(the most satisfying technique or result), between {min_s} and {max_s} seconds long.
Start and end on sentence boundaries from the transcript. All times are seconds in the
source video and must lie inside start..end. Never promise anything the clip does not show,
and never claim to be the creator."""


def plan_clip(cfg, title, channel_name, lines):
    transcript = "\n".join(f"[{l['start']:.1f}-{l['end']:.1f}] {l['text']}" for l in lines)
    client = anthropic.Anthropic()
    resp = client.beta.messages.parse(
        model=cfg["ai"]["model"],
        max_tokens=16000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": "high"},
        system=SYSTEM.format(niche=cfg["ai"]["page_niche"],
                             min_s=cfg["clip"]["min_seconds"], max_s=cfg["clip"]["max_seconds"]),
        messages=[{"role": "user", "content":
                   f"Video title: {title}\nCreator: {channel_name}\n\nTranscript:\n{transcript}"}],
        output_format=ClipPlan,
    )
    if resp.stop_reason == "refusal" or resp.parsed_output is None:
        raise RuntimeError(f"Claude did not return a clip plan (stop_reason={resp.stop_reason})")
    plan = resp.parsed_output
    # keep the clip inside Facebook's limits whatever happens
    plan.end = min(plan.end, plan.start + cfg["clip"]["max_seconds"])
    if plan.end - plan.start < cfg["clip"]["min_seconds"]:
        plan.end = plan.start + cfg["clip"]["min_seconds"]
    return plan
