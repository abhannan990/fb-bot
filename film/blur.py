# natural camera blur from optical flow (half shutter): blur.py IN OUT CUTS
import cv2,sys,glob,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
a,b=sys.argv[1:3];cuts={int(x) for x in sys.argv[3].split(',')};os.makedirs(b,exist_ok=True);F=sorted(glob.glob(a+'/*.jpg'));cv2.setNumThreads(1)
def go(i):
    im=cv2.imread(F[i]);h,w=im.shape[:2];j=i+1 if i+1<len(F) and i+1 not in cuts else i-1;sg=1 if j>i else -1
    g=lambda k:cv2.cvtColor(cv2.resize(cv2.imread(F[k]),(w//3,h//3),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);fl=d.calc(g(i),g(j),None)*3*sg
    m=np.linalg.norm(fl,axis=2,keepdims=True);fl*=np.minimum(1,90/(m+1e-3));fl=cv2.GaussianBlur(cv2.resize(fl,(w,h)),(0,0),5)
    X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'));N=9;ac=np.zeros((h,w,3),'f4')
    for k in range(N):q=(k/(N-1)-.5)*.42;ac+=cv2.remap(im,X+fl[...,0].astype('f4')*q,Y+fl[...,1].astype('f4')*q,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    cv2.imwrite(f'{b}/{i:04d}.jpg',ac/N,[1,95])
with ThreadPoolExecutor(4) as e:list(e.map(go,range(len(F))))
