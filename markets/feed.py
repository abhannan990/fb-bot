"""Free market data for the markets live stream. No paid keys.

- Coinbase Exchange public websocket ("ticker" channel): every trade price for the coins Coinbase lists.
- Coinbase public REST: 1-minute and 5-minute candles (BTC chart, Gold vs Bitcoin).
- CoinGecko (Demo key in COINGECKO_KEY, or keyless): top coins, market cap, 1h/24h/7d change, 7-day sparkline.
  Must be credited on screen ("Data by CoinGecko").
- Gold: PAX Gold (PAXG), a token backed by one troy ounce of gold each, trading 24/7. Shown as "Gold (PAXG)".
- alternative.me: the Crypto Fear & Greed index.
- News: RSS headlines (headline + source only; our own short summary is written by the AI).

Binance.com is not used: it refuses US servers, and GitHub's runners are in the US.
"""
import json
import os
import threading
import time
from collections import deque

import requests

from bot.util import log

CB = "https://api.exchange.coinbase.com"
CG = "https://api.coingecko.com/api/v3"
UA = {"User-Agent": "markets-stream/1.0"}
STABLE = {"usdt", "usdc", "usde", "dai", "fdusd", "usds", "pyusd", "tusd", "usd1", "busd", "usdd", "frax", "rlusd",
          "bsc-usd", "usdt0", "susde", "buidl", "usdtb", "usdf", "usdg", "eurc", "gho", "lusd", "crvusd", "usdy",
          "usyc", "ousg", "syrupusdc", "usd0", "usdx", "bfusd", "usdai", "susds", "sfrxusd", "ustb"}
SKIP_IDS = {"pax-gold", "tether-gold", "wrapped-bitcoin", "staked-ether", "wrapped-steth", "weth", "wrapped-eeth",
            "coinbase-wrapped-btc", "binance-bridged-usdt-bnb-smart-chain", "lido-staked-ether", "wrapped-beacon-eth",
            "jito-staked-sol", "rocket-pool-eth", "mantle-staked-ether", "kelp-dao-restaked-eth", "solv-btc",
            "renzo-restaked-eth", "ether-fi-staked-eth", "bitcoin-avalanche-bridged-btc-b", "lombard-staked-btc",
            "figure-heloc", "whitebit", "binance-staked-sol", "bridged-usdc-polygon-pos-bridge"}
NEWS_FEEDS = [
    ("CoinDesk", "https://www.coindesk.com/arc/outboundfeeds/rss/"),
    ("Cointelegraph", "https://cointelegraph.com/rss"),
    ("Decrypt", "https://decrypt.co/feed"),
    ("The Block", "https://www.theblock.co/rss.xml"),
    ("Bitcoin Magazine", "https://bitcoinmagazine.com/.rss/full/"),
    # central banks' own press releases (official sources)
    ("Federal Reserve", "https://www.federalreserve.gov/feeds/press_monetary.xml"),
    ("ECB", "https://www.ecb.europa.eu/rss/press.html"),
    ("Bank of England", "https://www.bankofengland.co.uk/rss/news"),
]


def _get(url, params=None, headers=None, timeout=15):
    h = dict(UA)
    h.update(headers or {})
    r = requests.get(url, params=params, headers=h, timeout=timeout)
    r.raise_for_status()
    return r.json()


def candles(product, granularity=60, hours=None):
    """Coinbase candles, oldest first: [(t, open, high, low, close, volume)]. Up to 300 per call."""
    params = {"granularity": granularity}
    if hours:
        end = int(time.time())
        params.update(start=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(end - hours * 3600)),
                      end=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(end)))
    rows = _get(f"{CB}/products/{product}/candles", params)
    return [(r[0], r[3], r[2], r[1], r[4], r[5]) for r in sorted(rows, key=lambda r: r[0])]


def kraken_candles(pair="PAXGUSD", minutes=5):
    """Kraken public OHLC, oldest first, same shape as candles()."""
    j = _get("https://api.kraken.com/0/public/OHLC", {"pair": pair, "interval": minutes})
    rows = next(v for k, v in j["result"].items() if k != "last")
    return [(int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4]), float(r[6])) for r in rows][-288:]


def stats(product):
    """24h open/high/low/last for one Coinbase product."""
    j = _get(f"{CB}/products/{product}/stats")
    return {k: float(j[k]) for k in ("open", "high", "low", "last") if j.get(k) not in (None, "")}


