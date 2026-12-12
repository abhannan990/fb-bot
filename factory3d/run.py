"""Reels Autopilot: pick a permitted video, cut and edit a Reel, post it to Facebook.

  python run.py            full run (pick, edit, post)
  python run.py --no-post  make the Reel but do not upload it (check output/ first)
  python run.py --sample URL [--transcribe-only | --plan plan.json]
                           make a private test Reel from one YouTube video, to show the
                           creator when asking for permission. Never uploads anything.
"""
import argparse
import datetime as dt
import json
from pathlib import Path

import yaml

from reels import ai, edit, pick, post, state as st, transcribe


def one_reel(cfg, state, do_post):
    channel, video = pick.pick_video(cfg, set(state["used_videos"]))
    print(f"Picked: {video.get('title')} ({channel['name']})")
    work = Path("output") / f"{dt.date.today()}_{video['id']}"
    source, info = pick.download(video["id"], work)

    print("Transcribing...")
    lines, words = transcribe.transcribe(source, cfg["clip"]["whisper_model"], cfg["clip"].get("language", "en"))
    if not lines:
        print("  no speech found, skipping this video")
        state["used_videos"].append(video["id"]); st.save(state)
        return

    print("Asking Claude for the best moment...")
    plan = ai.plan_clip(cfg, info.get("title", ""), channel["name"], lines)
    print(f"  {plan.start:.0f}s-{plan.end:.0f}s  hook: {plan.hook}")

    print("Editing...")
    reel = edit.render(source, plan, words, channel["credit"], cfg, work)
    tags = " ".join("#" + t.lstrip("#").replace(" ", "") for t in plan.hashtags)
    caption = f"{plan.description}\n\nVideo: {channel['credit']} (shared with permission)\n\n{tags}"
    (work / "caption.txt").write_text(caption, encoding="utf-8")
    (work / "plan.json").write_text(plan.model_dump_json(indent=2))
    source.unlink(missing_ok=True)   # keep the disk clean; the finished reel stays
    print(f"  saved {reel}")

    result = {"title": info.get("title"), "channel": channel["name"], "file": str(reel)}
    if do_post:
        print("Uploading to Facebook...")
        result.update(post.post_reel(reel, caption, cfg))
        print(f"  {result}")
    st.record(state, video["id"], result)


