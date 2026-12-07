"""Test: Google Images through a real browser on Actions."""
import re
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True)
    pg = b.new_page(locale="en-US", user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36")
    for q in ["Sikandar Raza ILT20", "Jason Holder ILT20"]:
        pg.goto(f"https://www.google.com/search?q={q.replace(' ', '+')}&udm=2&hl=en", wait_until="domcontentloaded")
        pg.wait_for_timeout(2500)
        html = pg.content()
        print("GOOGLE", q, pg.url[:80], len(html), "captcha" in html.lower() or "/sorry/" in pg.url)
        urls = re.findall(r'\["(https?://[^"]+?)",(\d+),(\d+)\]', html)
        big = [u for u in urls if int(u[1]) >= 600 and "gstatic" not in u[0]]
        print("  found", len(urls), "big", len(big))
        for u in big[:6]:
            print("  G", u)
    b.close()
