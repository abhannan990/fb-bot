"""Text, labels and captions of version 2 over the render. usage: comp2.py in.mp4 mix.wav out.mp4   or   comp2.py in.mp4 - /tmp/x_ 1,40,99 (stills)"""
import sys,subprocess,json,math,os
from PIL import Image,ImageDraw,ImageFont
import tl2 as q
H=os.path.dirname(os.path.abspath(__file__)); F=H+'/../assets/fonts/'
P={int(k):v for k,v in json.load(open(H+'/pos2.json')).items()}
_f={}
def ft(n,s): return _f.setdefault((n,s),ImageFont.truetype(F+n,s))
A_,B_='Anton-Regular.ttf','Inter-Black.otf'
YE,WH,RD,AM=(255,204,38,255),(255,255,255,255),(226,34,26,255),(255,170,40,255)
INK=(3,10,12,255)
W=lambda i,w,n=0:q.word(i,w,n)
T=[ # from, to, big lines at the top
 (0,q.C_CRANK,[("SHERMAN TANK",150,YE),("CRANKED BY HAND, 50 TIMES",76,WH)]),
 (q.L[1]-.03,W(2,"it")-.05,[("NOT TO START IT",120,WH)]),(W(2,"it")-.05,q.C_OPEN,[("TO SAVE IT",150,YE)]),
 (q.C_OPEN,q.C_NINE,[("AIRPLANE ENGINE",138,YE),("INSIDE THE SHERMAN",84,WH)]),
 (q.C_NINE,W(4,"upside")-.05,[("9 CYLINDERS",150,YE)]),(W(4,"upside")-.05,q.C_OIL,[("UPSIDE DOWN",150,WH)]),
 (W(5,'start')-.05,q.WALL-.02,[("STARTER ON",130,WH)]),
 (q.SNAP,q.C_SLOW,[("SNAPPED ROD",160,RD)]),
 (q.C_END+.35,q.END+1,[("50 TURNS. READY.",140,YE)])]
SIDE=Image.open(H+'/side.png').convert('RGBA').resize((174,93),Image.LANCZOS)
def text(d,xy,s,f,fill,sh=7,an='mm'): d.text(xy,s,font=f,fill=fill,anchor=an,stroke_width=sh,stroke_fill=INK)
def caps():
    out=[]
    for l in q.J['lines']:
        cur=[]
        for i,w in enumerate(l['words']):
            cur.append(w); s=' '.join(x['w'] for x in cur); nx=l['words'][i+1]['w'] if i+1<len(l['words']) else ''
            if w['w'][-1] in '.,' or not nx or len(s+' '+nx)>21: out.append([cur[0]['s'],None,cur]); cur=[]
    for a,b in zip(out,out[1:]): a[1]=b[0] if b[0]-a[2][-1]['s']<1.1 else a[2][-1]['s']+.9
    out[-1][1]=out[-1][2][-1]['s']+1.0
    return out
_v=q.J; q.J=json.load(open(H+'/voice_edit.json')); CAP=caps(); q.J=_v          # captions follow the tightened voice, the picture keeps its cuts
def arrow(d,a,b,col,w=12):
    ang=math.atan2(b[1]-a[1],b[0]-a[0]); h=40; m=(b[0]-math.cos(ang)*h*.8,b[1]-math.sin(ang)*h*.8)
    pts=[(b[0]+math.cos(ang+r)*h*(1 if r==0 else 1.1)-(math.cos(ang)*h if r==0 else 0),b[1]+math.sin(ang+r)*h*(1 if r==0 else 1.1)-(math.sin(ang)*h if r==0 else 0)) for r in(0,math.pi-.55,math.pi+.55)]
    d.line((a,m),fill=INK,width=w+10); d.polygon([(x+(x-m[0])*.22,y+(y-m[1])*.22) for x,y in pts],fill=INK); d.line((a,m),fill=col,width=w); d.polygon(pts,fill=col)
def mix_(a,b,x): return (a[0]+(b[0]-a[0])*x,a[1]+(b[1]-a[1])*x)
def cylp(f,k,r): return mix_(P[f][9],P[f][k],r/5.6)          # point on cylinder k's axis, r from the shaft
def badge(d,lab,big,col,x=540):                                # one row, above the zone the Shorts player covers (77 % height)
    f=ft(A_,80); l=ft(B_,34); a=l.getlength(lab); b=f.getlength('50 / 50'); w=(a+b+34)/2+30
    d.rounded_rectangle((x-w,1376,x+w,1474),16,fill=(6,14,16,235),outline=col,width=5); d.text((x-w+30,1425),lab,font=l,fill=col,anchor='lm'); d.text((x+w-30-b/2,1424),big,font=f,fill=WH,anchor='mm')
def tag(d,xy,s,to,col=WH,sz=62):
    arrow(d,xy,to,col); f=ft(A_,sz); w=f.getlength(s)/2+22; x,y=xy
    d.rounded_rectangle((x-w,y-sz*.72,x+w,y+sz*.72),14,fill=(6,14,16,240),outline=col,width=5); d.text((x,y),s,font=f,fill=col,anchor='mm')
