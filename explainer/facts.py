"""Facts for a country pair: the latest values from Wikidata (free, CC0), with Natural Earth numbers as a backup.

Every number the video says comes from here, already rounded into the words a narrator would say, so the AI
writer never has to invent or round a number itself.
"""
import math

import requests

from bot.util import log
from explainer import geo

UA = {"User-Agent": "explainer-shorts/1.0 (open-source video maker)"}
API = "https://www.wikidata.org/w/api.php"


def _claims(qid):
    r = requests.get(API, params={"action": "wbgetentities", "ids": qid, "props": "claims|labels", "languages": "en",
                                  "format": "json"}, headers=UA, timeout=20)
    r.raise_for_status()
    return r.json()["entities"][qid]


def _labels(ids):
    ids = [i for i in ids if i]
    if not ids:
        return {}
    r = requests.get(API, params={"action": "wbgetentities", "ids": "|".join(ids[:50]), "props": "labels",
                                  "languages": "en", "format": "json"}, headers=UA, timeout=20)
    r.raise_for_status()
    return {k: v.get("labels", {}).get("en", {}).get("value") for k, v in r.json()["entities"].items()}


def _best(ent, prop, kind="quantity"):
    """The preferred / latest statement of a property: (value, year)."""
    best = None
    for c in ent.get("claims", {}).get(prop, []):
        snak = c.get("mainsnak", {})
        if snak.get("snaktype") != "value" or c.get("rank") == "deprecated":
            continue
        v = snak["datavalue"]["value"]
        val = float(v["amount"]) if kind == "quantity" else v.get("id")
        unit = v.get("unit", "") if kind == "quantity" else ""
        year = 0
        for q in c.get("qualifiers", {}).get("P585", []):   # point in time
            try:
                year = int(q["datavalue"]["value"]["time"][1:5])
            except Exception:
                pass
        key = (c.get("rank") == "preferred", year)
        if best is None or key > best[0]:
            best = (key, val, year, unit)
    return (best[1], best[2], best[3]) if best else (None, 0, "")


def big(n, unit=""):
    """A number the way a narrator says it: 'about 241 million', '3.6 thousand'."""
    if n is None:
        return None
    a = abs(n)
    for div, word in ((1e12, "trillion"), (1e9, "billion"), (1e6, "million")):
        if a >= div:
            v = n / div
            s = f"{v:.1f}".rstrip("0").rstrip(".") if v < 100 else f"{v:.0f}"
            return f"{s} {word}{unit}"
    if a >= 10000:
        return f"{round(n, -3):,.0f}{unit}"
    if a >= 100:
        return f"{round(n):,.0f}{unit}"
    return f"{n:.1f}".rstrip("0").rstrip(".") + unit


def short(n):
    """For the screen: 241M, 881K, 3.2T."""
    if n is None:
        return "?"
    a = abs(n)
    for div, w in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if a >= div:
            v = n / div
            return (f"{v:.1f}".rstrip("0").rstrip(".") if v < 100 else f"{v:.0f}") + w
    return f"{n:.0f}"


# The names people say out loud (Wikidata's labels are formal: "People's Republic of China").
SPOKEN = {"USA": "the United States", "CIV": "Ivory Coast", "COD": "DR Congo", "COG": "Republic of the Congo",
          "SWZ": "Eswatini", "GMB": "The Gambia", "BIH": "Bosnia and Herzegovina", "CAF": "Central African Republic"}


def spoken_name(p):
    n = p.get("NAME") or p.get("ADMIN")
    if "." in n:
        n = p.get("NAME_EN") or n
    return SPOKEN.get(p.get("ADM0_A3"), n)


def country(code):
    f = geo.find(code)
    p = f["properties"]
    shape = geo.Shape(f)
    c = {"code": p["ADM0_A3"], "name": spoken_name(p), "shape": shape,
         "area": shape.area_km2, "population": float(p.get("POP_EST") or 0) or None,
         "gdp": float(p.get("GDP_MD") or 0) * 1e6 or None, "source": "Natural Earth"}
    qid = p.get("WIKIDATAID")
    if qid:
        try:
            ent = _claims(qid)
            area, _, unit = _best(ent, "P2046")
            if area and unit.endswith("Q712226"):      # square kilometre
                c["area"] = area
            pop, py, _ = _best(ent, "P1082")
            if pop:
                c["population"], c["population_year"] = pop, py
            gdp, gy, unit = _best(ent, "P2131")      # nominal GDP
            if gdp and unit.endswith("Q4917"):        # US dollar
                c["gdp"], c["gdp_year"] = gdp, gy
            le, _, _ = _best(ent, "P2250")
            if le:
                c["life_expectancy"] = le
            cap, _, _ = _best(ent, "P36", "item")
            hp, _, _ = _best(ent, "P610", "item")
            names = _labels([cap, hp])
            c["capital"] = names.get(cap)
            if hp:
                c["highest_point"] = names.get(hp)
                try:
                    ele, _, unit = _best(_claims(hp), "P2044")
                    if ele and unit.endswith("Q11573"):   # metre
                        c["highest_m"] = ele
                except Exception:
                    pass
            c["source"] = "Wikidata"
        except Exception as e:
            log(f"Wikidata failed for {code} ({str(e)[:80]}), using Natural Earth numbers")
    if c.get("population") and c.get("area"):
        c["density"] = c["population"] / c["area"]
    if c.get("gdp") and c.get("population"):
        c["gdp_per_person"] = c["gdp"] / c["population"]
    return c


