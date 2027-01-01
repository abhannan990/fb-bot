"""Breakfast test sound: tight voice, one unbroken music bed. python3 snd2.py OUT.wav"""
import sys, subprocess, numpy as np, soundfile as sf
H='/home/user/fb-bot/wj/spy'; END=23.3; SR=48000; N=int((END+.5)*SR)
src=open(f'{H}/mix.py').read(); src=src[:src.index('# ---- music, D minor')].replace("W, END = sys.argv[1], float(sys.argv[2])","pass").replace("os.path.dirname(os.path.abspath(__file__))","'"+H+"'"); exec(compile(src,'mix','exec'))
v,s0=sf.read('/tmp/t_voice.wav'); assert s0==SR
V=np.zeros(N,np.float32); V[:len(v)]=v; V[len(v)-int(.05*SR):len(v)]*=np.linspace(1,0,int(.05*SR))
# music: low strings whose chords overlap, so there is never a hole
for a,b,ms,g,c in ((-0,4.9,(26,38,45,53),.34,520),(4.3,9.6,(26,33,41),.36,480),(9.0,13.9,(34,41,50),.36,600),(13.3,18.0,(26,32,38),.42,460),(17.3,21.6,(31,38,46),.34,560),(20.9,23.3,(26,27,38),.42,460)): put(mus,pad(ms,b-a,c),a,g,fi=.5,fo=.75)
B=.3
for i in range(int(20.9/B)):
    t=i*B; r=26 if t<9.3 else 34 if t<13.6 else 26 if t<17.6 else 31
    k=.20 if t<4.6 else .32 if t<17.6 else .22
    put(mus,low(r+(0,12,7,12,3,12,7,12)[i%8],.42),t,k*(1.35 if i%4==0 else .9),.2*(-1)**i)
for t,m in ((.1,62),(1.44,65),(2.76,69),(4.1,68),(17.83,62),(19.4,65),(20.8,61),(22.0,57)): put(mus,piano(m),t,.3,.1,fo=.5)
for i,t in enumerate(np.arange(4.7,20.9,.6)): put(mus,tick(i%2==0),t,.12,.25*(-1)**i)
q=F(nz(13.6),'lowpass',420); put(fx,q,0,.02,fi=.1,fo=.2); put(fx,F(nz(7.2),'lowpass',420),16.1,.02,fi=.2,fo=.2); put(fx,load(S('rain'),2.6),13.55,.34,fi=.08,fo=.15)
def clink(t,g=.2,f=2350): q=T(.35); put(fx,nm(sum(np.sin(2*np.pi*f*k*q)*np.exp(-q*(14+9*i))*w for i,(k,w) in enumerate(((1,1),(2.76,.5),(5.4,.25))))),t,g)
def beep(t,g=.16,f=1320): q=T(.16); put(fx,np.sin(2*np.pi*f*q)*np.exp(-q*26),t,g)
def whoosh(t,g=.17): x=F(nz(.3),'bandpass',400,2600)*np.hanning(int(.3*SR)); put(fx,nm(x),t-.14,g)
[whoosh(t) for t in (1.40,2.72,4.62,7.98,9.36,11.26,13.6,16.12,17.74,21.28)]
[put(fx,step(),t,.3,-.3) for t in (.1,.4,.68)]; clink(1.72,.2); clink(.95,.1,2900); clink(3.0,.1,2100); put(fx,nm(whoosh.__code__ and np.sin(2*np.pi*520*T(.09))*np.exp(-T(.09)*40)),3.76,.2)
[beep(t,.1,2100) for t in (5.85,5.97,6.9,7.02)]; put(fx,boom(.8,58),5.8,.35); put(fx,boom(.8,54),6.85,.35); beep(8.31,.16); beep(8.71,.16,1560); put(fx,cloth(.35),8.0,.3)
put(fx,boom(1.2,48),9.81,.4); put(fx,boom(1.4,44),10.3,.6); put(fx,boom(.9,60),10.61,.4)
[put(fx,boom(.5,70),t,.4) for t in (11.65,11.86,12.07)]; [put(fx,load(S('paper2'))[:int(.25*SR)],12.73+i*.16,.5) for i in range(3)]; put(fx,breath(.8),12.5,.24)
put(fx,cloth(.5),14.4,.35); put(fx,boom(2,40),15.45,.6); put(mus,riser(1.0),15.97,.10,fo=.02); put(fx,boom(2.2,36),16.97,.95); put(fx,F(nz(.5),'bandpass',900,6000)*np.exp(-T(.5)*6)*.3,16.98,.5)
put(fx,F(nz(1.6),'bandpass',250,1500)*np.hanning(int(1.6*SR))*.35,19.0,.34); clink(20.62,.18)
[put(fx,heart(),t,.45) for t in (21.35,22.2)]; put(fx,nm(np.sin(2*np.pi*(190*T(.16)-380*T(.16)**2))*np.hanning(int(.16*SR))),22.02,.3); put(fx,boom(1.4,40),22.35,.6)
ir=np.stack([F(nz(1.2),'lowpass',2600)*np.exp(-T(1.2)*4.6) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0)); wet=lambda x,g:x+g*np.stack([fftconvolve(x[:,c],ir[:,c])[:N] for c in (0,1)],1)
mus,fx=wet(mus,.3),wet(fx,.14); rms=lambda x:np.sqrt((x**2).mean()); vr=np.sqrt((V[np.abs(V)>.02]**2).mean())
mus*=vr*10**(-17/20)/rms(mus[:,0]); fx*=vr*.9/np.abs(fx).max()
env=F((np.abs(V)>.02).astype(float),'lowpass',3); mus*=(1.35-.4*np.clip(env,0,1))[:,None]
o=V[:,None]+mus+fx; o=o[:int(END*SR)]; n=int(.45*SR); o[-n:]*=np.linspace(1,0,n)[:,None]; sf.write('/tmp/t_mix.wav',o*.7/max(1,np.abs(o).max()),SR,subtype='FLOAT'); sf.write('/tmp/t_mus.wav',(mus+fx)[:int(END*SR)],SR,subtype='FLOAT')
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/t_mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000',sys.argv[1]],check=True)
db=lambda x:round(20*np.log10(rms(x)+1e-9)); print('voice',db(V[np.abs(V)>.02]),'music each .5 s',[db((mus)[int(i*.5*SR):int((i*.5+.5)*SR)]) for i in range(46)])
