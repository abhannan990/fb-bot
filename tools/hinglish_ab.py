"""Before/after clip: the same English feed lines, plain Google Translate vs Hinglish (names + cricket words kept)."""
import asyncio, json, os, re, subprocess
os.environ["LIVE_LANG"] = "hi"
import requests, edge_tts
from live import commentary as c
c.NAMES |= {"Mandhana", "Smriti Mandhana", "Mlaba", "Nonkululeko Mlaba", "Bhatia", "Yastika Bhatia", "Dercksen",
            "Annerie Dercksen", "Kapp", "Marizanne Kapp", "India Women", "South Africa Women", "Shafali Verma", "Verma"}
LINES = ["Mlaba to Mandhana, no run.", "Tossed up outside off stump, Mandhana drives it to cover.",
         "Dercksen to Bhatia, FOUR runs, cracking cover drive by Yastika Bhatia.",
         "Short ball, comes in sharply and Bhatia defends it off the back foot.",
         "Squeezed out towards gully, the gully fielder gets it.", "Full on middle, worked to mid-on for a single.",
         "Kapp to Mandhana, OUT! Caught at slip, a big wicket for South Africa Women.",
         "This partnership is now worth 93 from 137 balls.", "The last wicket to fall was Shafali Verma, with the score on 9."]

def plain(t):
    r = requests.get("https://translate.googleapis.com/translate_a/single",
                     params={"client": "gtx", "sl": "en", "tl": "hi", "dt": "t", "q": t}, timeout=8)
    return "".join(p[0] for p in r.json()[0] if p and p[0]).strip()

async def _say(text, path):
    await edge_tts.Communicate(text, "hi-IN-MadhurNeural", rate="+8%").save(path)

def say_sync(text, path):
    import time
    for k in range(6):
        try:
            return asyncio.run(_say(text, path))
        except Exception as e:
            print("retry", k, str(e)[:60]); time.sleep(3 + 4 * k)
    raise SystemExit("edge voice failed")

os.makedirs("previews/hinglish", exist_ok=True)
rows, parts = [], []
T = c.T["hi"]
AFTER = [T["dot"][0].format(b="Mandhana", bw="Mlaba"), T["dot"][4].format(b="Mandhana", bw="Mlaba"),
         T["four"][3].format(b="Bhatia", bw="Dercksen"), T["dot"][1].format(b="Bhatia", bw="Dercksen"),
         T["run"][1], T["run"][0].format(b="Mandhana"), T["wicket"][0].format(b="Mandhana", bw="Kapp"),
         T["partnership"].format(pr=93, pb=137), "आखिरी wicket Shafali Verma का गिरा था, score तब 9 था।",
         "Smriti Mandhana 80 गेंदों में 47 रन पर खेल रहे हैं।", T["six"][0].format(b="Bhatia")]
for tag, fn in (("before", plain), ("after", None)):
    say_sync("पहले वाला तरीका" if tag == "before" else "नया तरीका", f"/tmp/{tag}-0.mp3")
    parts.append(f"/tmp/{tag}-0.mp3")
    for i, t in enumerate(LINES if fn else AFTER, 1):
        h = fn(t) if fn else t; rows.append({"version": tag, "english": t, "hindi": h}); print(tag, "|", h)
        p = f"/tmp/{tag}-{i}.mp3"; say_sync(h, p); parts.append(p)
open("/tmp/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", "/tmp/list.txt",
                "-c:a", "libmp3lame", "-b:a", "96k", "previews/hinglish/before-after.mp3"], check=True)
open("previews/hinglish/lines.json", "w").write(json.dumps(rows, ensure_ascii=False, indent=1))
