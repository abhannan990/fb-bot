"""Chooses the next country pair for a true-size Short, so the channel never repeats itself.

A good pair is one where the usual (Mercator) world map lies the most: a country far from the equator looks huge on
that map and one near the equator looks small, so showing them at true size surprises people. Every pair also has
at least one country that a US/UK viewer knows well, and the two must not be so different in size that one becomes
a dot. Pairs already made (in either order) are never made again, and a country used in the last few videos rests.
Political flashpoints (disputed lands, rival neighbours) are left out on purpose.
"""
import math
import random

from . import geo

# Countries viewers in the US/UK know at a glance; every pair has one of these.
KNOWN = {"USA": 3.0, "GBR": 3.0, "CAN": 2.2, "AUS": 2.2, "NZL": 1.4, "IRL": 1.4, "DEU": 1.6, "FRA": 1.6,
         "ITA": 1.4, "ESP": 1.4, "JPN": 1.5, "CHN": 1.5, "IND": 1.5, "BRA": 1.4, "MEX": 1.4, "RUS": 1.6,
         "GRL": 2.0, "EGY": 1.2, "ZAF": 1.1, "ARG": 1.1, "NOR": 1.1, "SWE": 1.1, "KOR": 1.0, "TUR": 1.0,
         "SAU": 1.0, "IDN": 1.0, "NGA": 0.9, "ISL": 1.1, "MDG": 0.9}
# Left out: disputed or highly political places.
SKIP = {"TWN", "PSX", "PSE", "ISR", "KOS", "SAH", "CYN", "SOL", "KAS", "ATA", "ATF", "SDS", "PRK"}
# Rival neighbours: comparisons draw angry comments, not views.
RIVALS = [{"IND", "PAK"}, {"IND", "CHN"}, {"ARM", "AZE"}, {"RUS", "UKR"}, {"GRC", "TUR"}, {"SAU", "IRN"},
          {"ETH", "ERI"}, {"KOR", "JPN"}, {"SDN", "SSD"}, {"MAR", "DZA"}, {"VEN", "GUY"}, {"SRB", "HRV"}]
MIN_AREA = 25_000        # km²: smaller ones turn into a dot next to most partners
MAX_RATIO = 25           # bigger size gaps make a dull picture
REST = 5                 # a country sits out this many videos after it is used (KNOWN ones: 3)
TIRED = 0.7              # each use in the last 20 videos makes a country this much less likely again

_CACHE = {}


def countries():
    if not _CACHE:
        for f in geo.load():
            p = f["properties"]
            code = p.get("ADM0_A3")
            if p.get("TYPE") not in ("Sovereign country", "Country") and code != "GRL":
                continue
            if code in SKIP:
                continue
            s = geo.Shape(f)
            if s.area_km2 < MIN_AREA:
                continue
            _CACHE[code] = dict(code=code, name=p.get("NAME"), area=s.area_km2, lat=s.lat0)
    return _CACHE


def _key(a, b):
    return "-".join(sorted((a, b)))


def score(A, B):
    """How good a Short this pair makes (higher is better); None when it does not work at all."""
    if {A["code"], B["code"]} in RIVALS or A["code"] == B["code"]:
        return None
    ratio = max(A["area"], B["area"]) / min(A["area"], B["area"])
    if ratio > MAX_RATIO:
        return None
    known = max(KNOWN.get(A["code"], 0), KNOWN.get(B["code"], 0))
    if not known:
        return None
    sec2 = lambda lat: 1 / max(math.cos(math.radians(min(abs(lat), 80))), 0.17) ** 2
    true = A["area"] / B["area"]
    looks = true * sec2(A["lat"]) / sec2(B["lat"])          # how the pair looks on a Mercator map
    lie = abs(math.log(looks / true))                        # how wrong the usual map is
    flip = (looks > 1) != (true > 1)                         # the one that looks bigger is really smaller
    size = 1.0 if ratio <= 6 else max(0.3, 1 - (ratio - 6) / 25)
    both = 0.4 if (KNOWN.get(A["code"]) and KNOWN.get(B["code"])) else 0
    return (lie * 1.6 + (1.5 if flip else 0) + 0.3) * size * (0.6 + 0.25 * known) + both


def candidates():
    cs = countries()
    out = []
    for a in cs.values():
        if a["code"] not in KNOWN:
            continue
        for b in cs.values():
            if b["code"] in KNOWN and b["code"] < a["code"]:
                continue        # each pair of two known countries once
            s = score(a, b)
            if s is not None:
                out.append((s, a["code"], b["code"]))
    out.sort(reverse=True)
    return out


def pick(done_pairs, recent, seed=None, top=12):
    """done_pairs: set of "AAA-BBB" keys already made; recent: country codes of the latest videos, newest first.
    Returns (a, b): a is the country the video is about (shown first), b the one it is measured against."""
    resting = set()
    for i, c in enumerate(recent):
        if i < (3 if c in KNOWN else REST) * 2:     # recent lists two codes per video
            resting.add(c)
    used = recent[:40]
    pool = sorted(((s * TIRED ** (used.count(a) + used.count(b)), a, b) for s, a, b in candidates()
                   if _key(a, b) not in done_pairs and a not in resting and b not in resting), reverse=True)
    if not pool:
        pool = [(s, a, b) for s, a, b in candidates() if _key(a, b) not in done_pairs]
    if not pool:
        raise SystemExit("Every pair has been made")
    pool = pool[:top]
    rnd = random.Random(seed)
    s, a, b = rnd.choices(pool, weights=[max(x[0], 0.01) ** 2 for x in pool])[0]
    # Lead with the country the usual map makes look too big (furthest from the equator): "how big is X really?"
    cs = countries()
    if abs(cs[b]["lat"]) > abs(cs[a]["lat"]):
        a, b = b, a
    return a, b


if __name__ == "__main__":
    cs = countries()
    for s, a, b in candidates()[:40]:
        print(f"{s:5.2f}  {cs[a]['name']} vs {cs[b]['name']}  ({cs[a]['area']:,.0f} / {cs[b]['area']:,.0f} km²)")
