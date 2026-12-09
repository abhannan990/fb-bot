"""Money-by-country facts from free sources whose terms allow reuse with credit:

- World Bank, World Development Indicators (CC BY 4.0): price level ratio (what $100 is worth), income per person
  (GNI per capita, Atlas and PPP), inflation, GDP per person.
- ILOSTAT, International Labour Organization (CC BY 4.0): average monthly earnings and minimum wage, in US dollars.

Everything is cached in data/moneyshorts.json for a day, so a run of several Shorts asks each source once.
"""
import csv
import io
import json
import os
import time

import requests

from bot.util import log

UA = {"User-Agent": "money-shorts/1.0 (AH MARKETS)"}
CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "moneyshorts.json")

WB = {
    "plr": ("PA.NUS.PPPC.RF", "Price level ratio of PPP conversion factor to market exchange rate"),
    "gni": ("NY.GNP.PCAP.CD", "GNI per capita, Atlas method (current US$)"),
    "gni_ppp": ("NY.GNP.PCAP.PP.CD", "GNI per capita, PPP (current international $)"),
    "infl": ("FP.CPI.TOTL.ZG", "Inflation, consumer prices (annual %)"),
    "gdp_pc": ("NY.GDP.PCAP.CD", "GDP per capita (current US$)"),
}
ILO = {
    "salary": ("EAR_4MTH_SEX_CUR_NB_A", "Average monthly earnings of employees, US dollars"),
    "minwage": ("EAR_4MMN_CUR_NB_A", "Statutory nominal gross monthly minimum wage, US dollars"),
}
# countries an international audience knows; Shorts pick from these
POPULAR = ["USA", "GBR", "CAN", "AUS", "DEU", "FRA", "ITA", "ESP", "NLD", "CHE", "NOR", "SWE", "IRL", "POL", "TUR",
           "JPN", "KOR", "CHN", "IND", "PAK", "BGD", "IDN", "PHL", "VNM", "THA", "MYS", "SGP", "ARE", "SAU", "QAT",
           "EGY", "NGA", "ZAF", "KEN", "MAR", "BRA", "MEX", "ARG", "COL", "CHL", "RUS", "NZL", "ISR", "PRT", "GRC",
           "LKA", "NPL", "IRN", "ETH", "UKR"]
SHORT_NAMES = {"USA": "the US", "GBR": "the UK", "ARE": "the UAE", "KOR": "South Korea", "RUS": "Russia",
               "IRN": "Iran", "VNM": "Vietnam", "EGY": "Egypt", "TUR": "Turkey", "NLD": "the Netherlands",
               "PHL": "the Philippines"}
SCREEN_NAMES = {"USA": "USA", "GBR": "UK", "ARE": "UAE", "KOR": "South Korea", "RUS": "Russia", "IRN": "Iran",
                "VNM": "Vietnam", "EGY": "Egypt", "TUR": "Türkiye", "NLD": "Netherlands", "PHL": "Philippines"}


def _get(url, params=None, timeout=40):
    r = requests.get(url, params=params, headers=UA, timeout=timeout)
    r.raise_for_status()
    return r


def countries():
    """iso3 -> {name, iso2, region} for real countries (aggregates left out)."""
    out = {}
    j = _get("https://api.worldbank.org/v2/country", {"format": "json", "per_page": 400}).json()
    for c in j[1]:
        if c["region"]["id"] == "NA":
            continue
        out[c["id"]] = {"name": c["name"], "iso2": c["iso2Code"].lower(), "region": c["region"]["value"]}
    return out


def _sdmx_csv(txt):
    """Make an SDMX csv (REF_AREA, SEX, CUR, TIME_PERIOD, OBS_VALUE) look like the ILOSTAT bulk csv."""
    first = txt.split("\n", 1)[0]
    if "ref_area" in first:
        return txt
    rows = list(csv.DictReader(io.StringIO(txt)))
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["ref_area", "sex", "classif1", "time", "obs_value"])
    for r in rows:
        g = lambda k: next((v for kk, v in r.items() if kk and kk.split(":")[0].strip().upper() == k), "")
        cur = g("CUR") or g("CLASSIF1")
        w.writerow([g("REF_AREA"), "SEX_T" if g("SEX") in ("SEX_T", "", "T") else g("SEX"),
                    ("CUR_TYPE_USD" if "USD" in cur.upper() else cur), g("TIME_PERIOD"), g("OBS_VALUE")])
    return buf.getvalue()


