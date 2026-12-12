"""Step 1: pick a video from an approved channel and download it."""
import random
from pathlib import Path

import yaml
from yt_dlp import YoutubeDL


def approved_channels(path="approved_channels.yaml"):
    data = yaml.safe_load(Path(path).read_text()) or {}
    ok = []
    for ch in data.get("channels", []):
        if ch.get("permission_proof") and ch.get("facebook_monetization_ok") is True:
            ok.append(ch)
        else:
            print(f"  skipping {ch.get('name')}: no written permission recorded")
    return ok


def list_videos(channel_url, limit):
    opts = {"extract_flat": "in_playlist", "playlistend": limit, "quiet": True}
    with YoutubeDL(opts) as ydl:
        info = ydl.extract_info(channel_url.rstrip("/") + "/videos", download=False)
    return [e for e in info.get("entries") or [] if e and e.get("id")]


def pick_video(cfg, used_ids):
    channels = approved_channels()
    if not channels:
        raise SystemExit("No approved channels. Fill in approved_channels.yaml first.")
    random.shuffle(channels)
    min_len = cfg["clip"]["max_seconds"] + 20
    for ch in channels:
        vids = list_videos(ch["url"], cfg["limits"]["scan_latest_videos"])
        fresh = [v for v in vids
                 if v["id"] not in used_ids and (v.get("duration") or 0) >= min_len]
        if fresh:
            best = max(fresh, key=lambda v: v.get("view_count") or 0)
            return ch, best
    raise SystemExit("Every approved video has been used. Add channels or raise scan_latest_videos.")


def download(video_id, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    opts = {
        "format": "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080][ext=mp4]/b",
        "merge_output_format": "mp4",
        "outtmpl": str(out_dir / "source.%(ext)s"),
        "quiet": True,
    }
    with YoutubeDL(opts) as ydl:
        info = ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}")
    return out_dir / "source.mp4", info
