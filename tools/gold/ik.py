import numpy as np
from anim import *
def ik_arm(RR,hip,q,target,pole,w=1.,handdir=None):
    """2-bone IK in character space: put hand_q at target (world=character space here)"""
    if w<=0:return RR
    R,P=fk(RR,hip);s_=P[BI['upperarm_'+q]];e_=P[BI['lowerarm_'+q]];h_=P[BI['hand_'+q]]
    a=np.linalg.norm(e_-s_);b=np.linalg.norm(h_-e_);t=np.asarray(target,float);d=t-s_;L=np.clip(np.linalg.norm(d),1e-3,a+b-1e-3);dn=d/np.linalg.norm(d)
    ca=(a*a+L*L-b*b)/(2*a*L);ang=np.arccos(np.clip(ca,-1,1));pl=np.asarray(pole,float)-s_;pl=pl-dn*(pl@dn);pl/=np.linalg.norm(pl)+1e-9
    ed=dn*np.cos(ang)+pl*np.sin(ang);E=s_+ed*a;fd=nz(s_+dn*L-E)
    for bn,dv in(('upperarm_'+q,ed),('lowerarm_'+q,fd),('hand_'+q,handdir if handdir is not None else fd)):
        RR[bn]=lerpR(RR[bn],mr(T[BI[bn]]-H[BI[bn]],nz(dv)),w)
    return RR
