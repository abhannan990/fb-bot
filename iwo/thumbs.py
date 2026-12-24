from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageChops
import math
F='/home/user/fb-bot/assets/fonts/Anton-Regular.ttf'
W,H=1280,720
def frame(name, y0):
    im=Image.open(f'/tmp/iwo/th/big_{name}.png').convert('RGB')  # 980x718
    h=int(980*9/16); im=im.crop((0,y0,980,y0+h)).resize((W,H),Image.LANCZOS)
    im=im.filter(ImageFilter.UnsharpMask(2,90,2))
    im=ImageEnhance.Color(im).enhance(1.55); im=ImageEnhance.Contrast(im).enhance(1.18)
    return im
def vign(im,s=0.55):
    m=Image.new('L',(W//4,H//4),0); d=ImageDraw.Draw(m); d.ellipse((-60,-50,W//4+60,H//4+50),fill=255)
    m=m.filter(ImageFilter.GaussianBlur(25)).resize((W,H))
    dark=ImageEnhance.Brightness(im).enhance(s); return Image.composite(im,dark,m)
def text(im,s,x,y,size,fill=(255,214,0),anchor='la',stroke=12):
    d=ImageDraw.Draw(im); f=ImageFont.truetype(F,size)
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((x+8,y+10),s,font=f,fill=(0,0,0,200),anchor=anchor,stroke_width=stroke,stroke_fill=(0,0,0,200))
    sh=sh.filter(ImageFilter.GaussianBlur(6)); im.paste(sh,(0,0),sh)
    d.text((x,y),s,font=f,fill=fill,anchor=anchor,stroke_width=stroke,stroke_fill=(0,0,0))
def arrow(im,x0,y0,x1,y1,w=34):
    a=math.atan2(y1-y0,x1-x0); L=math.hypot(x1-x0,y1-y0); hl=w*2.6; hw=w*2.0
    pts=[(0,-w/2),(L-hl,-w/2),(L-hl,-hw/2-w/2),(L,0),(L-hl,hw/2+w/2),(L-hl,w/2),(0,w/2)]
    P=[(x0+px*math.cos(a)-py*math.sin(a), y0+px*math.sin(a)+py*math.cos(a)) for px,py in pts]
    d=ImageDraw.Draw(im); d.polygon(P,fill=(230,20,20),outline=(255,255,255),width=7)
def face(tint_hi=(255,170,90), tint_lo=(25,10,8)):
    k=Image.open('/home/user/fb-bot/iwo/photos/kuribayashi.jpg').convert('L')
    k=ImageOps.autocontrast(k,cutoff=1); k=ImageOps.colorize(k,tint_lo,tint_hi,mid=(150,70,40))
    return k
def soft_paste(im,src,box,ell):
    src=src.resize((box[2]-box[0],box[3]-box[1]),Image.LANCZOS)
    m=Image.new('L',src.size,0); ImageDraw.Draw(m).ellipse(ell,fill=255); m=m.filter(ImageFilter.GaussianBlur(40))
    im.paste(src,box[:2],m)

# A: flame stream + arrow to tank + NO CANNON?
a=frame('957.5',100); a=vign(a,0.6)
text(a,'NO CANNON?',1250,20,190,anchor='ra')
arrow(a,560,470,700,600)   # check tank position
a.save('/tmp/iwo/th/out/A.jpg',quality=92)
# B: marines + fire wall
b=frame('982.5',150); b=vign(b,0.6)
text(b,'NOWHERE',40,10,200); text(b,'TO HIDE',40,215,200,fill=(255,255,255))
arrow(b,640,380,900,470)
b.save('/tmp/iwo/th/out/B.jpg',quality=92)
# C: Kuribayashi face lit by fire + flame
c=frame('956.5',60); c=vign(c,0.5)
k=face(); kw=560; kh=int(k.height*kw/k.width)
soft_paste(c,k.crop((0,0,k.width,int(k.width*1.25))),(W-kw+20,-10,W+20,int(kw*1.25)-10),(40,30,kw-30,int(kw*1.25)-20))
text(c,'21,000 HID.',40,20,170); text(c,'THEN THIS CAME',40,215,110,fill=(255,255,255),stroke=9)
arrow(c,330,480,700,560)
c.save('/tmp/iwo/th/out/C.jpg',quality=92)

# v2 fixes
def crop_frame(name,box):
    im=Image.open(f'/tmp/iwo/th/big_{name}.png').convert('RGB').crop(box).resize((W,H),Image.LANCZOS)
    im=im.filter(ImageFilter.UnsharpMask(2,90,2))
    im=ImageEnhance.Color(im).enhance(1.55); return ImageEnhance.Contrast(im).enhance(1.18)
# 1: marines (person) + fire
b=crop_frame('982.5',(0,160,800,610)); b=vign(b,0.65)
text(b,'NOWHERE TO HIDE',30,8,150)
arrow(b,470,200,650,290,w=28)
b.save('/tmp/iwo/th/out/1.jpg',quality=92)
# 2: the real flame tank photo, toned + fire coloured
p=Image.open('/home/user/fb-bot/iwo/photos/flame_tank_iwo.jpg').convert('L')
p=ImageOps.autocontrast(p,cutoff=0.5)
col=ImageOps.colorize(p,(18,14,12),(250,232,200),mid=(125,100,75))
m=p.point(lambda v:255 if v>205 else 0).crop((0,0,1280,1013))
box=Image.new('L',p.size,0); ImageDraw.Draw(box).polygon([(165,295),(330,262),(470,255),(600,250),(700,268),(800,292),(790,312),(600,325),(420,338),(330,342),(170,318)],fill=255); box=box.filter(ImageFilter.GaussianBlur(4))
m=ImageChops.multiply(m,box).filter(ImageFilter.GaussianBlur(6))
fc=ImageOps.colorize(p,(90,15,0),(255,250,215),mid=(255,130,15))
sm=ImageChops.multiply(box.filter(ImageFilter.GaussianBlur(14)),p.point(lambda v:max(0,min(255,(v-120)*3))))
col=Image.composite(fc,col,sm)
gm=sm.resize((320,253)).filter(ImageFilter.GaussianBlur(10)).resize(p.size).point(lambda v:int(v*0.5))
col=ImageChops.add(col,ImageChops.multiply(Image.new('RGB',p.size,(255,80,0)),Image.merge('RGB',[gm]*3)))
t=col.crop((0,150,1280,870)).filter(ImageFilter.UnsharpMask(2,80,2))
t=ImageEnhance.Contrast(t).enhance(1.12)
g=Image.new('L',(1,H)); [g.putpixel((0,y),int(255*max(0,1-y/260))) for y in range(H)]; g=g.resize((W,H))
t=Image.composite(ImageEnhance.Brightness(t).enhance(0.45),t,g); t=vign(t,0.55)
arrow(t,700,330,860,180,w=26)
T2=t.copy(); T2.save('/tmp/iwo/th/out/2clean.jpg',quality=95)
text(t,'NO CANNON?',40,440,190)
t.save('/tmp/iwo/th/out/2raw.jpg',quality=92)
# 3: general + flames, fixed
c=crop_frame('956.5',(40,70,980,599)); c=vign(c,0.5)
k=face(); kw=560; kh=int(kw*1.25)
src=k.crop((0,0,k.width,int(k.width*1.25))).resize((kw,kh),Image.LANCZOS)
mm=Image.new('L',(kw,kh),0); ImageDraw.Draw(mm).ellipse((90,40,kw-40,kh+80),fill=255); mm=mm.filter(ImageFilter.GaussianBlur(55))
c.paste(src,(W-kw+10,-20),mm)
text(c,'21,000 HID.',40,20,170); text(c,'THEN THIS CAME',40,215,110,fill=(255,255,255),stroke=9)
c.save('/tmp/iwo/th/out/3.jpg',quality=92)

# v3: simpler words than "cannon" (person 24 Dec 10:26 UTC)
v=T2.copy(); text(v,'NO BIG GUN.',40,250,190); text(v,'JUST FIRE',40,465,190,fill=(255,255,255))
v.save('/tmp/iwo/th/out/2b2.jpg',quality=92)
v=T2.copy(); text(v,'THIS TANK',40,300,150,fill=(255,255,255),stroke=10); text(v,'HAD NO BIG GUN',40,470,170)
v.save('/tmp/iwo/th/out/2c2.jpg',quality=92)

# 9:16 Facebook cover (key parts inside the centre 4:5 area, feeds crop to it)
fb=Image.new('RGB',(1080,1920),(12,10,9))
bgc=T2.resize((1080*3//4,608*3//4)).filter(ImageFilter.GaussianBlur(30)).resize((3240,1824)).crop((1080,0,2160,1824)).resize((1080,1920))
fb=ImageEnhance.Brightness(bgc).enhance(0.35)
ph=T2.resize((1080,608),Image.LANCZOS); fb.paste(ph,(0,690))
def ctext(im,s,y,size,fill):
    f=ImageFont.truetype(F,size); d=ImageDraw.Draw(im)
    d.text((540+6,y+8),s,font=f,fill=(0,0,0),anchor='ma',stroke_width=12,stroke_fill=(0,0,0))
    d.text((540,y),s,font=f,fill=fill,anchor='ma',stroke_width=12,stroke_fill=(0,0,0))
ctext(fb,'THIS TANK',330,150,(255,255,255)); ctext(fb,'HAD NO BIG GUN',490,150,(255,214,0))
ctext(fb,'JUST FIRE',1330,190,(255,214,0))
fb.save('/tmp/iwo/th/out/fb-cover.jpg',quality=92)
