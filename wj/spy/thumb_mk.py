exec(open('/tmp/comp2.py').read())
# A: they stand in the door behind him
bg=svg('''<defs><radialGradient id="g" cx=".72" cy=".5" r=".75"><stop offset="0" stop-color="#1d55ff"/><stop offset=".55" stop-color="#0b1f8a"/><stop offset="1" stop-color="#050a33"/></radialGradient><linearGradient id="d" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe34d"/><stop offset="1" stop-color="#ff7a00"/></linearGradient></defs><rect width="1280" height="720" fill="url(#g)"/>''')[...,:3].astype(np.float32)
door=svg('<path d="M690,178 L1242,178 V720 H690Z" fill="#0a1650"/><path d="M722,208 H1210 V720 H722Z" fill="url(#d)"/><defs><linearGradient id="d" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff07a"/><stop offset="1" stop-color="#ff8a00"/></linearGradient></defs>')
i=over(bg,glow(door,70,(255,150,20),1.0)); i=over(i,door)
def sil(p,s,cx,top):
    q=place(p,s,cx,top); q[...,:3]=q[...,:3]*.03+np.array([22,5,12]); return q
mm=sil('/tmp/c_pair_m.png',1.75,870,290); dd=sil('/tmp/c_pair_d.png',1.75,1060,250)
i=over(i,mm); i=over(i,dd)
# burning eyes
def eyes(x,y,w,tilt=7): return ''.join(f'<path d="M{x+s*w*.45},{y+tilt*.5} L{x+s*w*1.75},{y-tilt} Q{x+s*w*1.5},{y+tilt*1.1} {x+s*w*.45},{y+tilt*.5}Z" fill="#ff1a1a" stroke="#ff1a1a" stroke-width="5" stroke-linejoin="round"/>' for s in(-1,1))
ev=EY=eyes(*EA)+eyes(*EB) if 'EA' in globals() else eyes(836,407,19,9)+eyes(1005,368,19,9)
e=svg(ev); i=over(i,glow(e,14,(255,30,20),1.6)); i=over(i,e); i=over(i,svg(ev.replace('#ff1a1a','#ffd9c0').replace('stroke-width="5"','stroke-width="0"')))
t=place('/tmp/c_teen.png',.86,300,-95); i=over(i,glow(t,30,(0,0,20),.8)); i=over(i,halo(t,9,(255,255,255))); i=over(i,t)
i=over(i,svg(T('THEY KNOW',890,142,124,'#ffe600',-2)))
cv2.imwrite('/tmp/tA.jpg',i.clip(0,255),[1,94])
# B: half mother, half spy
L=svg('<defs><radialGradient id="g" cx=".5" cy=".5" r=".7"><stop offset="0" stop-color="#ffe95c"/><stop offset="1" stop-color="#ff9a00"/></radialGradient></defs><rect width="1280" height="720" fill="url(#g)"/>')[...,:3].astype(np.float32)
R=svg('<defs><radialGradient id="g" cx=".5" cy=".5" r=".7"><stop offset="0" stop-color="#e0142c"/><stop offset="1" stop-color="#3a0010"/></radialGradient></defs><rect width="1280" height="720" fill="url(#g)"/>')[...,:3].astype(np.float32)
a=place('/tmp/c_mom.png',.86,690,-95); b=place('/tmp/c_spy.png',.86,690,-95)
A=over(over(L,halo(a,9,(255,255,255))),a); b[...,:3]=b[...,:3]*np.array([1.12,.86,.74]); b[...,:3]=b[...,:3].clip(0,255); B=over(over(R,halo(b,9,(255,255,255))),b)
yy,xx=np.mgrid[0:H,0:W]; m=((xx-648-(yy-360)*-.10)<0)[...,None]; j=np.where(m,A,B)
ev=''.join(f'<circle cx="{x}" cy="{y}" r="17" fill="#ff2020"/>' for x,y in [RE]) if 'RE' in globals() else ''
j=over(j,svg(f'<path d="M{648+36},0 L{648-36},720" stroke="#fff" stroke-width="9"/>'+T('MOM',180,430,122,'#21d07a',-4)+T('SPY',1122,430,150,'#ff2a3a',4)))
cv2.imwrite('/tmp/tB.jpg',j.clip(0,255),[1,94])
cv2.imwrite('/tmp/tt.jpg',np.vstack([i,j]).clip(0,255))
