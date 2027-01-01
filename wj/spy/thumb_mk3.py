exec(open('/tmp/comp2.py').read())
k=cv2.resize(cv2.imread('/tmp/kit.png'),(W,H)).astype(np.float32)/255
k=cv2.warpAffine(k,np.float32([[1.05,0,150],[0,1.05,20]]),(W,H),borderMode=cv2.BORDER_REFLECT); k=np.clip(k*1.5,0,1)**.8
h=cv2.cvtColor(k,cv2.COLOR_BGR2HSV); h[...,1]=(h[...,1]*2.3).clip(0,1); k=cv2.GaussianBlur(cv2.cvtColor(h,cv2.COLOR_HSV2BGR)*255,(0,0),1.2)
i=k.clip(0,255)
i=over(i,svg('<defs><radialGradient id="g" cx=".7" cy=".55" r=".6"><stop offset="0" stop-color="#fff6a0" stop-opacity=".55"/><stop offset="1" stop-color="#ff9a00" stop-opacity=".25"/></radialGradient></defs><rect width="1280" height="720" fill="url(#g)"/>'))
def put(i,p,s,cx,top,r=7):
    q=place(p,s,cx,top); i=over(i,glow(q,22,(40,10,0),.55)); i=over(i,halo(q,r,(255,255,255))); return over(i,q)
i=put(i,'/tmp/c_dad_s.png',.74,1135,205); i=put(i,'/tmp/c_mom_s.png',.70,850,275); i=put(i,'/tmp/c_teen_s.png',1.02,300,-90,9)
ink='#1a1020'
def drop(x,y,s,r=0): return f'<g transform="translate({x},{y}) rotate({r}) scale({s})"><path d="M0,-26 C10,-8 17,0 17,10 A17,17 0 0 1 -17,10 C-17,0 -10,-8 0,-26Z" fill="#6fd8ff" stroke="{ink}" stroke-width="4"/><path d="M-8,10 a9,9 0 0 0 7,9" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/></g>'
def dash(x,y,rs,l=46): return ''.join(f'<g transform="translate({x},{y}) rotate({r})"><path d="M-8,-{48} L8,-{48} L4,-{48+l} L-4,-{48+l}Z" fill="#ffe600" stroke="{ink}" stroke-width="4" stroke-linejoin="round"/></g>' for r in rs)
def hand(x,y,r,m=1): return f'<g transform="translate({x},{y}) rotate({r}) scale({m},1)">'+''.join(f'<rect x="{-50+j*25}" y="{-6+abs(j-1.3)*5}" width="27" height="{62-abs(j-1.3)*6}" rx="13" fill="#eec48d" stroke="{ink}" stroke-width="5"/>' for j in range(4))+'</g>'
def arrow(x1,y1,cx,cy,x2,y2,c):
    a=np.degrees(np.arctan2(y2-cy,x2-cx)); d=f'M{x1},{y1} Q{cx},{cy} {x2},{y2}'; hd=f'<path transform="translate({x2},{y2}) rotate({a})" d="M-8,-24 L30,0 L-8,24Z"'
    return f'<path d="{d}" stroke="#000" stroke-width="30" fill="none" stroke-linecap="round"/>{hd} fill="#000" stroke="#000" stroke-width="18" stroke-linejoin="round"/><path d="{d}" stroke="{c}" stroke-width="13" fill="none" stroke-linecap="round"/>{hd} fill="{c}" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>'
fold=f'''<g transform="translate(310,690) rotate(-5) scale(.92)"><path d="M-205,-88 h130 l22,-26 h110 l18,26 h130 v240 h-410Z" fill="#a80f1c" stroke="{ink}" stroke-width="7" stroke-linejoin="round"/><rect x="-185" y="-96" width="370" height="230" fill="#fff" stroke="{ink}" stroke-width="5" transform="rotate(2)"/><path d="M-215,-66 h430 l-8,230 h-414Z" fill="#ff2a3a" stroke="{ink}" stroke-width="7" stroke-linejoin="round"/><text x="0" y="22" {F} font-size="62" fill="#fff" stroke="{ink}" stroke-width="5" paint-order="stroke">TOP SECRET</text></g>'''
i=over(i,svg(fold+hand(112,646,-5)+hand(506,612,-5)+drop(145,205,1.25,10)+drop(470,300,1.0,-12)+drop(112,330,.8,10)+dash(610,330,(25,48,71),44)
 +arrow(520,200,490,205,462,235,'#ff2f3f')+T('SPY',612,222,92,'#ff2f3f',-4)))
if 1: i=over(i,svg(T('THEY KNOW?!',880,112,104,'#ffe600',-2)))
cv2.imwrite('/tmp/tC.jpg',i.clip(0,255),[1,94])
