import sys,cv2,glob,json,os,numpy as np
S=sys.argv[1]
for s in 'S2 S4 S6 S12 C1 C3 C4 D8 F6 G13 D5 G2'.split():
    for zf in sorted(glob.glob(f'{S}/{s}_z*.png'))[:1]:
        f=zf[-8:-4]; im=cv2.resize(cv2.imread(f'{S}/{s}_p{f}.jpg'),(640,360)); z=cv2.resize(cv2.imread(zf,-1),(640,360),interpolation=cv2.INTER_NEAREST)/500
        for y in range(30,360,50):
            for x in range(30,640,74): cv2.putText(im,f'{z[y,x]:.1f}',(x-14,y),0,.42,(0,0,0),3); cv2.putText(im,f'{z[y,x]:.1f}',(x-14,y),0,.42,(0,255,255),1)
        cv2.putText(im,s+' '+' '.join(f"{q['who']}:{q['head'][0]:.2f},{1-q['head'][1]:.2f},{q['head'][2]:.1f}" for q in json.load(open(f'{S}/{s}_{f}.json')) if 'head' in q)[:70],(5,352),0,.42,(0,255,0),1); cv2.imwrite(f'/tmp/zs_{s}.png',im)
