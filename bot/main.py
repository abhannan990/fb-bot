"""Main program. GitHub runs this every 10 minutes.

  python -m bot.main               normal run (posts a new story if there is one)
  python -m bot.main --mode now    post right away, even outside active hours
  python -m bot.main --mode preview  make the image/reel but DON'T post (files go to output/)
  python -m bot.main --mode check  test your keys, Facebook token and news feeds
"""
import argparse
import json
import os
import sys
import time
import traceback

from . import state as st
from .alerts import alert
from .util import OUTPUT, load_config, log, now_local


def time_to_post(cfg, state, now):
    start, end = cfg["active_hours"]
    if not (start <= now.hour < end):
        return f"outside active hours ({start}:00-{end}:00)"
    cap = cfg.get("max_posts_per_day") or 0
    if cap and state["today_posts"] >= cap:
        return f"daily limit of {cap} reached"
    gap = time.time() - state.get("last_post_ts", 0)
    if gap < cfg["min_gap_minutes"] * 60:
        return f"last post was only {int(gap / 60)} min ago"
    return None


def choose_kind(cfg, state, breaking, forced, hour):
    if forced:
        return forced
    if breaking and cfg.get("breaking_reels"):
        return "reel"
    every = cfg.get("reel_every") or 0
    if hour in cfg.get("peak_hours", []) and cfg.get("reel_every_peak"):
        every = cfg["reel_every_peak"]
    if every and (state.get("total_posts", 0) + 1) % every == 0:
        return "reel"
    return "photo"


def run_check(cfg):
    from .facebook import Facebook
    from .news import fetch_candidates
    ok = True
    print("\n== AI key ==")
    key = "ANTHROPIC_API_KEY" if cfg["ai_provider"] == "claude" else "GEMINI_API_KEY"
    print(f"{key}: {'found' if os.environ.get(key) else 'MISSING'}")
    ok &= bool(os.environ.get(key))
    print("\n== Facebook ==")
    try:
        print(f"Token works. Page name: {Facebook(cfg).check()}")
    except Exception as e:
        ok = False
        print(f"PROBLEM: {e}")
    print("\n== News feeds ==")
    cands = fetch_candidates(cfg, st.load())
    print(f"{len(cands)} fresh stories ready to post. Top 5:")
    for c in cands[:5]:
        print(f"  - [{', '.join(sorted(c['sources']))}] {c['title']}")
    if not ok:
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default=os.environ.get("BOT_MODE") or "auto", choices=["auto", "now", "preview", "check", "demo"])
    ap.add_argument("--kind", default=os.environ.get("BOT_KIND") or "", choices=["", "photo", "reel"])
    ap.add_argument("--sample", help="use a sample story JSON file instead of live news (for testing)")
    args = ap.parse_args()

    cfg = load_config()
    if args.mode == "check":
        return run_check(cfg)
    if args.mode == "demo":  # design test: real photos + a ready-made story, no AI key and no Facebook needed
        with open(os.path.join(os.path.dirname(OUTPUT), "samples", "demo.json"), encoding="utf-8") as f:
            demo = json.load(f)
        os.makedirs(OUTPUT, exist_ok=True)
        for kind in ("photo", "reel"):
            story = {**demo["story"], "breaking": True}
            publish(cfg, json.loads(json.dumps(demo["content"])), story, kind, "preview")
        return

    state = st.load()
    now = now_local(cfg)
    st.new_day_if_needed(state, now.strftime("%Y-%m-%d"))

    if args.mode == "auto":
        why_not = time_to_post(cfg, state, now)
        if why_not:
            log(f"Not posting now: {why_not}")
            st.save(state)
            return

    from .news import article_text, fetch_candidates, is_breaking
    from .writer import debate_prompt, write_post

    today = now.strftime("%Y-%m-%d")
    if (args.mode == "auto" and not args.sample and now.hour == cfg.get("debate_post_hour", -1)
            and state.get("debate_day") != today):
        state["debate_day"] = today
        return debate_post(cfg, state, now, args, write_post, debate_prompt)

    if args.sample:
        with open(args.sample, encoding="utf-8") as f:
            s = json.load(f)
        s.setdefault("published", time.time())
        cands = [{**s, "sources": set(s.get("sources", [s["source"]])), "latest": s["published"], "also": []}]
    else:
        cands = fetch_candidates(cfg, state)
    if not cands:
        log("No new stories right now.")
        st.save(state)
        return
    # breaking stories first, then the most reported, then the newest
    cands.sort(key=lambda c: (is_breaking(c, cfg), len(c["sources"]), c["latest"]), reverse=True)

    os.makedirs(OUTPUT, exist_ok=True)
    for story in cands[:4]:  # if the AI skips a story (sensitive topic), try the next one
        breaking = is_breaking(story, cfg)
        log(f"Story: {story['title']}  [{', '.join(sorted(story['sources']))}]{'  BREAKING' if breaking else ''}")
        data = write_post(cfg, story, "" if args.sample else article_text(story["url"]))
        if data.get("skip"):
            log("AI says this topic is not suitable - skipping it.")
            st.mark_seen(state, story, "skipped")
            for other in story["also"]:
                st.mark_seen(state, other, "skipped")
            continue
        story["breaking"] = breaking
        kind = choose_kind(cfg, state, breaking, args.kind, now.hour)
        fb_id, caption = publish(cfg, data, story, kind, args.mode)
        if fb_id is None:
            return
        st.record_post(state, story, kind, fb_id, caption)
        for other in story["also"]:
            st.mark_seen(state, other, "duplicate")
        st.save(state)
        return
    st.save(state)
    log("No suitable story this time.")


