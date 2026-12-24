"""Sound of version 2: narrator + effects + quiet music written in code, all on the picture's timeline (tl2.py). usage: sound2.py out.wav"""
import numpy as np, subprocess, sys, math, os
from scipy.signal import butter,sosfilt,fftconvolve
import tl2 as q
SR=48000; BT=.5; N=int(q.N/q.FPS*SR); rng=np.random.default_rng(4); R='..'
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

D0=36.71
mu,fx,en=(bus() for _ in range(3)); S=lambda b,x,sec,g=1.: add(b,x,sec/BT,g)
def noise(d,lo,hi): return filt(rng.normal(size=int(d*SR)),'bandpass',[lo,hi])
def click(f=2600,d=.05): x=t(d); return (np.sin(2*np.pi*f*x)*.5+np.sin(2*np.pi*f*1.51*x)*.35)*np.exp(-x*110)+noise(d,1500,7000)*np.exp(-x*160)*.5
def swell(d,lo,hi): x=t(d); return noise(d,lo,hi)*np.sin(np.pi*x/d)**2
# --- hand crank: ratchet clicks and a heavy creak on every turn
def crank(a,b,g):
    for k in range(int(q.turns(a)*6)+1,int(q.turns(b-.02)*6)+1):
        lo,hi=a,b
        for _ in range(30):
            m=(lo+hi)/2
            if q.turns(m)*6<k: lo=m
            else: hi=m
        S(fx,click(2300 if k%6 else 1500),lo,g*(.8 if k%6 else 1.5))
        if k%6==0: S(fx,hit[(k//6)%5][:int(.35*SR)]*np.exp(-t(.35)*9)[:len(hit[(k//6)%5][:int(.35*SR)])],lo,g*.55)
crank(0,q.C_OPEN,.30); crank(q.C_LAST,q.C_END,.42)
S(fx,swell(1.5,200,1400),.0,.16)                                                       # sweep round the tank
S(fx,slam,q.C_OPEN+.12,.35); S(fx,swell(1.0,120,900),q.C_OPEN+.1,.30)                  # hull slides open
for k in range(9): S(fx,pluck(D0*8*2**([0,3,5,7,10,12,15,17,19][k]/12),.5),q.word(3,'nine')+k*.085,.13); S(fx,click(3000),q.word(3,'nine')+k*.085,.16)
def drop_(f): x=t(.16); return np.sin(2*np.pi*(f*x+f*3.2*x*x))*np.exp(-x*30)*np.minimum(1,x/.004)
z=q.C_OIL+.35
while z<q.C_HIT-.2: S(fx,drop_(rng.uniform(420,820)),z,.26); z+=rng.uniform(.16,.34)
# --- starter motor winds up, piston meets the oil, rod snaps
d=q.WALL-q.START; x=t(d); f=70+150*(x/d)**1.6; S(en,(np.tanh(2*np.sin(2*np.pi*np.cumsum(f)/SR))*.5+saw(1,np.cumsum(f*2)/SR)*.22+noise(d,300,2500)*.10)*np.minimum(1,x/.05)*np.minimum(1,(d-x)/.02),q.START,.30)
S(fx,boom(),q.WALL,1.7); S(fx,hit[1],q.WALL,1.1)
d=q.SNAP-q.WALL; x=t(d); S(en,(np.tanh(3*np.sin(2*np.pi*58*x))*.5+noise(d,200,1200)*.15)*(.6+.4*np.sin(2*np.pi*13*x))*np.exp(-x*1.2),q.WALL,.30)   # motor stalls
S(fx,slam,q.SNAP,2.4); S(fx,hit[3],q.SNAP+.02,2.0); S(fx,boom(),q.SNAP,1.8)
for k in range(5): S(fx,hit[k],q.SNAP+.18+.11*k,.30/(1+.7*k))
# --- turned slowly, stuck, plug out, oil out
for k in range(9): S(fx,click(1900),q.L[5]+.35+k*(q.JAM-q.L[5]-.4)/9,.22)
S(fx,hit[2],q.JAM,.55); S(fx,hit[2],q.JAM+.33,.32)
for k in range(8): S(fx,click(3600,.04),q.PLUG+.05+k*.13,.16)
S(fx,hit[4],q.DRAIN+.45,.20)
d=1.6; x=t(d); g_=noise(d,250,1500)*(.55+.45*np.sin(2*np.pi*(9*x+2*np.sin(7*x))))*np.minimum(1,x/.1)*np.minimum(1,(d-x)/.5); S(fx,g_,q.DRAIN,.30)
for k in range(14): S(fx,drop_(rng.uniform(260,520)),q.DRAIN+.1+k*.1,.16)
# --- the engine fires and settles (recorded engine)
a=q.C_END; n=N-int(a*SR); x=np.arange(n)/SR; sp=.75+.75*np.minimum(1,x/.5)-.35*np.clip((x-1.2)/1.2,0,1); ph=np.cumsum(sp)%(len(eng)-1); am=np.minimum(1,x/.08)*(1-.35*np.clip((x-.9)/1.0,0,1))
en[int(a*SR):]+=np.interp(ph,np.arange(len(eng)),eng)*am*.62; S(fx,boom(),a,.75); S(fx,slam,a+1.9,.5)
# --- music: quiet, tense, 100 beats a minute; silent when the rod snaps, comes back warmer
B=.6; roots=[D0,D0,D0*2**(3/12),D0*2**(-2/12)]
def bar(z,r,lv,lead):
    S(mu,kick(.4,110,42),z,.50*lv)
    for k,(m,g) in enumerate(((2,.5),(2,.35),(3,.35),(2,.4))): S(mu,bass(r*m,.24,520),z+k*B/2,.34*g*lv*2)
    if lead:
        for k,o in enumerate(lead): S(mu,pluck(r*4*2**(o/12),.9),z+k*B/2,.13*lv)
z=.0;k=0
while z<q.C_HIT-.3: bar(z,roots[(k//2)%4],1,(0,7,12,7) if z<q.C_NINE else (0,3,7,3)); z+=2*B; k+=1
x=t(q.WALL-q.C_HIT); S(mu,filt(saw(D0*2,x)+saw(D0*2*1.006,x)+.6*saw(D0*2*2**(1/12),x),'lowpass',420)*(x/x[-1])**1.2,q.C_HIT,.10)
for k in range(int((q.WALL-q.C_HIT)/.3)): S(mu,kick(.25,90,44),q.C_HIT+k*.3,.18+.03*k)
z=q.L[5];k=0
while z<q.C_LAST-.5: bar(z,roots[(k//2)%4],.8,(0,3,7,12)); z+=2*B; k+=1
bar(q.C_LAST,D0*2**(-2/12),1,(0,4,7,12)); 
for o in (0,7,12,16): S(mu,pluck(D0*2**(3/12)*4*2**(o/12),3.2),q.C_END,.17); S(mu,pluck(D0*2**(3/12)*4*2**(o/12),2.6),q.C_END+1.5,.13)
# --- mix: everything steps down while the narrator talks
v=load('voice.flac'); v=np.pad(v,(0,max(0,N-len(v))))[:N]
e=np.sqrt(np.convolve(v*v,np.ones(4800)/4800,'same')); on=np.clip(e/.03,0,1); on=np.convolve(on,np.ones(7200)/7200,'same')
wet=fftconvolve(mu*.8+fx*.35,(lambda k:k*np.exp(-np.arange(len(k))/SR*7))(np.random.default_rng(1).normal(size=int(.9*SR))))[:N]*.012
bed=(mu*.50+filt(wet,'highpass',300))*(1-.80*on)+(fx*.62+en*.62)*(1-.84*on)
fade=np.clip((N/SR-np.arange(N)/SR)/1.3,0,1)**1.2; bed=np.tanh(bed*.9*fade)
st=np.stack([v*1.55+bed,v*1.55+np.roll(bed,int(.0004*SR))]); st=np.tanh(st*.8)/.8
fr=int(.2*SR); r=lambda y:np.sqrt((y[:N//fr*fr].reshape(-1,fr)**2).mean(1)+1e-12); V_,B_=r(v*1.55),r(bed); sel=V_>.03
print('voice over bed, median dB',round(float(np.median(20*np.log10(V_[sel]/B_[sel]))),1),' under 10 dB:',round(float((20*np.log10(V_[sel]/B_[sel])<10).mean()*100),1),'%')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000','-c:a','pcm_s16le',sys.argv[1]],input=st.T.astype(np.float32).tobytes(),check=True)
