"""War Daddy edit plan. P[pid] = list of (sentence_index, kind, params): a shot starts at that sentence and runs until the next item
(several items on one sentence split it evenly). kind '3d' = wd3d clip; else a 2D card from shots.py. OV[(pid, sentence)] = text overlay."""
import json, math, os
from shots import AMB, CY, WHITE, RED
R = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "route.json")))
PI = math.pi

def S(set_, p0, p1, l0, l1=None, f0=40, f1=None, o=None, build=None, shake=None, **k):
    d = dict(set=set_, cam=dict(p0=p0, p1=p1, l0=l0, l1=l1 or l0, f0=f0, f1=f1 or f0), o=o or {}, **k)
    if build: d["build"] = build
    if shake is not None: d["shake"] = shake
    return d
def T(spec): return ("3d", spec)
# ---- set builds (same dict = same built set)
BASE = dict(kind="base", tod="grey", tanks=[[0, 0, 0]], jeep=[-5, 3.2, 0], men=[[-4.4, 4.9, PI], [6, -5, PI / 2], [9, -7, PI / 2]], smokes=[[70, -50, 4], [-40, -80, 3]])
CREW = dict(kind="base", tod="grey", tanks=[[0, 0, 0]], crew=5, smokes=[[70, -50, 4]])
DUSK = dict(kind="base", tod="dusk", tanks=[[0, 0, 0]], jeep=[-5, 3.2, 0], helmet=1)
HEDGE = dict(kind="hedge", tod="day", tanks=[[-5, 0, 0]], crew=5, blasts=[[3, 5.4, 1.6, .5]])
HEDGE2 = dict(kind="hedge", tod="day", tanks=[[0, 0, 0]], crew=5, smokes=[[.6, 0, 1.6]])
ROAD = dict(kind="road", tod="day", village=1, tanks=[[-10, 0, 0]], p38=1, crew=5, blasts=[[8, 14, 1, 1.2], [-2, -15, 1, 1.4]])
COL = dict(kind="road", tod="day", tanks=[[0, 0, 0], [-15, 0, 0], [-30, 0, 0], [-45, 0, 0], [-60, 0, 0]], names=["IN THE MOOD"], cmdr=[-.35, -.25, 1.85])
RAV = dict(kind="ravine", tod="grey", tanks=[[22, 0, 0], [8, 0, 0], [-6, 0, 0]], names=["IN THE MOOD", "", ""], crater=[17.5, 0], teeth=50,
           men=[[24, -3, PI / 2], [25, -4, PI / 2], [23.5, -5, PI / 2]], smokes=[[90, -30, 5]])
RAVW = dict(RAV, men=[[16, 3.5, PI], [14, 4.5, PI], [12.5, 3, PI], [13, -3.5, PI / 2]], smokes=[[17.5, 0, 2.2], [90, -30, 5]])
MAP = dict(route=R["route"], marks=[[*R["marks"][k], k] for k in R["marks"]])
def MAPO(n=None, grow=None, marks=None):
    rt = R["route"][: n or len(R["route"])]; mk = [m for m in MAP["marks"] if not marks or m[2] in marks]
    return dict(route=rt, marks=mk, grow=grow)
BACKED = dict(back=[0, .01], tip=[0, .01], tipY=-1.0, backD=4.5, hide=[1, 2])

