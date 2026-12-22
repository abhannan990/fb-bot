import numpy as np,subprocess as sp
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000;T=5.875;N=int(T*SR);rng=np.random.default_rng(3);bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def ld(f,s,d):return np.frombuffer(sp.run(['ffmpeg','-v','error','-ss',str(s),'-t',str(d),'-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
o=np.zeros(N+SR)
def put(x,t,g):
    i=int(t*SR)
    if 0<=i<N:x=x[:len(o)-i];o[i:i+len(x)]+=x*g
r=ld('/home/user/st/sfx/rain-thunder.ogg',6,T);r=r/np.sqrt((r**2).mean());o[:len(r)]+=r*.045
def step(wet):
    n=int(.22*SR);t=np.arange(n)/SR;q=rng.normal(size=n)
    th=np.sin(2*np.pi*(95*t-140*t*t))*np.exp(-t*38);sc=bp(q,700,2600)*np.exp(-t*34);sp_=bp(rng.normal(size=n),2200,8500)*np.exp(-t*17)*(1-np.exp(-t*140));return th*.9+sc*.55+sp_*wet
for st,L,g in((0,2.3,.30),(2.3,1.25,.55),(3.55,2.33,.24)):
    k=0
    while True:
        a=(k//2+(.52 if k%2 else 0))*.6+.03
        if a>=L:break
        put(step(.75 if g>.4 else .5),st+a,g*rng.uniform(.88,1.1));k+=1
def breath(d,hi):
    n=int(d*SR);t=np.linspace(0,1,n);return bp(rng.normal(size=n),500 if not hi else 900,2300 if not hi else 3800)*np.sin(np.pi*t**.8)**2
t=.12
while t<T-.3:
    g=.16 if t<2.3 else .07 if t<3.5 else .26;put(breath(.24,1),t,g*.8);put(breath(.30,0),t+.29,g);t+=.62
# music: racing low strings + heartbeat, rising to the close-up
tt=np.arange(N)/SR;m=np.zeros(N);b=.3
for i in range(int(T/b)):
    f=[73.4,73.4,87.3,73.4,69.3,73.4,87.3,98][i%8]*(1 if i<12 else 1.122);n=int(.28*SR);x=np.arange(n)/SR;s=sum(np.sin(2*np.pi*f*k*x+k)/k**1.1 for k in range(1,9))*np.exp(-x*9)*(1-np.exp(-x*250));j=int(i*b*SR);e=min(N,j+n);m[j:e]+=s[:e-j]*(.10+.012*i)
pad=sum(np.sin(2*np.pi*f*tt+3*np.sin(tt*5+f)*.02)/k for f in(146.8,174.6,220) for k in(1,2));m+=pad*.028*np.clip((tt-2.8)/2,0,1);o[:N]+=m*.55
th=ld('/home/user/st/sfx/distant_expl.wav',0,3);th=th/np.abs(th).max();put(sosfilt(butter(2,400,fs=SR,output='sos'),th),3.5,.45)
o=o[:N];o*=np.minimum(1,np.minimum(tt/.03,(T-tt)/.35));o=np.tanh(o*1.3)/1.3;wavfile.write('/tmp/run.wav',SR,(o/np.abs(o).max()*.8*32767).astype('i2'))
