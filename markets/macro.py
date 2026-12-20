"""Global markets data for AH MARKETS, from free sources whose terms allow showing them (with credit):

- Forex: Frankfurter (central-bank reference rates, once a day ~16:00 CET). Shown as "reference rates", not live quotes.
- FRED (free key, secret FRED_API_KEY): US Treasury yields, Fed / ECB rates, US CPI, jobs, GDP, retail sales,
  oil (WTI, Brent), natural gas, heating oil, US gasoline, and the release calendar. (IMF commodity
  prices and ECBDFR on FRED are marked copyright, so they are not used; the ECB rate comes from the ECB Data Portal.)
  FRED's terms: a series owned by someone else (its notes say "Copyright") needs that owner's permission, so
  those are skipped automatically (this is why S&P 500 / Nasdaq / Dow / VIX / Nikkei are NOT shown).
- Bank of England: Bank Rate (its database allows reuse with credit).
- World Bank: GDP growth and inflation by country (yearly, CC BY 4.0).
- xaus.com: silver spot (free, indicative mid-market price).
- Trading sessions: computed here from each exchange's regular hours (holidays not included).

Everything is fetched in the background every 30-60 minutes; the screen reads whatever is loaded.
"""
import csv
import datetime as dt
import io
import os
import threading
import time
from zoneinfo import ZoneInfo

import requests

from bot.util import log

UA = {"User-Agent": "markets-stream/1.0 (AH MARKETS live)"}
FRED = "https://api.stlouisfed.org/fred"

PAIRS = [("EUR", "USD"), ("GBP", "USD"), ("USD", "JPY"), ("USD", "CHF"), ("USD", "CAD"), ("AUD", "USD"),
         ("NZD", "USD"), ("EUR", "GBP"), ("EUR", "JPY"), ("GBP", "JPY"), ("USD", "CNY"), ("USD", "INR"),
         ("USD", "MXN"), ("USD", "TRY"), ("USD", "SGD"), ("USD", "KRW")]

# FRED series: key -> (series id, label, unit, kind)
SERIES = {
    "us3m": ("DGS3MO", "3M", "%", "yield"), "us2y": ("DGS2", "2Y", "%", "yield"), "us5y": ("DGS5", "5Y", "%", "yield"),
    "us10y": ("DGS10", "10Y", "%", "yield"), "us30y": ("DGS30", "30Y", "%", "yield"),
    "fed_hi": ("DFEDTARU", "Fed upper target", "%", "rate"), "fed_lo": ("DFEDTARL", "Fed lower target", "%", "rate"),
    "wti": ("DCOILWTICO", "WTI crude", "$/bbl", "energy"), "brent": ("DCOILBRENTEU", "Brent crude", "$/bbl", "energy"),
    "natgas": ("DHHNGSP", "Natural gas (Henry Hub)", "$/MMBtu", "energy"),
    "heating": ("DHOILNYH", "Heating oil (NY Harbor)", "$/gal", "energy"),
    "gasoline": ("GASREGW", "US gasoline (retail, weekly)", "$/gal", "energy"),
    "cpi": ("CPIAUCSL", "CPI index", "", "econ"), "core": ("CPILFESL", "Core CPI index", "", "econ"),
    "unrate": ("UNRATE", "Unemployment rate", "%", "econ"), "payems": ("PAYEMS", "Non-farm payrolls", "k", "econ"),
    "gdp": ("A191RL1Q225SBEA", "GDP growth (annualised)", "%", "econ"), "retail": ("RSAFS", "Retail sales", "$m", "econ"),
    "pce": ("PCEPI", "PCE price index", "", "econ"),
}
RELEASES = {   # FRED release name (start) -> what we call it
    "Consumer Price Index": "US CPI (inflation)", "Employment Situation": "US jobs report (payrolls)",
    "Gross Domestic Product": "US GDP", "Producer Price Index": "US PPI", "Advance Monthly Sales for Retail": "US retail sales",
    "Personal Income and Outlays": "US PCE inflation", "Job Openings and Labor Turnover Survey": "US job openings (JOLTS)",
    "Unemployment Insurance Weekly Claims": "US jobless claims",
}
COUNTRIES = [("USA", "United States"), ("CHN", "China"), ("DEU", "Germany"), ("JPN", "Japan"), ("IND", "India"),
             ("GBR", "United Kingdom"), ("FRA", "France"), ("CAN", "Canada"), ("BRA", "Brazil"), ("AUS", "Australia"),
             ("KOR", "South Korea"), ("SAU", "Saudi Arabia")]
