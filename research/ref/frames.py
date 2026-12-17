"""Reference video study frames (analysis only, nothing re-published).
For each id in research/ref/ids.txt -> research/ref/<id>/: cuts.txt (scene-cut times), sheet_NN.jpg (one frame every 4 s, 6x5 grids),
info.json. Uses yt-dlp at 360p (video deleted after); falls back to YouTube storyboard sprites."""
import json, os, re, subprocess, sys, time, glob, requests
H = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"}
def sh(c): print(c); return subprocess.run(c, shell=True, capture_output=True, text=True)
for vid in [l.strip() for l in open("research/ref/ids.txt") if l.strip() and not l.startswith("#")]:
    d = f"research/ref/{vid}"
    if os.path.exists(f"{d}/info.json"): continue
    os.makedirs(d, exist_ok=True)
    r = sh(f'yt-dlp -q -f "bv*[height<=360]+ba/b[height<=360]/18" --merge-output-format mp4 -o /tmp/{vid}.mp4 "https://www.youtube.com/watch?v={vid}"')
    print(r.stderr[-800:])
    if os.path.exists(f"/tmp/{vid}.mp4"):
        dur = float(sh(f"ffprobe -v error -show_entries format=duration -of csv=p=0 /tmp/{vid}.mp4").stdout.strip() or 0)
        cuts = sh(f"ffmpeg -i /tmp/{vid}.mp4 -vf \"select='gt(scene,0.3)',showinfo\" -an -f null - 2>&1 | grep -o 'pts_time:[0-9.]*'").stdout
        ts = [float(x.split(':')[1]) for x in cuts.split()]
        open(f"{d}/cuts.txt", "w").write("\n".join(f"{t:.2f}" for t in ts))
        sh(f"ffmpeg -v error -i /tmp/{vid}.mp4 -vf \"fps=1/4,scale=320:-2,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='%{{pts\\:hms}}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black,tile=6x5\" {d}/sheet_%02d.jpg")
        sh(f"ffmpeg -v error -i /tmp/{vid}.mp4 -t 60 -vf \"fps=1,scale=320:-2,drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf:text='%{{pts\\:hms}}':x=4:y=4:fontsize=14:fontcolor=yellow:box=1:boxcolor=black,tile=6x5\" {d}/first60_%02d.jpg")
        json.dump(dict(id=vid, dur=dur, cuts=len(ts), sec_per_cut=round(dur / max(1, len(ts)), 2)), open(f"{d}/info.json", "w")); os.remove(f"/tmp/{vid}.mp4"); continue
    # fallback: storyboard via innertube
    j = requests.post("https://www.youtube.com/youtubei/v1/player", json={"videoId": vid, "context": {"client": {"clientName": "WEB", "clientVersion": "2.20241201.00.00", "hl": "en"}}}, headers=H, timeout=30).json()
    spec = (j.get("storyboards", {}).get("playerStoryboardSpecRenderer") or {}).get("spec")
    if not spec: print("no storyboard", vid, j.get("playabilityStatus", {}).get("status")); continue
    parts = spec.split("|"); base = parts[0]; L = len(parts) - 2; lv = parts[-1].split("#")
    w, h, cnt, cols, rows, _, name, sigh = lv[:8]; n = (int(cnt) + int(cols) * int(rows) - 1) // (int(cols) * int(rows))
    for k in range(n):
        u = base.replace("$L", str(L)).replace("$N", name.replace("$M", str(k))) + "&sigh=" + sigh
        rr = requests.get(u, headers=H, timeout=30)
        if rr.ok: open(f"{d}/sb_{k:03d}.jpg", "wb").write(rr.content)
    json.dump(dict(id=vid, storyboard=True, count=cnt, cols=cols, rows=rows, dur=j.get("videoDetails", {}).get("lengthSeconds")), open(f"{d}/info.json", "w"))
