import cv2,numpy as np,sys
P='/home/user/fb-bot/witness/grant/photos/'; A='/home/user/fb-bot/reels3/grant/assets/p_'
crops=dict(face=('brady',(0,0,1280,1600)),porch=('last',(130,40,1090,770)),steps=('family_doc',(60,50,1215,960)),wife=('porch',(0,0,1,1)),paper=('library',(0,0,1,1)))
for n,(f,(x0,y0,x1,y1)) in crops.items():
    im=cv2.imread(P+f+'.jpg'); print(n,im.shape)
    if n=='wife': x0,y0,x1,y1=120,140,1120,840
    if n=='paper': x0,y0,x1,y1=290,170,1110,1260
    im=im[y0:y1,x0:x1]; h=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    lo,hi=np.percentile(h,[1,99]); v=np.clip((h.astype(np.float32)-lo)/(hi-lo),0,1)**1.12
    sh=np.array([26,20,16.]); hl=np.array([188,222,240.]) if n!='x' else 0
    out=(sh+(hl-sh)*v[...,None]).astype(np.uint8)
    cv2.imwrite(A+n+'_doc.jpg',out,[1,93])
    if n=='face':
        q=cv2.bilateralFilter(h,9,60,9); q=cv2.bilateralFilter(q,9,60,9); q=cv2.resize(q,(900,1125)); e=cv2.adaptiveThreshold(cv2.GaussianBlur(q,(5,5),0),255,cv2.ADAPTIVE_THRESH_MEAN_C,cv2.THRESH_BINARY,21,7)
        pal=np.array([(40,34,30),(70,90,150),(130,170,225),(200,225,245)],np.uint8); c=pal[np.digitize(q,[60,120,175])]; c[e==0]=(24,18,16); cv2.imwrite(A+'face_comic.jpg',c,[1,93])
