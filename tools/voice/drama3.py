"""Three narrator takes from Fish Audio's official Drama 3 Space (licence: free commercial use under USD 500k/yr). -> out/*.aac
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
    import urllib.parse, httpx
    base = c.src.rstrip("/") + "/"
    get = lambda u: httpx.get(u, headers=c.headers, cookies=getattr(c, "cookies", None), timeout=60).raise_for_status()
    host = urllib.parse.urlparse(base).hostname
    if urllib.parse.urlparse(playlist).hostname != host: raise ValueError("playlist on another host")
    segs = [l.strip() for l in get(playlist).text.splitlines() if l.strip() and not l.startswith("#")]
    print("segments", len(segs), segs[:1], flush=True)
    data = b""
    for u in segs:
        url = urllib.parse.urljoin(playlist, u)
        if urllib.parse.urlparse(url).hostname != host: raise ValueError("segment on another host")
        data += get(url).content
    open(out, "wb").write(data)  # ADTS AAC segments join byte for byte


bad = 0
for k, desc in WHO.items():
    kw = {"text": STORY, "mode": "Design", "name": "Narrator", "description": desc, "scene": "a quiet room, late evening"}
    names = {n: next((p for p in P if n in p), n) for n in kw}
    try:
        job = c.submit(**{names[n]: v for n, v in kw.items() if names[n] in P}, api_name="/perform")
        r = job.result(timeout=240)
        # the last update can leave the audio field unchanged, so take the playlist from any update
        url = next(x[0]["url"] for x in [r, *job.outputs()] if isinstance(x[0], dict) and x[0].get("url"))
        print(k, str(r)[:700], flush=True)
        fetch(url, f"out/{k}.aac")
    except Exception as e:
        bad += 1; print(k, "FAILED", type(e).__name__, str(e)[:500], flush=True)
        break  # the free daily quota is small: never record more takes while saving is broken
sys.exit(bool(bad))
