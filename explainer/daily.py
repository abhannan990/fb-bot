"""Makes and schedules the explainer channel's Shorts by itself.

Each run looks at what the channel already has, finds the next publishing times that have no video yet
(EXPLAINER_SLOTS, hours in UTC; default 17,20,0 = UK evening, US lunch and US evening), picks a fresh country pair
(explainer/topics.py), renders the Short and uploads it scheduled for that time. Safety: never more uploads in 24 hours
than there are slots, and at most EXPLAINER_MAKE videos per run.

  python -m explainer.daily              # make what is due (needs the YouTube secrets)
  python -m explainer.daily --dry        # render the next video only, no upload
"""
import argparse
import datetime as dt
import json
import os

from bot.util import log

from . import topics, upload

UTC = dt.timezone.utc


def slots(now, hours, ahead_h=30, lead_min=25):
    out = []
    day = now.replace(minute=0, second=0, microsecond=0, hour=0)
    for d in range(3):
        for h in hours:
            t = day + dt.timedelta(days=d, hours=h)
            if now + dt.timedelta(minutes=lead_min) <= t <= now + dt.timedelta(hours=ahead_h):
                out.append(t)
    return sorted(out)


def due(now, hours, hist):
    """Publishing times still without a video, earliest first, and how many uploads are still allowed today."""
    taken = [v["publish_at"] for v in hist if v.get("publish_at")]
    free = [t for t in slots(now, hours) if not any(abs((t - p).total_seconds()) < 50 * 60 for p in taken)]
    recent = sum(1 for v in hist if v.get("uploaded") and now - v["uploaded"] < dt.timedelta(hours=24))
    return free, max(0, len(hours) - recent)


def make_one(a, b, out_dir):
    from . import make
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.join(out_dir, f"{a.lower()}-{b.lower()}")
    m = make.build(a, b, stem + ".mp4", cover=stem + ".jpg", meta=stem + ".json", script_path=stem + ".script.json")
    m["description"] += f"\n\n{upload.MARK} {a}-{b}"
    json.dump(m, open(stem + ".json", "w"), indent=1, ensure_ascii=False, default=str)
    return stem + ".mp4", stem + ".jpg", m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true", help="render the next video, do not upload")
    ap.add_argument("--out", default="explainer-out")
    ap.add_argument("--pair", help="make this pair, e.g. MDG-GBR (instead of choosing one)")
    a = ap.parse_args()

    now = dt.datetime.now(UTC)
    hours = [int(h) % 24 for h in (os.environ.get("EXPLAINER_SLOTS") or "17,20,0").split(",") if h.strip()]
    per_run = int(os.environ.get("EXPLAINER_MAKE") or 2)
    tok = None if a.dry else upload.token()
    hist = upload.history(tok) if tok else []
    done = {topics._key(*v["topic"]) for v in hist if v.get("topic")}
    recent = [c for v in hist if v.get("topic") for c in v["topic"]]
    if a.dry:
        free, allowed = [None], 1
    else:
        free, allowed = due(now, hours, hist)
        log(f"{len(hist)} videos on the channel; free times: {[t.strftime('%d %b %H:%M UTC') for t in free]}; "
            f"{allowed} more allowed in the last 24 h")
    todo = free[:min(per_run, allowed)]
    if not todo:
        log("Nothing due")
        return
    for when in todo:
        for attempt in range(3):
            if a.pair and attempt == 0:
                x, y = a.pair.upper().split("-")
            else:
                x, y = topics.pick(done, recent, seed=f"{now:%Y%m%d%H}-{attempt}-{len(done)}")
            done.add(topics._key(x, y))
            log(f"Next: {x} vs {y}" + (f" for {when:%d %b %H:%M} UTC" if when else ""))
            try:
                video, cover, meta = make_one(x, y, a.out)
                break
            except (Exception, SystemExit) as e:
                log(f"{x} vs {y} could not be made ({str(e)[:200]}), choosing another")
        else:
            raise SystemExit("Three pairs in a row failed")
        recent = [x, y] + recent
        if not a.dry:
            upload.upload(video, meta, cover, publish_at=when, tok=tok)


if __name__ == "__main__":
    main()
