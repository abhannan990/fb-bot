"""Title, description and tags for each 6-hour markets live video. Honest: AI-read, data credits, not advice."""
import time

from markets.look import BRAND, short_price


def title(feed):
    p = feed.px("BTC")
    head = f"Bitcoin Live {short_price(p)}" if p else "Bitcoin Live Price"
    t = f"{head} | Crypto & Gold Prices 24/7, Live Charts, Market News"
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

The voice is an AI news reader. It reports prices and headlines; it does not give advice.
Nothing on this stream is financial advice. Prices can be delayed or wrong: check before you act.

Data: prices from Coinbase; market data by CoinGecko; Fear & Greed index from alternative.me.
Gold is shown with PAX Gold (PAXG), a token backed by one troy ounce of gold each.
Headlines belong to the sources named on screen.

#bitcoin #crypto #cryptonews #btc #gold #livestream"""


def tags():
    return ["bitcoin live", "bitcoin price", "btc live", "crypto live", "crypto news", "bitcoin price live",
            "ethereum price", "solana", "xrp", "crypto market", "gold price", "gold price live", "live crypto prices",
            "crypto heat map", "bitcoin chart", "crypto today", "market news", "24/7 live", "btc usd", "fear and greed index"]
