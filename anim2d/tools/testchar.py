# placeholder layered character (only to test the rig until real artist-drawn parts arrive)
import cairo, json, os, sys
D = sys.argv[1]; os.makedirs(D, exist_ok=True)
INK = (0.12, 0.1, 0.1)
def part(name, w, h, fn):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s); c.set_line_width(4); c.set_line_join(cairo.LINE_JOIN_ROUND); fn(c, w, h); s.write_to_png(f'{D}/{name}.png')
def rr(c, x, y, w, h, r, col):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -1.57, 0); c.arc(x + w - r, y + h - r, r, 0, 1.57); c.arc(x + r, y + h - r, r, 1.57, 3.14); c.arc(x + r, y + r, r, 3.14, 4.71); c.close_path()
    c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
SKIN, SHIRT, PANT, SHOE, HAIR = (0.93, 0.74, 0.6), (0.2, 0.55, 0.3), (0.25, 0.27, 0.35), (0.3, 0.2, 0.12), (0.15, 0.1, 0.08)
part('torso', 140, 220, lambda c, w, h: rr(c, 4, 4, w - 8, h - 8, 26, SHIRT))
def head(c, w, h):
    c.save(); c.translate(w / 2, 60); c.scale(1, 1.15); c.arc(0, 0, 48, 0, 6.3); c.restore(); c.set_source_rgb(*SKIN); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
    c.rectangle(42, 100, 26, 28); c.set_source_rgb(*SKIN); c.fill()
    c.arc(w / 2, 44, 48, 3.3, 6.1); c.close_path(); c.set_source_rgb(*HAIR); c.fill()
part('head', 110, 130, head)
for side in 'LR':
    part('arm' + side, 40, 110, lambda c, w, h: rr(c, 3, 3, w - 6, h - 6, 16, SHIRT))
    part('foreArm' + side, 36, 100, lambda c, w, h: rr(c, 3, 3, w - 6, h - 6, 14, SKIN))
    part('hand' + side, 40, 45, lambda c, w, h: rr(c, 3, 3, w - 6, h - 6, 15, SKIN))
    part('leg' + side, 50, 150, lambda c, w, h: rr(c, 3, 3, w - 6, h - 6, 18, PANT))
    part('shin' + side, 44, 140, lambda c, w, h: rr(c, 3, 3, w - 6, h - 6, 16, PANT))
    part('foot' + side, 70, 30, lambda c, w, h: rr(c, 3, 3, w - 6, h - 6, 12, SHOE))
def eyes(open_):
    def f(c, w, h):
        for x in (18, 62):
            if open_: c.arc(x, 12, 7, 0, 6.3); c.set_source_rgb(*INK); c.fill()
            else: c.move_to(x - 8, 12); c.line_to(x + 8, 12); c.set_source_rgb(*INK); c.stroke()
    return f
part('eyes_open', 80, 24, eyes(True)); part('eyes_closed', 80, 24, eyes(False))
MOUTH = {'rest': (14, 2), 'm': (14, 1), 'e': (14, 5), 'a': (12, 10), 'o': (8, 9)}
for k, (rw, rh) in MOUTH.items():
    def f(c, w, h, rw=rw, rh=rh): c.save(); c.translate(20, 10); c.scale(rw, max(rh, 1)); c.arc(0, 0, 1, 0, 6.3); c.restore(); c.set_source_rgb(0.45, 0.12, 0.12); c.fill()
    part('m_' + k, 40, 20, f)
P = [dict(name='torso', img='torso.png', pivot=[70, 210], at=[0, 0], parent=None, z=5),
     dict(name='head', img='head.png', pivot=[55, 125], at=[70, 12], parent='torso', z=8)]
for side, x, zs in (('L', 22, 2), ('R', 118, 9)):
    P += [dict(name='arm' + side, img=f'arm{side}.png', pivot=[20, 12], at=[x, 28], parent='torso', z=zs),
          dict(name='foreArm' + side, img=f'foreArm{side}.png', pivot=[18, 10], at=[20, 98], parent='arm' + side, z=zs),
          dict(name='hand' + side, img=f'hand{side}.png', pivot=[20, 6], at=[18, 92], parent='foreArm' + side, z=zs)]
for side, x, zs in (('L', 45, 3), ('R', 95, 4)):
    P += [dict(name='leg' + side, img=f'leg{side}.png', pivot=[25, 10], at=[x, 205], parent='torso', z=zs),
          dict(name='shin' + side, img=f'shin{side}.png', pivot=[22, 8], at=[25, 140], parent='leg' + side, z=zs),
          dict(name='foot' + side, img=f'foot{side}.png', pivot=[20, 10], at=[22, 132], parent='shin' + side, z=zs)]
json.dump(dict(origin=[0, 480], parts=P, faceSlot='head', face=dict(eyes=[15, 48], mouth=[35, 86]),
               eyes=dict(open='eyes_open.png', closed='eyes_closed.png'), mouths={k: f'm_{k}.png' for k in MOUTH}), open(f'{D}/char.json', 'w'), indent=1)
print('ok')
