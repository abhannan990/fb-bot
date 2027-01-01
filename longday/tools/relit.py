import cv2,numpy as np,sys
src,out,x0,x1=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
im=cv2.imread(src,-1); im=cv2.resize(im,(1920,1080)); a=im[...,3].astype(np.float32)/255; a[:,:x0]=0; a[:,x1:]=0; a=np.clip((a-.25)/.6,0,1)
n,l,s,_=cv2.connectedComponentsWithStats((a>.4).astype(np.uint8)); k=1+np.argmax(s[1:,4]); a*=cv2.dilate((l==k).astype(np.uint8),np.ones((7,7)))
b=im[...,:3].astype(np.float32)/255; b=b**.85; g=cv2.GaussianBlur(b,(0,0),28); b=b+(b-g)*.5; g=cv2.GaussianBlur(b,(0,0),2); b=b+(b-g)*.6; L=b.mean(2,keepdims=True); b=np.clip(L+(b-L)*1.45,0,1); b=b+(b-.5)*.25*(1-np.abs(2*b-1)); b*=np.array([.93,1.,1.05])
cv2.imwrite(out,np.dstack([np.clip(b,0,1)*255,a*255]).astype(np.uint8))
