"""one face language for every rig: brow -1 angry..1 sad, up brow lift, smile -1..1, jaw 0..1, lid 0..1 closed, look (x,z) metres"""
from act import *
def face(R,w,brow=0,up=0,smile=0,jaw=0,wide=0,lid=0,look=(0,0),low=0):
    if w in('voss','crane'):
        for n,g in(('.L',1),('.R',-1)):
            R.rot('MSTR-Eyebrow'+n,0,0,g*(.32*max(0,brow)-.30*max(0,-brow)));R.loc('MSTR-Eyebrow'+n,-.004*g*max(0,-brow),0,.013*up+.004*max(0,brow)-.008*max(0,-brow))
            R.loc('MSTR-Eyelid_Upper'+n,0,0,-.030*lid+.003*up-.004*max(0,-brow));R.loc('MSTR-Eyelid_Lower'+n,0,0,.005*low)
            R.loc('ACT-Lips_Corner'+n,g*(.012*max(0,smile)-.004*max(0,-smile)+.004*wide-.005*jaw*(1-wide)),0,.014*max(0,smile)-.012*max(0,-smile))
        R.rot('Jaw',.27*jaw);R.loc('MSTR-Lip_Bottom',0,0,-.008*wide);R.loc('MSTR-Lip_Top',0,0,.004*wide)
    else:
        for n,g in(('.L',1),('.R',-1)):
            R.rot('MSTR-Eyebrow'+n,0,0,g*(.30*max(0,brow)-.20*max(0,-brow)));R.loc('MSTR-Eyebrow'+n,-.004*g*max(0,-brow),0,.012*up+.006*max(0,brow)-.007*max(0,-brow))
            R.loc('ACT-Eyelid_Upper'+n,0,0,-.040*lid+.003*up);R.loc('ACT-Eyelid_Lower'+n,0,0,.005*low)
            R.loc('ACT-Lips_Corner'+n,g*(.010*max(0,smile)-.003*max(0,-smile)-.005*jaw*(1-wide)+.003*wide),0,.012*max(0,smile)-.008*max(0,-smile))
        R.rot('MSTR-Jaw',.22*jaw)
    R.loc('TGT-Eyes',look[0],0,look[1])
WR={'voss':'IK-Wrist','crane':'IK-Wrist','rosa':'IK-Hand','dana':'IK-Hand'}
def rigof(w):
    if w=='mia':return Rig('RIG-Mia',{'L':('hand_ik_ctrl_L',(.8,0,-.55),(-.55,0,-.8)),'R':('hand_ik_ctrl_R',(-.8,0,-.55),(.55,0,-.8))},'master')
    n={'voss':'RIG-Snow','crane':'RIG-Snow','rosa':'RIG-rain','dana':'RIG-rain'}[w];return Rig(n,{'L':(WR[w]+'.L',(1,0,0),(0,0,-1)),'R':(WR[w]+'.R',(-1,0,0),(0,0,-1))})
def fing(R,w,side,a):
    p='FK-Finger_' if w in('voss','crane') else 'FK-'
    for n,k in(('Index',.8),('Middle',.95),('Ring',1.05),('Pinky',1.15)):
        for i in(1,2,3):R.curl(f'{p}{n}{i}.{side}',a*k*(.8 if i==1 else 1))
    for i in(2,3):R.curl(f'{p}Thumb{i}.{side}',a*.5)
