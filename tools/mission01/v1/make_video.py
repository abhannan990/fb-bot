"""frames + sound + captions -> mp4.  python make_video.py FRAMES_DIR mix.wav out.mp4"""
import sys,os,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__))+'/';TL=json.load(open(D+'cut.json'));FR,MIX,OUT=sys.argv[1:4];FPS=24;W,H=1080,1920
f=ImageFont.truetype(D+'../Bebas.ttf',92);fs=ImageFont.truetype(D+'../Barlow.ttf',44);fb=ImageFont.truetype(D+'../Bebas.ttf',150)
BT=json.load(open(D+'beats.json'));CAP=json.load(open(D+'caps.json'))   # [start,end,[words...],[word starts]]
def text(d,x,y,t,ft,col,sw=6):d.text((x,y),t,font=ft,fill=col,stroke_width=sw,stroke_fill=(10,12,20))
GAM=float(os.environ.get('GAMMA',1));LUT=[int(255*(i/255)**GAM+.5) for i in range(256)]*3
N=sum(round(t*FPS) for t in TL);p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',MIX,'-c:v','libx264','-crf','21','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
g=0
for k,t in zip('ABCDEFGHIJ',TL):
    for i in range(round(t*FPS)):
        im=Image.open(f'{FR}/{k}_{i:04d}.jpg').convert('RGB')
        if im.size!=(W,H):im=im.resize((W,H),Image.LANCZOS)
        if GAM!=1:im=im.point(LUT)
        T=g/FPS;d=ImageDraw.Draw(im)
        for a,b,ws,st in CAP:
            if a<=T<b:
                w=[d.textlength(x,font=f) for x in ws];sp=22;x=(W-sum(w)-sp*(len(w)-1))/2
                for j,q in enumerate(ws):
                    on=T>=st[j]-.02 and (j+1==len(ws) or T<st[j+1]-.02);text(d,x,430 if k=='F' else 1235,q,f,(255,220,60) if on else (255,255,255));x+=w[j]+sp
        F_=lambda z:ImageFont.truetype(D+'../Bebas.ttf',int(z));mid=lambda y,tx,z,col,sw=9:d.text((W/2,y),tx,font=F_(z),fill=col,anchor='mm',stroke_width=sw,stroke_fill=(10,12,20))
        if T<2.4:mid(215,'I AM BREAKING INTO',104,(255,255,255));mid(345,'PRISON',158,(255,168,60))
        if k=='B':
            t0=i/FPS;n_=sum(t0>=q for q in BT);z=1+.35*np.exp(-(t0-([0]+BT)[n_])*16);tx=('ONE MASK','ONE LANTERN','ZERO PLAN',"LET'S GO!")[n_];mid(1330,tx,200*z,(255,168,60) if n_==3 else (255,255,255),12)
            if n_==3:mid(250,'MISSION 01',190*z,(255,255,255),12)
        E=N/FPS
        if T>E-1.5:mid(225,'MISSION 01',150,(255,168,60));mid(345,'HOW DO I GET OUT?',96,(255,255,255))
        if not(T<2.4 or k=='B' or T>E-1.5):   # camera screen
            if T%1<.6:d.ellipse((60,150,88,178),fill=(255,60,50))
            d.text((104,164),f'REC  00:{int(T):02d}',font=ImageFont.truetype(D+'../Barlow.ttf',52),fill=(255,255,255),anchor='lm',stroke_width=3,stroke_fill=(10,12,20))
        p.stdin.write(im.tobytes());g+=1
p.stdin.close();p.wait();print('frames',g)
