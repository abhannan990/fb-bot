"""Player cut-outs: the person without the photo's background (like TV graphics), made once per photo with a
free person-segmentation model (U2-Net human, ONNX) and kept in data/cutouts/<player>.png.

    cutout.get(name, photo_path) -> RGBA image or None (never raises; None when the model is missing)
"""
import os
import threading

import numpy as np
from PIL import Image, ImageFilter

from bot.util import log

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "data", "cutouts")
MODEL_URL = os.environ.get("CUTOUT_MODEL_URL",
                           "https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx")
MODEL = os.path.join(os.path.expanduser("~"), ".cache", "u2net_human_seg.onnx")
_sess = None
_lock = threading.Lock()


def _session():
    global _sess
    if _sess is not None:
        return _sess or None
    with _lock:
        if _sess is not None:
            return _sess or None
        try:
            import onnxruntime as ort
            if not os.path.exists(MODEL):
                import requests
                os.makedirs(os.path.dirname(MODEL), exist_ok=True)
                log("cutout: downloading the person model (once)")
                with requests.get(MODEL_URL, stream=True, timeout=120) as r:
                    r.raise_for_status()
                    with open(MODEL + ".part", "wb") as f:
                        for ch in r.iter_content(1 << 20):
                            f.write(ch)
                os.replace(MODEL + ".part", MODEL)
            so = ort.SessionOptions()
            so.intra_op_num_threads = 2          # leave the other cores to the video
            _sess = ort.InferenceSession(MODEL, so, providers=["CPUExecutionProvider"])
        except Exception as e:
            log(f"cutout: model not available ({e})")
            _sess = False
    return _sess or None


def make(img):
    """RGBA cut-out of the person in this photo, cropped to him. None if the model is missing or finds nobody."""
    s = _session()
    if s is None:
        return None
    img = img.convert("RGB")
    x = np.asarray(img.resize((320, 320), Image.LANCZOS), dtype=np.float32) / 255.0
    x = (x - (0.485, 0.456, 0.406)) / (0.229, 0.224, 0.225)
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    out = s.run(None, {s.get_inputs()[0].name: x})[0][0, 0]
    out = (out - out.min()) / max(1e-6, out.max() - out.min())
    m = Image.fromarray((out * 255).astype(np.uint8)).resize(img.size, Image.LANCZOS)
    m = m.point(lambda v: 0 if v < 40 else 255 if v > 200 else int((v - 40) * 255 / 160))   # crisp but soft edge
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    if (np.asarray(m) > 128).mean() < 0.06:          # hardly anything found: not a usable cut-out
        return None
    rgba = img.convert("RGBA")
    rgba.putalpha(m)
    bb = m.point(lambda v: 255 if v > 30 else 0).getbbox()
    return rgba.crop(bb) if bb else None


def path(name):
    from bot.players import slug
    return os.path.join(DIR, slug(name) + ".png")


def get(name, photo_path=None, make_now=False):
    """The saved cut-out for this player; with make_now, make it from photo_path when missing."""
    p = path(name)
    try:
        if os.path.exists(p) and (not photo_path or os.path.getmtime(p) >= os.path.getmtime(photo_path)):
            return Image.open(p).convert("RGBA")
        if not make_now or not photo_path:
            return None
        im = make(Image.open(photo_path))
        if im is None:
            return None
        os.makedirs(DIR, exist_ok=True)
        im.save(p, optimize=True)
        log(f"cutout ready: {name}")
        return im
    except Exception as e:
        log(f"cutout failed for {name}: {e}")
        return None
