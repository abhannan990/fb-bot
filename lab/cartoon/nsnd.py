import numpy as np, scipy.signal as ss, soundfile as sf
SR=24000; N=SR*15; t=np.arange(N)/SR; r=np.random.default_rng(9); n=lambda: r.normal(0,1,N)
def bp(x,lo,hi): b,a=ss.butter(2,[lo/(SR/2),hi/(SR/2)],'band'); return ss.lfilter(b,a,x)
def lp(x,f): b,a=ss.butter(2,f/(SR/2)); return ss.lfilter(b,a,x)
def env(t0,att,dec): e=np.zeros(N); i=int(t0*SR); tt=np.arange(N-i)/SR; e[i:]=np.minimum(tt/att,1)*np.exp(-tt/dec); return e
mix=bp(n(),150,900)*0.05                                     # wind
cr=np.zeros(N)                                               # crickets (real ones) chirping, stop at the click
for k in np.arange(0.2,6.6,0.42):
    for j in range(3): i=int((k+j*0.05)*SR); m=int(0.03*SR); cr[i:i+m]+=np.sin(2*np.pi*4300*np.arange(m)/SR)*np.hanning(m)
mix+=cr*0.05
mix+=lp(n(),120)*env(2.0,0.05,1.0)*0.4+lp(n(),120)*env(9.5,0.05,1.2)*0.3   # distant guns
def click(t0,g):
    global mix; i=int(t0*SR); m=int(0.035*SR); tt=np.arange(m)/SR; mix[i:i+m]+=(np.sin(2*np.pi*2600*tt)*np.exp(-tt*160)+0.6*r.normal(0,1,m)*np.exp(-tt*260))*g
click(6.7,0.9); click(14.25,1.0)
mix+=bp(n(),2000,7000)*((t>9.0)&(t<10.8))*0.06*np.abs(np.sin(t*7))          # grass rustle as figure rises
hb=np.zeros(N)
for b in np.arange(6.9,14.2,0.55-0.0):
    for o,a in ((0,1),(0.14,.6)): i=int((b+o)*SR); m=int(0.15*SR); tt=np.arange(m)/SR; hb[i:i+m]+=a*np.sin(2*np.pi*50*tt)*np.exp(-tt*26)
mix+=hb*0.5
dr=(np.sin(2*np.pi*55*t)+0.4*np.sin(2*np.pi*82.5*t))*np.clip((t-6.7)/7,0,1)*0.10*(t<14.25); mix+=dr  # rising drone
mix+=np.sin(2*np.pi*1100*t)*env(6.7,0.4,1.2)*0.03                              # stinger
v,_=sf.read('nvo.wav'); mix+=v[:N]*1.6
mix/=np.abs(mix).max()*1.1; sf.write('nmix.wav',mix,SR)
