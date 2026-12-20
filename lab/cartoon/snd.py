import numpy as np, scipy.signal as ss, soundfile as sf, json
SR=24000; N=SR*20; t=np.arange(N)/SR; r=np.random.default_rng(5)
def bp(x,lo,hi): b,a=ss.butter(2,[lo/(SR/2),hi/(SR/2)],'band'); return ss.lfilter(b,a,x)
def lp(x,f): b,a=ss.butter(2,f/(SR/2)); return ss.lfilter(b,a,x)
def env(t0,att,dec): e=np.zeros(N); i=int(t0*SR); tt=np.arange(N-i)/SR; e[i:]=np.minimum(tt/att,1)*np.exp(-tt/dec); return e
mix=np.zeros(N); n=lambda: r.normal(0,1,N)
mix+=bp(n(),200,1200)*0.03                                   # night wind
for tb in (3.2,9.8,12.0,15.5,17.2): mix+=lp(n(),150)*env(tb,0.02,0.8)*0.5   # distant artillery
def boom(t0,g): 
    global mix; mix+=(lp(n(),300)*env(t0,0.004,0.6)+np.sin(2*np.pi*45*t)*env(t0,0.002,0.5)+bp(n(),800,5000)*env(t0,0.002,0.15)*0.6)*g
boom(0.15,1.2); boom(7.15,2.2); boom(19.0,0.9)
def ting(t0,f,g): 
    global mix; mix+=(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*2.76*t))*env(t0,0.001,0.25)*g
ting(0.4,2200,0.25); ting(1.55,1700,0.35); ting(18.0,2200,0.25); ting(18.7,1500,0.3)
m=(t>5.6)&(t<7.15); f=1400-500*np.clip((t-5.6)/1.55,0,1); ph=np.cumsum(2*np.pi*f/SR); mix+=np.sin(ph)*m*0.18*np.clip((t-5.6)/1.5,0,1)   # whistle
mix+=np.sin(2*np.pi*3800*t)*env(7.4,0.3,1.6)*0.05                              # ear ring
mix+=bp(n(),1500,6000)*((r.random(N)<0.004)&(t>7.5)&(t<10)).astype(float)*2*0.15   # dirt patter
mix+=bp(n(),3000,9000)*((t>13)&(t<15.5))*0.04                                    # sizzle
# tense drum pulse + payoff chord
for b in np.arange(0.0,7.1,0.5): mix+=np.sin(2*np.pi*70*t)*env(b,0.002,0.12)*0.25
for fq in (220,277,330): mix+=np.sin(2*np.pi*fq*t)*env(16.5,0.3,2.5)*0.05
L=json.load(open('lines.json')); LT=[1.0,2.7,5.1,10.7,13.4,16.6]
for i,(w,tx,d) in enumerate(L):
    a,sr=sf.read(f'v{i}.wav'); a=ss.resample(a,int(len(a)*SR/sr)); s=int(LT[i]*SR); mix[s:s+len(a)]+=a*1.4
mix/=np.abs(mix).max()*1.1; sf.write('mix.wav',mix,SR)