def publish(cfg, data, story, kind, mode):
    """Make the image/reel and post it. Returns (Facebook id or None in preview mode, caption)."""
    from .writer import final_caption
    stamp = time.strftime("%Y%m%d-%H%M%S")
    media = make_media(cfg, data, story, kind, stamp)
    caption = final_caption(cfg, story, data, kind)
    with open(os.path.join(OUTPUT, f"{stamp}-caption.txt"), "w", encoding="utf-8") as f:
        f.write(caption)
    print("\n----- CAPTION -----\n" + caption + "\n-------------------\n")
    if mode == "preview":
        log(f"Preview only, nothing posted. Files are in output/ ({os.path.basename(media)})")
        return None, caption
    from .facebook import Facebook
    fb = Facebook(cfg)
    fb_id = fb.post_reel(media, caption) if kind == "reel" else fb.post_photo(media, caption)
    log(f"Posted {kind} to Facebook: {fb_id}")
    if cfg.get("source_link_in_comment") and story.get("url"):
        fb.comment(fb_id, f"📰 Read more ({story['source']}): {story['url']}")
    return fb_id, caption


def debate_post(cfg, state, now, args, write_post, debate_prompt):
    titles = [s["title"] for s in state["seen"] if s["status"] == "posted"][-8:]
    story = {"id": "debate-" + now.strftime("%Y%m%d"), "title": "Fan debate", "url": "",
             "source": cfg["page_name"], "label": "FAN DEBATE"}
    data = write_post(cfg, story, "", prompt=debate_prompt(cfg, titles))
    if data.get("skip"):
        st.save(state)
        return
    log(f"Daily fan debate: {data['image_headline']}")
    kind = args.kind or "photo"
    fb_id, caption = publish(cfg, data, story, kind, args.mode)
    if fb_id:
        st.record_post(state, story, kind, fb_id, caption)
    st.save(state)


def make_media(cfg, data, story, kind, stamp):
    from .images import ai_background, make_post_image, prepare_photo, template_background
    photos = []
    if cfg.get("use_real_photos", True):
        from .photos import find_photos
        photos = find_photos(data, want=4 if kind == "reel" else 1)
    if kind == "reel":
        from .reels import make_reel
        work = os.path.join(OUTPUT, "tmp")
        os.makedirs(work, exist_ok=True)
        return make_reel(cfg, data, story, os.path.join(OUTPUT, f"{stamp}-reel.mp4"), work, photos)
    data["used_ai_image"] = False
    if photos:
        bg, credit = prepare_photo(photos[0].img, 1080, 1080), photos[0].credit
        data["photo_credits"] = [credit]
    else:
        credit = None
        bg = ai_background(data["image_prompt"], cfg["n"]["image_style"], 1080, 1080)
        data["used_ai_image"] = bg is not None
        bg = bg or template_background(cfg["n"]["colors"], 1080, 1080)
    return make_post_image(cfg, data, story, bg, os.path.join(OUTPUT, f"{stamp}-post.jpg"), credit)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        traceback.print_exc()
        alert(f"{type(e).__name__}: {e}")
        sys.exit(1)
