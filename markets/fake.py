"""Made-up market data for building the screen offline (python -m markets.stream --fake). Never streamed:
the stream refuses --fake together with YouTube."""
import math
import random
import time

from markets.feed import Feed

COINS = [("BTC", "Bitcoin", 91250), ("ETH", "Ethereum", 3120), ("XRP", "XRP", 2.08), ("BNB", "BNB", 885),
         ("SOL", "Solana", 136.4), ("TRX", "TRON", 0.281), ("DOGE", "Dogecoin", 0.142), ("ADA", "Cardano", 0.418),
         ("HYPE", "Hyperliquid", 31.2), ("LINK", "Chainlink", 13.9), ("BCH", "Bitcoin Cash", 571), ("XLM", "Stellar", 0.244),
         ("SUI", "Sui", 1.62), ("AVAX", "Avalanche", 13.6), ("LTC", "Litecoin", 82.1), ("HBAR", "Hedera", 0.137),
         ("TON", "Toncoin", 1.61), ("SHIB", "Shiba Inu", 0.0000083), ("DOT", "Polkadot", 2.15), ("UNI", "Uniswap", 5.42),
         ("XMR", "Monero", 382), ("AAVE", "Aave", 186), ("PEPE", "Pepe", 0.0000044), ("NEAR", "NEAR Protocol", 1.78),
         ("ETC", "Ethereum Classic", 13.1), ("APT", "Aptos", 1.71), ("ICP", "Internet Computer", 3.42), ("ONDO", "Ondo", 0.47),
         ("POL", "Polygon", 0.121), ("ARB", "Arbitrum", 0.208), ("ATOM", "Cosmos", 2.31), ("RENDER", "Render", 1.64),
         ("ALGO", "Algorand", 0.134), ("FIL", "Filecoin", 1.43), ("OP", "Optimism", 0.311), ("INJ", "Injective", 5.62)]


class FakeFeed(Feed):
    def load(self):
        rnd = random.Random(4)
        caps = [1.82e12, 3.76e11, 1.25e11, 1.22e11, 7.6e10, 2.66e10, 2.15e10, 1.53e10, 1.05e10, 9.6e9, 1.14e10, 7.8e9,
                5.9e9, 5.8e9, 6.2e9, 5.8e9, 3.9e9, 4.9e9, 3.4e9, 3.3e9, 7.0e9, 2.8e9, 1.85e9, 2.2e9, 2.0e9, 1.3e9, 1.8e9,
                1.5e9, 1.3e9, 1.1e9, 1.1e9, 0.85e9, 1.1e9, 0.95e9, 0.6e9, 0.55e9]
        now = time.time()
        for i, (s, n, p) in enumerate(COINS):
            ch24 = rnd.gauss(-0.5, 4.5)
            spark = [p * (1 + 0.05 * math.sin(k / 14 + i) + rnd.gauss(0, 0.006)) for k in range(168)]
            spark[-1] = p
            self.coins.append({"id": n.lower(), "sym": s, "name": n, "price": p, "cap": caps[i], "vol": caps[i] * 0.04,
                               "ch1h": rnd.gauss(0, 1.2), "ch24": ch24, "ch7d": rnd.gauss(0, 8), "high24": p * 1.03,
                               "low24": p * 0.96, "rank": i + 1, "spark": spark, "image": None})
            self.price[s] = p
            self.open24[s] = p / (1 + ch24 / 100)
        self.coins[12]["ch1h"] = 6.8
        self.price["PAXG"] = 4215.0
        self.open24["PAXG"] = 4198.0
        self.products = {f"{s}-USD" for s, _, _ in COINS[:20]} | {"PAXG-USD"}
        p = 89900.0
        for k in range(300):
            o = p
            p *= 1 + rnd.gauss(0.00005, 0.0012)
            self.btc_1m.append((now - (300 - k) * 60, o, max(o, p) * 1.0006, min(o, p) * 0.9994, p, 12))
        p, g = 90800.0, 4198.0
        for k in range(288):
            o, og = p, g
            p *= 1 + rnd.gauss(0.0, 0.0025)
            g *= 1 + rnd.gauss(0.00002, 0.0006)
            self.btc_5m.append((now - (288 - k) * 300, o, p, p, p, 1))
            self.gold_5m.append((now - (288 - k) * 300, og, g, g, g, 1))
        self.price["BTC"] = self.btc_1m[-1][4]
        self.fng = (38, "Fear")
        self.headlines = [
            {"title": "Bitcoin holds above $90,000 as traders weigh Fed rate path ahead of December meeting",
             "source": "CoinDesk", "ts": now - 600, "link": ""},
            {"title": "Ether ETFs see third straight day of inflows, led by BlackRock fund", "source": "The Block",
             "ts": now - 1500, "link": ""},
            {"title": "Solana network upgrade goes live, promising faster block times", "source": "Decrypt",
             "ts": now - 2400, "link": ""},
        ]

    def start(self):
        import threading
        threading.Thread(target=self._walk, daemon=True).start()

    def _walk(self):
        rnd = random.Random(9)
        while not self.stop.wait(0.35):
            with self.lock:
                for s in rnd.sample(list(self.price), 4):
                    self._set(s, self.price[s] * (1 + rnd.gauss(0, 0.0007)), time.time())