EDGE=Image.new('L',(1080,1)); EDGE.putdata([int(225*max(0,1-min(x,1079-x)/46)**1.3) for x in range(1080)]); EDGE=Image.merge('RGBA',[Image.new('L',(1080,1920),c) for c in(3,12,14)]+[EDGE.resize((1080,1920))])
def frame(f):
    t=q.t(f); im=EDGE.copy(); d=ImageDraw.Draw(im)
    if q.SNAP<=t<q.SNAP+.12: im.paste((255,240,225,int(170*(1-(t-q.SNAP)/.12))),(0,0,1080,1920))
    for a,z,ls in T:
        if a<=t<z:
            pop=1+.10*math.exp(-(t-a)*14)*(a>0); y=236
            if q.C_HIT<=t<q.C_SLOW: w=ft(A_,ls[0][1]).getlength(ls[0][0])/2+44; d.rounded_rectangle((540-w,222,540+w,250+ls[0][1]*1.12),20,fill=(6,14,16,238),outline=ls[0][2],width=6)
            for s,sz,c in ls: fo=ft(A_,int(sz*pop)); text(d,(540,y+sz*.55),s,fo,c); y+=sz*1.22
    n=int(q.turns(t)+1e-6)
    if t<q.C_OPEN: badge(d,'HAND TURNS',f'{min(50,n+1)} / 50',YE)
    elif q.C_LAST<=t<q.C_END: badge(d,'HAND TURNS',f'{min(50,n+1 if n<50 else 50)} / 50',YE)
    if q.C_NINE<=t<q.C_OIL:                                   # count the nine cylinders
        t0=W(3,'nine')
        for k in range(9):
            b=t0+k*.085
            if t>=b: x,y=cylp(f,k,3.95); r=40*(1+.5*math.exp(-(t-b)*12)); d.ellipse((x-r,y-r,x+r,y+r),fill=YE,outline=INK,width=5); d.text((x,y),str(k+1),font=ft(B_,46),fill=(20,10,0,255),anchor='mm')
        if t>=W(4,'bottom'):                                  # the two that hang upside down
            for k in(4,5): x,y=cylp(f,k,3.95); r=58+6*math.sin(t*9); d.ellipse((x-r,y-r,x+r,y+r),outline=INK,width=16); d.ellipse((x-r+3,y-r+3,x+r-3,y+r-3),outline=WH,width=9)
    if W(4,'oil')-.05<=t<q.C_HIT: o_=(540,cylp(f,4,5.0)[1]+30); arrow(d,o_,cylp(f,4,3.95),AM); tag(d,o_,'OIL',cylp(f,5,3.95),AM,84)
    if q.C_HIT<=t<W(5,'start')-.05: tag(d,(745,cylp(f,4,5.0)[1]+40),"CAN'T BE SQUEEZED",cylp(f,5,3.8),AM,54)
    if t>=q.SNAP+.15 and t<q.C_SLOW: x,y=P[f][10]; r=125; d.ellipse((x-r-5,y-r-5,x+r+5,y+r+5),outline=INK,width=21); d.ellipse((x-r,y-r,x+r,y+r),outline=RD,width=11)
    if q.JAM<=t<q.PLUG: tag(d,(745,cylp(f,4,5.0)[1]+40),'STUCK',cylp(f,5,3.35),RD,80)
    if q.PLUG<=t<q.DRAIN: x,y=cylp(f,5,5.0+1.5*q.plug(t)); tag(d,(745,cylp(f,4,5.0)[1]+40),'SPARK PLUG',(x+45,y),WH,62)
    if q.mode(t)=='engine' :                                   # where we are in the tank
        x0,y0=300,1372; d.rounded_rectangle((x0,y0,x0+480,y0+104),16,fill=(14,34,34,240),outline=YE,width=5); im.alpha_composite(SIDE,(x0+12,y0+6)); cx,cy=x0+12+45,y0+6+51; r=12+3*math.sin(t*6)
        d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=RD,outline=WH,width=3); d.text((x0+202,y0+34),'SHERMAN',font=ft(B_,36),fill=WH,anchor='lm'); d.text((x0+202,y0+72),'ENGINE',font=ft(B_,36),fill=YE,anchor='lm')
    for a,z,ws in CAP:
        if a-.03<=t<z-.03:
            fo=ft(B_,58); s=[x['w'] for x in ws]; sp=fo.getlength(' '); w=sum(fo.getlength(x) for x in s)+sp*(len(s)-1); x=540-w/2; act=max([i for i,o in enumerate(ws) if o['s']-.03<=t],default=0)
            for i,o in enumerate(s): d.text((x,1330),o,font=fo,fill=YE if i==act else WH,anchor='lm',stroke_width=8,stroke_fill=INK); x+=fo.getlength(o)+sp
    return im
src,wav,out=sys.argv[1:4]; only=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
if only:
    for f in only:
        if src.endswith('.mp4'): subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{(f-1)/30+.001:.3f}','-i',src,'-frames:v','1','-vf','scale=1080:1920','/tmp/bg.png'],check=True); bg='/tmp/bg.png'
        else: bg=src+'%04d.png'%f
        im=Image.open(bg).convert('RGBA').resize((1080,1920)); im.alpha_composite(frame(f)); im.convert('RGB').save(f'{out}{f:04d}.jpg',quality=88)
    sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-i',src,'-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-i',wav,'-filter_complex','[0]scale=1080:1920:flags=lanczos,setsar=1,unsharp=5:5:0.7:5:5:0,format=gbrp,split[o][g];[g]scale=270:480,curves=all=0/0 0.62/0 1/0.6,gblur=sigma=9,scale=1080:1920:flags=bicubic[gl];[o][gl]blend=all_mode=screen,format=yuv444p[a];[a][1]overlay=format=auto,format=yuv420p[v]','-map','[v]','-map','2:a','-c:v','libx264','-preset','medium','-crf','17','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
for f in range(1,q.N+1): p.stdin.write(frame(f).tobytes())
p.stdin.close(); sys.exit(p.wait())
