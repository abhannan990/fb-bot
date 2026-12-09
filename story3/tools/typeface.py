"""Convert a TTF/OTF font to three.js typeface JSON (for TextGeometry), e.g.
python story3/tools/typeface.py assets/fonts/Anton-Regular.ttf story3/assets/anton.typeface.json"""
import json, sys
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen

CHARS = "".join(chr(c) for c in range(32, 127)) + "£€°×→·’"


class Pen(BasePen):
    def __init__(self, gs):
        super().__init__(gs)
        self.o = []

    def _moveTo(self, p):
        self.o += ["m", round(p[0]), round(p[1])]

    def _lineTo(self, p):
        self.o += ["l", round(p[0]), round(p[1])]

    def _qCurveToOne(self, c, p):
        self.o += ["q", round(p[0]), round(p[1]), round(c[0]), round(c[1])]

    def _curveToOne(self, c1, c2, p):
        self.o += ["b", round(p[0]), round(p[1]), round(c1[0]), round(c1[1]), round(c2[0]), round(c2[1])]


def main(src, dst):
    f = TTFont(src)
    gs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f["hmtx"]
    glyphs = {}
    for ch in CHARS:
        g = cmap.get(ord(ch))
        if not g:
            continue
        pen = Pen(gs)
        gs[g].draw(pen)
        glyphs[ch] = {"ha": hmtx[g][0], "o": " ".join(str(x) for x in pen.o)}
    head, hhea = f["head"], f["hhea"]
    json.dump({"glyphs": glyphs, "familyName": f["name"].getDebugName(1), "resolution": head.unitsPerEm,
               "ascender": hhea.ascent, "descender": hhea.descent, "underlineThickness": 50,
               "boundingBox": {"xMin": head.xMin, "yMin": head.yMin, "xMax": head.xMax, "yMax": head.yMax},
               "original_font_information": {}}, open(dst, "w"), separators=(",", ":"))


if __name__ == "__main__":
    main(*sys.argv[1:3])
