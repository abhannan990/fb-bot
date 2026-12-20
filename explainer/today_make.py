"""Earth & Space Today: one Short about one of today's real events (see today.py), with free tools only.

    python -m explainer.today_make --out s.mp4 [--kind storm] [--stories stories.json] [--cover c.jpg] [--meta m.json]

The numbers in the script all come from the day's data (checked like the country Shorts), the voice is one take,
and every scene is drawn from the same data (today_render.py).
"""
import argparse
import datetime as dt
import json
import math
import multiprocessing as mp
import os
import re
import subprocess
import tempfile
import time

import numpy as np

from bot.util import log
from explainer import geo, make, script as S, today, today_render

UTC = dt.timezone.utc
make.MIN_DUR.update({"hook": 2.6, "where": 3.4, "stat": 3.0, "gauge": 3.4, "swirl": 3.0, "orbit": 4.2, "size": 3.6,
                     "countdown": 3.2, "flyby": 2.5})

SCENES = {
    "hook": "HOOK: the globe flies in from space to the event. Opening line only, under 14 words, makes people stay.",
    "where": "close-up globe on the exact spot (storm track / quake ripples / launch pad / aurora ring). Say where it is.",
    "stat": "one big number counting up. Needs \"stat\": one key from STATS. The line must say that number.",
    "gauge": "a dial for the strength (storm category, quake magnitude or Kp index). Say what the level means.",
    "swirl": "the storm's spiral turning over the ocean. Talk about what the storm is doing.",
    "orbit": "Earth and the Moon's orbit to scale with the asteroid's path at its true distance. Compare with the Moon.",
    "size": "the asteroid next to everyday things of similar size. Say how big it is.",
    "countdown": "a launch clock counting down to lift-off. Say when it launches (UTC).",
    "flyby": "a big Earth with the asteroid streaking past. Any extra fact about the asteroid.",
    "outro": "the globe turns slowly; one question for the comments, then 'Follow for daily Earth and space updates.' Last scene only.",
}
KIND_SCENES = {"storm": ["hook", "where", "swirl", "stat", "gauge", "outro"],
               "asteroid": ["hook", "orbit", "stat", "size", "flyby", "outro"],
               "launch": ["hook", "where", "countdown", "stat", "outro"],
               "quake": ["hook", "where", "gauge", "stat", "outro"],
               "aurora": ["hook", "where", "gauge", "outro"]}

SYSTEM = """You write the voice-over for "Earth & Space Today": a daily YouTube Short about ONE real event happening
right now, drawn with live data on a 3D globe. Audience: international, curious, scrolling fast. Style: a warm,
energetic science-news presenter telling ONE continuous story, not a list.
Rules:
- Use ONLY the facts given. Never invent a number, name, place, time, damage, death toll or prediction. If a fact is
  an estimate, say "about". Times are in UTC. No fear-mongering, no politics. Respectful if people may be affected.
- 85 to 125 words in total. Flowing speech: link ideas with "and", "so", "which means", "now", "here's the thing".
  Mix sentence lengths; never two short choppy sentences in a row.
- Explain why it matters or why it is amazing in everyday terms (compare with things people know), using only facts.
- Describe sizes honestly (never call a small rock "massive"); use "size_word" when it is given.
- Never describe the pictures ("watch the globe", "here on the map"): talk about the event itself.
- Get the timing right from "timing": future tense for what has not happened yet, present for what is happening.
- Only use comparisons that are in the facts (never invent "that's like X football pitches"). Write numbers in
  digits exactly as in the facts.
- Each scene is 1 or 2 sentences, 10 to 28 words. The hook is under 14 words.
- Scene 1 is "hook". The last scene is "outro". 4 to 6 scenes, each scene type at most once, only from SCENES.
Return JSON only: {"title": "YouTube title under 70 characters, curiosity-driven, true", "headline": "on-screen hook,
2 to 5 words", "tags": [8 to 12 search keywords], "scenes": [{"type": "...", "say": "...", "stat": "only for stat"}]}"""


# ---------------------------------------------------------------- facts
def _round(n, to):
    return int(round(n / to) * to)