SESSIONS = [  # name, city tz, open, close (regular hours, weekdays)
    ("SYDNEY", "ASX", "Australia/Sydney", (10, 0), (16, 0)),
    ("TOKYO", "TSE", "Asia/Tokyo", (9, 0), (15, 30)),
    ("HONG KONG", "HKEX", "Asia/Hong_Kong", (9, 30), (16, 0)),
    ("LONDON", "LSE", "Europe/London", (8, 0), (16, 30)),
    ("NEW YORK", "NYSE", "America/New_York", (9, 30), (16, 0)),
]


def _get(url, params=None, timeout=20, as_json=True):
    r = requests.get(url, params=params, headers=UA, timeout=timeout)
    r.raise_for_status()
    return r.json() if as_json else r.text


def session_status(now=None):
    """Each exchange: local time, open?, seconds to the next open/close, share of today's session done."""
    now = now or dt.datetime.now(dt.timezone.utc)
    out = []
    for name, exch, tz, o, c in SESSIONS:
        z = ZoneInfo(tz)
        loc = now.astimezone(z)
        op = loc.replace(hour=o[0], minute=o[1], second=0, microsecond=0)
        cl = loc.replace(hour=c[0], minute=c[1], second=0, microsecond=0)
        is_open = loc.weekday() < 5 and op <= loc < cl
        if is_open:
            left, done = (cl - loc).total_seconds(), (loc - op).total_seconds() / (cl - op).total_seconds()
        else:
            nxt = op if loc < op and loc.weekday() < 5 else op + dt.timedelta(days=1)
            while nxt.weekday() >= 5:
                nxt += dt.timedelta(days=1)
            left, done = (nxt - loc).total_seconds(), 0.0
        out.append({"name": name, "exchange": exch, "local": loc.strftime("%H:%M"), "open": is_open,
                    "secs": left, "done": done, "hours": f"{o[0]:02d}:{o[1]:02d}-{c[0]:02d}:{c[1]:02d}",
                    "utc_open": (op.astimezone(dt.timezone.utc).hour + op.astimezone(dt.timezone.utc).minute / 60),
                    "utc_close": (cl.astimezone(dt.timezone.utc).hour + cl.astimezone(dt.timezone.utc).minute / 60)})
    return out


