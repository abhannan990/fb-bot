"""Short ideas built straight from the data: every number said or shown comes from data.py, so nothing is made up.
Facts only: no advice, no predictions, no "best country to invest" lines.
"""
import datetime as dt
import random

from moneyshorts.data import POPULAR, WB, ILO, say_name, screen_name

WB_CREDIT = "World Bank, World Development Indicators (CC BY 4.0)"
ILO_CREDIT = "ILOSTAT, International Labour Organization (CC BY 4.0)"


def money_say(v):
    """How a narrator says an amount in dollars."""
    if v >= 1_000_000:
        return f"{v / 1e6:.1f} million dollars".replace(".0 ", " ")
    if v >= 10_000:
        return f"{round(v, -2):,.0f} dollars"
    if v >= 1000:
        return f"{round(v, -1):,.0f} dollars"
    if v >= 100:
        return f"{round(v):,.0f} dollars"
    return f"{v:,.0f} dollars"


def money_show(v):
    if v >= 100_000:
        return f"${v / 1000:,.0f}K"
    if v >= 10_000:
        return f"${round(v, -2):,.0f}"
    return f"${round(v):,.0f}"


def _pick(d, key, n, rnd, pool=None, need=None):
    s = d["series"].get(key) or {}
    pool = [c for c in (pool or POPULAR) if c in s and c in d["countries"] and (need is None or need(c))]
    return pool


def _years(items):
    ys = sorted({i["year"] for i in items})
    return str(ys[-1]) if len(ys) == 1 else f"{ys[0]}–{ys[-1]}"


def hundred(d, rnd, cheap=True):
    s = d["series"].get("plr") or {}
    pool = [c for c in POPULAR if c in s and c != "USA"]
    if len(pool) < 12:
        return None
    pool.sort(key=lambda c: s[c][0])
    chosen = pool[:8] if cheap else pool[-8:]
    if cheap:
        chosen = sorted(chosen, key=lambda c: 100 / s[c][0])          # reveal: smallest first, biggest at #1
    else:
        chosen = sorted(chosen, key=lambda c: -100 / s[c][0])         # reveal: least shrinking first, #1 shrinks most
    items = []
    for i, c in enumerate(chosen):
        v = 100 / s[c][0]
        rank = len(chosen) - i
        nm = say_name(d, c)
        if i == 0:
            say = f"Number {rank}: {nm}. Here, 100 dollars buys what {money_say(v)} buys in America."
        elif rank == 1:
            say = f"And number one: {nm}, where 100 dollars buys what {money_say(v)} buys in the US."
        else:
            say = f"Number {rank}: {nm}, {money_say(v)}."
        items.append({"c": c, "name": screen_name(d, c), "value": v, "show": money_show(v), "say": say,
                      "year": s[c][1], "rank": rank})
    if cheap:
        title = "Where $100 Goes Furthest"
        hook = "Change 100 dollars into local money, and in some countries it buys far more than in America."
        top = items[-1]
        cover = (f"$100 IN {top['name'].upper()}", f"= {top['show']} IN THE US")
    else:
        title = "Where $100 Buys the Least"
        hook = "In some countries, 100 dollars buys less than it does in America."
        top = items[-1]
        cover = (f"$100 IN {top['name'].upper()}", f"= ONLY {top['show']}")
    return {
        "kind": "rank", "id": "hundred-" + ("far" if cheap else "least"), "title": title,
        "kicker": "WHAT $100 IS REALLY WORTH", "unit": "US-price value of $100",
        "items": items, "intro": hook,
        "outro": "That's the price level gap, from World Bank data. Follow AH Markets for a money fact every day.",
        "source": f"{WB_CREDIT} · price level ratio, {_years(items)}",
        "note": "What $100 buys there, in US prices",
        "cover": cover, "tags": ["cost of living", "purchasing power", "ppp", "100 dollars", "cheapest countries",
                                 "most expensive countries", "money by country"],
        "explain": "How much $100 buys in each country, compared with what it buys in the United States. "
                   "Based on the World Bank's price level ratio (PPP conversion factor divided by the market "
                   "exchange rate).",
    }