class FakeMacro:
    """Made-up global data with the same shape as markets.macro.Macro (offline screen tests only)."""

    def __new__(cls):
        import datetime as dt
        from markets.macro import Macro, PAIRS, SERIES, COUNTRIES
        m = Macro.__new__(Macro)
        Macro.__init__(m)
        m.load = lambda: None
        m.start = lambda: None
        rnd = random.Random(7)
        base = {"EUR/USD": 1.164, "GBP/USD": 1.331, "USD/JPY": 155.4, "USD/CHF": 0.806, "USD/CAD": 1.383, "AUD/USD": 0.662,
                "NZD/USD": 0.578, "EUR/GBP": 0.874, "EUR/JPY": 180.9, "GBP/JPY": 206.8, "USD/CNY": 7.07, "USD/INR": 89.9,
                "USD/MXN": 18.2, "USD/TRY": 42.5, "USD/SGD": 1.297, "USD/KRW": 1468.0}
        for a, b in PAIRS:
            p = f"{a}/{b}"
            hist = [base[p] * (1 + 0.01 * math.sin(i / 5) + rnd.gauss(0, 0.002)) for i in range(31)]
            m.fx[p] = {"rate": hist[-1], "prev": hist[-2], "ch": (hist[-1] / hist[-2] - 1) * 100,
                       "ch30": (hist[-1] / hist[0] - 1) * 100, "hist": hist, "date": "2026-12-08"}
        m.fx_date = "2026-12-08"
        today = dt.date.today()
        vals = {"us3m": 3.62, "us2y": 3.52, "us5y": 3.66, "us10y": 4.12, "us30y": 4.76, "fed_hi": 3.75, "fed_lo": 3.5,
                "ecb": 2.0, "wti": 58.9, "brent": 62.6, "natgas": 4.6, "heating": 2.31, "gasoline": 2.98, "cpi": 324.4,
                "core": 330.5, "unrate": 4.4, "payems": 159500, "gdp": 3.8, "retail": 732000, "pce": 127.6,
                "copper": 10900, "alu": 2790, "nickel": 14800, "zinc": 3080, "wheat": 232, "corn": 198, "soy": 405,
                "coffee": 382, "sugar": 15.2, "cocoa": 5600, "cotton": 64.1}
        for k, (sid, label, unit, kind) in SERIES.items():
            daily = kind in ("yield", "energy", "rate")
            n = 500 if daily else 30
            step = 1 if daily else 30
            v = vals[k]
            obs = []
            for i in range(n):
                day = (today - dt.timedelta(days=(n - i) * step)).isoformat()
                if k in ("cpi", "core", "pce", "payems", "retail"):
                    x = v * (1 - 0.0025 * (n - 1 - i))
                elif kind == "rate":
                    x = v + (0.75 if i < n - 90 else 0)
                else:
                    x = v * (1 + 0.15 * math.sin(i / (40 if daily else 6) + len(k)) * (n - i) / n + rnd.gauss(0, 0.004))
                obs.append((day, x))
            obs[-1] = (obs[-1][0], v)
            m.series[k] = {"sid": sid, "label": label, "unit": unit, "kind": kind, "obs": obs, "latest": v,
                           "prev": obs[-2][1], "date": obs[-1][0]}
        m.boe = (4.0, "08 Dec 2026")
        m.silver = {"price": 58.4, "open": 57.9, "ts": time.time(), "day": today}
        for i, (c, nm) in enumerate(COUNTRIES):
            m.world.append({"code": c, "name": nm, "gdp": rnd.uniform(-0.5, 7), "gdp_year": 2024,
                            "infl": rnd.uniform(0.5, 9), "infl_year": 2024})
        names = ["US CPI (inflation)", "US jobless claims", "US retail sales", "Fed rate decision (FOMC)", "US PPI",
                 "US jobs report (payrolls)", "US GDP", "US PCE inflation"]
        m.calendar = [{"name": n, "date": (today + dt.timedelta(days=i * 2)).isoformat()} for i, n in enumerate(names)]
        return m
