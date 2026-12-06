"""Real crowd recordings for the stream's background sound, from Wikimedia Commons (free licences).

python -m live.crowd -> assets/crowd/<slug>.ogg (48 kHz stereo, vorbis) + assets/crowd/CREDITS.md
"""
import os
import re
import subprocess
import time

import requests

API = "https://commons.wikimedia.org/w/api.php"
H = {"User-Agent": "fb-bot-crowd/1.0 (cricket stream ambience; https://github.com/abhannan990/fb-bot)"}
OUT = "assets/crowd"
FILES = [
    "File:211146 unfa another-crowd.flac",
    "File:360703 eguobyte large-crowd-medium-distance-stereo.wav",
    "File:Arrowhead Stadium crowd noise.wav",
    "File:F1-Race-Crowd-Applause-Air-Horns.wav",
    "File:In the crowd.wav",
    "File:Thomas Bresson - Applaudissements.mp3",
    "File:277021 sandermotions applause-2.wav",
    "File:Applause at A12 Sep 9, 2023 12-56-51.wav",
    "File:Applause i.ogg",
    "File:Función de lucha libre en la Arena México 2.wav",
    "File:Función de lucha libre en la Arena México 3.wav",
]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60]


def main():
    os.makedirs(OUT, exist_ok=True)
    credits = []
    j = requests.get(API, params={"format": "json", "action": "query", "titles": "|".join(FILES), "prop": "imageinfo",
                                  "iiprop": "url|extmetadata"}, headers=H, timeout=30).json()
    for p in j["query"]["pages"].values():
        t = p.get("title", ""); ii = (p.get("imageinfo") or [{}])[0]
        if "url" not in ii:
            print("missing", t); continue
        meta = ii.get("extmetadata", {})
        lic = (meta.get("LicenseShortName") or {}).get("value", "")
        raw = f"/tmp/{slug(t)}.src"
        for k in range(5):
            r = requests.get(ii["url"], headers=H, timeout=120)
            print(t, r.status_code, len(r.content))
            if r.status_code == 200:
                open(raw, "wb").write(r.content); break
            time.sleep(5 * (k + 1))
        else:
            continue
        name = slug(t.split(":", 1)[1].rsplit(".", 1)[0]) + ".ogg"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-ar", "48000", "-ac", "2", "-c:a", "libvorbis",
                        "-q:a", "5", f"{OUT}/{name}"], check=True)
        author = re.sub("<[^>]+>", "", (meta.get("Artist") or {}).get("value", "")).strip()
        credits.append(f"- `{name}`: [{t}]({ii.get('descriptionurl', '')}), {author}, {lic}")
        time.sleep(2)
    open(f"{OUT}/CREDITS.md", "w").write("# Crowd sound credits (Wikimedia Commons)\n\n" + "\n".join(credits) + "\n")


if __name__ == "__main__":
    main()