class Macro:
    def __init__(self):
        self.key = os.environ.get("FRED_API_KEY")
        self.fx = {}            # "EUR/USD" -> {rate, prev, ch, date, hist[]}
        self.fx_date = None
        self.series = {}        # key -> {label, unit, kind, obs:[(date, value)], latest, prev, date, sid}
        self.blocked = set()    # FRED series owned by others (copyright): never shown
        self.calendar = []      # [{name, date}]
        self.world = []         # [{code, name, gdp, gdp_year, infl, infl_year}]
        self.silver = None      # {price, ts}
        self.boe = None         # (rate, date)
        self.lock = threading.RLock()
        self.stop = threading.Event()

    # ---------- loading ----------
    def load(self):
        for f in (self._fx, self._fred, self._ecb, self._boe, self._world, self._calendar, self._silver):
            try:
                f()
            except Exception as e:
                log(f"macro {f.__name__}: {str(e)[:160]}")
        log(f"macro: {len(self.fx)} fx pairs ({self.fx_date}), {len(self.series)} FRED series "
            f"({len(self.blocked)} skipped for copyright), {len(self.calendar)} calendar dates, {len(self.world)} countries, "
            f"silver {self.silver}, BoE {self.boe}")

    def start(self):
        threading.Thread(target=self._loop, daemon=True).start()
        threading.Thread(target=self._silver_loop, daemon=True).start()

    def _silver_loop(self):
        while not self.stop.wait(15):
            try:
                self._silver()
            except Exception as e:
                log(f"macro silver: {str(e)[:120]}")

    def _loop(self):
        k = 0
        while not self.stop.wait(60):
            k += 1
            jobs = []
            if k % 30 == 0:
                jobs += [self._fx, self._fred, self._ecb, self._boe]
            if k % 180 == 0:
                jobs += [self._calendar]
            if k % 720 == 0:
                jobs += [self._world]
            for f in jobs:
                try:
                    f()
                except Exception as e:
                    log(f"macro {f.__name__}: {str(e)[:160]}")

    def _fx(self):
        end = dt.date.today()
        start = end - dt.timedelta(days=45)
        cur = sorted({c for p in PAIRS for c in p} - {"EUR"})
        j = _get(f"https://api.frankfurter.dev/v1/{start}..{end}", {"base": "EUR", "symbols": ",".join(cur)})
        days = sorted(j["rates"])

        def rate(day, a, b):
            r = j["rates"][day]
            va = 1.0 if a == "EUR" else r.get(a)
            vb = 1.0 if b == "EUR" else r.get(b)
            return vb / va if va and vb else None
        out = {}
        for a, b in PAIRS:
            hist = [v for v in (rate(d, a, b) for d in days) if v]
            if len(hist) >= 2:
                out[f"{a}/{b}"] = {"rate": hist[-1], "prev": hist[-2], "ch": (hist[-1] / hist[-2] - 1) * 100,
                                   "ch30": (hist[-1] / hist[0] - 1) * 100, "hist": hist, "date": days[-1]}
        with self.lock:
            self.fx, self.fx_date = out, days[-1] if days else None

    def _fred(self):
        if not self.key:
            log("macro: no FRED_API_KEY, US rates/economy/energy scenes stay off")
            return
        start = (dt.date.today() - dt.timedelta(days=800)).isoformat()
        for k, (sid, label, unit, kind) in SERIES.items():
            if sid in self.blocked:
                continue
            try:
                if k not in self.series:
                    info = _get(f"{FRED}/series", {"series_id": sid, "api_key": self.key, "file_type": "json"})["seriess"][0]
                    if "copyright" in (info.get("notes") or "").lower():
                        self.blocked.add(sid)
                        log(f"macro: {sid} is owned by another publisher (copyright), not shown")
                        continue
                obs = _get(f"{FRED}/series/observations", {"series_id": sid, "api_key": self.key, "file_type": "json",
                                                           "observation_start": start})["observations"]
                vals = [(o["date"], float(o["value"])) for o in obs if o["value"] not in (".", "")]
                if len(vals) < 2:
                    continue
                with self.lock:
                    self.series[k] = {"sid": sid, "label": label, "unit": unit, "kind": kind, "obs": vals,
                                      "latest": vals[-1][1], "prev": vals[-2][1], "date": vals[-1][0]}
                time.sleep(0.6)          # well under FRED's 120 requests a minute
            except Exception as e:
                log(f"FRED {sid}: {str(e)[:120]}")

    def _ecb(self):
        """ECB deposit facility rate from the ECB Data Portal (reuse allowed with the source named)."""
        if "ecb" in self.series:
            return
        txt = _get("https://data-api.ecb.europa.eu/service/data/FM/D.U2.EUR.4F.KR.DFR.LEV",
                   {"format": "csvdata", "lastNObservations": 400}, as_json=False)
        rows = list(csv.DictReader(io.StringIO(txt)))
        vals = [(r["TIME_PERIOD"], float(r["OBS_VALUE"])) for r in rows if r.get("OBS_VALUE")]
        if len(vals) >= 2:
            with self.lock:
                self.series["ecb"] = {"sid": "ECB", "label": "ECB deposit rate", "unit": "%", "kind": "rate", "obs": vals,
                                      "latest": vals[-1][1], "prev": vals[-2][1], "date": vals[-1][0], "src": "ecb"}

    def _boe(self):
        url = "https://www.bankofengland.co.uk/boeapps/database/_iadb-fromshowcolumns.asp"
        txt = _get(url, {"csv.x": "yes", "Datefrom": (dt.date.today() - dt.timedelta(days=400)).strftime("%d/%b/%Y"),
                         "Dateto": "now", "SeriesCodes": "IUDBEDR", "CSVF": "TN", "UsingCodes": "Y", "VPD": "Y",
                         "VFD": "N"}, as_json=False)
        rows = [r for r in csv.reader(io.StringIO(txt)) if len(r) >= 2]
        vals = []
        for r in rows[1:]:
            try:
                vals.append((r[0], float(r[1])))
            except ValueError:
                pass
        if vals:
            with self.lock:
                self.boe = (vals[-1][1], vals[-1][0])

    def _world(self):
        out = []
        codes = ";".join(c for c, _ in COUNTRIES)
        data = {}
        for ind, key in (("NY.GDP.MKTP.KD.ZG", "gdp"), ("FP.CPI.TOTL.ZG", "infl")):
            j = _get(f"https://api.worldbank.org/v2/country/{codes}/indicator/{ind}",
                     {"format": "json", "per_page": 400, "mrv": 3})
            for row in (j[1] if len(j) > 1 and j[1] else []):
                c = row["countryiso3code"]
                if row["value"] is None:
                    continue
                d = data.setdefault(c, {})
                if key not in d or int(row["date"]) > d[key + "_year"]:
                    d[key], d[key + "_year"] = float(row["value"]), int(row["date"])
        for c, nm in COUNTRIES:
            if c in data and "gdp" in data[c]:
                out.append(dict(code=c, name=nm, **data[c]))
        with self.lock:
            self.world = out

    def _calendar(self):
        if not self.key:
            return
        today = dt.date.today()
        j = _get(f"{FRED}/releases/dates", {"api_key": self.key, "file_type": "json", "realtime_start": today.isoformat(),
                                             "realtime_end": (today + dt.timedelta(days=21)).isoformat(),
                                             "include_release_dates_with_no_data": "true", "limit": 1000,
                                             "sort_order": "asc"})
        out, seen = [], set()
        for r in j.get("release_dates", []):
            nm = r.get("release_name") or ""
            ours = next((v for k, v in RELEASES.items() if nm.startswith(k)), None)
            if not ours or (ours, r["date"]) in seen:
                continue
            seen.add((ours, r["date"]))
            out.append({"name": ours, "date": r["date"]})
        with self.lock:
            self.calendar = sorted(out, key=lambda x: x["date"])[:12]

    def _silver(self):
        j = _get("https://xaus.com/api/v1/spot")
        p = j.get("silver_usd_oz") or (j.get("silver") or {}).get("usd_oz") if isinstance(j, dict) else None
        if p:
            with self.lock:
                prev = self.silver
                self.silver = {"price": float(p), "ts": time.time(),
                               "open": prev["open"] if prev and prev.get("day") == dt.date.today() else float(p),
                               "day": dt.date.today()}

    # ---------- reading ----------
    def s(self, key):
        return self.series.get(key)

    def yoy(self, key):
        """Year-on-year % change of a monthly index (CPI)."""
        x = self.series.get(key)
        if not x or len(x["obs"]) < 13:
            return None, None
        return (x["obs"][-1][1] / x["obs"][-13][1] - 1) * 100, x["obs"][-1][0]

    def change(self, key, back=1):
        x = self.series.get(key)
        if not x or len(x["obs"]) <= back:
            return None
        a, b = x["obs"][-1][1], x["obs"][-1 - back][1]
        return a - b

    def has(self, scene):
        if scene == "forex":
            return len(self.fx) >= 6
        if scene == "sessions":
            return True
        if scene == "energy":
            return sum(1 for k in ("wti", "brent", "natgas") if k in self.series) >= 2
        if scene == "commod":
            return sum(1 for v in self.series.values() if v["kind"] == "commod") >= 6
        if scene == "rates":
            return sum(1 for k in ("us2y", "us10y", "us30y") if k in self.series) >= 3
        if scene == "economy":
            return sum(1 for k in ("cpi", "unrate", "payems", "gdp") if k in self.series) >= 3
        if scene == "world":
            return len(self.world) >= 6
        if scene == "calendar":
            return len(self.calendar) >= 3
        return False
