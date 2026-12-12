"""Live numbers from our own YouTube video for the screen: subscribers, likes, and a viewer poll answered in chat.

One per stream process (module-level LIVE). Costs YouTube API quota, so it reads slowly:
  stats (video + channel, 2 units) every LIVE_STATS_SECS (120 s), chat (about 5 units) every LIVE_POLL_SECS (120 s).
LIVE_CHAT=0 turns the chat reading off. Comments are filtered (links, abuse) before they reach the screen.
"""
import os
import re
import threading
import time

from bot.util import log

LIVE = None          # the running Stats, read by the renderer


BAD = re.compile(r"(https?://|www\.|\.com|@\w+\.|fuck|shit|bitch|sex|porn|nigg|cunt|whatsapp|telegram|"
                 r"subscribe to my|sub4sub|madarchod|behenchod|bhenchod|chutiya|gandu|randi)", re.I)


def _clean(text):
    text = re.sub(r"\s+", " ", re.sub(r"[^\w\s!?.,'’@-]", "", text or "")).strip()
    return text if 2 <= len(text) <= 140 and not BAD.search(text) else ""


class Stats:
    def __init__(self, broadcast_id):
        self.bid = broadcast_id
        self.subs = None
        self.likes = None
        self.views = None
        self.chat_id = None
        self.page = None
        self.q = None                     # (key, question, [options]) set by the renderer
        self.votes = {}
        self.voted = {}                   # author -> option (one vote each, latest wins)
        self.lock = threading.Lock()
        self.comments = []                # [(name, text)] newest last: real viewer comments for the screen
        # chat prediction league: every over viewers call FOUR / SIX / OUT; right calls score a point
        self.names = {}                   # author id -> display name
        self.points = {}                  # author id -> points this stream
        self.shout = []                   # lists of winner names the commentators read out (taken by the voice)
        self.last_win = ([], None, 0.0)   # (names, outcome text, time) for the screen
        self.game_over = None             # over number the open prediction is for

    def start(self):
        global LIVE
        LIVE = self
        if self.bid:
            threading.Thread(target=self._stats_loop, daemon=True).start()
            if os.environ.get("LIVE_CHAT", "1") != "0":
                threading.Thread(target=self._chat_loop, daemon=True).start()
        return self

    # ---------- subscribers / likes ----------
    def _stats_loop(self):
        from live import ytlive
        every = float(os.environ.get("LIVE_STATS_SECS", "120"))
        while True:
            try:
                tok = ytlive._token()
                v = ytlive._call("GET", f"videos?part=statistics,snippet&id={self.bid}", tok).get("items") or []
                if v:
                    st = v[0].get("statistics") or {}
                    self.likes = int(st.get("likeCount") or 0)
                    self.views = int(st.get("viewCount") or 0)
                    ch = (v[0].get("snippet") or {}).get("channelId")
                    if ch:
                        c = ytlive._call("GET", f"channels?part=statistics&id={ch}", tok).get("items") or []
                        if c and not (c[0].get("statistics") or {}).get("hiddenSubscriberCount"):
                            self.subs = int((c[0].get("statistics") or {}).get("subscriberCount") or 0)
            except Exception as e:
                log(f"ytstats: {str(e)[:150]}")
            time.sleep(every)

    # ---------- poll in chat ----------
    def ask(self, key, question, options):
        """The renderer sets the current question; a new key starts a new count."""
        with self.lock:
            if self.q and self.q[0] == key:
                return
            self.q = (key, question, list(options))
            self.votes = {o: 0 for o in options}
            self.voted = {}

    # ---------- prediction league ----------
    OPTS = ["FOUR", "SIX", "OUT"]

    def game_tick(self, view):
        """Called by the renderer with every new score: settles the finished over and opens the next one."""
        try:
            n, balls = view.get("this_over") or (None, [])
            if n is None:
                return
            if self.game_over is None:
                self.game_over = n
                self.ask(f"over{n}", f"OVER {n + 1}", self.OPTS)
                return
            if n == self.game_over:
                return
            pn, pballs = view.get("last_over") or (None, [])
            if pn == self.game_over:
                self.settle(pballs)
            self.game_over = n
            self.ask(f"over{n}", f"OVER {n + 1}", self.OPTS)
        except Exception as e:
            log(f"prediction game: {str(e)[:120]}")

    def settle(self, balls):
        hit = set()
        for b in balls or []:
            b = str(b).upper()
            if "W" in b and "WD" not in b:
                hit.add("OUT")
            if b.startswith("6") or b == "6":
                hit.add("SIX")
            if b.startswith("4") or b == "4":
                hit.add("FOUR")
        with self.lock:
            won = [w for w, pick in self.voted.items() if pick in hit]
            for w in won:
                self.points[w] = self.points.get(w, 0) + 1
            names = [self.names.get(w, "") for w in won]
            names = [x for x in names if x]
        what = " + ".join(o for o in self.OPTS if o in hit) or "NO BOUNDARY, NO WICKET"
        self.last_win = (names, what, time.time())
        if names:
            self.shout.append(names[:4])
        return names

    def board(self, n=3):
        with self.lock:
            top = sorted(self.points.items(), key=lambda kv: -kv[1])[:n]
            return [(self.names.get(w, "?"), p) for w, p in top]

    def take_shout(self):
        with self.lock:
            return self.shout.pop(0) if self.shout else None

    def recent(self, n=6):
        with self.lock:
            return list(self.comments[-n:])

    def result(self):
        with self.lock:
            if not self.q:
                return None
            return self.q[1], self.q[2], dict(self.votes)

    def _vote(self, who, text):
        if not self.q:
            return
        t = " " + re.sub(r"[^a-z0-9 ]", " ", text.lower()) + " "
        alias = {"four": (" four ", " 4 ", " chauka ", " boundary "), "six": (" six ", " 6 ", " chakka ", " chhakka "),
                 "out": (" out ", " wicket ", " wkt ", " w ")}
        opts = self.q[2]
        pick = None
        for o in opts:
            ol = o.lower()
            words = {"yes": (" yes ", " y ", " haan ", " han ", " ha ", " ji ", " yess ", " yup "),
                     "no": (" no ", " nahi ", " nhi ", " nope ", " n ", " na "), **alias}.get(ol, (f" {ol} ",))
            if any(w in t for w in words):
                if pick is not None:
                    return                      # names both: not counted
                pick = o
        if pick is None:
            return
        with self.lock:
            old = self.voted.get(who)
            if old == pick:
                return
            if old:
                self.votes[old] -= 1
            self.voted[who] = pick
            self.votes[pick] += 1

    def _chat_loop(self):
        from live import ytlive
        every = float(os.environ.get("LIVE_CHAT_SECS", "90"))
        try:
            tok = ytlive._token()
            j = ytlive._call("GET", f"liveBroadcasts?part=snippet&id={self.bid}", tok)
            self.chat_id = ((j.get("items") or [{}])[0].get("snippet") or {}).get("liveChatId")
        except Exception as e:
            log(f"poll chat: {str(e)[:150]}")
            return
        while self.chat_id:
            try:
                tok = ytlive._token()
                path = f"liveChat/messages?liveChatId={self.chat_id}&part=snippet,authorDetails&maxResults=2000"
                if self.page:
                    path += f"&pageToken={self.page}"
                j = ytlive._call("GET", path, tok)
                self.page = j.get("nextPageToken")
                for m in j.get("items") or []:
                    txt = ((m.get("snippet") or {}).get("textMessageDetails") or {}).get("messageText") or ""
                    who = (m.get("authorDetails") or {}).get("channelId") or ""
                    if txt and who:
                        self._vote(who, txt)
                    name = (m.get("authorDetails") or {}).get("displayName") or ""
                    if who and _clean(name):
                        self.names[who] = _clean(name).lstrip("@")[:22]
                    c = _clean(txt)
                    if c and _clean(name):
                        with self.lock:
                            self.comments = (self.comments + [(_clean(name).lstrip("@")[:22], c)])[-12:]
            except Exception as e:
                log(f"poll read: {str(e)[:150]}")
            time.sleep(every)


