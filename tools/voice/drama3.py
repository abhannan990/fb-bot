"""Three narrator takes from Fish Audio's official Drama 3 Space (licence: free commercial use under USD 500k/yr). -> out/*.wav
Uses HF_TOKEN for the free ZeroGPU quota (approved by abdul 23 Dec, "Test both")."""
import json, os, sys
from gradio_client import Client
c = Client("fishaudio/Drama-3", token=os.environ["HF_TOKEN"], download_files=False)
api = c.view_api(return_format="dict")["named_endpoints"]
os.makedirs("out", exist_ok=True); json.dump(api, open("out/api.json", "w"), indent=1, default=str)
P = [p["parameter_name"] for p in api["/perform"]["parameters"]]; print(P)
STORY = ("Every night, German shells fell on the tank crews. So some of them crawled under their tanks to sleep. "
         "Thirty tons of steel made a perfect roof. Then the rain came.")
WHO = {"grandpa": "American man, about seventy, a retired soldier; warm, weathered, slightly raspy voice; talks slowly and plainly, like telling his grandson at the kitchen table",
       "documentary": "American man in his fifties, a television history documentary narrator; deep, natural, restrained voice, close to the microphone",
       "friend": "American man in his late thirties, ordinary everyday voice, relaxed and conversational, telling a friend a story he can hardly believe",
       "british": "British man, about sixty, calm low voice, a museum historian who quietly loves this story",
       "radio": "smooth warm baritone, an American late-night radio host, relaxed and intimate, close to the mic"}


def fetch(playlist, out):
    """streamed takes come back as an HLS playlist: download its segments in order and join them"""
    import subprocess, urllib.parse, httpx
    base = c.src.rstrip("/") + "/"
    get = lambda u: httpx.get(u, headers=c.headers, cookies=getattr(c, "cookies", None), timeout=60).raise_for_status()
    host = urllib.parse.urlparse(base).hostname
    if urllib.parse.urlparse(playlist).hostname != host: raise ValueError("playlist on another host")
    segs = [l.strip() for l in get(playlist).text.splitlines() if l.strip() and not l.startswith("#")]
    print("segments", len(segs), segs[:1], flush=True)
    names = []
    for i, u in enumerate(segs):
        url = urllib.parse.urljoin(playlist, u)
        if urllib.parse.urlparse(url).hostname != host: raise ValueError("segment on another host")
        names.append(f"/tmp/seg{i}.aac"); open(names[-1], "wb").write(get(url).content)
    open("/tmp/l.txt", "w").write("".join(f"file '{n}'\n" for n in names))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "/tmp/l.txt", "-ac", "1", out], check=True)


bad = 0
for k, desc in WHO.items():
    kw = {"text": STORY, "mode": "Design", "name": "Narrator", "description": desc, "scene": "a quiet room, late evening"}
    names = {n: next((p for p in P if n in p), n) for n in kw}
    try:
        r = c.predict(**{names[n]: v for n, v in kw.items() if names[n] in P}, api_name="/perform")
        print(k, str(r)[:700], flush=True)
        fetch(r[0]["url"], f"out/{k}.wav")
    except Exception as e:
        bad += 1; print(k, "FAILED", type(e).__name__, str(e)[:500], flush=True)
sys.exit(bad == len(WHO))
