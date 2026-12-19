from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
import random, sys
W,H=1280,720; F='/home/user/wtw/reels3/tiger/fonts/'; random.seed(5)
bg=Image.open('/tmp/spy/thumb/bgst.png').convert('RGB').resize((W,H)); bg=ImageEnhance.Brightness(bg).enhance(1.15).filter(ImageFilter.GaussianBlur(2.2))
gl=Image.new('RGB',(W,H),(0,0,0)); g=ImageDraw.Draw(gl); g.ellipse([-300,-200,500,500],fill=(30,60,200)); g.ellipse([700,300,1400,1000],fill=(120,10,10))
bg=ImageChops.add(bg,gl.filter(ImageFilter.GaussianBlur(120)).point(lambda v:int(v*0.8)))
# Putin smaller, bottom-right, head-and-shoulders
PH=470
p=Image.open('/tmp/spy/thumb/putin.jpg').convert('RGB').crop((150,250,1800,2432)); p=p.resize((int(PH*p.width/p.height),PH)); p=ImageEnhance.Contrast(p).enhance(1.25)
r,gc,b=p.split(); p=Image.merge('RGB',(r,gc,b.point(lambda v:min(255,int(v*1.08)))))
rim=Image.new('RGB',p.size); ImageDraw.Draw(rim).ellipse([int(p.width*.75),-100,p.width+250,PH+100],fill=(150,20,20)); p=ImageChops.add(p,rim.filter(ImageFilter.GaussianBlur(60)))
m=Image.new('L',p.size,255); md=ImageDraw.Draw(m)
for x in range(140): md.line([(x,0),(x,PH)],fill=int(255*x/140))
import numpy as np
ma=np.array(m,np.float32); ramp=np.clip(np.arange(PH)/110,0,1)[:,None]; m=Image.fromarray((ma*ramp).astype('uint8'))
px,py=W-p.width+30,H-PH
canvas=bg.copy(); canvas.paste(p,(px,py),m); canvas=canvas.convert('RGBA')
# envelope, big, centre-left
ew,eh=600,320; env=Image.new('RGBA',(ew,eh),(236,227,206,255)); e=ImageDraw.Draw(env)
for i in range(400): e.point((random.randrange(ew),random.randrange(eh)),fill=(150,130,100,random.randrange(15,45)))
e.rectangle([ew-112,18,ew-26,118],fill=(255,255,255)); e.rectangle([ew-104,26,ew-34,110],fill=(125,24,48)); e.ellipse([ew-86,40,ew-52,84],fill=(240,230,230)); e.rectangle([ew-94,84,ew-44,102],fill=(240,230,230))
hf=ImageFont.truetype(F+'Caveat.ttf',62)
for i,l in enumerate(['Embassy of the','Russian Federation','London']): e.text((56,118+i*58),l,font=hf,fill=(24,32,70))
st=Image.new('RGBA',(330,90),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rectangle([4,4,326,86],outline=(200,20,25,235),width=7); sd.text((165,47),"TOP SECRET",font=ImageFont.truetype(F+'BlackOpsOne-Regular.ttf',50),fill=(200,20,25,235),anchor='mm')
env.alpha_composite(st.rotate(-14,expand=True,resample=Image.BICUBIC),(20,6))
sh=Image.new('RGBA',(ew+80,eh+80),(0,0,0,0)); ImageDraw.Draw(sh).rectangle([40,50,ew+40,eh+50],fill=(0,0,0,220)); sh=sh.filter(ImageFilter.GaussianBlur(18))
ex,ey=60,170; canvas.alpha_composite(sh.rotate(6,expand=True,resample=Image.BICUBIC),(ex-30,ey-20)); canvas.alpha_composite(env.rotate(6,expand=True,resample=Image.BICUBIC),(ex,ey))
d=ImageDraw.Draw(canvas); rx,ry=ex+270,ey+250; R=150
for w in range(7): d.ellipse([rx-R-w,ry-R*.62-w,rx+R+w,ry+R*.62+w],outline=(235,30,30))
# red arrow from Putin toward envelope
ax,ay=px+10,py+120; d.polygon([(ax-200,ay-10),(ax-120,ay-75),(ax-128,ay-35),(ax,ay-45),(ax+6,ay+15),(ax-118,ay+25),(ax-110,ay+65)],fill=(235,30,30))
for (x,y,sx,sy) in [(24,24,1,1),(W-24,24,-1,1),(24,H-24,1,-1),(W-24,H-24,-1,-1)]:
    d.line([(x,y),(x+sx*60,y)],fill=(240,240,240),width=5); d.line([(x,y),(x,y+sy*60)],fill=(240,240,240),width=5)
d.ellipse([W-178,44,W-156,66],fill=(235,30,30)); d.text((W-146,55),"REC",font=ImageFont.truetype(F+'Oswald.ttf',30),fill=(240,240,240),anchor='lm')
# TOP line: big, RUSSIA highlighted in red box
tf=ImageFont.truetype(F+'Anton-Regular.ttf',96); x=50; y=30
a="HE WROTE TO "; d.text((x,y),a,font=tf,fill=(255,255,255),stroke_width=5,stroke_fill=(0,0,0)); x+=d.textlength(a,font=tf)
w=d.textlength("RUSSIA?",font=tf); d.rectangle([x-8,y+14,x+w+10,y+122],fill=(214,24,30)); d.text((x,y),"RUSSIA?",font=tf,fill=(255,255,255))
# bottom: MI5 in yellow box + WROTE BACK white, huge
bf=ImageFont.truetype(F+'Anton-Regular.ttf',150); y=H-200; x=40
w=d.textlength("MI5",font=bf); d.rectangle([x-6,y+20,x+w+14,y+190],fill=(255,214,0)); d.text((x+4,y),"MI5",font=bf,fill=(10,10,10))
x+=w+34; d.text((x,y),"WROTE BACK",font=bf,fill=(255,255,255),stroke_width=7,stroke_fill=(0,0,0))
canvas.convert('RGB').save(sys.argv[1],quality=92)
