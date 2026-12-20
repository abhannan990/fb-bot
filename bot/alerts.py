"""Sends you a Telegram message when something goes wrong (optional).
GitHub also emails you automatically when a run fails."""
import os

import requests

from .util import log


def alert(text):
    log(f"ALERT: {text}")
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return
    try:
        requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      data={"chat_id": chat, "text": f"⚠️ Facebook bot: {text}"[:4000]}, timeout=20)
    except Exception as e:
        log(f"Telegram alert failed: {e}")
