"""anime frame: painted background from the realistic render + cel-shaded man from the flat EXR. python anime.py flat.exr real.jpg out.jpg"""
import OpenEXR,numpy as np,cv2,sys
f=OpenEXR.File(sys.argv[1],separate_channels=True);ch={k:v.pixels for p in f.parts for k,v in p.channels.items()}
g=lambda n,c='RGB':np.dstack([ch[f'ViewLayer.{n}.{x}'] for x in c]).astype(np.float32)
AL=g('Diffuse Color');EM=g('Emission');C=g('Combined');N=g('Normal','XYZ');Z=np.minimum(ch['ViewLayer.Depth.Z'],40).astype(np.float32);ID=np.rint(ch['ViewLayer.Object Index.X']).astype(np.int32);H,W=ID.shape
lum=lambda x:x@np.array([.3,.59,.11],np.float32);hx=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)],np.float32)
sat=lambda im,s:(lambda l:l+(im-l)*s)(lum(im)[...,None])
# ---- painted background
b=cv2.resize(cv2.imread(sys.argv[2]),(W,H),interpolation=cv2.INTER_AREA)
q=cv2.resize(b,(W//2,H//2),interpolation=cv2.INTER_AREA)
for _ in range(3):q=cv2.bilateralFilter(q,9,40,7)
q=cv2.medianBlur(q,5);bg=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255
l=bg.max(2,keepdims=True);st=np.floor(l*8)/8+np.clip((l*8-np.floor(l*8)-.5)*5+.5,0,1)/8;bg=bg*(.3+.7*st/np.maximum(l,1e-3));bg=np.clip(sat(bg,1.3)*1.05,0,1)
# ---- the man, cel shaded
man=(ID>0)&(ID<100);mf=man.astype(np.float32)
y=lum(np.clip(C-EM,0,None))/np.maximum(lum(AL),.02);v=np.log2(np.maximum(y,.02));ref=np.percentile(v[man],60) if man.any() else 0
vs=cv2.GaussianBlur(cv2.medianBlur(np.clip(v*20+120,0,255).astype(np.uint8),5).astype(np.float32),(0,0),1.5);vs=(vs-120)/20
t1=np.clip((vs-ref+.1)/.12+.5,0,1)[...,None];t2=np.clip((vs-ref+1.4)/.12+.5,0,1)[...,None]
alb=np.clip(AL,0,1)**(1/2.2)
light=np.clip(C-EM,0,None);tint=cv2.GaussianBlur(light,(0,0),W/25);tint=tint/np.maximum(tint.max(2,keepdims=True),1e-4);tint=.55+.45*tint
fl=alb*(.42+.33*t2+.38*t1)*tint
goldm=man&(AL[...,0]>.6)&(AL[...,2]<.2)&(AL[...,1]>.25)
fac=cv2.GaussianBlur(N,(0,0),.7)@np.array([-.45,-.65,.6],np.float32);fv=np.clip(fac*1.3+.35,-1,1)
G=[hx('9A5410'),hx('E8A021'),hx('FFD86A'),hx('FFF4C8')];gi=np.where(fv>.75,3,np.where(fv>.35,2,np.where(fv>-.15,1,0)));fl[goldm]=np.array(G)[gi[goldm]]
# rim light on the man's edge facing the brightest side
dist=cv2.distanceTransform(man.astype(np.uint8),cv2.DIST_L2,3);rim=np.clip(1-dist/(W/180),0,1)*(N[...,0]>.25)*man;fl=fl+rim[...,None]*hx('FF9A70')*.5
aa=cv2.GaussianBlur(mf,(0,0),.7)[...,None];o=bg*(1-aa)+cv2.GaussianBlur(np.where(man[...,None],fl,bg),(0,0),.5)*aa
# ---- line art: dark warm lines on him, thin blue lines on the set
e=np.zeros((H,W),np.float32)
for d in((0,1),(1,0)):
    e=np.maximum(e,((ID!=np.roll(ID,d,(0,1)))&(man|np.roll(man,d,(0,1)))).astype(np.float32))
    e=np.maximum(e,((np.abs(Z-np.roll(Z,d,(0,1)))>np.maximum(.02,Z*.015))&man).astype(np.float32))
n2=cv2.GaussianBlur(N,(0,0),1.3);dn=np.zeros((H,W),np.float32)
for d in((0,2),(2,0)):dn=np.maximum(dn,1-(n2*np.roll(n2,d,(0,1))).sum(2))
e=np.maximum(e,((dn>.28)&man).astype(np.float32));e=np.maximum(e,((dn>.05)&goldm).astype(np.float32)*.6)
be=np.zeros((H,W),np.float32);iz=1/np.maximum(Z,.3)
for d in((0,1),(1,0)):be=np.maximum(be,(np.abs(iz-np.roll(iz,d,(0,1)))*np.minimum(Z,30)>.05).astype(np.float32))
be[man]=0;be[EM.max(2)>.2]=0
wl=max(.75,W/800);E=np.clip((cv2.GaussianBlur(e,(0,0),wl)-.12)/.18,0,1)[...,None];B=np.clip((cv2.GaussianBlur(be,(0,0),.8)-.15)/.3,0,1)[...,None]
o=o*(1-B*.45)+hx('1A1830')*B*.45;o=o*(1-E)+hx('1C0E18')*E
# lasers from the flat pass on top, glow (not on the mask)
em=np.clip(EM,0,6);o=np.maximum(o,np.clip(em,0,1)*~man[...,None]);gl=cv2.GaussianBlur(em,(0,0),W/110)*.55+cv2.GaussianBlur(em,(0,0),W/30)*.35;o=1-(1-np.clip(o,0,1))*(1-np.clip(gl,0,1))
bl=cv2.GaussianBlur(np.clip(o-.8,0,1)*(1-mf[...,None]),(0,0),W/45);o=np.clip(o+bl*.6,0,1)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);vg=1-.25*(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2);o=o*vg[...,None]
cv2.imwrite(sys.argv[3],(np.clip(o,0,1)[...,::-1]*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
