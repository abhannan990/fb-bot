"""Timeline of version 2 (the hand crank story). Every time is in seconds and hangs on the narrator's lines (voice.json)."""
import json,os
FPS=30
_p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'voice.json')
J=json.load(open(_p))
L=[l['start'] for l in J['lines']]; LE=[l['end'] for l in J['lines']]
def word(i,w,n=0):
    """start of the n-th word beginning with w in line i (1-based)"""
    h=[x['s'] for x in J['lines'][i-1]['words'] if x['w'].lower().startswith(w)]; return h[n]
END=J['end']; N=int(round(END*FPS))
def t(f): return (f-1)/FPS
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
# cuts
C_CRANK=word(1,'fifty')-.12              # close on the crank
C_OPEN=L[2]-.10                          # hull slides open
C_NINE=word(3,'nine')-.10                # engine alone, nine cylinders
C_OIL=word(4,'and')-.10                  # close on the bottom cylinders
C_HIT=L[4]-.10                           # one cylinder
C_SLOW=L[5]-.10                          # by hand
C_LAST=L[6]-.10                          # crank again, counter to 50
C_END=word(7,'and')-.05                  # whole tank, engine running
START=word(5,'start'); WALL=word(5,'wall'); SNAP=word(5,'snaps')
JAM=word(6,'jammed'); PLUG=word(6,'took'); DRAIN=word(6,'let')
S0,SC,SX=5.0,6.05,.27                    # engine position at rest, where the piston meets the oil, how far it goes on when the rod snaps
FAST=180.
def s(x):
    if x<START: return S0
    if x<C_SLOW:
        if x<WALL: return S0+(SC-S0)*((x-START)/(WALL-START))**1.7
        if x<SNAP: return SC+.012*((int(x*30)%2)*2-1)*(1 if x<WALL+.45 else .4)
        return SC+SX*(1-(1-min(1,(x-SNAP)/.16))**3)
    a=L[5]+.25
    if x<JAM: return S0+(SC-S0)*ease((x-a)/(JAM-a)) if x>a else S0
    if x<DRAIN+1.0: return SC-.03*abs(__import__('math').sin((x-JAM)*9))*(x<JAM+.7)
    if x<C_END: return SC+1.5*(x-DRAIN-1.0)
    return SC+(x-C_END)*FAST
def fast(x): return x>=C_END
def fill(x):
    """how full of oil the bottom cylinder is, 0..1"""
    if x<C_OIL+.25: return 0
    if x<C_HIT: return ease((x-C_OIL-.25)/(C_HIT-C_OIL-.5))
    if x<DRAIN: return 1
    return max(0,1-(x-DRAIN)/1.35)
def plug(x): return ease((x-PLUG)/(DRAIN+.05-PLUG)) if x>=C_SLOW else 0
def turns(x):
    """hand crank turns shown on the counter"""
    if x<C_OPEN: return 1.35*x
    if x>=C_LAST: return 50-1.9*max(0,(C_END-.15-x))
    return 0
def opened(x):
    """0 = hull whole, 1 = hull cut open"""
    if x<C_OPEN+.1: return 0
    if x<C_END: return ease((x-C_OPEN-.1)/.9)
    return 1-ease((x-C_END-.9)/1.0)
def mode(x): return 'tank' if x<C_NINE or x>=C_LAST else 'engine'
