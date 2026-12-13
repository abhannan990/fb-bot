"""Factory 3D Reels on GitHub Actions (laptop off).

Run from the factory3d/ folder:
  python autopost.py pages    write the Pages the token can manage to status/pages.txt (names + ids only)
  python autopost.py prep     for each new line in prep.txt: download, transcribe, make contact sheets
                              into prep/<video id>/ so Claude can pick shots and write a plan
  python autopost.py queue    render the next item in queue/ and post it (only approved creators)

A queue item is queue/<name>.json:
  {"url": "https://www.youtube.com/watch?v=...",   # or "file_url": a direct / Google Drive link to the video
   "channel": "Awesome Restorations",               # must match a name in approved_channels.yaml
   "plan": "plans/xyz.json",
   "test": false}                                   # true = render only, never post (no permission needed)
"""
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import traceback
from pathlib import Path

import requests
import yaml

from reels import montage, pick, post, transcribe

STATUS = Path("status")
OUT = Path("output")


def log(msg):
    print(msg, flush=True)
    STATUS.mkdir(exist_ok=True)
    with open(STATUS / "log.txt", "a", encoding="utf-8") as f:
        f.write(f"{dt.datetime.utcnow():%Y-%m-%d %H:%M} UTC  {msg}\n")


def cfg_load():
    cfg = yaml.safe_load(Path("config.yaml").read_text(encoding="utf-8"))
    if os.environ.get("FB_REELS_PAGE_ID"):
        cfg["facebook"]["page_id"] = os.environ["FB_REELS_PAGE_ID"]
    return cfg


# ---------------------------------------------------------------- download

