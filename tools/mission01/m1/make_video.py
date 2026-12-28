"""frames + sound + captions -> mp4.  python make_video.py FRAMES_DIR mix.wav out.mp4"""
import sys,os,json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
D=os.path.dirname(os.path.abspath(__file__))+'/';TL=json.load(open(D+'cut.json'));FR,MIX,OUT=sys.argv[1:4];FPS=24;W,H=1080,1920
f=ImageFont.truetype(D+'../Bebas.ttf',92);fs=ImageFont.truetype(D+'../Barlow.ttf',44);fb=ImageFont.truetype(D+'../Bebas.ttf',150)
CAP=json.load(open(D+'caps.json'))   # [start,end,[words...],[word starts]]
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
                    on=T>=st[j]-.02 and (j+1==len(ws) or T<st[j+1]-.02);text(d,x,1235,q,f,(255,220,60) if on else (255,255,255));x+=w[j]+sp
        if T<2.3:
            u=min(1,T/.12);t1='HE IS BREAKING INTO';t2='PRISON';d.text((W/2,235),t1,font=ImageFont.truetype(D+'../Bebas.ttf',104),fill=(255,255,255),anchor='mm',stroke_width=7,stroke_fill=(10,12,20));d.text((W/2,365),t2,font=fb,fill=(255,168,60),anchor='mm',stroke_width=8,stroke_fill=(10,12,20))
        E=N/FPS
        if T>E-1.9:
            a=min(1,(T-(E-1.9))/.35);o=Image.new('RGBA',(W,H),(0,0,0,0));q=ImageDraw.Draw(o);q.text((W/2,250),'MISSION 01',font=fb,fill=(255,168,60,int(255*a)),anchor='mm',stroke_width=7,stroke_fill=(10,12,20,int(255*a)));q.text((W/2,370),'NOW HE HAS TO GET OUT',font=f,fill=(255,255,255,int(255*a)),anchor='mm',stroke_width=6,stroke_fill=(10,12,20,int(255*a)));im.paste(o,(0,0),o)
        p.stdin.write(im.tobytes());g+=1
p.stdin.close();p.wait();print('frames',g)