def world_bank(ind):
    """iso3 -> (value, year): latest of the last 6 years."""
    for k in range(3):
        try:
            j = _get(f"https://api.worldbank.org/v2/country/all/indicator/{ind}",
                     {"format": "json", "per_page": 20000, "mrv": 8}, timeout=120).json()
            break
        except Exception:
            if k == 2:
                raise
            time.sleep(5)
    if len(j) < 2 or not j[1]:
        log(f"World Bank {ind}: no rows ({str(j)[:160]})")
    out = {}
    for row in (j[1] if len(j) > 1 and j[1] else []):
        c, v = row["countryiso3code"], row["value"]
        if not c or v is None:
            continue
        y = int(row["date"])
        if c not in out or y > out[c][1]:
            out[c] = (float(v), y)
    return out


def ilostat(ind):
    """iso3 -> (value in US$, year), total for both sexes, latest year."""
    tries = [(f"https://rplumber.ilo.org/files/website/bulk/indicator/{ind}.csv.gz", None),
             (f"https://sdmx.ilo.org/rest/data/ILO,DF_{ind[:-2]},1.0/", {"format": "csvfilewithlabels",
                                                                         "startPeriod": "2015"}),
             ("https://rplumber.ilo.org/data/indicator/", {"id": ind, "format": ".csv"}),
             ("https://rplumber.ilo.org/data/indicator/", {"id": ind, "type": "code", "format": ".csv"}),
             ("https://rplumber.ilo.org/data/indicator/", {"id": ind, "lang": "en", "type": "code", "format": ".csv.gz"}),
             (f"https://www.ilo.org/ilostat-files/WEB_bulk_download/indicator/{ind}.csv.gz", None)]
    r, err = None, None
    for url, params in tries:
        try:
            r = _get(url, params, timeout=120)
            if url.endswith(".gz") or (params or {}).get("format", "").endswith(".gz"):
                import gzip
                txt = gzip.decompress(r.content).decode("utf-8", "replace")
            else:
                txt = r.text
            if "obs_value" in txt[:3000].lower():
                txt = _sdmx_csv(txt)
                log(f"ILOSTAT {ind}: from {url}")
                break
            err, r = f"no data from {url}", None
        except Exception as e:
            err, r = str(e)[:120], None
    if r is None:
        raise RuntimeError(err)
    out = {}
    r_text = txt
    for row in csv.DictReader(io.StringIO(r_text)):
        if row.get("sex", "SEX_T") not in ("SEX_T", "") or "USD" not in (row.get("classif1") or "USD"):
            continue
        try:
            v, y = float(row["obs_value"]), int(str(row["time"])[:4])
        except (ValueError, KeyError, TypeError):
            continue
        c = row.get("ref_area")
        if c and (c not in out or y > out[c][1]):
            out[c] = (v, y)
    return out


def load(max_age=86400):
    if os.path.exists(CACHE) and time.time() - os.path.getmtime(CACHE) < max_age:
        try:
            return json.load(open(CACHE))
        except Exception:
            pass
    d = {"countries": countries(), "series": {}, "fetched": time.strftime("%Y-%m-%d")}
    for k, (ind, _) in WB.items():
        try:
            d["series"][k] = world_bank(ind)
        except Exception as e:
            log(f"World Bank {ind}: {str(e)[:120]}")
    if len(d["series"].get("plr") or {}) < 50:         # price level = PPP factor / market exchange rate
        try:
            ppp, fx = world_bank("PA.NUS.PPP"), world_bank("PA.NUS.FCRF")
            d["series"]["plr"] = {c: (ppp[c][0] / fx[c][0], min(ppp[c][1], fx[c][1])) for c in ppp
                                  if c in fx and fx[c][0] and abs(ppp[c][1] - fx[c][1]) <= 1}
        except Exception as e:
            log(f"World Bank PPP/FX: {str(e)[:120]}")
    for k, (ind, _) in ILO.items():
        try:
            d["series"][k] = ilostat(ind)
        except Exception as e:
            log(f"ILOSTAT {ind}: {str(e)[:120]}")
    log("money data: " + ", ".join(f"{k} {len(v)}" for k, v in d["series"].items()))
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(d, open(CACHE, "w"))
    return d


def say_name(d, c):
    return SHORT_NAMES.get(c) or d["countries"].get(c, {}).get("name", c)


def screen_name(d, c):
    return SCREEN_NAMES.get(c) or d["countries"].get(c, {}).get("name", c)
