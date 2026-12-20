"""Main program.

  python -m bot.main --loop          SERVER MODE (fastest): runs non-stop, live scores every ~45 s, news every ~2 min
  python -m bot.main                 one check (used by GitHub every 5 minutes)
  python -m bot.main --mode now      post the top story right away
  python -m bot.main --mode preview  make the image/reel but DON'T post (files go to output/)
  python -m bot.main --mode check    test your keys, Facebook token, news feeds and live scores
  python -m bot.main --mode demo     design test with ready-made stories (no keys needed)
"""
import argparse
import json
import os
import re
import sys
import time
import traceback

from . import state as st
from .alerts import alert
from .util import OUTPUT, ROOT, load_config, log, now_local


# ---------------------------------------------------------------- decisions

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


def choose_kind(cfg, state, data, story, forced):
    """Pictures for most posts. Reels only for big stories (and only a few a day)."""
    if forced:
        return forced
    rc = cfg.get("reels") or {}
    if state.get("today_reels", 0) >= rc.get("max_per_day", 5):
        return "photo"
    if data.get("importance", 5) >= rc.get("min_importance", 8):
        return "reel"
    if story.get("result") and rc.get("big_results", True):
        from .results import is_big
        if is_big(story["result"], cfg) and data.get("importance", 5) >= 7:
            return "reel"
    return "photo"


def sport_mix_order(cands, state, cfg, is_breaking):
    """Breaking first; otherwise avoid posting the same sport too many times in a row."""
    recent = state.get("recent_sports", [])
    n = cfg.get("max_same_sport_in_row", 2)
    tired = recent[-1] if len(recent) >= n and len(set(recent[-n:])) == 1 else None
    prio = [k.lower() for k in (cfg.get("n") or {}).get("priority_keywords", [])]

    def key(c):
        b = is_breaking(c, cfg)
        text = f" {c['title']} {c.get('summary', '')} ".lower()
        p = bool(prio) and any(re.search(rf"\b{re.escape(k)}", text) for k in prio)  # e.g. Pakistan stories first
        return (b and p, p, b, b or c.get("sport") != tired, len(c["sources"]), c["latest"])
    return sorted(cands, key=key, reverse=True)


def remember_sport(state, sport):
    state["recent_sports"] = (state.get("recent_sports", []) + [sport or "general"])[-10:]


# ---------------------------------------------------------------- making + posting

def make_media(cfg, data, story, kind, stamp):
    from .colors import make_palette
    from .images import ai_background, make_clean_image, make_post_image, prepare_photo, template_background
    photos = []
    data["sport_hint"] = {"football": "football", "basketball": "basketball", "f1": "racing driver", "ufc": "fighter",
                          "tennis": "tennis", "cricket": "cricket", "american-football": "american football"
                          }.get(story.get("sport"), "")
    data.setdefault("title_hint", story.get("title", "") if not story.get("result") else "")
    if story.get("url") and not story.get("result"):  # the article's own photo comes first
        data["article_urls"] = [story["url"]] + [o["url"] for o in story.get("also", []) if o.get("url")]
        data["article_urls"].sort(key=lambda u: "news.google.com" in u)  # direct site links first
        data["feed_images"] = [x for x in [story.get("image")] + [o.get("image") for o in story.get("also", [])] if x]
    data.setdefault("generic_photo_search", cfg["n"].get("photo_search", ""))
    if cfg.get("use_real_photos", True):
        from .photos import find_photos
        photos = find_photos(data, want=4 if kind == "reel" else 1, cfg=cfg)
    # colour scheme for THIS post: team colours, else the photo's colours
    dark, accent = make_palette(cfg, data, photos[0].img if photos else None, story.get("result"))
    if cfg["n"].get("brand_accent") and cfg.get("post_style") == "clean":
        accent = cfg["n"]["brand_accent"]  # one bright brand colour: never blue-on-blue with the jersey
    pcfg = {**cfg, "n": {**cfg["n"], "colors": [dark, accent]}}
    log(f"Colours: {dark} / {accent}")
    if kind == "reel":
        from .reels import make_reel
        work = os.path.join(OUTPUT, "tmp")
        os.makedirs(work, exist_ok=True)
        return make_reel(pcfg, data, story, os.path.join(OUTPUT, f"{stamp}-reel.mp4"), work, photos)
    data["used_ai_image"] = False
    W, H = cfg.get("post_size", [1080, 1350])
    if photos:
        bg, credit = prepare_photo(photos[0].img, W, H), photos[0].credit
        data["photo_credits"] = [credit]
    else:
        credit = None
        bg = ai_background(data["image_prompt"], cfg["n"]["image_style"], W, H)
        data["used_ai_image"] = bg is not None
        bg = bg or template_background(pcfg["n"]["colors"], W, H)
    if bg.size != (W, H):
        bg = prepare_photo(bg, W, H)
    draw = make_clean_image if cfg.get("post_style", "classic") == "clean" else make_post_image
    return draw(pcfg, data, story, bg, os.path.join(OUTPUT, f"{stamp}-post.jpg"), credit)


