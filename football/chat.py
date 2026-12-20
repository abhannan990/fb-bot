"""Reads the live chat of our YouTube live video, so the commentators can answer viewers by name.
Costs YouTube API quota (about 5 units a read), so it reads every FOOTBALL_CHAT_SECS (90) seconds."""
import os
import re
import threading
import time

from bot.util import log

BAD = re.compile(r"(https?://|www\.|\.com|@|fuck|shit|bitch|sex|porn|nigg|cunt|whatsapp|telegram|subscribe to my|sub4sub)",
                 re.I)


def clean(text):
    text = re.sub(r"\s+", " ", re.sub(r"[^\w\s!?.,'’-]", "", text or "")).strip()
    return text if 3 <= len(text) <= 120 and not BAD.search(text) else ""


class LiveChat:
    def __init__(self, broadcast_id):
        self.bid = broadcast_id
        self.chat_id = None
        self.page = None
        self.new = []
        self.recent = []          # everything said lately, for the screen
        self.lock = threading.Lock()
        self.every = float(os.environ.get("FOOTBALL_CHAT_SECS", "90"))

    def start(self):
        if not self.bid or os.environ.get("FOOTBALL_CHAT", "1") == "0":
            return self
        threading.Thread(target=self._run, daemon=True).start()
        return self

    def _run(self):
        from live import ytlive
        try:
            tok = ytlive._token()
            j = ytlive._call("GET", f"liveBroadcasts?part=snippet&id={self.bid}", tok)
            self.chat_id = ((j.get("items") or [{}])[0].get("snippet") or {}).get("liveChatId")
        except Exception as e:
            log(f"chat: {str(e)[:150]}")
            return
        first = True
        while self.chat_id:
            try:
                tok = ytlive._token()
                path = f"liveChat/messages?liveChatId={self.chat_id}&part=snippet,authorDetails&maxResults=200"
                if self.page:
                    path += f"&pageToken={self.page}"
                j = ytlive._call("GET", path, tok)
                self.page = j.get("nextPageToken")
                if not first:
                    got = []
                    for m in j.get("items") or []:
                        txt = clean(((m.get("snippet") or {}).get("textMessageDetails") or {}).get("messageText"))
                        who = clean(((m.get("authorDetails") or {}).get("displayName") or "").lstrip("@"))
                        if txt and who:
                            got.append((who.split()[0][:20], txt))
                    with self.lock:
                        self.new = (self.new + got)[-20:]
                        self.recent = (self.recent + got)[-30:]
                first = False                      # the messages from before we joined are skipped
            except Exception as e:
                log(f"chat read: {str(e)[:150]}")
            time.sleep(self.every)

    def shown(self):
        with self.lock:
            return list(self.recent)

    def take(self, n=2):
        """The newest viewer comments not answered yet."""
        with self.lock:
            out, self.new = self.new[-n:], []
        return out