def coins(n=60):
    """Top coins by market cap (stablecoins, gold tokens and wrapped copies left out)."""
    key = os.environ.get("COINGECKO_KEY")
    hdr = {"x-cg-demo-api-key": key} if key else {}
    params = {"vs_currency": "usd", "order": "market_cap_desc", "per_page": 100, "page": 1,
              "sparkline": "true", "price_change_percentage": "1h,24h,7d"}
    for i in range(4):                     # keyless calls share a small limit per IP: wait and retry
        try:
            rows = _get(f"{CG}/coins/markets", params, hdr, 20)
            break
        except requests.HTTPError as e:
            if e.response is None or e.response.status_code != 429 or i == 3:
                raise
            time.sleep(15 * (i + 1))
    out = []
    for r in rows:
        if (r.get("symbol") or "").lower() in STABLE or r.get("id") in SKIP_IDS or not r.get("current_price"):
            continue
        out.append({
            "id": r["id"], "sym": r["symbol"].upper(), "name": r["name"], "price": float(r["current_price"]),
            "cap": float(r.get("market_cap") or 0), "vol": float(r.get("total_volume") or 0),
            "ch1h": r.get("price_change_percentage_1h_in_currency"),
            "ch24": r.get("price_change_percentage_24h_in_currency", r.get("price_change_percentage_24h")),
            "ch7d": r.get("price_change_percentage_7d_in_currency"),
            "high24": r.get("high_24h"), "low24": r.get("low_24h"), "rank": r.get("market_cap_rank"),
            "spark": [float(x) for x in ((r.get("sparkline_in_7d") or {}).get("price") or []) if x],
            "image": r.get("image"),
        })
        if len(out) >= n:
            break
    return out


def fear_greed():
    j = _get("https://api.alternative.me/fng/", {"limit": 1})
    d = j["data"][0]
    return int(d["value"]), d["value_classification"]


def news(limit=24):
    """Latest headlines, newest first: [{title, source, ts, link}]."""
    import calendar
    import feedparser
    out, seen = [], set()
    for src, url in NEWS_FEEDS:
        try:
            r = requests.get(url, headers=UA, timeout=15)
            f = feedparser.parse(r.content)
        except Exception as e:
            log(f"news {src}: {e}")
            continue
        for e in f.entries[:12]:
            t = " ".join((e.get("title") or "").split())
            k = t.lower()[:60]
            if not t or k in seen:
                continue
            seen.add(k)
            st = e.get("published_parsed") or e.get("updated_parsed")
            ts = calendar.timegm(st) if st else time.time()
            out.append({"title": t, "source": src, "ts": ts, "link": e.get("link") or ""})
    out.sort(key=lambda x: -x["ts"])
    return out[:limit]


