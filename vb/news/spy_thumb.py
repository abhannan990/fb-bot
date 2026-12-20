from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
import numpy as np, random, sys
W,H=1280,720; F='/home/user/wtw/reels3/tiger/fonts/'; random.seed(5); FD='/home/user/wtw/vb/news/img/fetched/'
photo, crop, PH, top, bottom, out = sys.argv[1], eval(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6]
b=Image.open('real/06.jpg').convert('RGB'); bw,bh=b.size
s=max(W/bw,H/bh)*1.25; b=b.resize((int(bw*s),int(bh*s))); b=b.crop((int(b.width*0.02),int(b.height*0.08),int(b.width*0.02)+W,int(b.height*0.08)+H))
b=ImageEnhance.Brightness(b).enhance(0.45); b=ImageEnhance.Color(b).enhance(0.35); b=b.filter(ImageFilter.GaussianBlur(2))
a=np.asarray(b,np.float32); a[...,2]*=1.25; a[...,1]*=1.05; b=Image.fromarray(np.clip(a,0,255).astype('uint8'))
gl=Image.new('RGB',(W,H)); g=ImageDraw.Draw(gl); g.ellipse([-300,-250,520,420],fill=(25,55,190)); g.ellipse([760,250,1500,1000],fill=(140,12,12))
b=ImageChops.add(b,gl.filter(ImageFilter.GaussianBlur(130)))
p=Image.open(FD+photo).convert('RGB').crop(crop); p=p.resize((int(PH*p.width/p.height),PH)); p=ImageEnhance.Contrast(p).enhance(1.2)
rim=Image.new('RGB',p.size); ImageDraw.Draw(rim).ellipse([int(p.width*.7),-100,p.width+300,PH+100],fill=(170,20,20)); p=ImageChops.add(p,rim.filter(ImageFilter.GaussianBlur(70)))
m=np.ones((PH,p.width),np.float32)*255; m[:, :120]*=np.linspace(0,1,120)[None,:]; m[:60,:]*=np.linspace(0,1,60)[:,None]
px,py=W-p.width+20,H-PH; b.paste(p,(px,py),Image.fromarray(m.astype('uint8')))

nv=np.asarray(b,np.float32); L=(nv[...,0]*.3+nv[...,1]*.59+nv[...,2]*.11)
mask=np.zeros((H,W),np.float32); mask[:, :px+60]=1; mask[:, px+60:px+200]=np.linspace(1,0,140)[None,:]
green=np.stack([L*.3,L*1.3+10,L*.45],-1); nv=nv*(1-mask[...,None]*.6)+green*(mask[...,None]*.6); nv[::4,:,:]*=0.85
b=Image.fromarray(np.clip(nv,0,255).astype('uint8'))
c=b.convert('RGBA')

