"""Render a story4 reel on Modal GPUs (free $30/month Starter credit). Frames are split over PARTS containers
(every PARTS-th frame each) and come back as zips.  modal run story4/modal_render.py --tl TL.json --scene pencil --out /tmp/frames
Optional: --person person.blend (put into the 'story4-assets' volume first, read by scenes via PERSON_BLEND)."""
import io, os, subprocess, zipfile, glob
import modal

BLENDER = "https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz"
GPU = os.environ.get("MODAL_GPU", "L4")
app = modal.App("story4-render")
vol = modal.Volume.from_name("story4-assets", create_if_missing=True)
image = (modal.Image.debian_slim(python_version="3.12")
         .apt_install("wget", "xz-utils", "zip", "libxi6", "libxxf86vm1", "libxfixes3", "libxrender1", "libgl1", "libegl1", "libsm6", "libxkbcommon0")
         .run_commands(f"wget -q {BLENDER} -O /tmp/b.tar.xz && mkdir -p /opt/blender && tar xf /tmp/b.tar.xz -C /opt/blender --strip-components=1 && rm /tmp/b.tar.xz")
         .add_local_dir("story4", "/root/repo/story4", ignore=["**/__pycache__/**", "out/**"])
         .add_local_dir("assets/fonts", "/root/repo/assets/fonts"))


@app.function(gpu=GPU, image=image, timeout=3 * 3600, volumes={"/assets": vol})
def render(tl_json: str, scene: str, part: str, res: str, spp: int, person: str) -> bytes:
    os.makedirs("/tmp/out", exist_ok=True); open("/tmp/tl.json", "w").write(tl_json)
    env = dict(os.environ)
    if person: env["PERSON_BLEND"] = f"/assets/{person}"
    w, h = res.split("x")
    r = subprocess.run(["/opt/blender/blender", "-b", "-P", "/root/repo/story4/reel.py", "--", "/tmp/tl.json", scene, "/tmp/out", w, h, str(spp), "GPU",
                        "--part", part], capture_output=True, text=True, env=env)
    open("/tmp/out/blender_tail.txt", "w").write(r.stdout[-20000:] + "\n---\n" + r.stderr[-5000:])
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for f in glob.glob("/tmp/out/*"):
            n = os.path.basename(f)
            z.write(f, n.replace("render_log.json", f"render_log_{part.replace('/', 'of')}.json").replace("blender_tail.txt", f"blender_tail_{part.replace('/', 'of')}.txt"))
    return buf.getvalue()


@app.local_entrypoint()
def main(tl: str, scene: str, out: str = "/tmp/frames", parts: int = 8, res: str = "720x1280", spp: int = 48, person: str = ""):
    data = open(tl).read(); os.makedirs(out, exist_ok=True)
    args = [(data, scene, f"{k}/{parts}", res, spp, person) for k in range(parts)]
    for zb in render.starmap(args):
        zipfile.ZipFile(io.BytesIO(zb)).extractall(out)
    print("frames", len(glob.glob(os.path.join(out, "b*.jpg"))))
