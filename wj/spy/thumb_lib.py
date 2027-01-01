import cv2,numpy as np,cairosvg,sys
W,H=1280,720
def svg(b): 
    q=cv2.imdecode(np.frombuffer(cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{b}</svg>'.encode()),np.uint8),-1); return q if q.shape[2]==4 else np.dstack([q,np.full((H,W),255,np.uint8)])
def over(i,q): a=q[...,3:].astype(np.float32)/255; return i*(1-a)+q[...,:3].astype(np.float32)*a
def place(p,s,cx,top,rot=0,crop=True):   # person, s = height scale of the picture, cx = where the middle of the person goes
    q=cv2.imread(p,-1); xs=np.where(q[...,3].max(0)>40)[0]; ys=np.where(q[...,3].max(1)>40)[0]; q=q.astype(np.float32); q[...,:3]*=q[...,3:]/255
    mx=(xs[0]+xs[-1])/2; M=cv2.getRotationMatrix2D((float(mx),float(ys[0]+300)),rot,s); M[0,2]+=cx-mx; M[1,2]+=top-(ys[0]+300-300*s)
    o=cv2.warpAffine(q,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC); a=o[...,3:]; o[...,:3]=np.where(a>0,o[...,:3]*255/np.maximum(a,1),0); return o.clip(0,255)
def halo(q,r,c):  # outline of colour c, r px
    a=q[...,3].clip(0,255).astype(np.uint8); d=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)),(0,0),1); return np.dstack([np.full((H,W,3),c[::-1],np.uint8),d])
def glow(q,s,c,k=1): a=cv2.GaussianBlur(q[...,3].astype(np.float32),(0,0),s)*k; return np.dstack([np.full((H,W,3),c[::-1],np.float32),a.clip(0,255)])
F='font-family="Lilita One" font-weight="400" text-anchor="middle"'
def T(t,x,y,s,c,r=0,k=1): p=f'x="{x}" y="{y}" {F} font-size="{s}" transform="rotate({r} {x} {y})"'; return f'<text {p} fill="#000" stroke="#000" stroke-width="{s*.28}" stroke-linejoin="round">{t}</text><text {p} fill="#fff" stroke="#fff" stroke-width="{s*.12}" stroke-linejoin="round">{t}</text><text {p} fill="{c}">{t}</text>'
