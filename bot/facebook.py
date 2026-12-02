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
        self.base = f"https://graph.facebook.com/{cfg.get('graph_version', 'v23.0')}"
        self.version = cfg.get("graph_version", "v24.0")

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

    def check(self):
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