def ranking(d, rnd, key, n=8):
    s = d["series"].get(key) or {}
    pool = [c for c in POPULAR if c in s]
    if len(pool) < n:
        return None
    chosen = rnd.sample(pool, n)
    chosen.sort(key=lambda c: s[c][0])                  # reveal from lowest to highest
    meta = {
        "gni": ("Average Income Per Person", "INCOME PER PERSON · PER YEAR", "a year",
                "Gross national income per person, Atlas method", WB_CREDIT, ["average income", "income by country",
                                                                             "richest countries", "gni per capita"]),
        "salary": ("Average Monthly Salary", "AVERAGE MONTHLY PAY", "a month",
                   "Average monthly earnings of employees, in US dollars", ILO_CREDIT,
                   ["average salary", "salary by country", "monthly salary", "wages around the world"]),
        "minwage": ("Minimum Wage Around the World", "MINIMUM WAGE · PER MONTH", "a month",
                    "Monthly minimum wage, converted to US dollars at the year's average exchange rate", ILO_CREDIT,
                    ["minimum wage", "minimum wage by country", "wages", "salary by country"]),
        "infl": ("Where Prices Rose the Most", "INFLATION · ONE YEAR", "",
                 "Consumer price inflation, annual %", WB_CREDIT, ["inflation", "inflation by country", "prices",
                                                                   "cost of living"]),
    }[key]
    title, kicker, per, note, credit, tags = meta
    if key == "minwage":
        credit = ILO_CREDIT + "; exchange rates: " + WB_CREDIT
    items = []
    for i, c in enumerate(chosen):
        v, y = s[c]
        rank = n - i
        nm = say_name(d, c)
        if key == "infl":
            show = f"{v:.1f}%"
            val = f"{v:.1f} percent".replace(".0 ", " ")
        else:
            show, val = money_show(v), money_say(v)
        if i == 0:
            say = f"Number {rank}: {nm}, at {val}{' ' + per if per else ''}."
        elif rank == 1:
            say = f"And number one: {nm}, with {val}."
        else:
            say = f"{nm}: {val}."
        items.append({"c": c, "name": screen_name(d, c), "value": v, "show": show, "say": say, "year": y,
                      "rank": rank})
    intros = {
        "gni": f"How much does the average person earn in a year? Here are {n} countries, from lowest to highest.",
        "salary": f"What does an average worker earn in a month? {n} countries, in US dollars.",
        "minwage": f"The legal minimum wage, per month, in US dollars. {n} countries.",
        "infl": f"How fast did prices rise in a year? {n} countries, from lowest to highest.",
    }
    top = items[-1]
    title = f"{title}: {top['name']} Is #1"
    return {"kind": "rank", "id": key, "title": title, "kicker": kicker, "unit": note, "items": items,
            "intro": intros[key],
            "outro": "Numbers from official data, not opinions. Follow AH Markets for a money fact every day.",
            "source": f"{credit} · {_years(items)}", "note": note, "tags": tags,
            "cover": (f"{top['name'].upper()}", top["show"] + (" A MONTH" if per == "a month" else "")),
            "explain": note + "."}


def versus(d, rnd, a=None, b=None):
    se = d["series"]
    pool = [c for c in POPULAR if all(c in (se.get(k) or {}) for k in ("gni", "infl"))]
    if a is None:
        a, b = rnd.sample(pool, 2)
    na, nb = say_name(d, a), say_name(d, b)
    rows = []
    def row(key, label, fmt_show, fmt_say):
        s = se.get(key) or {}
        if a in s and b in s:
            rows.append({"label": label, "a": s[a][0], "b": s[b][0], "show_a": fmt_show(s[a][0]),
                         "show_b": fmt_show(s[b][0]), "year": max(s[a][1], s[b][1]),
                         "say": fmt_say(s[a][0], s[b][0])})
    row("gni", "INCOME PER PERSON / YEAR", money_show,
        lambda x, y: f"Income per person: {money_say(x)} in {na}, {money_say(y)} in {nb}.")
    row("salary", "AVERAGE MONTHLY PAY", money_show,
        lambda x, y: f"Average monthly pay: {money_say(x)} against {money_say(y)}.")
    row("minwage", "MINIMUM WAGE / MONTH", money_show,
        lambda x, y: f"Minimum wage: {money_say(x)} against {money_say(y)} a month.")
    row("plr", "WHAT $100 IS WORTH", lambda v: money_show(100 / v),
        lambda x, y: f"And 100 dollars buys what {money_say(100 / x)} buys in America in {na}, "
                     f"and {money_say(100 / y)} in {nb}.")
    row("infl", "INFLATION / YEAR", lambda v: f"{v:.1f}%",
        lambda x, y: f"Prices rose {x:.1f} percent in {na} and {y:.1f} percent in {nb}.")
    an, bn = screen_name(d, a), screen_name(d, b)
    return {"kind": "versus", "id": f"vs-{a}-{b}", "a": a, "b": b, "name_a": an, "name_b": bn,
            "title": f"{an} vs {bn}", "kicker": "MONEY · HEAD TO HEAD", "rows": rows,
            "intro": f"{na.capitalize() if na[0].islower() else na} versus {nb}. How does money compare?",
            "outro": "Official numbers, side by side. Follow AH Markets for a money fact every day.",
            "source": f"{WB_CREDIT}; {ILO_CREDIT}", "cover": (f"{an.upper()} vs {bn.upper()}", "MONEY COMPARED"),
            "tags": [f"{an} vs {bn}", f"{an.lower()} economy", f"{bn.lower()} economy", "country comparison",
                     "salary comparison", "cost of living"],
            "explain": "Income per person, pay, minimum wage, what $100 buys and inflation, from official data."}


ROTATION = ["hundred_far", "salary", "vs", "gni", "hundred_least", "minwage", "vs", "infl"]


def make(d, name, seed):
    rnd = random.Random(seed)
    if name == "hundred_far":
        return hundred(d, rnd, True)
    if name == "hundred_least":
        return hundred(d, rnd, False)
    if name == "vs":
        return versus(d, rnd)
    return ranking(d, rnd, name)


def candidates(d, day=None, n=40):
    """Many different Shorts for today, in rotation order (the uploader skips ones already posted)."""
    day = day or dt.date.today()
    out, seen = [], set()
    for i in range(n):
        name = ROTATION[(day.toordinal() * 4 + i) % len(ROTATION)]
        t = make(d, name, f"{day}-{i}")
        if t and (t.get("items") or t.get("rows")) and t["title"] not in seen:
            seen.add(t["title"])
            out.append(t)
    return out


def todays(d, count=3, day=None):
    """`count` different Shorts for a day, rotating through ROTATION."""
    day = day or dt.date.today()
    k0 = day.toordinal() * count
    out = []
    for i in range(count * 2):
        name = ROTATION[(k0 + i) % len(ROTATION)]
        t = make(d, name, f"{day}-{i}")
        if t and (t.get("items") or t.get("rows")):
            out.append(t)
        if len(out) >= count:
            break
    return out
