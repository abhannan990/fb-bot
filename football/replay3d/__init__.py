"""3D goal replays for the live stream.

On every real goal the stream asks GitHub Actions (workflow football-replay3d.yml) to render a short 3D replay
from the feed's facts on several runners at once; about 10 minutes later the finished clip is downloaded and played
between live moments, with the crowd. Needs GITHUB_TOKEN with actions: write (set in football-live.yml).
Off: variable FOOTBALL_3D = 0."""
import io
import json
import os
import tempfile
import threading
import time
import zipfile

API = "https://api.github.com"
WORKFLOW = "football-replay3d.yml"


def log(msg):
    print(f"[3d] {msg}", flush=True)


class Replays:
    def __init__(self):
        self.repo = os.environ.get("GITHUB_REPOSITORY", "")
        self.token = os.environ.get("GITHUB_TOKEN", "")
        self.ref = os.environ.get("FOOTBALL_3D_REF") or os.environ.get("GITHUB_REF_NAME") or "main"
        self.on = os.environ.get("FOOTBALL_3D", "1") != "0" and bool(self.repo and self.token)
        self.wait = int(os.environ.get("FOOTBALL_3D_WAIT", "1800"))
        self.ready = []
        self.asked = set()
        self.lock = threading.Lock()
        self.dir = tempfile.mkdtemp(prefix="replay3d-")

    def _h(self):
        return {"Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json"}

    def request(self, spec):
        import requests
        if not self.on or spec["id"] in self.asked:
            return False
        self.asked.add(spec["id"])
        body = {"ref": self.ref, "inputs": {"spec": json.dumps(spec, separators=(",", ":"), ensure_ascii=False)}}
        try:
            r = requests.post(f"{API}/repos/{self.repo}/actions/workflows/{WORKFLOW}/dispatches", headers=self._h(),
                              json=body, timeout=20)
            if r.status_code >= 300:
                log(f"could not start the replay render: {r.status_code} {r.text[:200]}")
                return False
        except Exception as e:
            log(f"could not start the replay render: {e}")
            return False
        log(f"rendering 3D replay {spec['id']} ({spec.get('minute')} {spec.get('scorer')})")
        threading.Thread(target=self._fetch, args=(spec,), daemon=True).start()
        return True

    def _fetch(self, spec):
        import requests
        name = f"replay3d-{spec['id']}"
        end = time.time() + self.wait
        time.sleep(240)
        while time.time() < end:
            try:
                r = requests.get(f"{API}/repos/{self.repo}/actions/artifacts", headers=self._h(),
                                 params={"name": name, "per_page": 5}, timeout=20)
                arts = [a for a in (r.json().get("artifacts") or []) if not a.get("expired")]
                if arts:
                    z = requests.get(arts[0]["archive_download_url"], headers=self._h(), timeout=120)
                    d = os.path.join(self.dir, spec["id"])
                    zipfile.ZipFile(io.BytesIO(z.content)).extractall(d)
                    meta = json.load(open(os.path.join(d, "clip.json")))
                    meta["path"] = os.path.join(d, "clip.mp4")
                    with self.lock:
                        self.ready.append(meta)
                    log(f"replay {spec['id']} ready ({meta['dur']:.1f}s)")
                    return
            except Exception as e:
                log(f"waiting for replay {spec['id']}: {str(e)[:150]}")
            time.sleep(30)
        log(f"replay {spec['id']} did not arrive in time: skipped")

    def take(self):
        with self.lock:
            return self.ready.pop(0) if self.ready else None


class Player:
    """Plays a finished clip into the stream, frame by frame, at the stream's size."""

    def __init__(self, meta, w, h, fps):
        import subprocess
        self.meta = meta
        self.size = w * h * 3
        self.n = 0
        self.goal_frame = int(meta.get("goal_t", 0) * fps)
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", meta["path"], "-vf", f"fps={fps},scale={w}:{h}",
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

    def next(self):
        b = self.p.stdout.read(self.size)
        if len(b) < self.size:
            self.close()
            return None
        self.n += 1
        return b

    def close(self):
        try:
            self.p.kill()
        except Exception:
            pass
