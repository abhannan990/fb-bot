"""Safe check that the Facebook page token can start live videos by itself.
Creates a hidden (UNPUBLISHED) live video on the page and deletes it at once. Nothing appears on the page."""
import os
import sys

import requests

from live.stream import FB_GRAPH, fb_page_token


def main():
    page, token = os.environ.get("FB_PAGE_ID"), os.environ.get("FB_PAGE_TOKEN")
    if not (page and token):
        print("FB_PAGE_ID or FB_PAGE_TOKEN is missing")
        return 1
    dbg = requests.get(f"{FB_GRAPH}/me", timeout=30, params={"access_token": token, "fields": "id,name"}).json()
    print("token belongs to:", dbg.get("name"), dbg.get("id"), dbg.get("error", {}).get("message", ""))
    token = fb_page_token(page, token)
    me2 = requests.get(f"{FB_GRAPH}/me", timeout=30, params={"access_token": token, "fields": "id,name"}).json()
    print("using token of:", me2.get("name"), me2.get("id"))
    perms = requests.get(f"{FB_GRAPH}/{page}", timeout=30, params={"access_token": token, "fields": "name,followers_count"}).json()
    print("page:", perms.get("name"), "followers:", perms.get("followers_count"), perms.get("error", {}).get("message", ""))
    r = requests.post(f"{FB_GRAPH}/{page}/live_videos", timeout=30, data={
        "status": "UNPUBLISHED", "title": "API check (deleted at once)", "access_token": token}).json()
    if "error" in r:
        e = r["error"]
        print(f"FAILED: code {e.get('code')} / {e.get('error_subcode')}: {e.get('message')}")
        return 1
    vid = r.get("id")
    print("OK: live video created", vid, "stream url:", bool(r.get("secure_stream_url")))
    d = requests.delete(f"{FB_GRAPH}/{vid}", timeout=30, params={"access_token": token}).json()
    print("deleted:", d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