def sample_reel(cfg, url, plan_file=None, transcribe_only=False, prep=False):
    """Test Reel for a permission pitch: no permission gate, never posted.

    With --transcribe-only it stops after saving transcript.txt / words.json, so a plan can be
    written by hand (or by Claude in chat) and passed back with --plan plan.json; no API key needed.
    """
    from yt_dlp import YoutubeDL
    with YoutubeDL({"quiet": True}) as ydl:
        meta = ydl.extract_info(url, download=False)
    work = Path("output") / "samples" / meta["id"]
    work.mkdir(parents=True, exist_ok=True)
    source = work / "source.mp4"
    creator = meta.get("uploader") or meta.get("channel") or "the creator"
    title = meta.get("title", "")
    if not source.exists():
        source, _ = pick.download(meta["id"], work)
    print(f"Sample from: {title} ({creator})")

    if prep:   # contact sheets with timestamps, for choosing shots by eye (works for videos with no talking)
        import subprocess
        sheets = work / "sheets"
        sheets.mkdir(exist_ok=True)
        dur = float(meta.get("duration") or 0) or 3600
        step = 60   # one sheet per minute, one frame per 2 s
        for k, t0 in enumerate(range(0, int(dur) + 1, step)):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t0), "-t", str(step), "-i", str(source),
                            "-vf", f"fps=1/2,scale=240:-2,drawtext=text='%{{pts\\:flt\\:{t0}}}':x=4:y=4:"
                                   "fontsize=16:fontcolor=yellow:box=1:boxcolor=black,tile=6x5",
                            "-frames:v", "1", str(sheets / f"sheet_{k:03d}.jpg")], check=False)
        print(f"Contact sheets saved: {sheets.resolve()}")
        return

    words_file = work / "words.json"
    if words_file.exists():
        data = json.loads(words_file.read_text(encoding="utf-8"))
        lines, words = data["lines"], data["words"]
    else:
        print("Transcribing...")
        lines, words = transcribe.transcribe(source, cfg["clip"]["whisper_model"], cfg["clip"].get("language", "en"))
        words_file.write_text(json.dumps({"title": title, "creator": creator, "lines": lines, "words": words}),
                              encoding="utf-8")
        (work / "transcript.txt").write_text(
            f"{title} ({creator})\n" + "\n".join(f"[{l['start']:.1f}-{l['end']:.1f}] {l['text']}" for l in lines),
            encoding="utf-8")
    if not lines and not plan_file:
        raise SystemExit("No speech found in this video; try another one.")
    if transcribe_only:
        print(f"Transcript saved: {(work / 'transcript.txt').resolve()}")
        return

    if plan_file:   # a single plan, or a list of plans for several Reels from one video
        raw = json.loads(Path(plan_file).read_text(encoding="utf-8"))
        if isinstance(raw, dict) and raw.get("style") == "montage":   # v2 fast montage style
            from reels import montage
            out_dir = work / Path(plan_file).stem
            print(f"Montage: {raw.get('title', '')}")
            reel = montage.render(source, raw, cfg, out_dir, f"video: {creator} on youtube", words)
            montage.contact_sheet(reel, out_dir / "sheet.jpg")
            tags = " ".join("#" + t for t in raw.get("hashtags", []))
            mc = (out_dir / "music.txt").read_text(encoding="utf-8").strip() if (out_dir / "music.txt").exists() else ""
            (out_dir / "caption.txt").write_text(
                f"{raw.get('description', '')}\n\nVideo: {creator} on YouTube"
                + (f"\nMusic: {mc}" if mc else "") + f"\n\n{tags}", encoding="utf-8")
            print(f"  done (not posted): {reel.resolve()}")
            return
        plans = [ai.ClipPlan.model_validate(x) for x in (raw if isinstance(raw, list) else [raw])]
    else:
        print("Asking Claude for the best moment...")
        plans = [ai.plan_clip(cfg, title, creator, lines)]
    for k, plan in enumerate(plans, start=1):
        out_dir = work if len(plans) == 1 else work / f"reel_{k}"
        out_dir.mkdir(parents=True, exist_ok=True)
        print(f"Reel {k}: {plan.start:.0f}s-{plan.end:.0f}s  hook: {plan.hook}")
        reel = edit.render(source, plan, words, f"{creator} on YouTube", cfg, out_dir)
        tags = " ".join("#" + t.lstrip("#").replace(" ", "") for t in plan.hashtags)
        (out_dir / "caption.txt").write_text(
            f"{plan.description}\n\nVideo: {creator} on YouTube\n\n{tags}", encoding="utf-8")
        (out_dir / "plan.json").write_text(plan.model_dump_json(indent=2), encoding="utf-8")
        print(f"  done (not posted): {reel.resolve()}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-post", action="store_true", help="make the Reel but don't upload it")
    ap.add_argument("--sample", metavar="URL", help="make a private test Reel from one video; never posts")
    ap.add_argument("--plan", metavar="JSON", help="with --sample: use this edit plan instead of calling Claude")
    ap.add_argument("--transcribe-only", action="store_true", help="with --sample: stop after the transcript")
    ap.add_argument("--list-pages", action="store_true", help="show the Facebook Pages your token can manage")
    ap.add_argument("--prep", action="store_true", help="with --sample: download and make contact sheets only")
    args = ap.parse_args()
    cfg = yaml.safe_load(Path("config.yaml").read_text())
    if args.list_pages:
        from reels.post import list_pages
        list_pages(cfg)
        return
    if args.sample:
        sample_reel(cfg, args.sample, args.plan, args.transcribe_only, args.prep)
        return
    state = st.load()
    room = cfg["limits"]["max_reels_per_day"] - st.posts_today(state)
    for _ in range(max(0, min(cfg["limits"]["reels_per_run"], room))):
        one_reel(cfg, state, not args.no_post)
    if room <= 0:
        print("Daily limit reached, nothing to do.")


if __name__ == "__main__":
    main()