SRC = {k: "WIKIPEDIA · HISTORYNET · MILITARY TIMES" for k in "abdefghij"}
SRC["c"] = "WIKIPEDIA · MILITARY TIMES · FURY (2014) IS A WORK OF FICTION"
OV = {
 ("a1", 0): ("big", "19 SEPTEMBER 1944", "GERMANY, NEAR AACHEN"),
 ("a1", 3): ("tag", "PAUL KING, 20", "FROM TENNESSEE · LOADER FOR ONE DAY"),
 ("a2", 0): ("tag", "\"IN THE MOOD\"", "M4 SHERMAN · 3RD ARMORED DIVISION"),
 ("a2", 3): ("big", "\"NO SPEARHEADING TODAY, POOL.\"", "THE ORDER HE HATED"),
 ("a3", 0): ("big", "81 DAYS", "AT THE FRONT OF THE COLUMN"),
 ("b1", 0): ("tag", "LAFAYETTE G. POOL", "BORN 1919 · ODEM, TEXAS"),
 ("b2", 3): ("tag", "THE ARMY'S NEW M3 TANK", "HE CHOSE THE TANK OVER THE TITLE"),
 ("c1", 1): ("tag", "WILBERT RICHARDS", "DRIVER"), ("c1", 2): ("big", "\"BABY\"", "THE DRIVER"),
 ("c1", 3): ("tag", "WILLIS OLLER", "GUNNER"), ("c1", 4): ("big", "\"GROUND HOG\"", "THE GUNNER"),
 ("c1", 5): ("tag", "BERT CLOSE", "BOW GUNNER"), ("c1", 6): ("big", "\"SCHOOL BOY\"", "THE BOW GUNNER"),
 ("c1", 7): ("tag", "DEL BOGGS", "LOADER"), ("c1", 8): ("big", "\"JAILBIRD\"", "THE LOADER"),
 ("c2", 3): ("big", "\"WAR DADDY\"", "SERGEANT LAFAYETTE POOL"),
 ("c3", 0): ("big", "FURY (2014)", "A FILM · ITS STORY IS MADE UP"),
 ("d1", 0): ("big", "JUNE 1944", "NORMANDY, FRANCE"),
 ("d2", 4): ("tag", "SHERMAN No. 2", "SAME NAME: IN THE MOOD"),
 ("e1", 3): ("tag", "P-38 LIGHTNING", "AN AMERICAN FIGHTER-BOMBER"),
 ("e2", 2): ("tag", "SHERMAN No. 3", "SAME NAME AGAIN"),
 ("f2", 0): ("words", ["12 TANKS", "258 VEHICLES AND GUNS"]),
 ("f3", 0): ("big", "WARTIME CLAIMS", "NOT EVERY ONE CAN BE CHECKED"),
 ("g1", 0): ("big", "3:00 PM", "MUNSTERBUSCH, NEAR STOLBERG"),
 ("g1", 2): ("tag", "THE SIEGFRIED LINE", "GERMANY'S WESTERN DEFENCES"),
 ("g3", 5): ("big", "\"BACK HER UP, BABY!\"", "POOL TO HIS DRIVER"),
 ("g4", 2): ("tag", "PAUL KING", "KILLED IN ACTION · 19 SEPTEMBER 1944"),
 ("h1", 4): ("big", "\"SOMEBODY TAKE CARE OF MY TANK.\"", "LAFAYETTE POOL"),
 ("i1", 1): ("big", "22 MONTHS", "IN HOSPITALS"),
 ("i3", 0): ("big", "19 SEPTEMBER 1949", "FIVE YEARS TO THE DAY"),
 ("i3", 1): ("big", "19 SEPTEMBER 1960", "HE RETIRES"),
 ("j1", 0): ("tag", "LAFAYETTE G. POOL", "1919 – 1991"),
}
P = {
"a1": [
 (0, "3d", S("field", [-34, 1.3, 20], [-28, 1.5, 16], [0, 1.6, 0], f0=36, build=BASE, o=dict(menWalk=[0, .5, .4]))),
 (1, "3d", S("field", [-22, 10, -22], [-15, 7.5, -15], [0, 1, 0], f0=40, build=BASE)),
 (2, "3d", S("field", [-16, 1.1, 8], [-13, 1.2, 8.5], [-9, 1, 3], [-5, 1.2, 3], f0=34, build=BASE, o=dict(jeepIn=[-50, 2.6]))),
 (3, "3d", S("field", [-.5, 1.9, 13], [-1, 1.9, 12], [-4.4, 1.3, 4.9], f0=34, build=BASE, o=dict(menWalk=[.35]))),
 (5, "3d", S("field", [-10, 2.2, 12], [-9, 2.1, 11], [-.2, 1.9, 0], f0=36, build=BASE, o=dict(menWalk=[.35]))),
],
"a2": [
 (0, "3d", S("field", [-1.2, 1.45, 6.2], [-.7, 1.38, 4.6], [-.2, 1.32, 1.3], f0=36, build=BASE)),
 (1, "3d", S("field", [-9, 1.3, 7], [-10, 1.4, 7.5], [-5, 1.3, 3.2], f0=34, build=BASE)),
 (2, "3d", S("field", [12, 2.4, 10], [10, 2.7, 8], [0, 2.4, 0], f0=38, build=BASE, o=dict(menWalk=[0, .6, .5]))),
 (3, "3d", S("field", [6.5, .6, 4], [5.4, .7, 3.4], [0, 2.6, 0], f0=32, build=BASE)),
],
"a3": [
 (0, "3d", S("maptable", [-.2, 1.9, 1.5], [.3, 1.7, 1.2], [0, .8, 0], f0=40, o=MAPO(grow=[0, 3.5]))),
 (1, "3d", S("field", [-14, 3, .6], [-11, 3, .4], [25, 1, 0], f0=40, build=BASE)),
 (2, "3d", S("field", [-12, 1.4, 12], [-9, 1.5, 9], [0, 2, 0], f0=38, build=BASE, exp=.75, tint=[1.05, .92, .85])),
],
"b1": [
 (0, "3d", S("town", [-10, 1.7, 1], [-5, 1.9, 1.2], [14, 12, -26], f0=50)),
 (1, "3d", S("town", [7, 1.2, 9], [8, 1.2, 8.5], [4, .8, 4.5], f0=40, o=dict(twins=1))),
 (2, "3d", S("town", [34, 2, -2], [26, 2.2, -2], [0, 2, 0], f0=42)),
 (3, "3d", S("gym", [-3.5, 1.6, 6], [-3.9, 1.55, 5.4], [-6.4, 1.6, 3], f0=40, o=dict(punch=1))),
],
"b2": [
 (0, "3d", S("gym", [-1, 1.6, 8], [-1.8, 1.6, 7.4], [-6.4, 1.6, 3], f0=40, o=dict(punch=1))),
 (1, "3d", S("gym", [6.2, 3.3, -6.8], [6.05, 3.4, -8.3], [6, 3.4, -11.8], f0=36)),
 (2, "3d", S("gym", [-6.4, 1.5, -7.2], [-7, 1.25, -7.9], [-8.2, .9, -9], f0=40, o=dict(boxer=False))),
 (3, "3d", S("gym", [10.3, 3.3, -8.6], [10.1, 3.4, -9.9], [10, 3.4, -11.8], f0=38)),
],
"b3": [
 (0, "3d", S("knox", [9, 2.4, 6], [7.5, 2.2, 5], [0, 1.5, -3], f0=40, build=dict(kind="shop"))),
 (1, "3d", S("field", [8.5, .9, 1.2], [7.6, .9, 1], [0, 2.2, 0], f0=34, build=CREW)),
 (2, "3d", S("field", [-30, 4, 14], [-26, 4.4, 12], [0, 1, 0], f0=40, build=COL, o=dict(speed=2.2))),
 (3, "3d", S("field", [14, .8, -3], [11, .9, -2], [0, 2, 0], f0=34, build=COL, o=dict(speed=2.2))),
],
"c1": [
 (0, "3d", S("field", [-1, 1.7, 15], [-.6, 1.6, 12.5], [0, 1.3, 2], f0=40, build=CREW, o=dict(crewLine=1))),
 (1, "3d", S("field", [-5, 1.6, 11], [-4.4, 1.6, 10.4], [-1.5, 1.2, 3.2], f0=32, build=CREW, o=dict(crewLine=1))),
 (3, "3d", S("field", [3, 1.3, 11], [2.4, 1.3, 10.6], [-.5, 1.2, 3.2], f0=32, build=CREW, o=dict(crewLine=1))),
 (5, "3d", S("field", [-3, 2.4, 12], [-2, 2.3, 11.4], [.5, 1.2, 3.2], f0=32, build=CREW, o=dict(crewLine=1))),
 (7, "3d", S("field", [6, 1.6, 10], [5.4, 1.6, 9.6], [1.5, 1.2, 3.2], f0=32, build=CREW, o=dict(crewLine=1))),
],
"c2": [
 (0, "3d", S("field", [-1, 1.4, 5.2], [-.7, 1.38, 4.4], [-.2, 1.32, 1.3], f0=36, build=CREW, o=dict(paint=[.3, 3.2]))),
 (1, "3d", S("field", [-.3, 1.35, 4.2], [-.2, 1.33, 3.6], [-.2, 1.32, 1.3], f0=34, build=CREW)),
 (2, "3d", S("field", [4, 4.6, 4], [3, 4.4, 3.2], [0, 2.5, 0], f0=38, build=CREW, o=dict(crewLine=1))),
],
"c3": [
 (0, "3d", S("field", [-14, 1.2, 9], [-12, 1.3, 7.6], [0, 2, 0], f0=36, build=DUSK)),
 (1, "3d", S("field", [9, 3.5, -9], [7, 3.2, -8], [0, 1.6, 0], f0=36, build=DUSK)),
 (2, "3d", S("maptable", [.6, 1.6, 1.4], [.2, 1.5, 1.1], [-.2, .8, .1], f0=40, o=MAPO())),
],
"d1": [
 (0, "3d", S("maptable", [-1.3, 1.5, 1.2], [-1.1, 1.3, 1.0], [-1.3, .8, .25], f0=40, o=MAPO(1, marks=["VILLIERS-FOSSARD"]))),
 (2, "3d", S("field", [-40, 14, .5], [-22, 9, .3], [10, 0, 0], f0=42, build=HEDGE, o=dict(speed=1.2))),
 (3, "3d", S("field", [-16, 2, 2.6], [-14, 1.9, 2.4], [-3, 1.8, 0], f0=36, build=HEDGE, o=dict(speed=1.5, bl=[1.2], hit=[1.5], shudder=[1.5]))),
],
"d2": [
 (0, "3d", S("field", [3.5, 4.4, 3.6], [3, 4.3, 3.2], [0, 2.6, 0], f0=38, build=HEDGE2, o=dict(bail=.2))),
 (1, "3d", S("field", [-9, 2.2, -3], [-8, 2.1, -2.8], [0, 1.6, -2], f0=40, build=HEDGE2, o=dict(bail=.4))),
 (3, "3d", S("field", [-14, 1.6, -3], [-12, 1.7, -2.6], [0, 1.6, -2], f0=40, build=HEDGE2, o=dict(bail=-6))),
 (4, "3d", S("field", [-1, 1.4, 5.2], [-.7, 1.38, 4.4], [-.2, 1.32, 1.3], f0=36, build=CREW, o=dict(paint=[.8, 3]))),
],
"e1": [
 (0, "3d", S("field", [18, .8, 2.4], [16, .9, 2.4], [-4, 1.8, 0], f0=36, build=ROAD, o=dict(speed=2.2))),
 (1, "3d", S("field", [-24, 2.5, 7], [-22, 2.6, 6], [-4, 1.5, 0], f0=40, build=ROAD, o=dict(speed=2.2, bl=[.4, 1.3]))),
 (2, "3d", S("field", [-4, 1.4, 6], [-4, 1.4, 6], [-30, 30, -20], [20, 14, 0], f0=46, follow=1, build=ROAD, o=dict(p38=[0, 3.6], p38a=[-120, 50, -40], p38b=[80, 25, 10], dive=0))),
 (3, "3d", S("field", [0, 1.8, 3], [0, 1.8, 3], [-20, 16, -6], [30, 8, 4], f0=26, follow=1, build=ROAD, o=dict(p38=[0, 3.4], p38a=[-70, 26, -30], p38b=[70, 12, 24], dive=4))),
 (4, "3d", S("field", [-26, 2, 6], [-22, 2.2, 5], [-6, 1.5, 0], f0=40, build=ROAD, o=dict(speed=1, p38=[0, 2.4], p38a=[-90, 40, -10], p38b=[40, 4, 0], dive=6))),
],
"e2": [
 (0, "3d", S("field", [-18, 1.6, 8], [-15, 1.7, 7], [-8, 1.6, 0], f0=36, build=ROAD, o=dict(hit=[.3], shudder=[.3], p38=[0, 1.6], p38a=[-60, 25, -6], p38b=[60, 18, 6], dive=0))),
 (1, "3d", S("field", [-24, 2.8, -9], [-22, 2.6, -8], [-10, 1.5, -1.5], f0=40, build=ROAD, o=dict(bail=-.5, hit=[-3]))),
 (2, "3d", S("field", [4, 1, 5], [3, 1.05, 4.2], [0, 2, 0], f0=36, build=CREW, o=dict(paint=[.2, 1.2]))),
 (3, "3d", S("field", [-.3, 1.35, 4.2], [-.2, 1.33, 3.4], [-.2, 1.32, 1.3], f0=34, build=CREW)),
],
"f1": [
 (0, "3d", S("field", [20, 12, 26], [10, 10, 20], [-20, 0, 0], f0=40, build=COL, o=dict(speed=2.4))),
 (1, "3d", S("maptable", [.4, 1.9, 1.4], [.7, 1.7, 1.0], [.5, .8, -.2], f0=40, o=MAPO(6, grow=[0, 3], marks=["VILLIERS-FOSSARD", "FROMENTAL", "MONS"]))),
 (2, "3d", S("field", [5, 3.6, 4.5], [4.4, 3.5, 4.1], [0, 3, 0], f0=34, build=COL, o=dict(speed=2.4), linear=True, rel=1)),
 (3, "3d", S("field", [-10, 32, -18], [4, 32, -16], [0, 0, 0], [8, 0, 0], f0=40, build=COL, o=dict(speed=2.4), linear=True, rel=1)),
],
"f2": [
 (0, "3d", S("field", [10, 1.4, 9], [6, 1.6, 8], [-15, 2, 0], f0=40, build=COL, o=dict(speed=2.4), rel=1)),
 (1, "s_bignum", dict(value=1000, suffix="+", label_s="GERMAN SOLDIERS KILLED", sub="AS CREDITED TO THE CREW BY SEPTEMBER 1944", tint=(44, 34, 22))),
 (2, "s_bignum", dict(value=250, label_s="CAPTURED", sub="AS CREDITED TO THE CREW", col=CY, tint=(44, 34, 22))),
],
"f3": [
 (0, "3d", S("maptable", [.5, 1.4, 1.3], [.1, 1.3, 1.0], [0, .8, 0], f0=40, o=MAPO(7))),
 (2, "3d", S("field", [-16, 1.3, 10], [-14, 1.4, 8.5], [0, 2, 0], f0=36, build=DUSK)),
],
"f4": [
 (0, "3d", S("field", [10, 2.2, 10], [8, 2.3, 9], [0, 2, 0], f0=38, build=BASE, o=dict(menWalk=[0, .5, .4]))),
 (1, "3d", S("field", [-8, 1.3, 7.5], [-8.5, 1.35, 7.2], [-5, 1.2, 3.2], f0=32, build=BASE)),
],
"g1": [
 (0, "3d", S("field", [-30, 3, 14], [-26, 3.2, 12], [10, 1, 0], f0=40, build=RAV)),
 (1, "3d", S("maptable", [1.2, 1.4, .3], [1.05, 1.25, .2], [1.2, .8, -.35], f0=40, o=MAPO(marks=["STOLBERG"]))),
 (2, "3d", S("field", [40, 4, -12], [44, 3.6, -10], [52, 0, 4], f0=40, build=RAV)),
 (3, "3d", S("field", [20, 4.2, .6], [21.5, 4.2, .5], [80, 3, 0], f0=40, build=RAV)),
],
"g2": [
 (0, "3d", S("field", [34, -4, 6], [34, -4.4, 4], [20, 2.4, 0], f0=40, build=RAV)),
 (1, "3d", S("field", [16, 2, -10], [18, 2.2, -9], [27, 0, -3], f0=40, build=RAV, o=dict(menWalk=[.9, .8, .85]))),
],
"g3": [
 (0, "3d", S("field", [10, 2.6, -8], [12, 2.6, -7], [18, 1.5, 24], f0=40, build=RAV, o=dict(guns=[.4, 1.1, 1.8]))),
 (2, "3d", S("field", [25, 4.2, -3.5], [24.5, 4.1, -3.1], [22, 2.6, 0], f0=36, build=RAV)),
 (3, "3d", S("field", [20, 4.4, 3.4], [20.4, 4.3, 3], [22, 2.4, 0], f0=36, build=RAV, exp=.85)),
 (4, "3d", S("field", [28, 1.2, 2.5], [27, 1.3, 2.2], [22, 1.8, 0], f0=34, build=RAV, o=dict(guns=[1, 10, 10]))),
 (5, "3d", S("field", [10, 1.5, 9], [11, 1.5, 8], [21, 1.8, 0], f0=36, build=RAV, o=dict(back=[.6, 4], backD=1.5, guns=[.2, 1.2, 10]))),
],
"g4": [
 (0, "3d", S("field", [27, 2.6, 5], [26.6, 2.6, 4.6], [22, 2.2, 0], f0=34, build=RAV, o=dict(hit=[.5], shudder=[.5], guns=[.3, 10, 10]), shake=.03)),
 (1, "3d", S("field", [25.5, 2.9, 2.2], [24.8, 2.75, 1.8], [23.3, 2.3, 0], f0=34, build=RAV, o=dict(hit=[-1.5]), exp=.85)),
 (2, "3d", S("field", [19, 2.5, 7], [19.2, 2.6, 6.4], [22, 2.4, 0], f0=36, build=RAV, o=dict(hit=[-4]), exp=.6, tint=[.95, .9, .9])),
 (3, "3d", S("field", [12, 2, 10], [13, 2, 9], [22, 1.6, 0], f0=40, build=RAV, o=dict(hit=[-6]), exp=.8)),
 (4, "3d", S("field", [23, 3.4, -4], [22.8, 3.3, -3.5], [22, 2.4, 0], f0=34, build=RAV, exp=.6, tint=[1, .9, .88])),
],
"g5": [
 (0, "3d", S("field", [28, 1.6, 6], [27, 1.7, 5.4], [22, 2.2, 0], f0=36, build=RAV, o=dict(hit=[.4], shudder=[.4], guns=[.2, 10, 10]), shake=.03)),
 (1, "3d", S("field", [12, 1.8, 10], [13, 1.9, 9], [18, 1, 0], f0=40, build=RAV, o=dict(back=[.2, 2.4], backD=4.5, tip=[1.6, 3.4], tipY=-1.0, hit=[-3]))),
],
"h1": [
 (0, "3d", S("field", [5, 3, 14], [6, 3, 13], [15, 1, 2], f0=38, build=RAVW, o=dict(BACKED), exp=.8)),
 (1, "3d", S("field", [1, 3, 16], [2, 3, 15], [15, 1, 3.5], f0=36, build=RAVW, o=dict(BACKED, menWalk=[0, 0, 0, .8]))),
 (2, "3d", S("field", [21, 2, 12], [20.5, 2, 11], [14.5, .7, 3.8], f0=34, build=RAVW, o=dict(BACKED))),
 (3, "3d", S("field", [-4, 2.4, 12], [-3, 2.4, 11.5], [12, 1.2, 3], f0=40, build=RAVW, o=dict(BACKED, menWalk=[-.6, -.6, -.6, 0]))),
 (4, "3d", S("field", [4, 2, 9], [5, 2, 8.5], [17.5, 1.2, 0], f0=36, build=RAVW, o=dict(BACKED), exp=.7)),
],
"h2": [
 (0, "3d", S("field", [22, 2.4, 13], [21.5, 2.4, 12.4], [16, 1.3, 3.5], f0=34, build=RAVW, o=dict(BACKED), exp=.8)),
 (1, "3d", S("field", [8, 2, 10], [9, 2, 9], [17.5, 1, 0], f0=40, build=RAVW, o=dict(BACKED, menWalk=[0, 0, 0, .5]), exp=.65, tint=[1.05, .92, .85])),
],
"i1": [
 (0, "3d", S("hosp", [-9, 1.4, 1], [-8, 1.45, .2], [-4, .9, -4.6], f0=36)),
 (1, "3d", S("hosp", [-4.4, 1.9, -5], [-4.2, 2.1, -5.6], [-4, 2.2, -6.83], f0=40, o=dict(cal=2.6))),
 (1, "3d", S("hosp", [-4, 1.5, 3], [-2, 1.5, 3], [-9, 1, -1], [-4, 1, -1], f0=40, o=dict(walk=1))),
],
"i2": [
 (0, "3d", S("knox", [-6, 1.6, 20], [-2, 1.8, 18], [0, 4, -14], f0=40, build=dict(kind="out"))),
 (1, "3d", S("knox", [9, 1.4, 12], [8, 1.5, 11], [-6, 1.4, 5], f0=36, build=dict(kind="out"))),
 (2, "3d", S("knox", [9, 2.4, 6], [7.5, 2.2, 5], [0, 1.5, -3], f0=40, build=dict(kind="shop"))),
],
"i3": [
 (0, "3d", S("knox", [0, 2.2, 9], [0, 2.3, 6], [0, 2.5, -9], f0=40, build=dict(kind="hall"))),
 (0, "3d", S("knox", [8, 3, 4], [6, 2.8, 3], [0, 2, -8], f0=36, build=dict(kind="hall"))),
 (1, "3d", S("knox", [-3, 2, -2], [-2.6, 2.1, -3], [-1.4, 2, -8.2], f0=36, build=dict(kind="hall"))),
 (2, "3d", S("knox", [12, 1.4, 6], [11, 1.6, 5], [10, 7, -2], f0=40, build=dict(kind="out"))),
],
"j1": [
 (0, "3d", S("town", [-6, 1.6, 2], [-3, 1.8, 2], [14, 12, -26], f0=46)),
 (2, "3d", S("knox", [-4, 1.8, 22], [0, 2, 19], [0, 4, -14], f0=40, build=dict(kind="out"))),
],
"j2": [
 (0, "3d", S("field", [-14, 1.4, 10], [-12, 1.5, 8.5], [0, 2, 0], f0=36, build=DUSK)),
 (1, "s_quote", dict(text="There were no heroes. No Rambos. We were a team.", who="LAFAYETTE G. POOL", emph=("heroes.", "team."), tint=(40, 32, 22))),
],
"j3": [
 (0, "3d", S("field", [-2.8, 2.4, 6], [-3.4, 2.2, 5.2], [-5.1, 1.6, 2.85], f0=36, build=DUSK)),
 (1, "3d", S("field", [-4.4, 1.85, 4.6], [-4.6, 1.8, 4.1], [-5.1, 1.55, 2.85], f0=30, build=DUSK)),
 (2, "3d", S("field", [-20, 2.4, 14], [-26, 3, 18], [-2, 1.5, 0], f0=40, build=DUSK, exp=.8)),
],
}
