# assemble: python asm.py FRAMES_DIR OUT W H FPS
import sys,subprocess as sp
from PIL import Image,ImageDraw,ImageFont
d,out,W,H,fps=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6])
C=[(.4,2.0,"There's nowhere to run."),(2.0,3.4,"Give me the bread."),(3.85,4.75,"Arrest me."),(4.75,6.45,"But let me take it home first."),(6.9,7.65,"Home?"),(7.65,8.75,"Who is it for?"),(9.4,11.6,"She hasn't eaten for two days.")]
f=ImageFont.truetype('/home/user/bl/baloo.ttf',int(W*.062));inp=[];fc='[0:v]scale=%d:%d:flags=lanczos,unsharp=5:5:0.35[v0]'%(W,H)
for i,(a,b,t) in enumerate(C):
    im=Image.new('RGBA',(W,H),(0,0,0,0));g=ImageDraw.Draw(im);g.text((W/2,H*.855),t,font=f,anchor='mm',fill='white',stroke_width=max(2,W//200),stroke_fill=(14,10,24,235));im.save(f'/tmp/c{i}.png');inp+=['-i',f'/tmp/c{i}.png'];fc+=f";[v{i}][{i+2}:v]overlay=enable='between(t,{a},{b})'[v{i+1}]"
sp.run(['ffmpeg','-v','error','-y','-framerate',str(fps),'-i',f'{d}/%04d.jpg','-i','/home/user/bl/mix.wav',*inp,'-filter_complex',fc,'-map',f'[v{len(C)}]','-map','1:a','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p','-r','24','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True)
