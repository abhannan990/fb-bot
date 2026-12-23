# Text, cylinder numbers and speed counter over the render. usage: comp.py in.mp4 mix.wav out.mp4 [frames-to-png]
import sys,subprocess,json,math,os
from PIL import Image,ImageDraw,ImageFont
import tl
H=os.path.dirname(os.path.abspath(__file__)); F=H+'/../assets/fonts/'
P={int(k):v for k,v in json.load(open(H+'/pos.json')).items()}
_f={}
def ft(n,s): return _f.setdefault((n,s),ImageFont.truetype(F+n,s))
A_,B_='Anton-Regular.ttf','Inter-Black.otf'
YE,WH,RD=(255,204,38,255),(255,255,255,255),(196,22,18,255)
def text(d,xy,s,f,fill,sh=7):
    x,y=xy; d.text((x,y),s,font=f,fill=fill,anchor='mm',stroke_width=sh,stroke_fill=(3,10,12,255))
T=[ # beat0, beat1, lines [(text,size,colour)]
 (0,8,[("THIS TANK RAN ON AN",92,WH),("AIRPLANE ENGINE",138,YE)]),
 (8.5,10.75,[("FUEL IN",150,(110,205,255,255))]),(10.75,13,[("SQUEEZE",150,(110,205,255,255))]),
 (13,17.5,[("FIRE",190,YE)]),(17.5,20,[("SMOKE OUT",150,(214,205,196,255))]),
 (20,32,[("9 CYLINDERS",120,WH),("IT SKIPS ONE EVERY TIME",82,YE)]),
 (32,36,[("ALL 9 PUSH",120,WH),("THE SAME CRANK",120,YE)]),
 (36,40,[("BACK TO",92,WH),("FULL SPEED",138,YE)]),
 (40,46.5,[("BUILT FOR PLANES",112,WH),("HIDDEN IN A SHERMAN",96,YE)]),
 (46.5,52.1,[("M4 SHERMAN",140,WH),("400 HP FROM 9 CYLINDERS",76,YE)])]
ORD=[1,3,5,7,9,2,4,6,8]
def frame(f):
    b=tl.beat(f); im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
    for a,z,ls in T:
        if a-1e-6<=b<z-1e-6:
            pop=1+.10*math.exp(-(b-a)*9)*(a>0); y=250
            for s,sz,c in ls: q=ft(A_,int(sz*pop)); text(d,(540,y+sz*.55),s,q,c); y+=sz*1.22
    if 20<=b<32:
        n=int(b-20+1e-6); fr=b-20-n; cur=ORD[n%9]
        for k in range(9):
            (x,y),(hx,hy)=P[f][k],P[f][9]; x=hx+(x-hx)*.865; y=hy+(y-hy)*.865; on=k+1==cur
            z=int(46+(34*math.exp(-fr*4) if on else 0)); 
            if on: r=z*.72; d.ellipse((x-r,y-r,x+r,y+r),fill=YE); d.text((x,y),str(k+1),font=ft(B_,z),fill=(20,10,0,255),anchor='mm')
            else: d.text((x,y),str(k+1),font=ft(B_,44),fill=(255,235,225,235),anchor='mm')
        for i,o in enumerate(ORD):     # firing order fills in below
            x=540+(i-4)*92; lit=i<=n; col=YE if i==n%9 and (n<9 or i==n%9) else WH if lit else (255,255,255,70)
            d.text((x,1500),str(o),font=ft(A_,86 if i==n%9 else 70),fill=col,anchor='mm',stroke_width=5,stroke_fill=(3,10,12,255))
    if not 20<=b<32:
        rt=tl.rate(b); rpm=rt/90*2400; slow=90/rt
        big='2,400 RPM' if rt>=89.9 else f'{int(round(rpm/10)*10) if rpm>100 else int(round(rpm)):,} RPM'
        lab='REAL SPEED' if rt>=89.9 else f'SLOWED DOWN {slow:.0f}x' if slow>=1.5 else 'ALMOST REAL SPEED'
        fnt=ft(A_,96); w=fnt.getlength('2,400 RPM'); x0,x1=540-w/2-34,540+w/2+34
        d.rounded_rectangle((x0,1410,x1,1590),18,fill=(6,14,16,225),outline=RD if rt>=89.9 else YE,width=6)
        d.text((540,1444),lab,font=ft(B_,33),fill=(255,96,84,255) if rt>=89.9 else YE,anchor='mm'); d.text((540,1526),big,font=fnt,fill=WH,anchor='mm')
    return im
src,wav,out=sys.argv[1:4]; only=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
if only:
    for f in only:
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{(f-1)/30+.001:.3f}','-i',src,'-frames:v','1','-vf','scale=1080:1920:flags=lanczos','/tmp/bg.png'],check=True)
        im=Image.open('/tmp/bg.png').convert('RGBA'); im.alpha_composite(frame(f)); im.convert('RGB').save(f'{out}{f:04d}.jpg',quality=90)
    sys.exit()
p=subprocess.Popen(['ffmpeg','-v','error','-y','-i',src,'-f','rawvideo','-pix_fmt','rgba','-s','1080x1920','-r','30','-i','-','-i',wav,'-filter_complex','[0]scale=1080:1920:flags=lanczos,setsar=1,format=gbrp,split[o][g];[g]scale=270:480,curves=all='0/0 0.62/0 1/0.75',gblur=sigma=9,scale=1080:1920:flags=bicubic[gl];[o][gl]blend=all_mode=screen,format=yuv444p[a];[a][1]overlay=format=auto,fade=t=out:st=25.75:d=0.25,format=yuv420p[v]','-map','[v]','-map','2:a','-c:v','libx264','-preset','medium','-crf','16','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',out],stdin=subprocess.PIPE)
for f in range(1,tl.N+1): p.stdin.write(frame(f).tobytes())
p.stdin.close(); sys.exit(p.wait())