class Feed:
    """Everything on screen, kept fresh in background threads. Read it from the render loop at any time."""

    def __init__(self):
        self.lock = threading.RLock()   # re-entrant: the screen holds it while calling move()
        self.coins = []                   # CoinGecko rows
        self.price = {}                   # SYM -> latest price (websocket beats CoinGecko)
        self.open24 = {}                  # SYM -> price 24h ago (for live % change)
        self.ticks = {}                   # SYM -> deque[(ts, price)] (last 70 minutes)
        self.tick_at = {}                 # SYM -> time of the last price change (for the flash)
        self.tick_dir = {}                # SYM -> +1 / -1
        self.btc_1m = []                  # candles
        self.btc_5m = []
        self.gold_5m = []
        self.fng = None
        self.headlines = []
        self.products = set()
        self.ws_ok = False
        self.stop = threading.Event()

    # ---- loading ----
    def load(self):
        """First full load (blocking): enough to draw every scene."""
        try:
            self.products = {p["id"] for p in _get(f"{CB}/products") if p.get("quote_currency") == "USD"
                             and p.get("status") == "online"}
        except Exception as e:
            log(f"coinbase products: {e}")
        self._coins()
        self._charts()
        try:
            self.fng = fear_greed()
        except Exception as e:
            log(f"fear & greed: {e}")
        try:
            self.headlines = news()
        except Exception as e:
            log(f"news: {e}")
        log(f"markets: {len(self.coins)} coins, {len(self.btc_1m)} BTC candles, {len(self.gold_5m)} gold candles, "
            f"{len(self.headlines)} headlines, fear&greed {self.fng}")

    def _coins(self):
        try:
            cs = coins()
        except Exception as e:
            log(f"coingecko: {e}")
            return
        with self.lock:
            self.coins = cs
            for c in cs:
                if c["sym"] not in self.ws_syms():
                    self._set(c["sym"], c["price"], time.time(), quiet=True)
                if c.get("ch24") is not None and c["sym"] not in self.open24:
                    self.open24[c["sym"]] = c["price"] / (1 + c["ch24"] / 100)

    def _charts(self):
        for attr, prod, g, hrs in (("btc_1m", "BTC-USD", 60, None), ("btc_5m", "BTC-USD", 300, 24),
                                   ("gold_5m", "PAXG-USD", 300, 24)):
            try:
                setattr(self, attr, candles(prod, g, hrs))
            except Exception as e:
                log(f"candles {prod}: {e}")
                if prod == "PAXG-USD":
                    try:
                        self.gold_5m = kraken_candles()
                    except Exception as e2:
                        log(f"kraken gold: {e2}")
        for sym in ("BTC", "PAXG"):
            try:
                s = stats(f"{sym}-USD")
                with self.lock:
                    self.open24[sym] = s["open"]
                    self._set(sym, s["last"], time.time(), quiet=True)
            except Exception as e:
                log(f"stats {sym}: {e}")
                if sym == "PAXG" and self.gold_5m:
                    with self.lock:
                        self.open24.setdefault("PAXG", self.gold_5m[0][1])
                        self._set("PAXG", self.gold_5m[-1][4], time.time(), quiet=True)

    def ws_syms(self):
        return {p.split("-")[0] for p in self.products}

    # ---- live ----
    def start(self):
        threading.Thread(target=self._ws, daemon=True).start()
        threading.Thread(target=self._slow, daemon=True).start()

    def _slow(self):
        k = 0
        while not self.stop.wait(30):
            k += 1
            if k % 2 == 0:
                self._coins()                 # CoinGecko: every minute (well under the free limit)
            try:
                c = candles("BTC-USD", 60)
                with self.lock:
                    self.btc_1m = c
            except Exception as e:
                log(f"candles: {e}")
            if k % 10 == 0:
                self._charts()
            if k % 20 == 0:
                try:
                    self.fng = fear_greed()
                except Exception:
                    pass
            if k % 8 == 0:
                try:
                    h = news()
                    if h:
                        self.headlines = h
                except Exception:
                    pass

    def _ws(self):
        import websocket
        while not self.stop.is_set():
            ids = [f"{c['sym']}-USD" for c in self.coins[:40] if f"{c['sym']}-USD" in self.products]
            ids += [p for p in ("BTC-USD", "PAXG-USD") if p not in ids]
            try:
                ws = websocket.create_connection("wss://ws-feed.exchange.coinbase.com", timeout=20)
                ws.send(json.dumps({"type": "subscribe", "product_ids": ids, "channels": ["ticker"]}))
                self.ws_ok = True
                log(f"websocket: {len(ids)} coins live")
                while not self.stop.is_set():
                    m = json.loads(ws.recv())
                    if m.get("type") != "ticker" or "price" not in m:
                        continue
                    sym = m["product_id"].split("-")[0]
                    with self.lock:
                        self._set(sym, float(m["price"]), time.time())
                        if m.get("open_24h"):
                            self.open24[sym] = float(m["open_24h"])
            except Exception as e:
                self.ws_ok = False
                log(f"websocket: {str(e)[:120]}, reconnecting")
                time.sleep(5)

    def _set(self, sym, p, ts, quiet=False):
        old = self.price.get(sym)
        self.price[sym] = p
        d = self.ticks.setdefault(sym, deque())
        if not d or ts - d[-1][0] >= 1 or p != d[-1][1]:
            d.append((ts, p))
        while d and ts - d[0][0] > 4200:
            d.popleft()
        if old is not None and p != old and not quiet:
            self.tick_at[sym] = ts
            self.tick_dir[sym] = 1 if p > old else -1

    # ---- reading ----
    def px(self, sym):
        return self.price.get(sym)

    def ch24(self, sym):
        p, o = self.price.get(sym), self.open24.get(sym)
        if p and o:
            return (p / o - 1) * 100
        c = next((c for c in self.coins if c["sym"] == sym), None)
        return c.get("ch24") if c else None

    def move(self, sym, secs):
        """% change over the last `secs` seconds from live ticks (None if we have not watched that long)."""
        with self.lock:                  # the websocket thread adds ticks while we read
            d = list(self.ticks.get(sym) or ())
        if not d or d[-1][0] - d[0][0] < secs * 0.9:
            return None
        now = d[-1][0]
        base = next((p for t, p in d if t >= now - secs), None)
        return (d[-1][1] / base - 1) * 100 if base else None