METRICS = {  # key: (label on screen, unit in speech, unit on screen)
    "area": ("AREA", " square kilometres", " km²"),
    "population": ("POPULATION", " people", ""),
    "density": ("PEOPLE PER KM²", " people per square kilometre", ""),
    "gdp": ("ECONOMY (GDP)", " US dollars", "$"),
    "gdp_per_person": ("GDP PER PERSON", " US dollars", "$"),
    "life_expectancy": ("LIFE EXPECTANCY", " years", " yrs"),
    "highest_m": ("HIGHEST POINT", " metres", " m"),
}


def screen_value(key, v):
    if v is None:
        return "?"
    if key in ("gdp", "gdp_per_person"):
        return "$" + short(v)
    if key == "life_expectancy":
        return f"{v:.0f} yrs"
    if key == "highest_m":
        return f"{v:,.0f} m"
    if key == "density":
        return f"{v:,.0f}"
    if key == "area":
        return short(v) + " km²"
    return short(v)


def pair(a, b):
    A, B = country(a), country(b)
    big_c, small_c = (A, B) if A["area"] >= B["area"] else (B, A)
    ratio = big_c["area"] / small_c["area"]
    facts = {"A": A["name"], "B": B["name"],
             "bigger": big_c["name"], "smaller": small_c["name"],
             "times_bigger": f"{ratio:.1f}".rstrip("0").rstrip("."),
             "distance_km": big(geo.distance_km(A["shape"].center_ll, B["shape"].center_ll), " kilometres"),
             "numbers": {}}
    # How the usual (Mercator) world map shows the pair: it stretches areas by 1/cos²(latitude).
    sec2 = lambda c: 1 / max(math.cos(math.radians(min(abs(c["shape"].lat0), 80))), 0.17) ** 2
    looks = A["area"] * sec2(A) / (B["area"] * sec2(B))
    true = A["area"] / B["area"]
    if abs(math.log(looks / true)) > 0.35:
        if 0.87 < looks < 1.15:
            seen = f"about the same size as {B['name']}"
        elif looks > 1:
            seen = f"{looks:.1f} times bigger than {B['name']}".replace(".0 times", " times")
        else:
            seen = f"{1 / looks:.1f} times smaller than {B['name']}".replace(".0 times", " times")
        facts["on_usual_map"] = (f"On the usual Mercator world map, {A['name']} looks {seen}, because that map "
                                 f"stretches places far from the equator. At true size it is the other way round."
                                 if (looks > 1) != (true > 1) else
                                 f"On the usual Mercator world map, {A['name']} looks {seen}, because that map "
                                 f"stretches places far from the equator.")
    for side, c in (("A", A), ("B", B)):
        d = {}
        for k, (_, unit, _) in METRICS.items():
            if c.get(k):
                v = c[k]
                if k == "density":
                    d[k] = f"{v:,.0f}{unit}"
                elif k == "life_expectancy":
                    d[k] = f"{v:.0f}{unit}"
                elif k == "highest_m":
                    d[k] = f"{v:,.0f}{unit}"
                elif k == "gdp_per_person":
                    d[k] = f"{round(v, -2):,.0f}{unit}"
                else:
                    d[k] = big(v, unit)
        for k in ("capital", "highest_point"):
            if c.get(k):
                d[k] = c[k]
        facts["numbers"][c["name"]] = d
    for k in ("population", "density", "gdp", "gdp_per_person", "life_expectancy"):
        va, vb = A.get(k), B.get(k)
        if va and vb:
            hi, lo = (A, B) if va >= vb else (B, A)
            r = max(va, vb) / min(va, vb)
            r = f"{r:,.0f}" if r >= 100 else f"{r:.1f}"
            label = {"gdp": "economy", "gdp_per_person": "average income per person"}.get(k, k.replace("_", " "))
            facts.setdefault("ratios", {})[k] = f"{hi['name']} has {r} times the {label} of {lo['name']}"
    return A, B, facts
