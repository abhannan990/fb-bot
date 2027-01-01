import sys,glob,cv2,numpy as np
# sheet2.py OUT COLS files...: labelled contact sheet
o,c,*f=sys.argv[1:];c=int(c);I=[]
for p in sorted(x for g in f for x in glob.glob(g)):
    i=cv2.resize(cv2.imread(p),(640,360),interpolation=cv2.INTER_AREA);cv2.putText(i,p.split('/')[-1][:-4],(8,24),0,.7,(0,255,255),2);I.append(i)
while len(I)%c:I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[k:k+c]) for k in range(0,len(I),c)]))
