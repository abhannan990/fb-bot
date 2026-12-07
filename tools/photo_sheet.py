"""Sample: one sheet with every player's saved photo and its check, to look over the photos quickly."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw
from live import espn
from bot import players as PL

info = espn.Match(sys.argv[1], sys.argv[2]).load_info()
todo = [(nm, team) for team, names in info["rosters"].items() for nm in names if nm]
idx = PL._index()
cols, cw, ch = 6, 240, 340
sheet = Image.new("RGB", (cols * cw, ((len(todo) + cols - 1) // cols) * ch), (10, 10, 20))
d = ImageDraw.Draw(sheet)
for i, (nm, team) in enumerate(todo):
    x, y = (i % cols) * cw, (i // cols) * ch
    e = idx.get(PL.slug(nm)) or {}
    if e.get("file") and os.path.exists(os.path.join(PL.LIB_DIR, e["file"])):
        sheet.paste(Image.open(os.path.join(PL.LIB_DIR, e["file"])).convert("RGB").resize((cw - 8, 290)), (x + 4, y + 4))
    d.text((x + 6, y + 298), nm[:30], fill=(255, 255, 255))
    d.text((x + 6, y + 316), (e.get("check") or e.get("source") or "no photo")[-38:], fill=(255, 210, 0))
sheet.save(sys.argv[3], quality=85)