# spy in trench coat + fedora, watching through binoculars from the shadows (between letter and face)
sil=Image.new('RGBA',(W,H),(0,0,0,0)); q=ImageDraw.Draw(sil); cx,cy=775,235; K=(3,4,6,255)
q.ellipse([cx-120,cy-26,cx+120,cy+22],fill=K); q.rounded_rectangle([cx-68,cy-100,cx+68,cy+4],26,fill=K)
q.ellipse([cx-62,cy-8,cx+62,cy+128],fill=K)
q.polygon([(cx-230,H),(cx-160,cy+150),(cx-50,cy+115),(cx+50,cy+115),(cx+160,cy+150),(cx+230,H)],fill=K)
q.polygon([(cx-70,cy+160),(cx+10,cy+10),(cx+50,cy+30),(cx-20,cy+190)],fill=K)   # raised arm
q.rounded_rectangle([cx-90,cy+30,cx-10,cy+80],14,fill=K); q.ellipse([cx-104,cy+34,cx-64,cy+78],fill=(30,34,40,255)); q.ellipse([cx-60,cy+34,cx-20,cy+78],fill=(30,34,40,255))  # binoculars
q.ellipse([cx-97,cy+44,cx-73,cy+68],fill=(120,170,255,255)); q.ellipse([cx-53,cy+44,cx-29,cy+68],fill=(120,170,255,255))  # lens glint
q.polygon([(cx-50,cy+115),(cx,cy+230),(cx+50,cy+115)],fill=(18,20,24,255))
gl2=Image.new('RGBA',(W,H),(0,0,0,0)); gl2.paste((70,140,255,255),(0,0),sil.getchannel('A').filter(ImageFilter.GaussianBlur(9)))
c.alpha_composite(gl2); c.alpha_composite(sil)
# envelope
ew,eh=600,320; env=Image.new('RGBA',(ew,eh),(240,232,212,255)); e=ImageDraw.Draw(env)
for i in range(250): e.point((random.randrange(ew),random.randrange(eh)),fill=(150,130,100,random.randrange(15,40)))
e.rectangle([ew-112,18,ew-26,120],fill=(255,255,255)); e.rectangle([ew-104,26,ew-34,112],fill=(125,24,48)); e.ellipse([ew-86,40,ew-52,84],fill=(240,230,230)); e.rectangle([ew-94,84,ew-44,104],fill=(240,230,230))
for i in range(4): e.arc([ew-250,28+i*13,ew-130,64+i*13],200,340,fill=(40,40,40),width=3)
hf=ImageFont.truetype(F+'Caveat.ttf',64)
for i,l in enumerate(['Embassy of the','Russian Federation','London']): e.text((50,112+i*60),l,font=hf,fill=(24,32,70))
st=Image.new('RGBA',(320,86),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rectangle([4,4,316,82],outline=(200,20,25,240),width=7); sd.text((160,45),"TOP SECRET",font=ImageFont.truetype(F+'BlackOpsOne-Regular.ttf',48),fill=(200,20,25,240),anchor='mm')
env.alpha_composite(st.rotate(-12,expand=True,resample=Image.BICUBIC),(16,4))
sh=Image.new('RGBA',(ew+80,eh+80),(0,0,0,0)); ImageDraw.Draw(sh).rectangle([40,50,ew+40,eh+50],fill=(0,0,0,230)); sh=sh.filter(ImageFilter.GaussianBlur(20))
ex,ey=40,150; c.alpha_composite(sh.rotate(-5,expand=True,resample=Image.BICUBIC),(ex-30,ey-20)); c.alpha_composite(env.rotate(-5,expand=True,resample=Image.BICUBIC),(ex,ey))
d=ImageDraw.Draw(c)
# scope reticle on the address (gaps so words stay readable)
rx,ry,R=ex+300,ey+265,150
for w in range(7): d.ellipse([rx-R-w,ry-R*.66-w,rx+R+w,ry+R*.66+w],outline=(235,30,30))
for a_,b_ in [((rx-R-45,ry),(rx-R+25,ry)),((rx+R-25,ry),(rx+R+45,ry)),((rx,ry-R*.66-45),(rx,ry-R*.66+25)),((rx,ry+R*.66-25),(rx,ry+R*.66+45))]: d.line([a_,b_],fill=(235,30,30),width=7)
# CCTV frame
for (x,y,sx,sy) in [(22,22,1,1),(W-22,22,-1,1),(22,H-22,1,-1),(W-22,H-22,-1,-1)]:
    d.line([(x,y),(x+sx*64,y)],fill=(240,240,240),width=6); d.line([(x,y),(x,y+sy*64)],fill=(240,240,240),width=6)
d.ellipse([60,46,84,70],fill=(235,30,30)); d.text((94,58),"REC  CAM 2",font=ImageFont.truetype(F+'Oswald.ttf',30),fill=(240,240,240),anchor='lm')

fx0,fy0,fx1,fy1=px+170,py+150,px+380,py+390
for (x,y,sx,sy) in [(fx0,fy0,1,1),(fx1,fy0,-1,1),(fx0,fy1,1,-1),(fx1,fy1,-1,-1)]:
    d.line([(x,y),(x+sx*40,y)],fill=(80,255,120),width=5); d.line([(x,y),(x,y+sy*40)],fill=(80,255,120),width=5)
mf=ImageFont.truetype(F+'Oswald.ttf',24)
d.rectangle([fx0,fy1+8,fx0+120,fy1+40],fill=(80,255,120)); d.text((fx0+8,fy1+24),"TARGET",font=mf,fill=(0,0,0),anchor='lm')
d.text((W-60,58),"02:14:07",font=ImageFont.truetype(F+'Oswald.ttf',30),fill=(240,240,240),anchor='rm')
d.text((60,100),"51.4936 N  0.1259 W",font=mf,fill=(160,255,170),anchor='lm')
if top:
    tf=ImageFont.truetype(F+'Anton-Regular.ttf',62); tw=d.textlength(top,font=tf); d.rectangle([px+40,90,px+60+tw,170],fill=(255,214,0)); d.text((px+50,94),top,font=tf,fill=(10,10,10))
bf=ImageFont.truetype(F+'Anton-Regular.ttf',158); y=H-215; x=36; w1,w2=bottom.split(' ',1)
d.text((x,y),w1+' ',font=bf,fill=(255,255,255),stroke_width=8,stroke_fill=(0,0,0)); x+=d.textlength(w1+' ',font=bf)
w=d.textlength(w2,font=bf); d.rectangle([x-10,y+24,x+w+12,y+200],fill=(214,24,30)); d.text((x,y),w2,font=bf,fill=(255,255,255))
c.convert('RGB').save(out,quality=92)
