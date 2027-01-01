"""in-between 3D frames by optical flow, so a shot played at another speed does not judder. python3 between.py LIST k n"""
import sys,cv2,numpy as np,os
L=[l.split() for l in open(sys.argv[1])][int(sys.argv[2])::int(sys.argv[3])];os.makedirs('/tmp/ip',exist_ok=True);cv2.setNumThreads(1)
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);Y,X=np.mgrid[0:1080,0:1920].astype(np.float32);near=0
for i,a,b,q,s in L:
    q=float(q);A=cv2.imread(a);B=cv2.imread(b)
    if A.shape[1]!=1920:A=cv2.resize(A,(1920,1080),interpolation=cv2.INTER_CUBIC);B=cv2.resize(B,(1920,1080),interpolation=cv2.INTER_CUBIC)
    g=[cv2.resize(cv2.cvtColor(k,6),(640,360),interpolation=cv2.INTER_AREA) for k in(A,B)];f=D.calc(g[0],g[1],None);h=D.calc(g[1],g[0],None)
    f=cv2.resize(f,(1920,1080))*3;h=cv2.resize(h,(1920,1080))*3
    P=cv2.remap(A,X-q*f[...,0],Y-q*f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);Q=cv2.remap(B,X-(1-q)*h[...,0],Y-(1-q)*h[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if cv2.absdiff(cv2.resize(P,(480,270),interpolation=3),cv2.resize(Q,(480,270),interpolation=3)).mean()>7:near+=1;O=A if q<.5 else B
    else:O=cv2.addWeighted(P,1-q,Q,q,0) if .25<q<.75 else (P if q<.5 else Q)
    cv2.imwrite(f'/tmp/ip/{int(i):05d}.jpg',O,[1,95])
print('made',len(L),'kept nearest',near)
