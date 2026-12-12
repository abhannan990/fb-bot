"""Free-licence factory footage for "How it's made" Reels (Pexels + Pixabay videos).

Both licences allow free commercial use with editing and no attribution required. A "stock" plan lists
scenes with search queries; this module finds and downloads a clip per scene and turns the plan into a
normal montage plan whose shots each carry their own "src" file.

Stock plan:
  {"style": "stock", "title": ..., "voice": ..., "hook": [...], "end_text": [...],
   "scenes": [{"q": ["molten glass furnace", "glass factory"], "dur": 1.8, "zoom": "in", "speed": 1.0}, ...],
   "narration": [{"shot": 0, "text": "..."}], "description": ..., "hashtags": [...]}
"""
import json
import os
import random
from pathlib import Path

import requests

UA = {"User-Agent": "factory3d-reels/1.0"}


def _pexels(q, min_dur):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return []
    r = requests.get("https://api.pexels.com/videos/search", headers={"Authorization": key, **UA},
                     params={"query": q, "per_page": 15, "size": "medium"}, timeout=30)
    if r.status_code != 200:
        print(f"    pexels {r.status_code} for '{q}'")
        return []
    out = []
    for v in r.json().get("videos", []):
        if (v.get("duration") or 0) < min_dur:
            continue
        files = [f for f in v.get("video_files", []) if f.get("file_type") == "video/mp4" and f.get("height")]
        # prefer >=1080 on the short side, but not 4K (slow to download and render)
        files.sort(key=lambda f: (abs(min(f["width"], f["height"]) - 1080), -f["height"]))
        if files:
            f = files[0]
            out.append({"id": f"pexels_{v['id']}", "url": f["link"], "w": f["width"], "h": f["height"],
                        "dur": v["duration"], "page": v.get("url"), "by": (v.get("user") or {}).get("name")})
    return out


def _pixabay(q, min_dur):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return []
    r = requests.get("https://pixabay.com/api/videos/", params={"key": key, "q": q[:100], "per_page": 15,
                                                                 "safesearch": "true"}, headers=UA, timeout=30)
    if r.status_code != 200:
        print(f"    pixabay {r.status_code} for '{q}'")
        return []
    out = []
    for v in r.json().get("hits", []):
        if (v.get("duration") or 0) < min_dur:
            continue
        vids = v.get("videos", {})
        f = vids.get("large") if (vids.get("large") or {}).get("url") else vids.get("medium")
        if f and f.get("url"):
            out.append({"id": f"pixabay_{v['id']}", "url": f["url"], "w": f.get("width", 1920),
                        "h": f.get("height", 1080), "dur": v["duration"], "page": v.get("pageURL"), "by": v.get("user")})
    return out


def find_clip(queries, min_dur, used):
    for q in queries:
        for search in (_pexels, _pixabay):
            try:
                hits = [h for h in search(q, min_dur) if h["id"] not in used]
            except Exception as e:
                print(f"    search error '{q}': {e}")
                hits = []
            if hits:
                # portrait clips fill 9:16 without cropping, so prefer them; then the first (most relevant) results
                hits.sort(key=lambda h: (h["h"] < h["w"]))
                pick = random.choice(hits[:3])
                pick["query"] = q
                return pick
    return None


def download(clip, folder):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{clip['id']}.mp4"
    if not path.exists():
        with requests.get(clip["url"], stream=True, timeout=120, headers=UA) as r:
            r.raise_for_status()
            with open(path, "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
    return path


def resolve(plan, work):
    """Stock plan -> montage plan with a downloaded "src" per shot. Writes footage.json (what was used)."""
    work = Path(work)
    used, shots, credits = set(), [], []
    for k, sc in enumerate(plan["scenes"]):
        qs = sc["q"] if isinstance(sc["q"], list) else [sc["q"]]
        speed = float(sc.get("speed", 1.0))
        need = float(sc.get("dur", 1.8)) * speed + 1.0
        clip = find_clip(qs, need, used)
        if not clip:
            print(f"  scene {k}: no footage for {qs}, skipped")
            continue
        used.add(clip["id"])
        src = download(clip, work / "footage")
        start = max(0.0, min(float(sc.get("in", 0.6)), clip["dur"] - need))
        shot = {k2: v for k2, v in sc.items() if k2 not in ("q", "in")}
        shot.update({"src": str(src), "in": round(start, 2), "focus_x": sc.get("focus_x", 0.5)})
        shot.setdefault("dur", 1.8)
        shots.append(shot)
        credits.append({"scene": k, "query": clip["query"], "id": clip["id"], "page": clip["page"], "by": clip["by"]})
        print(f"  scene {k}: {clip['id']} ({clip['w']}x{clip['h']}) for '{clip['query']}'")
    if len(shots) < max(4, len(plan["scenes"]) // 2):
        raise RuntimeError(f"only found footage for {len(shots)} of {len(plan['scenes'])} scenes")
    # narration lines point at scene numbers; re-map them after skipped scenes
    kept = [c["scene"] for c in credits]
    nar = []
    for line in plan.get("narration", []):
        s = line.get("shot", 0)
        nearest = min(range(len(kept)), key=lambda i: abs(kept[i] - s))
        nar.append({**line, "shot": nearest})
    out = {k: v for k, v in plan.items() if k not in ("scenes", "narration")}
    out.update({"style": "montage", "shots": shots, "narration": nar, "creator_voice": plan.get("creator_voice", "keep")})
    (work / "footage.json").write_text(json.dumps(credits, indent=2), encoding="utf-8")
    return out, credits
