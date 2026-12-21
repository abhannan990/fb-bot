import os
"""Zimmerit ep2 shot plan: P[(part, i)] = [(kind, params), ...] per spoken line. kind '3d' -> engine builder params (b + p);
other kinds = light-table cards drawn by zm/render.py. Camera coords: world metres; T-34 drives +x along z=0, its camera side is +z
(trench at z~6); the Tiger stands at the origin facing +x with its camera side -z."""
# helpers for cameras
def cam(p0, l0, p1=None, l1=None, ease="io"): return dict(cam=[p0, l0, p1 or p0, l1 or l0], ease=ease)
def east(**k): return ("3d", dict(b="east", p=k))
def tiger(**k): return ("3d", dict(b="tiger", p=k))
def fac(**k): return ("3d", dict(b="factory", p=k))
def mus(**k): return ("3d", dict(b="museum", p=k))
def mh(**k): return ("3d", dict(b="minehero", p=k))
def lt(kind, **k): return (kind, k)

P = {
 ("a", 0): [east(tx0=-14, tv=1.6, **cam([-4, 6, 24], [-6, 1, 0], [2, 4.5, 20], [-3, 1, 0]))],
 ("a", 1): [east(tx0=-9, tv=1.6, man="crouch", mx=1.5, fov=40, **cam([6, 1.4, 13], [-2, 1.2, 0], [7, 1.3, 12.6], [2, 1.2, 0])),
            east(tx0=-3, tv=1.6, follow=1, fov=34, **cam([4, 1.6, 7], [0, 1.6, 0], [3, 1.4, 6.4], [0, 1.4, 0]))],
 ("a", 2): [east(tx0=-2, tv=1.4, man="run", mx=6, fov=38, **cam([9, 1.5, 12], [3, 1.1, 3], [8, 1.4, 11], [2, 1.1, 2]))],
 ("a", 3): [mh(r=1.5, y=0.6)],
 ("a", 4): [east(tx0=0, tv=0.25, man="slap", slap=1.0, mine=1, fov=44, **cam([3.6, 2.4, 5.4], [0.4, 1.4, 1.6], [2.8, 2.0, 4.4], [0.4, 1.4, 1.6], "out")),
            east(tx0=0.3, tv=0.25, mine=1, glow=1, follow=1, fov=30, **cam([2.4, 1.85, 2.6], [0.6, 1.6, 1.3], [2.1, 1.8, 2.3], [0.6, 1.6, 1.3]))],
 ("a", 5): [east(tx0=0.6, tv=0.25, mine=1, knob=0.3, man="flee", follow=1, fov=36, **cam([2.2, 1.8, 2.4], [0.6, 1.6, 1.3], [3.4, 2.0, 4.6], [0.2, 1.4, 1.6], "out"))],
 ("a", 6): [lt("count", n=7, unit="SECONDS", sub="yellow fuse", dur=1.8),
            east(tx0=2.0, tv=0.2, mine=1, blast=0.5, fov=40, shake=0.6, **cam([10, 2.2, 14], [2.5, 1.0, 0], [9.5, 2.1, 13.5], [2.5, 1.2, 0]))],
 ("a", 7): [lt("words", w=["NO GUN.", "NO ROCKET.", "JUST A MAGNET."])],
 ("b", 0): [lt("stat", big="HAFTHOHLLADUNG", sub="the sticky hollow charge", src="Wikipedia: Hafthohlladung")] if not os.path.exists("/tmp/zm/ph/mine.jpg") else [lt("photo", img="mine", title="HAFTHOHLLADUNG", sub="\"sticky hollow charge\"", src="Photo: baku13, CC BY-SA 3.0, Deutsches Panzermuseum", loupe=(0.5, 0.88))],
 ("b", 1): [mh(r=1.2, y=0.15), lt("stat", big="3.5 KG", sub="3 magnets", src="Wikipedia: Hafthohlladung")],
 ("b", 2): [lt("count", n=547000, unit="MADE", sub="1942 to 1944", dur=2.0)],
 ("b", 3): [lt("badge")],
 ("b", 4): [east(tx0=0, tv=0.0, mine=1, glow=1, blast=2.5, shake=0.4, fov=36, dusk=1, **cam([14, 3.2, 16], [0, 1.6, 0], [10, 2.6, 11], [0, 1.8, 0]))],
 ("b", 5): [tiger(dusk=1, fov=34, **cam([-7, 1.2, -9], [0, 1.8, 0], [-6, 1.0, -8], [0, 2.0, 0]))],
 ("b", 6): [tiger(mines=1, mgap=0.22, red=1, fov=40, **cam([4.8, 1.6, -5.0], [0.3, 1.6, -1.5], [-1.6, 2.2, -8.0], [0, 1.4, 0]))],
 ("c", 0): [tiger(fov=40, **cam([-3, 7, -4], [0, 2.2, 0], [-1.2, 4.6, -1.8], [0, 2.2, 0]))],
 ("c", 1): [tiger(fov=34, **cam([10, 1.2, -4], [0, 1.6, 0], [9, 1.0, -6], [0, 1.6, 0])), lt("stat", big="57 TONNES", sub="100 mm of armour at the front", src="Tiger I")],
 ("c", 2): [tiger(fov=30, **cam([0.6, 1.8, -4.2], [0.6, 1.7, -1.5], [0.6, 1.8, -3.4], [0.6, 1.7, -1.5]))],
 ("c", 3): [tiger(stick=0.6, fov=30, **cam([1.9, 1.95, -3.0], [0.6, 1.72, -1.6], [1.6, 1.85, -2.6], [0.6, 1.72, -1.6], "out")), lt("words", w=["1 SOLDIER", "1 MAGNET", "7 SECONDS"])],
 ("c", 4): [tiger(fov=38, **cam([-4, 3.5, -8], [0, 1.4, 0], [-1, 4.5, -9], [0, 1.4, 0]))],
 ("d", 0): [lt("doc", lines=["CHEMISCHE WERKE", "ZIMMER & CO.", "BERLIN"], stamp="1943")],
 ("d", 1): [fac(reveal=1, fov=40, **cam([-6, 2.2, -7], [0, 1.5, 0], [-3, 2.4, -7.5], [1, 1.5, 0]))],
 ("d", 2): [lt("words", w=["THE RECIPE"])],
 ("d", 3): [lt("recipe", upto=2)],
 ("d", 4): [lt("recipe", upto=5)],
 ("d", 5): [fac(grow=1, fov=30, **cam([-1.6, 1.85, -3.0], [-0.4, 1.75, -1.6], [-0.6, 1.8, -2.8], [0.6, 1.7, -1.6]))],
 ("d", 6): [tiger(reveal=1, fov=40, **cam([-9.5, 1.4, -2], [0, 1.3, 0], [-1.2, 1.8, -9.2], [0, 1.3, 0]))],
 ("e", 0): [fac(fov=42, **cam([-8, 4.0, -7], [0, 1.4, 0], [-6, 3.2, -6.5], [0, 1.4, 0]))],
 ("e", 1): [fac(reveal=1, flat=1, fov=34, **cam([-2.5, 1.9, -4.0], [-1, 1.8, -1.6], [-0.5, 1.9, -3.8], [0.5, 1.8, -1.6])), lt("stat", big="2 MM", sub="then wait 4 hours", src="The Tank Museum")],
 ("e", 2): [fac(torch=1, flat=1, fov=32, **cam([-2.2, 1.7, -4.4], [-1.0, 1.9, -2.2], [1.8, 1.8, -4.4], [1.5, 1.9, -2.2]))],
 ("e", 3): [fac(grow=1, fov=28, **cam([-1.4, 1.85, -2.9], [-0.2, 1.75, -1.6], [-0.4, 1.8, -2.6], [0.6, 1.72, -1.6])), lt("stat", big="+4 MM", sub="combed into ridges", src="The Tank Museum")],
 ("e", 4): [fac(torch=1, fov=30, **cam([1.8, 1.8, -4.2], [0.8, 1.9, -2.2], [-1.6, 1.7, -4.2], [-1.0, 1.9, -2.2]))],
 ("e", 5): [lt("men")],
 ("e", 6): [lt("count", n=8, unit="DAYS", sub="to dry without fire", dur=1.6), fac(torch=1, fov=40, **cam([-6, 2.4, -6], [0, 1.6, 0], [-4.5, 2.2, -6.5], [0, 1.6, 0]))],
 ("f", 0): [tiger(paste=1, fov=34, **cam([-3, 1.4, -6], [0.6, 1.7, -1.5], [-1.5, 1.5, -4.5], [0.6, 1.7, -1.5]))],
 ("f", 1): [lt("graph")],
 ("f", 2): [tiger(paste=1, gap=99, fov=24, **cam([1.6, 1.84, -2.35], [0.6, 1.72, -1.6], [1.4, 1.8, -2.2], [0.6, 1.72, -1.6]))],
 ("f", 3): [tiger(paste=1, grow=1, fov=24, **cam([-0.6, 1.78, -2.4], [0.6, 1.72, -1.6], [0.2, 1.76, -2.3], [0.8, 1.72, -1.6]))],
 ("f", 4): [tiger(paste=1, gap=1.3, fov=34, **cam([2.6, 1.7, -4.4], [0.6, 1.5, -1.8], [2.5, 1.3, -4.2], [0.7, 0.8, -1.9], "out"))],
 ("f", 5): [tiger(paste=1, fov=38, **cam([-7, 1.0, -7], [0, 1.6, 0], [-6, 1.2, -8], [0, 1.8, 0]))],
 ("g", 0): [tiger(paste=1, fov=30, dusk=1, **cam([5, 1.0, -6], [0, 2.0, 0], [4.5, 1.1, -6.2], [0, 2.0, 0]))],
 ("g", 1): [lt("flags", rows=[("USA", "no magnetic mines"), ("BRITAIN", "no magnetic mines")])],
 ("g", 2): [lt("words", w=["NO ALLIED ARMY", "IN ANY REAL NUMBER"])],
 ("g", 3): [lt("photo", img="bazooka", title="BAZOOKA", sub="fired from a distance", src="US Army, 1944, public domain", loupe=(0.5, 0.35)), lt("words", w=["BRITISH: PIAT", "NO TOUCHING NEEDED"])],
 ("g", 4): [tiger(paste=1, drive=1.2, follow=1, tx0=-6, fov=38, **cam([2, 1.0, -9], [0, 1.6, 0], [0, 1.2, -8.5], [0, 1.6, 0]))],
 ("g", 5): [tiger(paste=1, fov=40, dusk=1, **cam([-10, 3, -8], [0, 1.3, 0], [-12, 4.5, -10], [0, 1.3, 0]))],
 ("h", 0): [tiger(paste=1, dusk=1, fov=30, **cam([-1.5, 1.8, -4.0], [0.5, 1.8, -1.6], [0.5, 1.8, -3.6], [1.5, 1.8, -1.6]))],
 ("h", 1): [tiger(paste=1, dusk=1, hit=0.6, fov=34, **cam([-3.5, 2.0, -6.0], [-0.4, 1.9, -1.5], [-3.0, 1.9, -5.4], [-0.4, 1.9, -1.5]))],
 ("h", 2): [lt("order", rows=[("9 SEPT 1944", "factories stop"), ("7 OCT 1944", "field units stop")])],
 ("h", 3): [lt("stamp", text="FALSE", sub="hardened Zimmerit does not burn")],
 ("h", 4): [lt("words", w=["ORDER NEVER", "CANCELLED"])],
 ("h", 5): [fac(flat=1, fov=30, **cam([-1.6, 1.8, -3.2], [-0.2, 1.8, -1.6], [-0.8, 1.8, -3.0], [0.4, 1.8, -1.6]))],
 ("h", 6): [tiger(fov=38, drive=1.5, follow=1, tx0=-8, **cam([3, 1.2, -9], [0, 1.6, 0], [1, 1.4, -9], [0, 1.6, 0]))],
 ("i", 0): [mus(fov=40, **cam([-9, 2.2, -7], [0, 1.4, 0], [-7, 1.8, -6], [0, 1.4, 0]))],
 ("i", 1): [lt("photo", img="tiger2a", title="TIGER II", sub="Bovington Tank Museum, today", src="Photo: Hohum, CC BY 3.0", loupe=(0.5, 0.5)),
            mus(fov=26, **cam([-1.5, 1.8, -3.4], [0, 1.8, -1.6], [0.8, 1.8, -3.2], [1.2, 1.8, -1.6]))],
 ("i", 2): [lt("xcards", items=["CAMOUFLAGE?", "GRIP?"])],
 ("i", 3): [lt("words", w=["NEITHER."])],
 ("i", 4): [mus(fov=36, **cam([4, 1.0, -6], [0, 1.6, 0], [2, 0.8, -7], [0, 1.8, 0]))],
 ("i", 6): [east(tx0=-3, tv=1.4, man="run", mx=6, dusk=1, fov=36, **cam([10, 2.4, 13], [3, 1.1, 3], [8.5, 1.9, 11.5], [2, 1.1, 2]))],
 ("i", 7): [east(tx0=0.3, tv=0.0, mine=1, glow=1, dusk=1, fov=34, **cam([2.2, 1.8, 2.4], [0.6, 1.6, 1.3], [10, 7, 14], [0, 1.2, 0], "out"))],
}
SRC = {"a": "Source: Wikipedia, Hafthohlladung", "b": "Source: Wikipedia, Hafthohlladung", "c": "Tiger I: 57 t, 100 mm front", "d": "Source: Wikipedia, Zimmerit",
       "e": "Source: The Tank Museum, Zimmerit and Why", "f": "Source: The Tank Museum", "g": "Source: Wikipedia, Zimmerit", "h": "Source: Wikipedia, Zimmerit", "i": "Source: The Tank Museum"}
STAMP = {("a", 0): ("SUMMER 1943", "EASTERN FRONT")}