def _nearest_land(lon, lat):
    """(km, country name) of the closest coast, from Natural Earth outlines."""
    la1 = math.radians(lat)
    best = (1e9, None, (lon, lat))
    for f in geo.load():
        p = f["properties"]
        if p.get("TYPE") in ("Disputed", "Indeterminate"):
            continue
        for r in geo._outer_rings(f["geometry"]):
            la2 = np.radians(r[:, 1])
            dlo = np.radians(r[:, 0] - lon)
            h = np.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * np.cos(la2) * np.sin(dlo / 2) ** 2
            dd = 2 * geo.R * np.arcsin(np.sqrt(np.clip(h, 0, 1)))
            i = int(dd.argmin())
            if dd[i] < best[0]:
                best = (float(dd[i]), p.get("NAME"), (float(r[i, 0]), float(r[i, 1])))
    return best


def _the(name):
    plural = ("Maldives", "Philippines", "Bahamas", "Seychelles", "Comoros", "Netherlands", "Solomon Is.", "Marshall Is.",
              "United States of America", "United Kingdom", "United Arab Emirates", "Dominican Rep.", "Central African Rep.")
    name = {"Solomon Is.": "Solomon Islands", "Marshall Is.": "Marshall Islands", "United States of America": "United States",
            "Dominican Rep.": "Dominican Republic", "Central African Rep.": "Central African Republic"}.get(name, name)
    return f"the {name}" if any(name.startswith(p.split(" Is.")[0].split(" Rep.")[0]) for p in plural) else name


def _ocean(lon, lat):
    lon = (lon + 180) % 360 - 180
    if 20 <= lon <= 147 and lat < 25:
        return "the Indian Ocean" if lon < 100 or lat < -10 else "the Pacific Ocean"
    if -70 <= lon <= 20 or (-100 <= lon < -70 and lat > 8):
        return "the Atlantic Ocean"
    return "the Pacific Ocean"