DEMO_NAMES = ["Rahul", "Ayesha", "Sameer K", "Priya", "Hamza", "Vikram", "Zainab", "Arjun", "Fatima", "Rohan"]
DEMO_EN = ["what a shot!", "SIX coming this over", "great bowling", "OUT next ball, watch", "FOUR for sure",
           "come on!!", "so tight now", "big over this", "4 please", "need a wicket"]
DEMO_LINES = ["kya shot tha yaar", "SIX aayega is over", "bowler ne kamaal kar diya", "OUT hoga dekhna",
              "FOUR pakka", "come on!!", "match full tight hai", "ye over important hai", "4 lagega", "wicket chahiye"]


def demo():
    """Sample videos only (LIVE_DEMO_CHAT=1): example names voting and chatting, so the screen can be judged."""
    st = Stats(None).start()

    def run():
        rnd = __import__("random").Random(7)
        while True:
            time.sleep(rnd.uniform(1.5, 4))
            i = rnd.randrange(len(DEMO_NAMES))
            who, name = f"demo{i}", DEMO_NAMES[i]
            lines = DEMO_LINES if os.environ.get("LIVE_LANG", "en").lower() in ("hi", "ur") else DEMO_EN
            txt = rnd.choice(lines + ["FOUR", "SIX", "OUT"])
            st.names[who] = name
            st._vote(who, txt)
            with st.lock:
                st.comments = (st.comments + [(name, txt)])[-12:]
    threading.Thread(target=run, daemon=True).start()
    return st
