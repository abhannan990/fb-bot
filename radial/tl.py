import math  # shared timeline: 120 BPM at 30 fps; s = spark index (80 deg of crank each)
FPS=30; FB=15; BEATS=52; N=BEATS*FB
FAST=90.0
LN=math.log(FAST)
def rate(b):
    if b<4 or b>=42: return FAST
    if b<8: return FAST**(1-(b-4)/4)
    if b<13: return 1.0
    if b<18: return 0.5
    if b<20: return 1.0
    if b<36: return 1.0
    return FAST**((b-36)/6)
def s(b):
    if b<4: return -5-4*(FAST-1)/LN-(4-b)*FAST
    if b<8:
        x=(b-4)/4; return -5-4*(FAST**(1-x)-1)/LN
    if b<13: return b-13.0
    if b<18: return (b-13)*0.5
    if b<20: return 2.5+(b-18)
    if b<36: return b-20.0
    if b<42: return 16+6*(FAST**((b-36)/6)-1)/LN
    return 16+6*(FAST-1)/LN+(b-42)*FAST
def beat(f): return (f-1)/FB
def phase(j,b):
    n=(5*j)%9
    return ((s(b)-n)%9)*80
