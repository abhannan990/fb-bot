"""Make a fixed (static) heavy cut of the variable TikTok Sans font, named 'Reel Sans',
so subtitle renderers on every OS pick the right weight instead of falling back to Arial."""
from pathlib import Path

FONT_DIR = Path("assets/fonts")
STATIC = FONT_DIR / "ReelSans-Heavy.ttf"


def ensure_static_font(weight=800):
    if STATIC.exists():
        return "Reel Sans"
    src = FONT_DIR / "TikTokSans.ttf"
    if not src.exists():
        return "Arial Black"
    try:
        from fontTools.ttLib import TTFont
        from fontTools.varLib.instancer import instantiateVariableFont
    except ImportError:
        print("  (pip install fonttools for the TikTok Sans caption font; using Arial Black)")
        return "Arial Black"
    f = TTFont(str(src))
    inst = instantiateVariableFont(f, {"wght": weight, "wdth": 100, "opsz": 36, "slnt": 0})
    name = inst["name"]
    for rec in list(name.names):
        if rec.nameID in (1, 4, 16):
            rec.string = "Reel Sans"
        elif rec.nameID in (2, 17):
            rec.string = "Regular"
        elif rec.nameID == 6:
            rec.string = "ReelSans-Regular"
    if "STAT" in inst:
        del inst["STAT"]
    inst["OS/2"].usWeightClass = 400       # treat it as the regular weight of its own family
    inst["OS/2"].fsSelection = (inst["OS/2"].fsSelection & ~0b100001) | 0b1000000
    inst["head"].macStyle = 0
    inst.save(str(STATIC))
    return "Reel Sans"
