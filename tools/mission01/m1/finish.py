"""raw render -> finished picture. toon: jpg + exr -> toon grade AND anime. low: jpg -> grade.  python finish.py IN_DIR OUT_DIR [style]"""
import sys,os,glob,numpy as np,cv2
cv2.setNumThreads(1);IN,OUT=sys.argv[1],sys.argv[2];STY=sys.argv[3] if len(sys.argv)>3 else 'toon'
hx=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],np.float32)/255
SKIN,SHIRT,CLOAK,HOOD,HEM,MASK,STRAP,LASH,BALL,LOCK,BROW,PANTS,BOOTS=range(1,14)
PAL={SKIN:('E8AC80','B9714F','7E4238'),SHIRT:('4C5672','333B55','1F2438'),CLOAK:('F97C1E','CC4E10','86300F'),HOOD:('F97C1E','CC4E10','86300F'),HEM:('FFA048','E06A1C','9C3C10'),MASK:('FFFAF0','C9C9DC','8D8DAA'),STRAP:('4A3428','33231B','221611'),LASH:('1A1014',)*3,LOCK:('30283A','1D1824','120E18'),BROW:('1E1720',)*3,PANTS:('3A4058','282C42','181B2C'),BOOTS:('4A3026','30201C','1C1214')}
def rain(H,W,f,seed,n=170,wind=.18):
    """rain that falls: each drop keeps its lane, the frame number moves it"""
    r=np.random.default_rng(seed);L=np.zeros((H//2,W//2),np.uint8);x=r.uniform(-.2,1.05,n);y0=r.uniform(0,1.2,n);sp=r.uniform(.16,.30,n);ln=r.uniform(.018,.055,n);al=r.uniform(40,140,n);h,w=L.shape
    for a,b,v,l,c in zip(x,y0,sp,ln,al):
        y=(b+v*f)%1.2-.1;xx=a+wind*y*.56;cv2.line(L,(int(xx*w*16),int(y*h*16)),(int((xx+wind*l*1.8)*w*16),int((y+l)*h*16)),float(c),1,cv2.LINE_AA,4)
    return cv2.resize(L,(W,H),interpolation=cv2.INTER_LINEAR).astype(np.float32)/255
def glow(im,th=.72,g=.5):
    h,w=im.shape[:2];q=cv2.resize(im,(w//4,h//4),interpolation=cv2.INTER_AREA);m=np.clip((q.max(2)-th)/(1-th),0,1)[...,None]*q;b=cv2.GaussianBlur(m,(0,0),w/4/32)*.6+cv2.GaussianBlur(m,(0,0),w/4/11)*.4;b=cv2.resize(b,(w,h));return 1-(1-im)*(1-np.clip(b*g,0,1))
def vig(im,a=.28):
    h,w=im.shape[:2];y,x=np.mgrid[-1:1:h*1j,-1:1:w*1j];return im*(1-a*np.clip(x*x*.7+y*y*.6-.35,0,1)[...,None]).astype(np.float32)
def sat(im,s):l=(im@np.array([.3,.59,.11],np.float32))[...,None];return l+(im-l)*s
LINE={}
def readexr(p):
    import OpenEXR
    f=OpenEXR.File(p,separate_channels=True);ch={}
    for q in f.parts:
        for k,v in q.channels.items():ch[k.split('.',1)[-1] if k.startswith('ViewLayer') else k]=v.pixels
    g=lambda n,c:np.dstack([ch[f'{n}.{x}'] for x in c]).astype(np.float32)
    return np.rint(ch['Object Index.X']).astype(np.uint8),g('Normal','XYZ'),np.minimum(ch['Depth.Z'],400).astype(np.float32),g('Diffuse Color','RGB'),g('Combined','RGB')
def anime(p,f,seed):
    ID,N,Z,AL,C=readexr(p+'.exr');H,W=ID.shape;S=W/1080
    b=cv2.imread(p+'.jpg')[...,::-1]
    # painted background: flat patches, no scan noise
    q=cv2.resize(b,(W//2,H//2),interpolation=cv2.INTER_AREA)
    for _ in range(2):q=cv2.bilateralFilter(q,7,34,5)
    q=cv2.medianBlur(q,5);bg=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255;l=bg.max(2,keepdims=True);st=np.floor(l*9)/9+np.clip((l*9-np.floor(l*9)-.5)*4+.5,0,1)/9;bg=bg*(.35+.65*st/np.maximum(l,1e-3));bg=np.clip(sat(bg,1.35)*1.06,0,1);bg=bg*(1-.10*(1-bg))+np.array([.0,.012,.045],np.float32)
    man=ID>0;ID=np.where(man,cv2.medianBlur(ID,3),0).astype(np.uint8);man=ID>0;o=bg.copy()
    edge=np.zeros((H,W),np.float32)
    if man.sum()>80:
        a=np.maximum(AL.mean(2),.012);irr=np.clip(C/a[...,None],0,30);y=irr.mean(2)
        for k in PAL:
            m=ID==k
            if m.any():pass
        ey=(ID==BALL)|(ID==LASH);v=np.log2(np.maximum(y,.02));ref=np.median(v[man&~ey]) if (man&~ey).any() else 0
        ys=cv2.GaussianBlur(cv2.medianBlur(np.clip(v*20+120,0,255).astype(np.uint8),5 if S>.6 else 3).astype(np.float32),(0,0),1.6*S);vs=(ys-120)/20
        big=lambda A,s:cv2.resize(cv2.GaussianBlur(cv2.resize(A,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),max(1,s*S/8)),(W,H))
        mf=man.astype(np.float32);loc=big(vs*mf,90)/np.maximum(big(mf,90),1e-3);thr=.55*loc+.45*ref
        t1=np.clip((vs-thr-.02)/.10+.5,0,1)[...,None];t2=np.clip((vs-thr+1.05)/.12+.5,0,1)[...,None]
        # colour of the light on him, soft; so lantern and moon still tint the flat colours
        tint=np.stack([big(np.clip(irr[...,i],0,12)*mf,60)/np.maximum(big(mf,60),1e-3) for i in range(3)],-1);lum=tint.mean(2,keepdims=True);tc=tint/np.maximum(lum,1e-3);ex=np.clip(.62+.20*np.log2(np.maximum(lum,.05)/.55),.50,1.10);tn=np.clip(.80+.20*tc,.7,1.2)*ex
        fl=np.zeros((H,W,3),np.float32)
        for k,pp in PAL.items():
            m=ID==k
            if m.any():A,B,D=[hx(z) for z in pp];fl[m]=((D*(1-t2)+B*t2)*(1-t1)+A*t1)[m]
        m=ID==BALL
        if m.any():
            e=np.clip(AL,0,1);e=np.where(e<=.0031308,e*12.92,1.055*np.maximum(e,1e-5)**(1/2.4)-.055);e=np.clip(sat(e,1.15)*1.08,0,1);hl=(C.max(2)>1.6*np.percentile(C[m].max(1),70))&(AL.max(2)<.45);e[hl]=1;fl[m]=e[m]
        gd=((ID==MASK)&(AL[...,0]-AL[...,2]>.30)).astype(np.float32);gd=np.clip(cv2.GaussianBlur(gd,(0,0),.9)*2.2,0,1)[...,None];fl=fl*(1-gd)+hx('F2B02C')*gd
        gl=((ID==SKIN)&(np.abs(AL[...,0]-.10)<.05)&(AL[...,2]<.05));fl[gl]=(hx('6A4030')*t1+hx('40261F')*(1-t1))[gl]
        fl=np.clip(fl*tn,0,1);fl[m]=np.clip(fl[m]*1.1,0,1)
        aa=cv2.GaussianBlur(mf,(0,0),.7);o=bg*(1-aa[...,None])+cv2.GaussianBlur(np.where(man[...,None],fl,bg),(0,0),.55)*aa[...,None]
        I=ID.copy();I[I==LASH]=SKIN;I[I==HEM]=CLOAK;hair=I==LOCK
        for d in((0,1),(1,0)):
            df=I!=np.roll(I,d,(0,1));edge=np.maximum(edge,df&(man|np.roll(man,d,(0,1))));zz=np.abs(Z-np.roll(Z,d,(0,1)));edge=np.maximum(edge,(zz>np.maximum(.02,Z*.012))&man)
        n2=cv2.GaussianBlur(N,(0,0),1.3*S)
        for d in((0,2),(2,0)):dn=1-(n2*np.roll(n2,d,(0,1))).sum(2);edge=np.maximum(edge,(dn>.30)&np.isin(I,(CLOAK,HOOD,SHIRT,PANTS)))
    # thin lines on the set
    be=np.zeros((H,W),np.float32);iz=1/np.maximum(Z,.3)
    for d in((0,1),(1,0)):zz=np.abs(iz-np.roll(iz,d,(0,1)))*np.minimum(Z,60);be=np.maximum(be,zz>.055)
    n2=cv2.GaussianBlur(N,(0,0),2.0*S);
    for d in((0,3),(3,0)):be=np.maximum(be,((1-(n2*np.roll(n2,d,(0,1))).sum(2))>.42)&(Z<60)&(np.abs(N).sum(2)>.1))
    be[man]=0
    if os.path.basename(p)[0] in'BCFJ':be[:]=0   # soft background in the close shots: no lines there
    for A in(edge,be):A[:4]=0;A[:,:4]=0
    wl=max(.75,1.35*S);E=np.clip((cv2.GaussianBlur(edge.astype(np.float32),(0,0),wl)-.12)/.16,0,1)[...,None];B=np.clip((cv2.GaussianBlur(be.astype(np.float32),(0,0),.8*S+.2)-.15)/.3,0,1)[...,None]
    o=o*(1-B*.50)+hx('0C1530')*B*.50;o=o*(1-E)+hx('1C0E18')*E;o=glow(o,.80,.55);R=rain(H,W,f,seed)[...,None]*.50;return vig(o*(1-R)+np.array([.80,.90,1],np.float32)*R,.22)
if __name__=='__main__':
    os.makedirs(OUT+'/anime',exist_ok=True) if STY=='toon' else None;os.makedirs(f'{OUT}/{STY}',exist_ok=True)
    for j in sorted(glob.glob(IN+'/*.jpg')):
        nm=os.path.basename(j)[:-4];k,f=nm.split('_');f=int(f);seed=ord(k);a=cv2.imread(j)[...,::-1].astype(np.float32)/255;H,W=a.shape[:2]
        a=glow(np.clip(sat(a,1.18 if STY=='toon' else 1.12),0,1),.74,.6);R=rain(H,W,f,seed)[...,None]*(.34 if STY=='toon' else .26);a=vig(1-(1-a)*(1-R*np.array([.75,.88,1],np.float32)));w=lambda d,x:cv2.imwrite(f'{OUT}/{d}/{nm}.jpg',(np.clip(x,0,1)[...,::-1]*255+.5).astype(np.uint8),[1,94]);w(STY,a)
        if STY=='toon' and os.path.exists(j[:-4]+'.exr'):w('anime',anime(j[:-4],f,seed))
