"""Remembers which videos were used and how many Reels went out today."""
import json
import datetime as dt
from pathlib import Path

STATE_FILE = Path("state.json")


def load():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())
    return {"used_videos": [], "posts": []}


def save(state):
    STATE_FILE.write_text(json.dumps(state, indent=2))


def posts_today(state):
    today = dt.date.today().isoformat()
    return sum(1 for p in state["posts"] if p["date"] == today)


def record(state, video_id, result):
    state["used_videos"].append(video_id)
    state["posts"].append({"date": dt.date.today().isoformat(), "video_id": video_id, **result})
    save(state)
