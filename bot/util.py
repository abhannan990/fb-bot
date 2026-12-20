"""Small shared helpers: config, paths, logging."""
import os
import re
import datetime as dt
from zoneinfo import ZoneInfo

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.environ.get("BOT_DATA_DIR") or os.path.join(ROOT, "data")  # a server keeps its own copy
OUTPUT = os.path.join(ROOT, "output")
ASSETS = os.path.join(ROOT, "assets")
FONTS = os.path.join(ASSETS, "fonts")


def load_config():
    with open(os.path.join(ROOT, "config.yaml"), encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    if cfg["niche"] not in cfg["niches"]:
        raise SystemExit(f"config.yaml: niche '{cfg['niche']}' is not listed under niches")
    cfg["n"] = cfg["niches"][cfg["niche"]]
    return cfg


def now_local(cfg):
    return dt.datetime.now(ZoneInfo(cfg.get("timezone", "UTC")))


def log(msg):
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%H:%M:%S")
    print(f"[{stamp}] {msg}", flush=True)


def font(weight, size):
    from PIL import ImageFont
    name = {"black": "Inter-Black.otf", "bold": "Inter-Bold.otf", "medium": "Inter-Medium.otf",
            "anton": "Anton-Regular.ttf", "bebas": "BebasNeue-Regular.ttf"}[weight]
    return ImageFont.truetype(os.path.join(FONTS, name), size)


_EMOJI = re.compile("[\U00010000-\U0010FFFF☀-➿️‍]")


def strip_emoji(text):
    """Fonts on images can't draw emojis, so remove them from image text."""
    return re.sub(r"\s{2,}", " ", _EMOJI.sub("", text or "")).strip()


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
