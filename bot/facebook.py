"""Posts photos, reels and comments to your Facebook Page with the Graph API."""
import os
import time

import requests

from .util import log


class FBError(RuntimeError):
    def __init__(self, msg, code=None):
        super().__init__(msg)
        self.code = code


class Facebook:
    def __init__(self, cfg):
        self.page = os.environ.get("FB_PAGE_ID", "").strip()
        self.token = os.environ.get("FB_PAGE_TOKEN", "").strip()
        if not self.page or not self.token:
            raise FBError("FB_PAGE_ID or FB_PAGE_TOKEN secret is missing")
        self.base = f"https://graph.facebook.com/{cfg.get('graph_version', 'v27.0')}"
        self.version = cfg.get("graph_version", "v27.0")
        self._use_page_token()

    def _use_page_token(self):
        """If the secret holds a USER token, swap it for the page's own token (needed to post)."""
        try:
            me = requests.get(f"{self.base}/me", params={"fields": "id", "access_token": self.token}, timeout=30).json()
            if not me.get("id") or me["id"] == self.page:
                return
            j = requests.get(f"{self.base}/{self.page}", params={"fields": "access_token", "access_token": self.token}, timeout=30).json()
            tok = j.get("access_token")
            if not tok:
                acc = requests.get(f"{self.base}/me/accounts", params={"fields": "id,access_token", "limit": 100, "access_token": self.token}, timeout=30).json()
                tok = next((a.get("access_token") for a in acc.get("data", []) if a.get("id") == self.page), None)
            if tok:
                self.token = tok
                log("Note: FB_PAGE_TOKEN is a user token - switched to the page's own token automatically.")
            else:
                log(f"Warning: could not get a page token for page {self.page}: {j.get('error', {}).get('message')}")
        except Exception as e:
            log(f"Warning: page token check failed: {e}")

    def _check(self, r):
        try:
            j = r.json()
        except ValueError:
            r.raise_for_status()
            raise FBError(f"Facebook gave a strange answer: {r.text[:200]}")
        if "error" in j:
            e = j["error"]
            hint = " -> Your Facebook token expired or is wrong. Make a new one (see guide)." if e.get("code") == 190 else ""
            raise FBError(f"Facebook error {e.get('code')}: {e.get('message')}{hint}", e.get("code"))
        return j

    def diagnose(self):
        """Say what kind of token we have, without printing the token."""
        me = requests.get(f"{self.base}/me", params={"fields": "id,name", "access_token": self.token}, timeout=30).json()
        log(f"Token belongs to: {me.get('name')} (id {me.get('id')}) {'= the page, good' if me.get('id') == self.page else '<- NOT the page id ' + self.page}")
        if me.get("error"): log(f"  /me error: {me['error'].get('message')}")
        perms = requests.get(f"{self.base}/me/permissions", params={"access_token": self.token}, timeout=30).json()
        if perms.get("data"):
            log("  permissions: " + ", ".join(f"{p['permission']}={p['status']}" for p in perms["data"]))
        elif perms.get("error"):
            log(f"  permissions check: {perms['error'].get('message')}")
        tok = requests.get(f"{self.base}/{self.page}", params={"fields": "access_token", "access_token": self.token}, timeout=30).json()
        log(f"  page token available: {'yes' if tok.get('access_token') else 'no'}; {tok.get('error', {}).get('message', '')}")

    def check(self):
        try: self.diagnose()
        except Exception as e: log(f"  diagnose failed: {e}")
        j = self._check(requests.get(f"{self.base}/{self.page}", params={"fields": "id,name", "access_token": self.token}, timeout=30))
        return j.get("name")

    def post_photo(self, image_path, caption):
        with open(image_path, "rb") as f:
            r = requests.post(f"{self.base}/{self.page}/photos",
                              data={"message": caption, "published": "true", "access_token": self.token},
                              files={"source": ("post.jpg", f, "image/jpeg")}, timeout=120)
        j = self._check(r)
        return j.get("post_id") or j["id"]

    def post_reel(self, video_path, caption):
        start = self._check(requests.post(f"{self.base}/{self.page}/video_reels",
                                          data={"upload_phase": "start", "access_token": self.token}, timeout=60))
        vid = start["video_id"]
        size = os.path.getsize(video_path)
        with open(video_path, "rb") as f:
            up = requests.post(start.get("upload_url") or f"https://rupload.facebook.com/video-upload/{self.version}/{vid}",
                               headers={"Authorization": f"OAuth {self.token}", "offset": "0", "file_size": str(size)},
                               data=f, timeout=600)
        self._check(up)
        self._check(requests.post(f"{self.base}/{self.page}/video_reels",
                                  data={"upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
                                        "description": caption, "access_token": self.token}, timeout=60))
        # wait a little for Facebook to process it (it finishes by itself even if we stop waiting)
        for _ in range(12):
            time.sleep(10)
            st = requests.get(f"{self.base}/{vid}", params={"fields": "status", "access_token": self.token}, timeout=30).json()
            status = (st.get("status") or {}).get("video_status")
            if status in ("ready", "published"):
                break
            if status == "error":
                raise FBError(f"Facebook could not process the reel: {st}")
        return vid

    def comment(self, object_id, text):
        try:
            self._check(requests.post(f"{self.base}/{object_id}/comments",
                                      data={"message": text, "access_token": self.token}, timeout=60))
        except Exception as e:  # a missing comment is not worth failing the run
            log(f"Could not add source comment: {e}")
