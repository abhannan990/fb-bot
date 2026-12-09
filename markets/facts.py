"""Plain facts about each global-markets scene, for the AI news reader (and its built-in fallback lines)."""
import datetime as dt

from markets.macro import session_status
from markets.world import at_date


def _r(x, n=2):
    return None if x is None else round(x, n)


def world_facts(feed, m, name):
    if name == "sessions":
        ss = session_status()
        return {"time_gmt": dt.datetime.now(dt.timezone.utc).strftime("%H:%M"),
                "open": [s["name"].title() for s in ss if s["open"]],
                "closed": [s["name"].title() for s in ss if not s["open"]],
                "next_open": min(({"market": s["name"].title(), "minutes": int(s["secs"] // 60)} for s in ss if not s["open"]),
                                 key=lambda x: x["minutes"], default=None),
                "note": "stock exchange regular hours; crypto trades 24/7"}
    if name == "metals":
        g = feed.px("PAXG")
        sv = (m.silver or {}).get("price") if m else None
        return {"gold_per_oz": _r(g), "gold_per_gram": _r(g / 31.1035 if g else None), "gold_24h_pct": _r(feed.ch24("PAXG")),
                "silver_per_oz": _r(sv), "gold_silver_ratio": _r(g / sv if g and sv else None, 1),
                "note": "gold from the PAX Gold token, silver indicative spot"}
    if not m:
        return {}
    if name == "forex":
        rows = sorted(m.fx.items(), key=lambda kv: -abs(kv[1]["ch"]))
        eu = m.fx.get("EUR/USD")
        return {"type": "ECB daily reference rates, not live quotes", "date": m.fx_date,
                "eur_usd": {"pair": "EUR/USD", "rate": _r(eu["rate"], 4), "day_change_pct": _r(eu["ch"])} if eu else None,
                "pairs": [{"pair": p, "rate": _r(v["rate"], 4), "day_change_pct": _r(v["ch"]),
                           "change_30d_pct": _r(v["ch30"])} for p, v in rows[:6]]}
    if name == "energy":
        out = {"type": "daily closing prices, latest available"}
        for k in ("wti", "brent", "natgas", "heating", "gasoline"):
            s = m.s(k)
            if s:
                out[s["label"]] = {"price": _r(s["latest"]), "unit": s["unit"], "date": s["date"],
                                   "change_pct": _r((s["latest"] / s["prev"] - 1) * 100)}
        return out
    if name == "commod":
        rows = []
        for s in m.series.values():
            if s["kind"] == "commod":
                old = at_date(s["obs"], 365)
                if old:
                    rows.append({"name": s["label"], "price": _r(s["latest"]), "unit": s["unit"], "month": s["date"][:7],
                                 "change_12m_pct": _r((s["latest"] / old - 1) * 100, 1)})
        rows.sort(key=lambda r: -r["change_12m_pct"])
        return {"type": "IMF monthly average prices", "biggest_rises": rows[:3], "biggest_falls": rows[-3:][::-1]}
    if name == "rates":
        out = {}
        for k in ("us3m", "us2y", "us10y", "us30y"):
            s = m.s(k)
            if s:
                out[f"US {s['label']} yield"] = {"pct": s["latest"], "one_month_ago": at_date(s["obs"], 30)}
        if m.s("fed_lo") and m.s("fed_hi"):
            out["Fed target range"] = f"{m.s('fed_lo')['latest']:.2f} to {m.s('fed_hi')['latest']:.2f} percent"
        if m.s("ecb"):
            out["ECB deposit rate"] = m.s("ecb")["latest"]
        if m.boe:
            out["Bank of England Bank Rate"] = m.boe[0]
        if m.s("us2y") and m.s("us10y"):
            out["10y_minus_2y_points"] = _r(m.s("us10y")["latest"] - m.s("us2y")["latest"])
        return out
    if name == "economy":
        out = {}
        cpi, d = m.yoy("cpi")
        if cpi is not None:
            out["CPI inflation y/y"] = {"pct": _r(cpi, 1), "month": d[:7]}
        core, d = m.yoy("core")
        if core is not None:
            out["core CPI y/y"] = {"pct": _r(core, 1), "month": d[:7]}
        for k, lab in (("unrate", "unemployment rate pct"), ("gdp", "GDP growth annualised pct")):
            s = m.s(k)
            if s:
                out[lab] = {"value": s["latest"], "period": s["date"][:7]}
        p = m.s("payems")
        if p:
            out["jobs added (thousands)"] = {"value": _r(p["latest"] - p["prev"], 0), "month": p["date"][:7]}
        return out
    if name == "world":
        return {"source": "World Bank, latest full year", "countries": [
            {"country": r["name"], "gdp_growth_pct": _r(r.get("gdp"), 1), "inflation_pct": _r(r.get("infl"), 1),
             "year": r.get("gdp_year")} for r in sorted(m.world, key=lambda r: -r.get("gdp", 0))[:6]]}
    if name == "calendar":
        today = dt.date.today()
        return {"today": today.isoformat(), "upcoming": [
            {"release": c["name"], "date": c["date"], "days_away": (dt.date.fromisoformat(c["date"]) - today).days}
            for c in m.calendar if c["date"] >= today.isoformat()][:5]}
    return {}
