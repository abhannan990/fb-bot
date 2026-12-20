"""YouTube goes live by itself: a new live video for every match, with its own title, made through the YouTube API.

No stream key to copy. It uses the same 3 secrets as the Shorts upload (guides/6-youtube.md):
YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN. The refresh token must be made with the scope
https://www.googleapis.com/auth/youtube (the upload-only scope cannot make live videos).
If anything here fails, the stream falls back to the YOUTUBE_STREAM_KEY secret (when it is set).

YT_LIVE=0 turns this off. YT_LIVE_PRIVACY = public (default) / unlisted / private.
"""
import datetime as dt
import os

import requests

from bot.util import log

API = "https://www.googleapis.com/youtube/v3"
KEYS = ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")


def enabled():
    return os.environ.get("YT_LIVE", "1") != "0" and all(os.environ.get(k) for k in KEYS)


def _token():
    from bot.youtube import _token as tok
    return tok()


def _call(method, path, tok, **kw):
    r = requests.request(method, f"{API}/{path}", headers={"Authorization": f"Bearer {tok}"}, timeout=30, **kw)
    if r.status_code >= 300:
        try:
            err = r.json().get("error", {})
            msg = err.get("message") or r.text[:200]
            reason = ",".join(e.get("reason", "") for e in err.get("errors", []))
        except ValueError:
            msg, reason = r.text[:200], ""
        hint = ""
        if r.status_code == 403 and "insufficient" in (msg + reason).lower():
            hint = " -> make a new YT_REFRESH_TOKEN with the scope https://www.googleapis.com/auth/youtube (guide 6)"
        elif "liveStreamingNotEnabled" in reason:
            hint = " -> switch on live streaming for the channel in YouTube Studio (takes 24 hours the first time)"
        raise RuntimeError(f"YouTube {path.split('?')[0]} failed ({r.status_code} {reason}): {msg}{hint}")
    return r.json() if r.text else {}


def _clean(text, limit):
    return (text or "").replace("<", "").replace(">", "")[:limit]   # YouTube refuses < and > in titles


def marker(event):
    """A line in the description that tells our own scheduled live videos apart (one per match)."""
    return f"Match ID: {event}"


def find_upcoming(event, tok=None):
    """Our scheduled (not yet live) video for this match: (broadcast id, bound stream id) or (None, None)."""
    tok = tok or _token()
    page = ""
    for _ in range(5):
        j = _call("GET", "liveBroadcasts?part=snippet,contentDetails&broadcastStatus=upcoming&maxResults=50"
                  + (f"&pageToken={page}" if page else ""), tok)
        for b in j.get("items", []):
            if marker(event) in (b.get("snippet") or {}).get("description", ""):
                return b["id"], (b.get("contentDetails") or {}).get("boundStreamId")
        page = j.get("nextPageToken")
        if not page:
            break
    return None, None


def find_active(event, tok=None):
    """Our video for this match that is live right now (a stream handing over): (broadcast id, stream id)."""
    tok = tok or _token()
    j = _call("GET", "liveBroadcasts?part=snippet,contentDetails&broadcastStatus=active&maxResults=50", tok)
    for b in j.get("items", []):
        if marker(event) in (b.get("snippet") or {}).get("description", ""):
            return b["id"], (b.get("contentDetails") or {}).get("boundStreamId")
    return None, None


def _keep_open(tok, bid):
    """No auto-stop: a short gap (new code, the 6-hour limit) must not end the video. end() closes it."""
    try:
        b = _call("GET", f"liveBroadcasts?part=contentDetails&id={bid}", tok)["items"][0]["contentDetails"]
        cd = {"enableAutoStart": True, "enableAutoStop": False, "enableDvr": b.get("enableDvr", True),
              "recordFromStart": b.get("recordFromStart", True),
              "monitorStream": {"enableMonitorStream": False}}
        if b.get("enableAutoStop"):
            _call("PUT", "liveBroadcasts?part=contentDetails", tok, json={"id": bid, "contentDetails": cd})
    except Exception as e:
        log(f"(could not turn off auto-stop: {str(e)[:150]})")


def end_active(event):
    """Close this match's live video if one is still open (the match ended while streams were handing over)."""
    if not enabled():
        return
    try:
        bid, _ = find_active(event)
        if bid:
            end(bid)
    except Exception as e:
        log(f"(end_active: {str(e)[:150]})")


def _new_stream(tok, title, broadcast_id):
    s = _call("POST", "liveStreams?part=snippet,cdn,contentDetails", tok, json={
        "snippet": {"title": _clean(title, 100)},
        "cdn": {"ingestionType": "rtmp", "resolution": "variable", "frameRate": "variable"},
        "contentDetails": {"isReusable": False}})
    _call("POST", f"liveBroadcasts/bind?id={broadcast_id}&part=id,contentDetails&streamId={s['id']}", tok)
    return s


def _url(s):
    ing = s["cdn"]["ingestionInfo"]
    return f"{ing['ingestionAddress'].rstrip('/')}/{ing['streamName']}"


