# Music + effects written in code, 120 BPM, every hit taken from the same timeline as the picture (tl.py).
import numpy as np, subprocess, sys, math, os
from scipy.signal import butter,sosfilt,fftconvolve
import tl
SR=48000; BT=.5; N=int((tl.BEATS*BT)*SR); rng=np.random.default_rng(4); R='..'
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(np.float64)
def filt(x,k,f,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def bus(): return np.zeros(N)
def add(b,x,beat,g=1.):
    i=int(round(beat*BT*SR)); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i)
    if n>0: b[i:i+n]+=x[:n]*g
t=lambda d:np.arange(int(d*SR))/SR
def kick(d=.42,f0=150,f1=44): x=t(d); return np.tanh(2.2*np.sin(2*np.pi*(f1*x+(f0-f1)*(1-np.exp(-x*38))/38))*np.exp(-x*8.5))+.25*filt(rng.normal(size=len(x)),'highpass',3000)*np.exp(-x*260)
def snare(): x=t(.26); return .75*filt(rng.normal(size=len(x)),'bandpass',[900,9000])*np.exp(-x*19)+.5*np.sin(2*np.pi*190*x)*np.exp(-x*28)
def hat(d=.05): x=t(d+.03); return filt(rng.normal(size=len(x)),'highpass',8000)*np.exp(-x/d*3)
def saw(f,x): return sum(np.sin(2*np.pi*f*k*x+k)/k for k in range(1,14) if f*k<9000)
def bass(f,d=.2,cut=900): x=t(d); return np.tanh(1.6*filt(saw(f,x)+.6*saw(f*1.006,x),'lowpass',cut)*np.minimum(1,x/.004)*np.exp(-x*5))+.6*np.sin(2*np.pi*f*x)*np.exp(-x*5)
def pluck(f,d=1.3): x=t(d); return (np.sin(2*np.pi*f*x+1.6*np.exp(-x*7)*np.sin(2*np.pi*f*3.01*x))*np.exp(-x*3.4)+.35*np.sin(2*np.pi*f*2*x)*np.exp(-x*6))*np.minimum(1,x/.002)
def zap(): x=t(.11); return filt(rng.normal(size=len(x))*(rng.random(len(x))>.55),'highpass',3500)*np.exp(-x*42)+.4*np.sin(2*np.pi*(2600*x-7000*x*x))*np.exp(-x*50)
def boom(g=1): x=t(1.1); return np.tanh(2.5*filt(rng.normal(size=len(x)),'lowpass',420)*np.exp(-x*6.5))+1.1*np.sin(2*np.pi*(38*x+3*(1-np.exp(-x*25))))*np.exp(-x*4.2)
hit=[load(f'{R}/reels3/sfx_oga/metal_hit_0{i}.ogg') for i in range(1,6)]; slam=load(f'{R}/reels3/sfx_oga/metal_slam_01.ogg'); eng=load(f'{R}/vb/sfx_rec/engine_heavy.wav')
hit=[h/np.abs(h).max() for h in hit]; slam/=np.abs(slam).max(); eng/=np.abs(eng).max()
dr,bs,ml,fx,en=(bus() for _ in range(5))
D=36.71; roots=[D,D,D*2**(3/12),D*2**(-2/12)]        # D D F C
def full(b0,b1,lead=True):
    b=b0
    while b<b1:
        add(dr,kick(),b,.95)
        if b%2==1: add(dr,snare(),b,.62)
        for q in range(4): add(dr,hat(.03 if q%2==0 else .055),b+q/4,(.10,.07,.20,.07)[q])
        r=roots[int(b//4)%4]
        for q,(m,g) in enumerate(((1,.0),(2,.8),(1,.75),(2,.85))): add(bs,bass(r*m,.13,1100),b+q/4,g*.42)
        if lead:
            for q,o in enumerate((0,7,12,7)): add(ml,pluck(r*8*2**(o/12),.5),b+q/4,.085)
        b+=1
full(0,4)
for q in range(8): add(dr,hat(),4+q/2,.10*(1-q/8))
add(dr,kick(),4,.9)
# recorded engine loop: follows the crank speed. Playback rate glides with rpm.
idx=np.arange(N)/SR/BT; rate=np.array([tl.rate(b) for b in np.arange(0,tl.BEATS+.01,.02)]); rr=np.interp(idx,np.arange(len(rate))*.02,rate)
sp=1.35*(rr/90)**.42; amp=np.clip((rr/90)**.55,0,1)*(rr>2.5); amp=np.convolve(amp,np.ones(2400)/2400,'same')
ph=np.cumsum(sp)%(len(eng)-1); en+=np.interp(ph,np.arange(len(eng)),eng)*amp*.55
# firing frequency tone on top (real: 180 firings a second at 2,400 rpm)
fire=np.cumsum(rr*2/SR)*2*np.pi; en+=.16*filt(np.tanh(3*np.sin(fire))+.6*np.tanh(3*np.sin(fire/2+.4)),'lowpass',900)*np.where(rr>8,1,0)*np.convolve(amp,np.ones(4800)/4800,'same')
# slow part: one hit per spark
sc=[0,3,5,7,10,12,15,17,19]                                # nine notes, D minor pentatonic going up
fired=[]
for i in range(int(4.5*200),int(39.7*200)):
    a,b=i/200,(i+1)/200
    if abs(tl.s(b)-tl.s(a))<5 and tl.rate(a)<22:
        n0=math.floor(tl.s(b)+1e-9)
        if n0>tl.s(a)+1e-9: fired.append((a+(b-a)*(n0-tl.s(a))/(tl.s(b)-tl.s(a)) if tl.s(b)!=tl.s(a) else a,n0))
fired+=[(20.,0)]; fired.sort(); print([ (round(b,2),n) for b,n in fired][:40])
for b,n in fired:
    big=abs(b-13)<.02; k=n%9; v=1/(1+max(0,tl.rate(b)-1)*.35)
    add(fx,zap(),b,.42*v); add(fx,boom(),b,(1.0 if big else .34)*v**.6)
    if b>=36 or b<8: add(fx,hit[n%5],b,.22*v); add(dr,kick(.3),b,.75*v**.6)
    elif 20<=b<32: add(ml,pluck(D*8*2**(sc[k]/12)),b,.42); add(ml,pluck(D*16*2**(sc[k]/12)),b,.12)
    elif not big: add(ml,pluck(D*8*2**(sc[k]/12),.8),b,.16)
for b in np.arange(8,36,1.): add(dr,kick(.5,110,40),b,.55 if b<20 else .75)
for b in np.arange(20,36,.5): add(dr,hat(.04),b+.25*0+.0,.07 if b%1==0 else .13)
for b in np.arange(24,36,1.):
    r=roots[int(b//4)%4]
    for q in(.5,.75): add(bs,bass(r*2,.12,700),b+q,.30)
for b in np.arange(29,36,2.): add(dr,snare(),b,.40)
# drone under the slow part
x=t(28*BT); dro=filt(saw(D*2,x)+saw(D*2*1.004,x)+.7*saw(D*3,x),'lowpass',330)*np.minimum(1,x/1.5)*np.minimum(1,(x[-1]-x)/.8); add(ml,dro,8,.06)
for b,k in((8.5,1),(10.75,2),(17.5,3)): add(fx,hit[k],b,.30)   # stroke changes: valve clack
for i in range(16): add(dr,snare(),36+i*.25,.10+.30*(i/16)**1.5)
x=t(4*BT); ris=filt(rng.normal(size=len(x)),'highpass',1200)*(x/x[-1])**2.2; add(fx,ris,36,.22)
add(fx,boom(),40,.9); add(fx,slam,40,.35)
full(40,50); 
x=t(2.5*BT); add(fx,filt(rng.normal(size=len(x)),'bandpass',[250,1800])*np.sin(np.pi*x/x[-1])**2,46.5,.16)
add(fx,slam,48.95,.95); add(fx,boom(),49,.85); add(dr,kick(),50,.95); add(ml,pluck(D*8,2.),50,.4); add(ml,pluck(D*4,2.),50,.5); add(fx,boom(),50,.6)
# mix: music ducks under the kick, light room, limiter
env=np.zeros(N)
for b in range(0,50):
    if b<4 or b>=40: i=int(b*BT*SR); e=np.exp(-np.arange(int(.3*SR))/SR*11); n=min(len(e),N-i); env[i:i+n]=np.maximum(env[i:i+n],e[:n])
du=1-.55*env
L=dr+(bs+ml)*du+fx+en*(.55+.45*du)*.8
ir=lambda s:(lambda q:q*np.exp(-np.arange(len(q))/SR*7))(np.random.default_rng(s).normal(size=int(.9*SR)))
wet=ml*.9+fx*.35+dr*.12
def rev(s): w=fftconvolve(wet,ir(s))[:N]; return filt(w,'highpass',300)*.012
st=np.stack([L+rev(1),L+rev(2)]); fade=np.clip((tl.BEATS*BT-np.arange(N)/SR)/.95,0,1)**1.3; st*=fade
st=np.tanh(st*1.05)*.9
np.save('/tmp/stems.npy',np.stack([dr,bs+ml,fx,en]).astype(np.float32))
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000','-c:a','pcm_s16le',sys.argv[1]],input=st.T.astype(np.float32).tobytes(),check=True)
