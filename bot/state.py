"""Remembers what was posted (data/state.json) so nothing is posted twice."""
import json
import os
import time

from .util import DATA

STATE_FILE = os.path.join(DATA, "state.json")
HISTORY_FILE = os.path.join(DATA, "history.jsonl")
KEEP = 600  # how many old stories to remember


def load():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {"seen": [], "day": None, "today_posts": 0, "today_reels": 0, "last_post_ts": 0}


def save(state):
    os.makedirs(DATA, exist_ok=True)
    state["seen"] = state["seen"][-KEEP:]
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)


def new_day_if_needed(state, today):
    if state.get("day") == today:
        return False
    state.update(day=today, today_posts=0, today_reels=0)
    return True


def mark_seen(state, story, status):
    state["seen"].append({"id": story["id"], "title": story["title"], "status": status, "ts": int(time.time())})


def record_post(state, story, kind, fb_id, caption):
    mark_seen(state, story, "posted")
    state["today_posts"] += 1
    if kind == "reel":
        state["today_reels"] += 1
    state["last_post_ts"] = int(time.time())
    state["total_posts"] = state.get("total_posts", 0) + 1
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps({"ts": int(time.time()), "type": kind, "fb_id": fb_id, "title": story["title"],
                            "url": story.get("url", ""), "source": story["source"], "caption": caption},
                           ensure_ascii=False) + "\n")