def _compass(lon1, lat1, lon2, lat2):
    b = math.degrees(math.atan2(math.radians(lon2 - lon1) * math.cos(math.radians(lat1)), math.radians(lat2 - lat1)))
    return ["north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"][int((b % 360 + 22.5) // 45) % 8]


def facts(st):
    k = st["kind"]
    when = today._t(str(st.get("when")))
    f = {"kind": k, "event": st["name"], "time_utc": when.strftime("%d %B %Y, %H:%M UTC") if when else None}
    if when:
        hrs = (when - dt.datetime.now(UTC)).total_seconds() / 3600
        f["timing"] = (f"in about {max(1, round(hrs))} hours from now (has not happened yet)" if hrs > 0.5 else
                       f"about {max(1, round(-hrs))} hours ago" if hrs < -0.5 else "right now")
    if k == "storm":
        kts = float(st.get("wind_kts") or 0)
        kmh, mph = _round(kts * 1.852, 5), _round(kts * 1.151, 5)
        cat = 5 if kts >= 137 else 4 if kts >= 113 else 3 if kts >= 96 else 2 if kts >= 83 else 1 if kts >= 64 else 0
        d, land, (llon, llat) = _nearest_land(st["lon"], st["lat"])
        land = _the(land)
        f.update(name=st["name"], winds=f"{kmh} kilometres per hour, that's {mph} miles per hour",
                 strength=f"as strong as a Category {cat} hurricane" if cat else "below hurricane strength",
                 scale_meaning={1: "very dangerous winds that will produce some damage",
                                2: "extremely dangerous winds that will cause extensive damage",
                                3: "devastating damage will occur", 4: "catastrophic damage will occur",
                                5: "catastrophic damage will occur"}.get(cat),
                 scale_note=f"Category {cat} out of 5 on the hurricane wind scale" if cat else None,
                 where=f"over {_ocean(st['lon'], st['lat'])}", nearest_land=land,
                 position=f"about {_round(d, 50):,} kilometres {_compass(llon, llat, st['lon'], st['lat'])} of {land}",
                 latest_position_observed=f"{f['timing']} ({f['time_utc']})")
        f.pop("timing", None)
        f.pop("time_utc", None)
        if len(st.get("track") or []) >= 2:
            (a, b), (c, e) = st["track"][-2], st["track"][-1]
            f["heading"] = _compass(a, b, c, e)
        f["stats"] = {"wind_kmh": (f"{kmh} KM/H", "sustained winds"), "wind_mph": (f"{mph} MPH", "sustained winds"),
                      "land_km": (f"{_round(d, 50):,} KM", f"from {land}")}
        f["gauge"] = {"label": "hurricane scale", "min": 0, "max": 5, "value": cat, "show": f"CATEGORY {cat}",
                      "ticks": [(i, str(i)) for i in range(1, 6)]}
        f["place_short"] = f"{_ocean(st['lon'], st['lat'])}".replace("the ", "")
    elif k == "asteroid":
        dist = float(st["dist_km"])
        size = st.get("size_m") or 0
        des = re.sub(r"[()]", "", st["name"]).strip()
        m = re.match(r"(\d{4}) ([A-Z])", des)
        f["event"] = f"Asteroid {des}"
        f.update(name=des, closest_approach=f["time_utc"], distance=f"about {_round(dist, 1000):,} kilometres",
                 moon_distance="384,400 kilometres",
                 compared_with_moon=(f"about {round(dist / 384400 * 100)} percent of the distance to the Moon"
                                     if dist < 384400 else f"about {dist / 384400:.1f} times the distance to the Moon"),
                 speed=f"{st['speed_kms']} kilometres per second, about {_round(st['speed_kms'] * 3600, 1000):,} kilometres per hour",
                 size_estimate=f"about {size} metres across (estimated from its brightness)" if size else None,
                 size_word="small" if size and size < 30 else "large" if size and size > 140 else "medium-sized",
                 danger=("too small to be dangerous, because a rock this size would break up high in the atmosphere"
                         if size and size < 20 else "no chance of hitting Earth on this pass"))
        if m:
            idx = ord(m.group(2)) - ord("A") - (1 if m.group(2) > "I" else 0)     # half-month letter, I unused
            mon = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                   "November", "December"][min(11, idx // 2)]
            f["discovered"] = f"in the {'first' if idx % 2 == 0 else 'second'} half of {mon} {m.group(1)}"
        things = [("a person", 1.8), ("a car", 4.5), ("a bus", 12), ("a house", 10), ("a blue whale", 30),
                  ("a jumbo jet", 70), ("a football pitch", 105), ("the Eiffel Tower", 330)]
        if size:
            obj = min(things, key=lambda x: abs(math.log(x[1] / size)))
            f["size_compared"] = f"about the size of {obj[0]}"
        f["distance_compared"] = f"about {round(dist / 40075)} times around Earth's equator"
        mins = 5570 / (float(st["speed_kms"]) * 60)          # London to New York, about 5,570 km
        f["speed_compared"] = f"fast enough to fly from London to New York in about {max(1, round(mins))} minutes"
        f["subs"] = {"speed_kmh": f"LONDON TO NEW YORK IN {max(1, round(mins))} MIN"}
        f["stats"] = {"dist_km": (f"{_round(dist, 1000):,} KM", "from Earth"),
                      "speed_kmh": (f"{_round(st['speed_kms'] * 3600, 1000):,} KM/H", "speed")}
    elif k == "launch":
        f.update(rocket=st.get("rocket"), company=st.get("provider"), mission=st.get("mission"),
                 orbit=st.get("orbit"), launch_site=st.get("place"), pad=st.get("pad"), launch_time=f["time_utc"],
                 about_the_mission=st.get("about"), crewed=st.get("crewed"))
        f["stats"] = {"time": (when.strftime("%H:%M UTC"), "lift-off")}
        f["place_short"] = (st.get("place") or "").split(",")[0]
    elif k == "quake":
        mag = float(st["mag"])
        f.update(magnitude=f"{mag:.1f}", place=st.get("place"), depth=f"{st['depth_km']} kilometres",
                 tsunami_flag="the tsunami flag is set: check official warnings" if st.get("tsunami") else None,
                 energy_note="each step up the magnitude scale releases about 32 times more energy")
        f["stats"] = {"depth_km": (f"{st['depth_km']} KM", "deep")}
        f["gauge"] = {"label": "magnitude", "min": 0, "max": 10, "value": mag, "show": f"M {mag:.1f}",
                      "ticks": [(i, str(i)) for i in range(0, 11, 2)]}
        f["place_short"] = (st.get("place") or "").split(" of ")[-1]
    elif k == "aurora":
        kp = float(st["kp"])
        f.update(kp_index=f"{kp:.1f}", storm_level=f"G{st['storm_level']}", peak_time=f["time_utc"],
                 meaning="the higher the Kp index, the further from the poles the northern and southern lights can be seen")
        f["gauge"] = {"label": "Kp index", "min": 0, "max": 9, "value": kp, "show": f"KP {kp:.0f}",
                      "ticks": [(i, str(i)) for i in range(0, 10, 3)]}
        f["stats"] = {}
    return {a: b for a, b in f.items() if b not in (None, "", [])}


# ---------------------------------------------------------------- script
NUMW = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                                     "fifteen sixteen seventeen eighteen nineteen twenty".split()) if i >= 2}
NUMW.update({"thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90})
def _prompt(f):
    pub = {a: b for a, b in f.items() if a not in ("gauge", "stats", "place_short", "kind", "subs")}
    sc = {k: SCENES[k] for k in KIND_SCENES.get(f["kind"], SCENES)}
    return ("SCENES:\n" + json.dumps(sc, indent=1) + "\nSTATS (keys for stat scenes): " + json.dumps(list(f.get("stats", {})))
            + "\nFACTS:\n" + json.dumps(pub, indent=1, ensure_ascii=False) + "\nWrite today's Short.")


def check(sc, f):
    if not isinstance(sc, dict) or not isinstance(sc.get("scenes"), list):
        return None
    ok = S._allowed_numbers(f) | {"1", "2", "3", "4", "5", "10", "100", "24"}
    allowed = KIND_SCENES.get(f["kind"], list(SCENES))
    out, seen = [], set()
    for s in sc["scenes"]:
        if not isinstance(s, dict) or s.get("type") not in allowed or s["type"] in seen or not str(s.get("say", "")).strip():
            continue
        bad = [n for n in S.NUM.findall(s["say"]) if not S._near(n.replace(",", "").rstrip("."), ok)]
        bad += [w for w in re.findall(r"[a-z]+", s["say"].lower()) if w in NUMW and not S._near(str(NUMW[w]), ok)]
        if bad:
            log(f"Script: dropped a scene with numbers not in the facts {bad}: {s['say']}")
            continue
        if s["type"] == "stat" and s.get("stat") not in f.get("stats", {}):
            s["stat"] = next(iter(f.get("stats", {})), None)
            if not s["stat"]:
                continue
        if s["type"] == "gauge" and "gauge" not in f:
            continue
        seen.add(s["type"])
        out.append(s)
    words = sum(len(s["say"].split()) for s in out)
    longest = max((len(s["say"].split()) for s in out), default=0)
    if longest > 36:
        log(f"Script: a scene has {longest} words, too long for one picture")
        return None
    if re.search(r"\b(watch|look at) (the|this|our) (globe|map|screen)|\bon (the|this|our) (globe|map|screen)\b",
                 " ".join(s["say"] for s in out), re.I):
        log("Script: describes the pictures, not used")
        return None
    if len(out) < 3 or out[0]["type"] != "hook" or not 70 <= words <= 140:
        log(f"Script: not usable ({len(out)} scenes, {words} words)")
        return None
    sc["scenes"] = out
    return sc


def write(f):
    prompt = _prompt(f)
    drafts = []
    for attempt in range(2):
        for fn in (S._cloudflare, S._gemini, S._openrouter, S._groq):
            if len(drafts) >= 3:
                break
            txt = fn(prompt, system=SYSTEM)
            if not txt:
                continue
            try:
                j = json.loads(txt[txt.find("{"):txt.rfind("}") + 1])
            except Exception:
                continue
            j = check(j, f)
            if j:
                j["writer"] = getattr(fn, "last_model", fn.__name__.strip("_"))
                j["score"] = S.score(j)
                log(f"Draft by {j['writer']}: score {j['score']}")
                drafts.append(j)
        if len(drafts) >= 2 or (drafts and attempt):
            break
    base = builtin(f)
    base["score"] = S.score(base) + float(os.environ.get("TODAY_BUILTIN_BONUS", "4"))
    log(f"Built-in script: score {base['score']} (with bonus)")
    return max(drafts + [base], key=lambda d: d["score"])


def builtin(f):
    """Hand-written, fact-only scripts with a few ways to say each line: always correct and flowing."""
    import random
    rnd = random.Random(f.get("event", "") + dt.date.today().isoformat())
    pick = lambda *xs: rnd.choice([x for x in xs if x])
    k = f["kind"]
    follow = "and follow for daily Earth and space updates."
    if k == "storm":
        short = f["name"].split()[-1]
        cat = (f.get("gauge") or {}).get("value", 0)
        big = cat >= 4
        sc = [{"type": "hook", "say": pick(
                   f"Right now, one of the strongest storms on the planet is spinning {f['where']}." if big else None,
                   f"A {'monster' if big else 'powerful'} storm called {f['name']} is spinning {f['where']} right now.",
                   f"Something huge is spinning {f['where']} right now, and it has a name: {short}.")},
              {"type": "where", "say": pick(
                   f"This is {f['name']}, and its latest position puts it {f['position']}, moving {f.get('heading', 'slowly')}.",
                   f"{short} was last fixed {f['position']}, and it's heading {f.get('heading', 'across the ocean')}.")},
              {"type": "swirl", "say": pick(
                   "Storms like this feed on warm ocean water, pulling bands of cloud into a tight spiral around a calm eye.",
                   "It draws its energy from warm sea water, and the faster that air spirals in, the stronger the winds get.")},
              {"type": "stat", "stat": "wind_kmh", "say": f"Its sustained winds are around {f['winds']}, which makes it {f['strength']}."}]
        if cat:
            sc.append({"type": "gauge", "say": f"That's {f['scale_note']}, a level where forecasters warn that {f['scale_meaning']} if it reaches land."})
        sc.append({"type": "outro", "say": pick(f"Should we keep tracking {short} tomorrow? Tell me in the comments, {follow}",
                                                f"Have you ever lived through a storm like this? Tell me in the comments, {follow}")})
    elif k == "asteroid":
        when = f.get("timing", "")
        hrs = re.match(r"in about (\d+) hours", when)
        close = "between Earth and the Moon" if "percent" in f["compared_with_moon"] else "past Earth"
        sc = [{"type": "hook", "say": pick(
                   f"In about {hrs.group(1)} hours, a {f.get('size_word', 'small')} asteroid will slip {close}." if hrs else None,
                   f"A {f.get('size_word', 'small')} asteroid is about to fly {close}, and you won't feel a thing." if hrs else None,
                   f"A {f.get('size_word', 'small')} asteroid has just flown {close}.")},
              {"type": "orbit", "say": f"It's called {f['name']}, and at its closest, at {f['closest_approach'].split(', ')[-1]}, it will be {f['distance']} away, only {f['compared_with_moon']}."},
              {"type": "stat", "stat": "speed_kmh", "say": f"It's flying at {f['speed']}, {f['speed_compared']}."}]
        if f.get("size_estimate"):
            sc.append({"type": "size", "say": f"But it's only {f['size_estimate'].split(' (')[0]}, {f.get('size_compared', '')}, so it's {f['danger']}."})
        if f.get("discovered"):
            sc.append({"type": "flyby", "say": f"And here's the wild part: astronomers only spotted it {f['discovered']}."})
        sc.append({"type": "outro", "say": pick(f"Would you want to see a rock like this up close? Tell me in the comments, {follow}",
                                                f"How many of these do you think pass us every year? Tell me in the comments, {follow}")})
    else:
        sc = [{"type": "hook", "say": f"Here's what is happening right now: {f['event']}."},
              {"type": "where" if k != "aurora" else "gauge", "say": "And this is exactly where it is happening, drawn from live data."},
              {"type": "outro", "say": f"What should we track tomorrow? Tell me in the comments, {follow}"}]
    head = {"storm": f"{(f.get('name') or '').split()[-1].upper()} IS SPINNING", "asteroid": "ASTEROID PASSES CLOSE"}.get(k)
    kmh = ((f.get("stats") or {}).get("wind_kmh") or ("", ""))[0].lower()
    title = {"storm": f"{f.get('name')}: {kmh} winds right now",
             "asteroid": f"Asteroid {f.get('name')} passes closer than the Moon"}.get(k, f"{f['event']}: live data explained")
    return {"title": title[:80], "headline": head or today_render.KIND_LABEL.get(k, "TODAY"),
            "tags": [f["event"], k, f"{k} today", "space news", "earth today", "science news", "live data", "shorts"],
            "scenes": sc, "writer": "built-in"}


# ---------------------------------------------------------------- beats
SPLIT_AT = 5.0
CUES = {"storm": [(r"km/h|kilometres per hour|mph|miles per hour|wind", {"type": "stat", "stat": "wind_kmh"}),
                  (r"categor|strength|strong", {"type": "gauge"}),
                  (r"kilometres (north|south|east|west)|of the|from the|land|island|coast", {"type": "stat", "stat": "land_km"}),
                  (r"spiral|band|eye|cloud|spin|warm", {"type": "swirl"}),
                  (r"heading|track|moving|path", {"type": "where", "zoom": True})],
        "asteroid": [(r"per hour|per second|fast|speed|new york", {"type": "stat", "stat": "speed_kmh"}),
                     (r"metres across|size|small|big|tiny|car|bus|house", {"type": "size"}),
                     (r"moon|equator|kilometres", {"type": "stat", "stat": "dist_km"}),
                     (r"atmosphere|burn|danger|safe|harm", {"type": "flyby"})],
        "quake": [(r"magnitude|energy|strong", {"type": "gauge"}), (r"deep|depth", {"type": "stat", "stat": "depth_km"})],
        "launch": [(r"utc|lift|launch", {"type": "countdown"})]}
ROTATE = {"storm": [{"type": "swirl"}, {"type": "where", "zoom": True}, {"type": "gauge"}, {"type": "stat", "stat": "wind_kmh"}],
          "asteroid": [{"type": "flyby"}, {"type": "stat", "stat": "dist_km"}, {"type": "stat", "stat": "speed_kmh"}, {"type": "size"}],
          "quake": [{"type": "where", "zoom": True}, {"type": "gauge"}], "launch": [{"type": "where", "zoom": True}, {"type": "countdown"}],
          "aurora": [{"type": "where"}, {"type": "gauge"}]}


def _same(a, b):
    return a["type"] == b["type"] and a.get("stat") == b.get("stat") and bool(a.get("zoom")) == bool(b.get("zoom"))


def _beat(kind, x, words, prev, f, after=None, recent=None):
    text = " ".join(w for w, _, _ in words).lower()
    after = after or {"type": ""}
    recent = recent or []
    ok = lambda b: (not _same(b, x) and not _same(b, prev) and not _same(b, after)
                    and not any(_same(b, r) for r in recent[-3:]) and (b["type"] != "stat" or b["stat"] in f.get("stats", {}))
                    and (b["type"] != "gauge" or "gauge" in f))
    for pat, b in CUES.get(kind, []):
        if re.search(pat, text) and ok(b):
            return dict(b)
    return next((dict(b) for b in ROTATE.get(kind, []) if ok(b)), None)


def split_beats(timeline, kind, f):
    """No picture stays up longer than about 5 s: a long scene is cut at a clause and the second part gets the
    visual that matches what is said then (or the next one in the rotation)."""
    out = list(timeline)
    for _ in range(3):
        nxt, changed = [], False
        for j, x in enumerate(out):
            ws = x["words"]
            if x["type"] in ("hook", "outro") or x["dur"] < SPLIT_AT or len(ws) < 6:
                nxt.append(x)
                continue
            lo, hi = x["start"] + 1.8, x["start"] + x["dur"] - 1.6
            cands = [i for i in range(2, len(ws) - 2) if ws[i - 1][0][-1:] in ",.;:!?" and lo <= ws[i][1] <= hi]
            if not cands:
                cands = [i for i in range(2, len(ws) - 2) if lo <= ws[i][1] <= hi]
            if not cands:
                nxt.append(x)
                continue
            mid = x["start"] + x["dur"] / 2
            k = min(cands, key=lambda i: abs(ws[i][1] - mid))
            beat = _beat(kind, x, ws[k:], nxt[-1] if nxt else {"type": ""}, f, out[j + 1] if j + 1 < len(out) else None,
                         recent=nxt)
            if not beat:
                nxt.append(x)
                continue
            cut = ws[k][1] - 0.1
            a = dict(x, dur=cut - x["start"], words=ws[:k])
            b = {k2: v for k2, v in x.items() if k2 not in ("stat", "zoom", "sub")}
            b.update(beat, start=cut, dur=x["start"] + x["dur"] - cut, words=ws[k:])
            nxt += [a, b]
            changed = True
        out = nxt
        if not changed:
            break
    return out


# ---------------------------------------------------------------- build
_V = None


def _frame(i):
    return _V.render(i / make.render.FPS).tobytes()


def build(st, out, cover=None, meta=None):
    global _V
    t0 = time.time()
    f = facts(st)
    log("Facts: " + json.dumps({a: b for a, b in f.items() if a not in ("stats", "gauge")}, ensure_ascii=False)[:600])
    sc = write(f)
    log(f"Script ({sc.get('writer')}, {sum(len(s['say'].split()) for s in sc['scenes'])} words): "
        + " | ".join(s["say"] for s in sc["scenes"]))
    speed = 1.0
    for _ in range(4):
        vo, scene_words, starts, total = make.narrate_scenes(sc, speed)
        total += make.LEAD
        if total <= make.MAX_S:
            break
        speed = round(min(1.35, speed * max(1.04, total / make.MAX_S)), 3)
    timeline = []
    for i, s in enumerate(sc["scenes"]):
        if starts[i] is None:
            continue
        stt = 0.0 if not timeline else starts[i] + make.LEAD
        timeline.append(dict(s, start=stt, words=[(w, a + make.LEAD, b + make.LEAD) for w, a, b in scene_words[i]]))
    for i, x in enumerate(timeline):
        x["dur"] = (timeline[i + 1]["start"] if i + 1 < len(timeline) else total) - x["start"]
    timeline = split_beats(timeline, st["kind"], f)
    v = today_render.TodayVideo(st, f, sc, timeline, total)
    log(f"Length {total:.1f} s: " + ", ".join(f"{x['type']} {x['dur']:.1f}s" for x in timeline))
    mix = make.build_audio(total, vo, [dict(x, type="title" if x["type"] == "hook" else
                                            "compare" if x["type"] in ("stat", "gauge", "size") else x["type"]) for x in timeline], v)
    _V = v
    frames = int(total * make.render.FPS)
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "a.f32")
        mix.astype("<f4").tofile(wav)
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                              f"{make.render.W}x{make.render.H}", "-r", str(make.render.FPS), "-i", "-", "-f", "f32le",
                              "-ar", str(make.SR), "-ac", "2", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf",
                              "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                              "-shortest", out], stdin=subprocess.PIPE)
        workers = max(1, min(int(os.environ.get("EXPLAINER_WORKERS", os.cpu_count() or 1)), 8))
        with mp.get_context("fork").Pool(workers) as pool:
            for buf in pool.imap(_frame, range(frames), chunksize=6):
                p.stdin.write(buf)
        p.stdin.close()
        if p.wait():
            raise SystemExit("ffmpeg failed")
    log(f"Video {out}: {frames} frames, {time.time() - t0:.0f} s")
    if cover:
        words = (sc.get("headline") or today_render.KIND_LABEL.get(st["kind"], "")).upper()
        v.render(min(2.4, timeline[0]["dur"] - 0.1), cover=S_wrap(words)).save(cover, quality=92)
    src = {"storm": "NASA EONET", "asteroid": "NASA/JPL Center for Near-Earth Object Studies",
           "launch": "The Space Devs Launch Library 2", "quake": "USGS", "aurora": "NOAA Space Weather Prediction Center"}
    m = {"title": (sc.get("title") or f["event"])[:88] + " #shorts",
         "description": "\n".join([sc["scenes"][0]["say"], "",
                                   f"Drawn from live data ({src.get(st['kind'], '')}), as of {dt.datetime.now(UTC):%d %b %Y %H:%M} UTC.",
                                   f"Globe imagery: {v.earth.credit}. Narration voice is AI-generated.", "",
                                   " ".join("#" + re.sub(r"[^A-Za-z0-9]", "", x) for x in (sc.get("tags") or [])[:4] + ["shorts", "science"])]),
         "tags": [x for x in (sc.get("tags") or []) if isinstance(x, str)][:12] + ["earth and space today", "science news", "shorts"],
         "writer": sc.get("writer"), "seconds": round(total, 1), "script": sc["scenes"], "facts": f}
    if meta:
        json.dump(m, open(meta, "w"), indent=1, ensure_ascii=False, default=str)
    return m


def S_wrap(text):
    from explainer.render import wrap
    return wrap(text, 14)[:2]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="today.mp4")
    ap.add_argument("--cover")
    ap.add_argument("--meta")
    ap.add_argument("--kind")
    ap.add_argument("--stories")
    a = ap.parse_args()
    stories = json.load(open(a.stories)) if a.stories else today.stories()
    pick = [s for s in stories if s.get("score", 0) > 0 and (not a.kind or s["kind"] == a.kind)]
    if not pick:
        raise SystemExit("No story today")
    build(pick[0], a.out, a.cover, a.meta)
