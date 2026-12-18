import soundfile as sf, numpy as np, scipy.signal as ss, sys, subprocess
from faster_whisper import WhisperModel
SR=48000; M=WhisperModel("base.en",device="cpu",compute_type="int8")
def load(p):
    a,sr=sf.read(p,dtype="float32"); a=a.mean(1) if a.ndim>1 else a; return ss.resample_poly(a,SR,sr).astype(np.float32)
def trim(a, cut_after_words=None):
    if cut_after_words: a=a[:int(2.2*SR)]
    e=np.convolve(np.abs(a),np.ones(480)/480,'same'); th=e.max()*0.04; idx=np.where(e>th)[0]
    s=max(0,idx[0]-int(0.05*SR)); en=min(len(a),idx[-1]+int(0.12*SR)); b=a[s:en].copy()
    f=int(0.015*SR); b[:f]*=np.linspace(0,1,f); b[-f:]*=np.linspace(1,0,f); return b
def _old(a, cut_after_words=None):
    a16=ss.resample_poly(a,16000,SR).astype(np.float32)
    w=[x for s in M.transcribe(a16,language="en",word_timestamps=True)[0] for x in s.words]
    if cut_after_words: w=w[:cut_after_words]
    s=max(0,w[0].start-0.06); e=min(len(a)/SR,w[-1].end+0.12)
    b=a[int(s*SR):int(e*SR)].copy(); f=int(0.015*SR); b[:f]*=np.linspace(0,1,f); b[-f:]*=np.linspace(1,0,f); return b
v=sys.argv[1]; cut={0:7} if v=="lewis_hot" else {}
gaps=[0.55,1.15,0.45,0.35,0.7,0.0]
lines=[trim(load(f"v_{v}/l{i}.wav"),cut.get(i)) for i in range(6)]
# speed up slightly (pitch kept) via ffmpeg atempo later; build voice track
t=0.9; starts=[]; parts=[]
for b,g in zip(lines,gaps): starts.append(t); t+=len(b)/SR+g
T=t+2.6; N=int(T*SR); voice=np.zeros(N,np.float32)
for s,b in zip(starts,lines): voice[int(s*SR):int(s*SR)+len(b)]+=b
voice/=np.abs(voice).max()+1e-6
tt=np.arange(N)/SR; rng=np.random.default_rng(3)
def lp(x,f): b,a=ss.butter(2,f/(SR/2)); return ss.lfilter(b,a,x).astype(np.float32)
def env(a,b,fi=0.3,fo=0.3):
    e=np.zeros(N,np.float32); i0,i1=int(a*SR),int(b*SR); e[i0:i1]=1
    k=int(fi*SR); e[i0:i0+k]*=np.linspace(0,1,k); k=int(fo*SR); e[i1-k:i1]*=np.linspace(1,0,k); return e
help_t=starts[1]; kill_t=starts[3]+len(lines[3])/SR-0.55; last=starts[5]
drone=(np.sin(2*np.pi*55*tt)*0.5+np.sin(2*np.pi*82.4*tt)*0.3)*lp(rng.normal(0,1,N),400)*0.15+np.sin(2*np.pi*41.2*tt)*0.25
bed=drone*(env(0,help_t-0.05,1.5,0.05)+env(help_t+len(lines[1])/SR+0.6,T,1.2,0.8))*0.5
wind=lp(rng.normal(0,1,N),700)*0.05*(1+0.5*np.sin(2*np.pi*0.13*tt))
f=180+12*np.sin(2*np.pi*3.1*tt)+30*np.sin(2*np.pi*0.21*tt); ph=np.cumsum(f)/SR
buzz=lp(ss.sawtooth(2*np.pi*ph),2500)*0.05*(0.4+0.6*np.clip(np.sin(2*np.pi*0.09*tt+1),0,1))*env(starts[2]-0.3,T,2.0,1.0)
hb=np.zeros(N,np.float32)
for k,x in enumerate(np.arange(0.1,help_t-0.2,0.85)):
    for d,g in ((0,1),(0.18,0.7)):
        i=int((x+d)*SR); n=int(0.12*SR); hb[i:i+n]+=np.sin(2*np.pi*48*np.arange(n)/SR)*np.exp(-np.arange(n)/SR*30)*g*0.6
def boom(at,g=1.0,ln=2.5):
    i=int(at*SR); n=min(int(ln*SR),N-i); x=np.arange(n)/SR
    return i,(np.sin(2*np.pi*(38+40*np.exp(-x*8))*x)*np.exp(-x*2.2)+lp(rng.normal(0,1,n),300)*np.exp(-x*5)*0.6)*g
fx=np.zeros(N,np.float32)
for at,g in ((kill_t,0.8),(last+len(lines[5])/SR+0.25,1.2)):
    i,b=boom(at,g); fx[i:i+len(b)]+=b
r0=last-0.3; r1=last+len(lines[5])/SR+0.25; n=int((r1-r0)*SR); x=np.linspace(0,1,n)
fx[int(r0*SR):int(r0*SR)+n]+=lp(rng.normal(0,1,n),3000)*x**3*0.12
mix=voice*0.95+(bed+wind+buzz+hb+fx)*0.55
# duck music under voice
venv=np.convolve(np.abs(voice),np.ones(2400)/2400,'same'); duck=1-0.45*np.clip(venv*8,0,1)
mix=voice*0.95+(bed+wind+buzz+hb)*0.55*duck+fx*0.6
sf.write(f"mix_{v}.wav",mix/np.abs(mix).max()*0.9,SR)
print(v,round(T,1))