def publish(cfg, data, story, kind, mode):
    """Make the image/reel and post it. Returns (Facebook id or None in preview mode, caption)."""
    from .writer import final_caption
    os.makedirs(OUTPUT, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    t0 = time.time()
    media = make_media(cfg, data, story, kind, stamp)
    caption = final_caption(cfg, story, data, kind)
    with open(os.path.join(OUTPUT, f"{stamp}-caption.txt"), "w", encoding="utf-8") as f:
        f.write(caption)
    print("\n----- CAPTION -----\n" + caption + "\n-------------------\n")
    log(f"{kind} made in {time.time() - t0:.0f}s")
    if mode == "preview":
        log(f"Preview only, nothing posted. Files are in output/ ({os.path.basename(media)})")
        return None, caption
    from .facebook import Facebook
    fb = Facebook(cfg)
    fb_id = fb.post_reel(media, caption) if kind == "reel" else fb.post_photo(media, caption)
    if kind == "reel":
        from . import youtube
        if youtube.enabled(cfg):
            try:  # a YouTube problem must never stop the Facebook post
                youtube.upload_short(cfg, media, data, story, caption)
            except Exception as e:
                log(f"YouTube Shorts upload failed: {str(e)[:300]}")
    log(f"Posted {kind} to Facebook: {fb_id}")
    if cfg.get("source_link_in_comment") and story.get("url"):
        fb.comment(fb_id, f"📰 Read more ({story['source']}): {story['url']}")
    return fb_id, caption


# ---------------------------------------------------------------- the jobs

def do_results(cfg, state, args):
    """Post every match that has just finished. Returns how many were posted."""
    from .results import fetch_results, is_big, result_story
    from .writer import fallback_result, result_prompt, write_post
    done = 0
    # Spread results out: at most N per run (big games first), the rest wait in a queue for the next runs.
    limit = cfg.get("results", {}).get("max_per_run", 3) or 999
    now_ts = int(time.time())
    queue = [q for q in state.get("results_queue", []) if now_ts - q.get("queued", now_ts) < 6 * 3600]
    for r in fetch_results(cfg, state):
        r["queued"] = now_ts
        queue.append(r)
    queue.sort(key=lambda r: (not is_big(r, cfg), r.get("queued", 0)))
    todo, state["results_queue"] = queue[:limit], queue[limit:]
    if state["results_queue"]:
        log(f"{len(state['results_queue'])} more result(s) waiting for the next runs")
    for r in todo:
        story = result_story(r)
        log(f"RESULT: {story['title']}")
        try:
            data = write_post(cfg, story, "", prompt=result_prompt(cfg, story))
        except Exception as e:  # AI down: still post the result fast with a simple caption
            log(f"AI failed for result, using simple caption: {e}")
            data = fallback_result(story)
        if data.get("skip"):
            continue
        kind = choose_kind(cfg, state, data, story, args.kind)
        fb_id, caption = publish(cfg, data, story, kind, args.mode)
        if args.mode == "preview":
            continue
        st.record_post(state, story, kind, fb_id, caption)
        teams = [x["short"] for x in r["sides"][:2]]
        state["results_posted"] = (state.get("results_posted", []) + [{"teams": teams, "ts": int(time.time())}])[-50:]
        remember_sport(state, story["sport"])
        st.save(state)
        done += 1
    st.save(state)
    return done


def do_news(cfg, state, args, now):
    from .news import article_text, fetch_candidates, is_breaking
    from .writer import debate_prompt, write_post

    today = now.strftime("%Y-%m-%d")
    if args.mode == "auto" and now.hour == cfg.get("debate_post_hour", -1) and state.get("debate_day") != today:
        state["debate_day"] = today
        return debate_post(cfg, state, now, args, write_post, debate_prompt)

    cands = fetch_candidates(cfg, state)
    if not cands:
        log("No new stories right now.")
        st.save(state)
        return
    cands = sport_mix_order(cands, state, cfg, is_breaking)
    want, posted = max(1, cfg.get("news_per_run", 1)), 0
    for story in cands[:want + 4]:  # if the AI skips a story (sensitive topic), try the next one
        breaking = is_breaking(story, cfg)
        log(f"Story [{story['sport']}]: {story['title']}  [{', '.join(sorted(story['sources']))}]"
            f"{'  BREAKING' if breaking else ''}")
        try:
            data = write_post(cfg, story, article_text(story["url"]))
        except Exception as e:  # AI down: still post the news with a simple caption
            from .writer import fallback_news
            log(f"AI failed, using simple caption: {str(e)[:120]}")
            data = fallback_news(story)
        if data.get("skip"):
            log("AI says this topic is not suitable - skipping it.")
            st.mark_seen(state, story, "skipped")
            for other in story["also"]:
                st.mark_seen(state, other, "skipped")
            continue
        story["breaking"] = breaking
        kind = choose_kind(cfg, state, data, story, args.kind)
        log(f"Importance {data['importance']}/10 -> {kind}")
        fb_id, caption = publish(cfg, data, story, kind, args.mode)
        posted += 1
        if fb_id is not None:
            st.record_post(state, story, kind, fb_id, caption)
            for other in story["also"]:
                st.mark_seen(state, other, "duplicate")
            remember_sport(state, story["sport"])
            st.save(state)
        if posted >= want:
            return
    st.save(state)
    if not posted:
        log("No suitable story this time.")


def debate_post(cfg, state, now, args, write_post, debate_prompt):
    titles = [s["title"] for s in state["seen"] if s["status"] == "posted"][-8:]
    story = {"id": "debate-" + now.strftime("%Y%m%d"), "title": "Fan debate", "url": "",
             "source": cfg["page_name"], "label": "FAN DEBATE", "sport": "general"}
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


def run_once(cfg, args, news=True):
    state = st.load()
    now = now_local(cfg)
    st.new_day_if_needed(state, now.strftime("%Y-%m-%d"))
    do_results(cfg, state, args)
    if not news:
        return
    if args.mode == "auto":
        why_not = time_to_post(cfg, state, now)
        if why_not:
            log(f"News: not posting now ({why_not})")
            st.save(state)
            return
    do_news(cfg, state, args, now)


# ---------------------------------------------------------------- server mode

def loop(args):
    """Runs forever on a server. Checks live scores often and news a bit less often."""
    last_news, last_pull, last_alert = 0.0, time.time(), {}
    log("Server mode started.")
    while True:
        cfg = load_config()  # picks up config changes without a restart
        started = time.time()
        news_due = started - last_news >= cfg.get("check_news_every_seconds", 120)
        try:
            run_once(cfg, args, news=news_due)
        except Exception as e:
            traceback.print_exc()
            msg = f"{type(e).__name__}: {e}"
            if time.time() - last_alert.get(msg, 0) > 3600:  # same problem: alert once an hour at most
                alert(msg)
                last_alert[msg] = time.time()
        if news_due:
            last_news = started
        # every 15 minutes: get the newest code/settings from GitHub (restart happens on the next update)
        if time.time() - last_pull > 900 and os.path.isdir(os.path.join(ROOT, ".git")):
            before = os.popen(f"git -C '{ROOT}' rev-parse HEAD").read()
            os.system(f"git -C '{ROOT}' pull -q --ff-only >/dev/null 2>&1")
            last_pull = time.time()
            if os.popen(f"git -C '{ROOT}' rev-parse HEAD").read() != before:
                log("New version downloaded from GitHub - restarting.")
                os.execv(sys.executable, [sys.executable, "-m", "bot.main", "--loop"])
        time.sleep(max(5, cfg.get("check_scores_every_seconds", 45) - (time.time() - started)))


# ---------------------------------------------------------------- check / demo

def run_check(cfg):
    from .facebook import Facebook
    from .news import fetch_candidates
    from .results import _get, fetch_results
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
    print("\n== Live scores ==")
    if ((cfg.get("results") or {}).get("cricket") or {}).get("enabled"):
        from .results import fetch_cricket
        allc, total = fetch_cricket(cfg, {}, raw=True)
        print(f"  cricket: {total} matches on ESPN now, {len(allc)} finished")
    for sport, leagues in (cfg.get("results") or {}).get("leagues", {}).items():
        for lg in leagues:
            _, _, data, err = _get(sport, lg)
            n = len((data or {}).get("events", []))
            print(f"  {sport}/{lg}: {'ERROR ' + err if err else f'{n} games today'}")
    recent = fetch_results(cfg, {"results_init": True, "cricket_init": True, "results_seen": []})
    print(f"  finished in the last few hours: {len(recent)}")
    for r in recent[:8]:
        print(f"   - {r['league_name']}: " + " vs ".join(f"{s['name']} {s['score']}" for s in r["sides"])
              + f"  [{r['status']}] {'; '.join(r['details'][:4])}")
    print("\n== News feeds ==")
    cands = fetch_candidates(cfg, st.load())
    print(f"{len(cands)} fresh stories ready to post. Top 8:")
    for c in cands[:8]:
        print(f"  - [{c['sport']}] [{', '.join(sorted(c['sources']))}] {c['title']}")
    if not ok:
        sys.exit(1)


def run_demo(cfg):
    """Design test with REAL results from the last day. Uses the AI if a key is set, else a simple caption.
    Nothing is posted."""
    from .results import fetch_results, is_big, result_story
    from .writer import fallback_result, result_prompt, write_post
    cfg["post_style"] = cfg.get("demo_post_style", cfg.get("post_style"))  # try a new design before going live
    res = fetch_results(cfg, {"results_init": True, "results_seen": []}, lookback_days=1)
    res.sort(key=lambda r: (is_big(r, cfg), r["kind"] in ("match", "cricket"), r["start"]), reverse=True)
    picked, sports = [], set()
    for r in res:  # one per sport (cricket: one per series), up to 3
        key = r["league"] if r["sport"] == "cricket" else r["sport"]
        if key not in sports:
            picked.append(r)
            sports.add(key)
        if len(picked) == 3:
            break
    log(f"Demo: {len(res)} finished matches found, using {len(picked)}")
    if not picked:
        with open(os.path.join(ROOT, "samples", "demo.json"), encoding="utf-8") as f:
            for d in json.load(f):
                publish(cfg, d["content"], {**d["story"], "breaking": True}, d.get("kind", "photo"), "preview")
        return
    from .news import article_text, fetch_candidates
    from .writer import fallback_news
    news, nsports = [], set()
    cands = sport_mix_order(fetch_candidates(cfg, {"seen": []}), {}, cfg, lambda c, cfg: False)
    one_sport = len({c["sport"] for c in cands}) <= 1
    for c in cands:
        key = c["id"] if one_sport else c["sport"]  # cricket-only page: just the top stories
        if key not in nsports:
            news.append(c)
            nsports.add(key)
        if len(news) == cfg.get("demo_news", 3):
            break
    for n, story in enumerate(news):
        log(f"Demo news [{story['sport']}]: {story['title']}")
        try:
            data = write_post(cfg, story, article_text(story["url"]))
        except Exception as e:
            log(f"(no AI: {str(e)[:60]}) using simple caption")
            data = fallback_news(story)
        if not data.get("skip"):
            publish(cfg, data, {**story, "breaking": n == 0}, "photo", "preview")
    for i, r in enumerate(picked):
        story = result_story(r)
        try:
            data = write_post(cfg, story, "", prompt=result_prompt(cfg, story))
        except Exception as e:
            log(f"(no AI: {str(e)[:60]}) using simple caption")
            data = fallback_result(story)
        for kind in (["photo", "reel"] if i == 0 else ["photo"]):
            publish(cfg, json.loads(json.dumps(data)), story, kind, "preview")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", default=os.environ.get("BOT_MODE") or "auto",
                    choices=["auto", "now", "preview", "check", "demo"])
    ap.add_argument("--kind", default=os.environ.get("BOT_KIND") or "", choices=["", "photo", "reel"])
    ap.add_argument("--loop", action="store_true", help="server mode: run forever")
    args = ap.parse_args()

    if args.loop:
        return loop(args)
    if args.mode == "preview":  # a preview must not change what the bot remembers
        st.save = lambda state: None
        st.record_post = lambda *a, **k: None
    cfg = load_config()
    if args.mode == "check":
        return run_check(cfg)
    if args.mode == "demo":
        return run_demo(cfg)
    run_once(cfg, args)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        traceback.print_exc()
        alert(f"{type(e).__name__}: {e}")
        sys.exit(1)