def fetch(item, work):
    """Get the source video. Returns (path, meta). Raises with a clear message if YouTube blocks us."""
    work.mkdir(parents=True, exist_ok=True)
    src = work / "source.mp4"
    if item.get("file_url"):
        url = item["file_url"]
        if "drive.google.com" in url:
            import gdown
            gdown.download(url, str(src), quiet=True, fuzzy=True)
        else:
            with requests.get(url, stream=True, timeout=120) as r:
                r.raise_for_status()
                with open(src, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
        return src, {"id": work.name, "title": item.get("title", ""), "uploader": item.get("channel", "")}
    from yt_dlp import YoutubeDL
    with YoutubeDL({"quiet": True}) as ydl:
        meta = ydl.extract_info(item["url"], download=False)
    path, _ = pick.download(meta["id"], work)
    return path, meta


def video_id(url):
    from urllib.parse import parse_qs, urlparse
    u = urlparse(url)
    if "youtu.be" in u.netloc:
        return u.path.strip("/")
    if "/shorts/" in u.path:
        return u.path.split("/shorts/")[1].split("/")[0]
    return parse_qs(u.query).get("v", [u.path.strip("/").replace("/", "_") or "video"])[0]


# ---------------------------------------------------------------- modes

def do_pages(cfg):
    g = f"https://graph.facebook.com/{cfg['facebook']['graph_version']}"
    token = os.environ.get("FB_PAGE_TOKEN", "")
    r = requests.get(f"{g}/me/accounts", params={"fields": "id,name,tasks", "limit": 100, "access_token": token},
                     timeout=30).json()
    lines = [f"token used: {os.environ.get('TOKEN_SOURCE', '?')}"]
    if "error" in r:
        lines.append(f"Facebook error: {r['error'].get('message')}")
        me = requests.get(f"{g}/me", params={"fields": "id,name", "access_token": token}, timeout=30).json()
        lines.append(f"token belongs to: {me.get('name')} ({me.get('id')})")
    for p in r.get("data", []):
        lines.append(f"{p['id']}  {p['name']}  tasks: {','.join(p.get('tasks', []))}")
    if not lines:
        lines.append("token works but manages no Pages")
    pid = str(cfg["facebook"].get("page_id", ""))
    if pid.isdigit():   # can the token act for the configured Page, even if it isn't listed above?
        chk = requests.get(f"{g}/{pid}", params={"fields": "name,access_token", "access_token": token}, timeout=30).json()
        if "error" in chk:
            lines.append(f"configured page {pid}: NO ACCESS ({chk['error'].get('message')})")
        else:
            lines.append(f"configured page {pid}: {chk.get('name')}, can post: {'yes' if chk.get('access_token') else 'no'}")
    STATUS.mkdir(exist_ok=True)
    (STATUS / "pages.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    log("pages: " + " | ".join(lines))


def do_insights(cfg):
    """Read-only Page audit: followers, latest posts/reels and their views, written to status/insights.md."""
    g = f"https://graph.facebook.com/{cfg['facebook']['graph_version']}"
    pid = cfg["facebook"]["page_id"]
    tok = post.page_token(cfg)
    def get(path, **params):
        params["access_token"] = tok
        try:
            return requests.get(f"{g}/{path}", params=params, timeout=30).json()
        except Exception as e:
            return {"error": {"message": str(e)}}
    out = [f"# Page audit {dt.datetime.utcnow():%Y-%m-%d %H:%M} UTC", ""]
    info = get(pid, fields="name,followers_count,fan_count,category,about,link,verification_status")
    out.append("## Page\n```\n" + json.dumps(info, indent=2) + "\n```")
    for metric in ["page_impressions_unique", "page_post_engagements", "page_follows", "page_daily_follows_unique",
                   "page_video_views", "page_views_total"]:
        r = get(f"{pid}/insights", metric=metric, period="day", date_preset="last_28d")
        if "error" in r:
            out.append(f"- {metric}: error {r['error'].get('message', '')[:120]}")
        else:
            vals = [v.get("value") for d in r.get("data", []) for v in d.get("values", [])]
            nums = [v for v in vals if isinstance(v, (int, float))]
            out.append(f"- {metric} (28 days): total {sum(nums)}, per day {nums}")
    posts = get(f"{pid}/posts", fields="id,created_time,message,permalink_url,shares,"
                "reactions.summary(total_count),comments.summary(total_count)", limit=25)
    out.append("\n## Latest posts")
    for p in posts.get("data", []):
        msg = (p.get("message") or "").replace("\n", " ")[:90]
        out.append(f"- {p.get('created_time', '')[:10]} | reactions {p.get('reactions', {}).get('summary', {}).get('total_count', 0)}"
                   f" | comments {p.get('comments', {}).get('summary', {}).get('total_count', 0)}"
                   f" | shares {p.get('shares', {}).get('count', 0)} | {msg} | {p.get('permalink_url', '')}")
    if "error" in posts:
        out.append(f"- error: {posts['error'].get('message')}")
    vids = get(f"{pid}/videos", fields="id,created_time,title,description,length,views,permalink_url", limit=25)
    out.append("\n## Latest videos / reels")
    for v in vids.get("data", []):
        ins = get(f"{v['id']}/video_insights", metric="total_video_views,total_video_avg_time_watched,blue_reels_play_count")
        m = {d.get("name"): (d.get("values") or [{}])[0].get("value") for d in ins.get("data", [])}
        out.append(f"- {v.get('created_time', '')[:10]} | {v.get('length', 0):.0f}s | views {v.get('views')} | {m} | "
                   f"{(v.get('description') or v.get('title') or '').replace(chr(10), ' ')[:80]}")
    if "error" in vids:
        out.append(f"- error: {vids['error'].get('message')}")
    STATUS.mkdir(exist_ok=True)
    (STATUS / "insights.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    log("insights: written to status/insights.md")


def do_prep(cfg):
    todo = [l.strip() for l in Path("prep.txt").read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.startswith("#")] if Path("prep.txt").exists() else []
    for line in todo:
        item = {"file_url": line} if not ("youtube.com" in line or "youtu.be" in line) else {"url": line}
        vid = video_id(line) if "url" in item else Path(line).stem[:40]
        out = Path("prep") / vid
        if (out / "meta.json").exists():
            continue
        try:
            src, meta = fetch(item, OUT / vid)
        except Exception as e:
            log(f"prep {vid}: DOWNLOAD FAILED ({type(e).__name__}: {str(e)[:300]})")
            continue
        out.mkdir(parents=True, exist_ok=True)
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(src)], capture_output=True, text=True).stdout.strip() or 0)
        for k, t0 in enumerate(range(0, int(dur) + 1, 60)):
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t0), "-t", "60", "-i", str(src),
                            "-vf", f"fps=1/2,scale=240:-2,drawtext=text='%{{pts\\:flt\\:{t0}}}':x=4:y=4:"
                                   "fontsize=16:fontcolor=yellow:box=1:boxcolor=black,tile=6x5",
                            "-frames:v", "1", "-q:v", "4", str(out / f"sheet_{k:03d}.jpg")], check=False)
        lines, words = transcribe.transcribe(src, cfg["clip"]["whisper_model"], cfg["clip"].get("language", "en"))
        (out / "words.json").write_text(json.dumps({"lines": lines, "words": words}), encoding="utf-8")
        (out / "meta.json").write_text(json.dumps({
            "id": vid, "source": line, "title": meta.get("title"), "uploader": meta.get("uploader") or meta.get("channel"),
            "duration": dur, "views": meta.get("view_count"), "speech_lines": len(lines)}, indent=2), encoding="utf-8")
        log(f"prep {vid}: ok, {dur:.0f}s, {len(lines)} speech lines, sheets in prep/{vid}/")


