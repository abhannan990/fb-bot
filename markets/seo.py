"""Title, description and tags for each 6-hour markets live video. Honest: AI-read, data credits, not advice."""
import time

from markets.look import BRAND, short_price


def title(feed):
    p = feed.px("BTC")
    head = f"Bitcoin Live {short_price(p)}" if p else "Bitcoin Live Price"
    t = f"{head} | Crypto, Gold, Forex & Oil Prices 24/7, Live Charts, Market News"
    return t[:100]


def description(feed):
    day = time.strftime("%d %b %Y", time.gmtime()).lstrip("0")
    return f"""{BRAND}: live Bitcoin, Ethereum, Solana, XRP and top crypto prices, plus gold, around the clock ({day}, times in GMT).

On screen:
- Bitcoin live candle chart (1-minute candles)
- Market heat map of the top 30 coins
- Biggest gainers and losers of the last 24 hours
- Gold vs Bitcoin over 24 hours
- Latest crypto news headlines with a short AI summary
- Coin of the hour, Fear & Greed index, BIG MOVE alerts
- World stock market hours (Sydney, Tokyo, Hong Kong, London, New York): open or closed right now
- Forex: 16 currency pairs (ECB daily reference rates, not live quotes)
- Gold and silver per ounce and per gram, gold/silver ratio
- Oil and gas (WTI, Brent, natural gas, heating oil, US gasoline: latest daily closes)
- Commodities: copper, aluminium, wheat, corn, coffee, cocoa and more (IMF monthly averages)
- US Treasury yields, Fed / ECB / Bank of England rates
- US economy (inflation, jobs, GDP, retail sales), world GDP growth and inflation, economic calendar

The voice is an AI news reader. It reports prices and headlines; it does not give advice.
Nothing on this stream is financial advice. Prices can be delayed or wrong: check before you act.

Data: prices from Coinbase; market data by CoinGecko; Fear & Greed index from alternative.me.
Gold is shown with PAX Gold (PAXG), a token backed by one troy ounce of gold each.
Forex: Euro foreign exchange reference rates from the European Central Bank, via Frankfurter.
US rates, oil, gas, commodities and economic data: FRED, Federal Reserve Bank of St. Louis.
This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis.
FRED terms of use: https://fred.stlouisfed.org/legal/
World economy: World Bank, World Development Indicators (CC BY 4.0). Bank Rate: Bank of England. Silver: xaus.com.
Headlines belong to the sources named on screen.

#bitcoin #crypto #cryptonews #btc #gold #forex #oilprice #livestream"""


def tags():
    return ["bitcoin live", "bitcoin price", "btc live", "crypto live", "crypto news", "bitcoin price live",
            "ethereum price", "solana", "xrp", "crypto market", "gold price", "gold price live", "live crypto prices",
            "crypto heat map", "bitcoin chart", "crypto today", "market news", "24/7 live", "btc usd", "fear and greed index", "forex live", "eur usd", "oil price", "silver price",
            "stock market hours", "economic calendar", "treasury yields"]
