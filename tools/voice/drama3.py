"""Three narrator takes from Fish Audio's official Drama 3 Space (licence: free commercial use under USD 500k/yr). -> out/*.wav
Uses HF_TOKEN for the free ZeroGPU quota (approved by abdul 23 Dec, "Test both")."""
import json, os, shutil, sys
from gradio_client import Client
c = Client("fishaudio/Drama-3", token=os.environ["HF_TOKEN"])
api = c.view_api(return_format="dict")["named_endpoints"]
os.makedirs("out", exist_ok=True); json.dump(api, open("out/api.json", "w"), indent=1, default=str)
P = [p["parameter_name"] for p in api["/perform"]["parameters"]]; print(P)
STORY = ("[quietly, grave] Normandy, nineteen forty-four. [pause] Every night, German shells fell on the tank crews. So some crews crawled under their tanks to sleep. "
         "Thirty tons of steel made a perfect roof. [pause] Then the rain came, and did not stop. Night after night, the ground under the tanks turned to mud. "
         "[slower, lower] And while the men slept, the steel above them slowly sank. [pause] In the morning, some were found crushed under their own tank. "
         "[softly] After that, most crews slept beside their tank, under a sheet of canvas.")
WHO = {"grandpa": "American man, about seventy, a retired soldier; warm, weathered, slightly raspy voice; talks slowly and plainly, like telling his grandson at the kitchen table",
       "documentary": "American man in his fifties, a television history documentary narrator; deep, natural, restrained voice, close to the microphone",
       "friend": "American man in his late thirties, ordinary everyday voice, relaxed and conversational, telling a friend a story he can hardly believe"}
bad = 0
for k, desc in WHO.items():
    kw = {"text": STORY, "mode": "Design", "name": "Narrator", "description": desc, "scene": "a quiet room, late evening"}
    names = {n: next((p for p in P if n in p), n) for n in kw}
    try:
        r = c.predict(**{names[n]: v for n, v in kw.items() if names[n] in P}, api_name="/perform")
        print(k, str(r)[:700], flush=True)
        def files(x):
            if isinstance(x, str) and os.path.isfile(x): yield x
            elif isinstance(x, dict):
                for y in x.values(): yield from files(y)
            elif isinstance(x, (list, tuple)):
                for y in x: yield from files(y)
        for i, f in enumerate(files(r)): shutil.copy(f, f"out/{k}_{i}{os.path.splitext(f)[1]}")
    except Exception as e:
        bad += 1; print(k, "FAILED", type(e).__name__, str(e)[:500], flush=True)
sys.exit(bad == len(WHO))