def finish(qf, item, reel, caption, cfg, test):
    from reels import montage as m
    result = {"reel_seconds": round(m._dur(reel), 1), "when": f"{dt.datetime.utcnow():%Y-%m-%d %H:%M} UTC"}
    m.contact_sheet(reel, STATUS / f"{qf.stem}_check.jpg")
    if test:
        Path("previews").mkdir(exist_ok=True)
        shutil.copy(reel, Path("previews") / f"{qf.stem}.mp4")   # workflow artifact, not committed
        result["posted"] = "no (test)"
    else:
        result.update(post.post_reel(reel, caption, cfg))
    item["result"], item["caption"] = result, caption
    done = Path("queue") / "done" / qf.name
    done.parent.mkdir(exist_ok=True)
    done.write_text(json.dumps(item, indent=2), encoding="utf-8")
    qf.unlink()
    log(f"queue {qf.name}: done {result}")


def stock_item(cfg, qf, item, plan, test):
    from reels import stock
    work = OUT / qf.stem
    mplan, credits = stock.resolve(plan, work)
    reel = montage.render(None, mplan, cfg, work / "render", "", [])
    tags = " ".join("#" + t for t in plan.get("hashtags", []))
    mc = (work / "render" / "music.txt").read_text(encoding="utf-8").strip() if (work / "render" / "music.txt").exists() else ""
    caption = (plan.get("description", "") + "\n\nFootage: Pexels / Pixabay (free licence)"
               + (f"\nMusic: {mc}" if mc else "") + f"\n\n{tags}")
    STATUS.mkdir(exist_ok=True)
    (STATUS / f"{qf.stem}_footage.json").write_text(json.dumps(credits, indent=2), encoding="utf-8")
    finish(qf, item, reel, caption, cfg, test)


def do_queue(cfg):
    items = sorted(p for p in Path("queue").glob("*.json"))
    if not items:
        log("queue: empty, nothing to do")
        return
    approved = {c["name"].lower(): c for c in pick.approved_channels()}
    for qf in items[: cfg["limits"]["reels_per_run"]]:
        item = json.loads(qf.read_text(encoding="utf-8"))
        test = bool(item.get("test"))
        plan = json.loads(Path(item["plan"]).read_text(encoding="utf-8"))
        if plan.get("style") == "stock":       # free-licence footage: no creator permission needed
            try:
                stock_item(cfg, qf, item, plan, test)
            except Exception as e:
                log(f"queue {qf.name}: FAILED ({type(e).__name__}: {str(e)[:300]})")
                traceback.print_exc()
            continue
        ch = approved.get(str(item.get("channel", "")).lower())
        if not test and not ch:
            log(f"queue {qf.name}: SKIPPED, '{item.get('channel')}' has no written permission in approved_channels.yaml")
            continue
        try:
            vid = video_id(item["url"]) if item.get("url") else qf.stem
            work = OUT / vid
            src, meta = fetch(item, work)
            words = []
            pw = Path("prep") / vid / "words.json"
            if pw.exists():
                words = json.loads(pw.read_text(encoding="utf-8"))["words"]
            creator = item.get("channel") or meta.get("uploader") or "the creator"
            out_dir = work / Path(item["plan"]).stem
            show_credit = cfg.get("edit", {}).get("show_credit", True)
            reel = montage.render(src, plan, cfg, out_dir, f"video: {creator} on youtube" if show_credit else "", words)
            sheet = Path("status") / f"{qf.stem}_check.jpg"
            montage.contact_sheet(reel, sheet)
            tags = " ".join("#" + t for t in plan.get("hashtags", []))
            mc = (out_dir / "music.txt").read_text(encoding="utf-8").strip() if (out_dir / "music.txt").exists() else ""
            credit = (ch or {}).get("credit") or f"{creator} on YouTube"
            caption = (f"{plan.get('description', '')}" + (f"\n\nVideo: {credit}" if show_credit else "")
                       + (f"\nMusic: {mc}" if mc else "") + f"\n\n{tags}")
            result = {"reel_seconds": round(montage._dur(reel), 1), "when": f"{dt.datetime.utcnow():%Y-%m-%d %H:%M} UTC"}
            if test:
                Path("previews").mkdir(exist_ok=True)
                shutil.copy(reel, Path("previews") / f"{qf.stem}.mp4")   # uploaded as a workflow artifact, not committed
                result["posted"] = "no (test)"
            else:
                result.update(post.post_reel(reel, caption, cfg))
            item["result"] = result
            item["caption"] = caption
            done = Path("queue") / "done" / qf.name
            done.parent.mkdir(exist_ok=True)
            done.write_text(json.dumps(item, indent=2), encoding="utf-8")
            qf.unlink()
            log(f"queue {qf.name}: done {result}")
        except Exception as e:
            log(f"queue {qf.name}: FAILED ({type(e).__name__}: {str(e)[:300]})")
            traceback.print_exc()


if __name__ == "__main__":
    cfg = cfg_load()
    for mode in sys.argv[1:] or ["queue"]:
        {"pages": do_pages, "insights": do_insights, "prep": do_prep, "queue": do_queue}[mode](cfg)
