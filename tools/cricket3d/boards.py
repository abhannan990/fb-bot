"""Replace the stadium model's advertising boards (third-party brands) with our own AH CRICKET boards.
python boards.py in.png out.png [ymin]  (text is drawn mirrored, like the model's own boards)"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
import numpy as np

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PANELS = [((8, 14, 40), (255, 196, 0), "AH CRICKET"), ((0, 170, 220), (255, 255, 255), "LIVE SCORE"),
          ((230, 30, 60), (255, 255, 255), "SIX! FOUR! OUT!"), ((8, 14, 40), (0, 210, 255), "SUBSCRIBE"),
          ((255, 196, 0), (8, 14, 40), "AH CRICKET")]


def board(w, h):
    pw = max(h * 5, 40)
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for i, x in enumerate(range(0, w, pw)):
        bg, fg, txt = PANELS[i % len(PANELS)]
        d.rectangle((x, 0, x + pw, h), fill=bg)
        size = max(6, int(h * 0.62))
        f = ImageFont.truetype(FONT, size)
        while d.textlength(txt, font=f) > pw * 0.9 and size > 6:
            size -= 1; f = ImageFont.truetype(FONT, size)
        d.text((x + pw // 2, h // 2), txt, font=f, fill=fg, anchor="mm")
    return ImageOps.mirror(img)


def main(src, out, ymin=0):
    im = Image.open(src).convert("RGBA")
    a = np.array(im)
    rgb = a[..., :3].astype(int)
    mask = (a[..., 3] > 10) & ~((rgb > 235).all(-1))
    mask[:ymin] = False
    rows = mask.any(1)
    y = 0
    H = a.shape[0]
    while y < H:
        if not rows[y]:
            y += 1; continue
        y2 = y
        while y2 < H and rows[y2]:
            y2 += 1
        on = mask[y:y2].any(0)
        x = 0
        W = a.shape[1]
        while x < W:                      # each run of board columns (small gaps bridged) is filled whole
            if not on[x]:
                x += 1; continue
            x1, gap = x, 0
            while x1 < W and gap <= 4:
                gap = 0 if on[x1] else gap + 1
                x1 += 1
            x1 -= gap
            b = np.array(board(x1 - x, y2 - y).convert("RGBA"))
            a[y:y2, x:x1] = b
            x = x1
        y = y2
    Image.fromarray(a).save(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 0)