def set_meta(tok, video_id, title, description, tags):
    """Tags (the keyword box in YouTube Studio) and the Sports category. A failure never stops the stream."""
    if not tags:
        return
    try:
        _call("PUT", "videos?part=snippet", tok, json={"id": video_id, "snippet": {
            "title": _clean(title, 100), "description": _clean(description, 4900), "categoryId": "17",
            "tags": [_clean(t, 100) for t in tags]}})
        log(f"YouTube tags set ({len(tags)})")
    except Exception as e:
        log(f"(could not set the tags: {str(e)[:150]})")


def schedule(title, description, start_iso, event, tags=None):
    """Makes the live video ahead of time, so it shows on the channel as 'Upcoming' (viewers can set a reminder).
    Returns (broadcast id, made now?) or (None, False)."""
    if not enabled():
        return None, False
    try:
        tok = _token()
        bid, _ = find_upcoming(event, tok)
        if bid:
            return bid, False
        desc = _clean(description, 4800) + "\n\n" + marker(event)
        b = _call("POST", "liveBroadcasts?part=snippet,status,contentDetails", tok, json={
            "snippet": {"title": _clean(title, 100), "description": desc, "scheduledStartTime": start_iso},
            "status": {"privacyStatus": (os.environ.get("YT_LIVE_PRIVACY") or "public"), "selfDeclaredMadeForKids": False},
            "contentDetails": {"enableAutoStart": True, "enableAutoStop": False, "enableDvr": True,
                               "recordFromStart": True, "monitorStream": {"enableMonitorStream": False}}})
        _new_stream(tok, title, b["id"])
        _label_ai(tok, b["id"])
        set_meta(tok, b["id"], title, desc, tags)
        log(f"YouTube upcoming live video made: https://youtu.be/{b['id']} ({start_iso})")
        return b["id"], True
    except Exception as e:
        log(f"YouTube upcoming video not made: {str(e)[:400]}")
        return None, False


def start(title, description, event=None, tags=None):
    """Makes a live video that starts by itself when our stream arrives and ends when it stops.
    Uses the match's scheduled video when there is one. Returns (broadcast id, rtmp url) or (None, None)."""
    if not enabled():
        return None, None
    resume = os.environ.get("LIVE_RESUME", "")
    if "|" in resume:                       # the same job after a code update: carry on in the same video
        bid, url = resume.split("|", 1)
        log(f"YouTube: carrying on in https://youtu.be/{bid}")
        return bid, url
    if event:
        try:
            tok = _token()
            for kind, find in (("live", find_active), ("scheduled", find_upcoming)):
                bid, sid = find(event, tok)
                if bid:
                    items = _call("GET", f"liveStreams?part=cdn&id={sid}", tok).get("items", []) if sid else []
                    s = items[0] if items else _new_stream(tok, title, bid)
                    _keep_open(tok, bid)
                    log(f"YouTube: using the {kind} video https://youtu.be/{bid}")
                    return bid, _url(s)
        except Exception as e:
            log(f"(scheduled video not usable, making a new one: {str(e)[:200]})")
    try:
        tok = _token()
        now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        if event:
            description = _clean(description, 4800) + "\n\n" + marker(event)
        b = _call("POST", "liveBroadcasts?part=snippet,status,contentDetails", tok, json={
            "snippet": {"title": _clean(title, 100), "description": _clean(description, 4900), "scheduledStartTime": now},
            "status": {"privacyStatus": (os.environ.get("YT_LIVE_PRIVACY") or "public"), "selfDeclaredMadeForKids": False},
            "contentDetails": {"enableAutoStart": True, "enableAutoStop": False, "enableDvr": True,
                               "recordFromStart": True, "monitorStream": {"enableMonitorStream": False}}})
        s = _new_stream(tok, title, b["id"])
        url = _url(s)
        _label_ai(tok, b["id"])
        set_meta(tok, b["id"], title, description, tags)
        log(f"YouTube live video made: https://youtu.be/{b['id']}")
        return b["id"], url
    except Exception as e:
        log(f"YouTube live not made by the API: {str(e)[:400]}")
        return None, None


def _label_ai(tok, video_id):
    """Ticks 'altered or synthetic content' (the commentary is AI). A failure here never stops the stream."""
    try:
        _call("PUT", "videos?part=status", tok, json={"id": video_id, "status": {
            "privacyStatus": (os.environ.get("YT_LIVE_PRIVACY") or "public"), "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True}})
    except Exception as e:
        log(f"(could not set the AI label: {str(e)[:150]})")


def end(broadcast_id):
    """Auto-stop ends it anyway when the stream stops; this just makes it quicker."""
    if not broadcast_id:
        return
    try:
        _call("POST", f"liveBroadcasts/transition?broadcastStatus=complete&id={broadcast_id}&part=status", _token())
        log("YouTube live video ended")
    except Exception as e:
        log(f"(YouTube end: {str(e)[:150]})")


def set_thumbnail(video_id, path):
    """Upload the match thumbnail to the live video (needs a verified channel; failures are only logged)."""
    if not (video_id and path and os.path.exists(path)):
        return False
    try:
        with open(path, "rb") as f:
            r = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={video_id}",
                              headers={"Authorization": f"Bearer {_token()}", "Content-Type": "image/jpeg"},
                              data=f.read(), timeout=60)
        if r.status_code >= 300:
            log(f"YouTube thumbnail not set ({r.status_code}): {r.text[:200]}")
            return False
        log("YouTube thumbnail set")
        return True
    except Exception as e:
        log(f"YouTube thumbnail failed: {e}")
        return False
