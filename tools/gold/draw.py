"""crayon drawings on cardboard -> tex/*.png"""
import numpy as np,random,math,os;from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.makedirs('tex',exist_ok=True);R=random.Random(3)
def card(w,h,seed,tone=1.):
    g=np.random.default_rng(seed);b=np.array((196,146,92),float)*tone;n=np.asarray(Image.fromarray((g.random((h//24,w//24))*255).astype('uint8')).resize((w,h),3),float)/255-.5;f=g.normal(0,1,(h,w));fib=np.asarray(Image.fromarray(((g.random((h//2,w//40)))*255).astype('uint8')).resize((w,h),3),float)/255-.5;c=np.arange(h)[:,None]%22;flu=np.where(c<3,-1,0)*.035;a=b*(1+.09*n+.018*f+.05*fib+flu)[...,None];return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def cray(im,pts,col,w):
    d=ImageDraw.Draw(im,'RGBA');
    for a,b in zip(pts,pts[1:]):
        L=max(1,int(math.dist(a,b)/3))
        for k in range(L):
            x,y=a[0]+(b[0]-a[0])*k/L,a[1]+(b[1]-a[1])*k/L
            for _ in range(int(w*.9)):
                ang=R.random()*6.28;r=w/2*math.sqrt(R.random());X,Y=x+math.cos(ang)*r,y+math.sin(ang)*r;q=R.choice((1,1,2));d.ellipse((X-q,Y-q,X+q,Y+q),fill=(*col,R.randint(120,230)))
def wob(pts,j=5,n=8):
    o=[]
    for a,b in zip(pts,pts[1:]):o+=[(a[0]+(b[0]-a[0])*k/n+R.gauss(0,j),a[1]+(b[1]-a[1])*k/n+R.gauss(0,j)) for k in range(n)]
    return o+[pts[-1]]
F=lambda s:ImageFont.truetype('../Bebas.ttf',s)
def text(im,t,xy,s,col,rot=0):
    m=Image.new('L',(int(s*len(t)*.6)+40,int(s*1.3)),0);ImageDraw.Draw(m).text((20,0),t,font=F(s),fill=255);m=m.rotate(rot,expand=True);a=np.asarray(m,float)*(np.random.default_rng(1).random((m.height,m.width))>.22);im.paste(Image.new('RGB',m.size,col),xy,Image.fromarray(a.astype('uint8')).filter(ImageFilter.GaussianBlur(.8)))
K=(28,26,30);RE=(200,30,28);BL=(30,70,190);W,H=1024,1400
for i in range(4):
    im=card(W,H,i,1+.05*(i-1.5))
    for r in range(9):
        y=90+r*150
        cray(im,wob([(0,y),(W,y)],4),K,7)
        for c in range(5):x=c*230+(115 if r%2 else 0)+R.randint(-12,12);cray(im,wob([(x,y),(x,y+150)],3,3),K,7)
    if i in(0,2):
        x0,y0,x1,y1=280,330,760,860;ImageDraw.Draw(im).rectangle((x0,y0,x1,y1),fill=(120,170,215) if i==0 else (60,62,70));cray(im,wob([(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)],5),K,20)
        for k in range(1,5):x=x0+(x1-x0)*k/5;cray(im,wob([(x,y0),(x,y1)],6),K,24)
    if i==1:ImageDraw.Draw(im).polygon([(130,300),(900,260),(910,600),(150,640)],fill=(236,228,206));text(im,'NO ESCAPE',(190,300),180,RE,3)
    if i==3:
        ImageDraw.Draw(im).polygon([(240,250),(800,270),(790,960),(250,950)],fill=(240,234,216));text(im,'WANTED',(300,270),150,K,-2);cray(im,[(520+150*math.cos(a),640+180*math.sin(a)) for a in np.linspace(0,6.3,40)],(214,160,20),26)
        for sx in(-1,1):cray(im,wob([(520+sx*30,600),(520+sx*100,590)],3),K,16)
        text(im,'$1',(440,790),150,RE)
    im.save(f'tex/wall{i}.jpg',quality=88)
im=card(1024,1024,9,.92)
for k in range(5):cray(im,wob([(0,100+k*205),(1024,100+k*205)],3),(120,82,46),4)
im.save('tex/floor.jpg',quality=88)
for sd in(0,1):   # door halves with drawn bars
    im=card(700,1400,20+sd,.97);cray(im,wob([(25,25),(675,25),(675,1375),(25,1375),(25,25)],4),K,22)
    for k in range(1,5):x=k*140;cray(im,wob([(x,60),(x,1340)],7),K,30)
    for y in(420,980):cray(im,wob([(30,y),(670,y)],5),K,26)
    d=ImageDraw.Draw(im);x=700 if sd==0 else 0;d.ellipse((x-190,510,x+190,890),fill=(238,230,210));cray(im,[(x+190*math.cos(a),700+190*math.sin(a)) for a in np.linspace(0,6.3,50)],RE,16);text(im,'JA' if sd==0 else 'IL',(x-165 if sd==0 else 8,590),190,RE);im.save(f'tex/door{sd}.jpg',quality=88)
# paper guard, cut out
im=Image.new('RGBA',(700,1500),(0,0,0,0));m=Image.new('L',im.size,0);d=ImageDraw.Draw(m);d.ellipse((190,60,510,400),fill=255);d.rounded_rectangle((120,380,580,960),60,fill=255);d.rectangle((170,940,330,1480),fill=255);d.rectangle((370,940,530,1480),fill=255);d.polygon([(130,420),(20,760),(90,800),(200,560)],fill=255);d.polygon([(570,420),(680,200),(620,160),(500,480)],fill=255);d.rounded_rectangle((170,20,530,170),40,fill=255)
im=card(700,1500,31,1.04).convert('RGBA');q=ImageDraw.Draw(im);q.rounded_rectangle((120,380,580,960),60,fill=(48,84,170));q.rectangle((170,940,330,1480),fill=(36,46,90));q.rectangle((370,940,530,1480),fill=(36,46,90));q.rounded_rectangle((170,20,530,170),40,fill=(36,46,90));q.rectangle((130,150,570,185),fill=(20,24,40));c3=im.convert('RGB');cray(c3,[(350+155*math.cos(a),235+160*math.sin(a)) for a in np.linspace(.1,3.0,30)],K,12)
for sx in(-1,1):cray(c3,wob([(350+sx*25,235),(350+sx*95,205)],2),K,14);cray(c3,[(350+sx*60+16*math.cos(a),262+16*math.sin(a)) for a in np.linspace(0,6.3,14)],K,14)
cray(c3,wob([(280,345),(350,322),(420,345)],2),K,12);cray(c3,wob([(350,400),(350,940)],3),K,8);cray(c3,[(230+30*math.cos(a),520+30*math.sin(a)) for a in np.linspace(0,6.3,20)],(240,200,20),30);im=c3.convert('RGBA');im.putalpha(m);im.save('tex/guard.png')
