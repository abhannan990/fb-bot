"""voice + rain, sea, thunder, wood steps, searchlight, cloak, door, heartbeat, dark strings -> mix.wav, caps.json"""
import json,os,subprocess,sys,numpy as np
from scipy.signal import butter,sosfilt
D=os.path.dirname(os.path.abspath(__file__))+'/';sys.path.insert(0,D);SR=48000;r=np.random.default_rng(9);TL=json.load(open(D+'cut.json'));B=np.r_[0,np.cumsum(TL)];END=B[-1];N=int(END*SR);S=dict(zip('ABCDEFGHIJ',B))
def load(p):a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy();return a/(np.abs(a).max() or 1)
bp=lambda a,lo,hi:sosfilt(butter(2,[lo,hi],'band',fs=SR,output='sos'),a);nz=lambda n:r.standard_normal(n);X=lambda d:np.arange(int(d*SR))/SR
fx=np.zeros((N,2));mu=np.zeros((N,2))
def put(b,a,t,g,pan=0.):
    i=int(t*SR)
    if i<0:a=a[-i:];i=0
    a=a[:max(0,N-i)]
    if len(a):b[i:i+len(a),0]+=a*g*(1-max(0,pan));b[i:i+len(a),1]+=a*g*(1+min(0,pan))
# --- voice, one line per shot
TM=json.load(open(D+'timeline.json'));vo=load(D+'voice.flac');V=np.zeros(N);caps=[]
seg=[]   # source start, source end, time in the film
Ls=TM['lines'];w0=Ls[0]['words'];cut=(w0[5]['e']+w0[6]['s'])/2
seg.append((0.05,cut,S['A']+.12,w0[:6]));seg.append((cut,Ls[0]['end']+.08,S['B']+.10,w0[6:]))
for k,l,d in zip('CDEFGHIJ',Ls[1:],(.22,.25,.25,.30,.45,.40,.35,.30)):seg.append((l['start']-.02,l['end']+.09,S[k]+d,l['words']))
for a,b,t,w in seg:
    q=vo[int(a*SR):int(b*SR)].copy();e=int(.012*SR);q[:e]*=np.linspace(0,1,e);q[-e:]*=np.linspace(1,0,e);i=int(t*SR);q=q[:N-i];V[i:i+len(q)]+=q
    g=[];
    for j,x in enumerate(w):
        g.append(x)
        if len(g)>=3 and j!=len(w)-2 or x['w'][-1] in'.,?!' or j==len(w)-1:caps.append([g[0]['s']-a+t-.04,g[-1]['e']-a+t+.10,[z['w'].strip('.,').upper() for z in g],[z['s']-a+t for z in g]]);g=[]
for a,b in zip(caps,caps[1:]):
    if b[0]-a[1]<.35:a[1]=b[0]
json.dump(caps,open(D+'caps.json','w'))
# --- weather
ins=np.interp(np.arange(N)/SR,[0,S['J']+.5,S['J']+1.15,END],[1,1,.28,.28])
for c in(0,1):fx[:,c]+=(bp(nz(N),1200,9000)*.045+bp(nz(N),250,900)*.020)*ins
tt=np.arange(N)/SR
for c in(0,1):fx[:,c]+=bp(nz(N),90,700)*(.10+.09*np.sin(tt*1.25+c*.7)**2)*ins*np.interp(tt,[S['G']-.2,S['G'],S['I']-.2,S['I']],[.7,1.6,1.6,.6])
wd=bp(nz(N),140,520);wd=wd/np.abs(wd).max()*(1+.8*np.sin(tt*.9)+.5*np.sin(tt*2.3+1));fx+=np.repeat((wd*ins*.10)[:,None],2,1)
def thunder(t,g):x=X(3.);a=bp(nz(len(x)),28,240)*np.exp(-x*1.3)*(1+.6*np.sin(x*19))*2.4+bp(nz(len(x)),300,4500)*np.exp(-x*9)*.9;put(fx,a,t,g)
thunder(0,.50);thunder(S['D']+.1,.24);thunder(S['F'],.30);thunder(S['I']-.15,.28)
# --- steps on wood, timed from the animation
from shots import act,SH,BI
wh=load(D+'../sfx/wood_hits.mp3')
def step(t,g,p=0):x=X(.22);f=r.uniform(85,120);a=np.sin(2*np.pi*f*x)*np.exp(-x*26)+.55*bp(nz(len(x)),250,1900)*np.exp(-x*42)+.25*np.sin(2*np.pi*f*2.7*x)*np.exp(-x*34);put(fx,a,t,g*r.uniform(.8,1.1),p)
for k,g in(('A',.34),('B',.30),('D',.12),('E',.62),('I',.50)):
    fr=act(k)[30:]
    for q in('l','r'):
        z=np.array([min(f['P'][BI['foot_'+q]][2],f['P'][BI['ball_'+q]][2]+.055) for f in fr]);lo=z.min()+.035
        for i in range(1,len(z)):
            if z[i]<lo<=z[i-1]:step(S[k]+i/24,g,-.15 if q=='l' else .15)
def flap(t,g):x=X(.16);put(fx,bp(nz(len(x)),120,900)*np.sin(np.pi*x/.16)**2,t,g)
for t in np.arange(S['E'],S['F'],.19):flap(t+r.uniform(-.03,.03),.55)
for t in np.arange(S['I'],S['J'],.26):flap(t+r.uniform(-.03,.03),.38)
# searchlight: electric hum and a deep whoosh when it sweeps
def whoosh(t,d,g,lo=120,hi=1400):x=X(d);put(fx,bp(nz(len(x)),lo,hi)*np.sin(np.pi*x/d)**2.2,t,g)
def hum(t,d,g):x=X(d);put(fx,(np.sin(2*np.pi*100*x)+.5*np.sin(2*np.pi*200*x)+.25*np.sin(2*np.pi*300*x))*np.minimum(1,x*8)*np.minimum(1,(d-x)*8),t,g)
hum(S['D'],TL[3],.030);hum(S['F'],TL[5],.045);hum(S['H'],TL[7],.028);whoosh(S['D']+.7,1.4,.55);whoosh(S['E']+.9,1.5,.5);whoosh(S['H']+.1,1.3,.7);whoosh(S['A']+.2,1.6,.35)
def boom(t,g,f=46):x=X(1.6);put(mu,np.sin(2*np.pi*(f*x+26*(1-np.exp(-x*22))/22))*np.exp(-x*2.9),t,g)
sl=load(D+'../sfx/metal_slam_01.ogg');x=X(.16);put(fx,bp(nz(len(x)),900,6000)*np.exp(-x*60),S['F'],.8);put(fx,sl,S['F'],.16)
# lantern creak, boat splash
def splash(t,g,d=.7):x=X(d);put(fx,bp(nz(len(x)),350,2600)*np.exp(-x*6)*np.minimum(1,x*40),t,g)
splash(S['G']+.05,.5);splash(S['G']+1.4,.25,.9);splash(S['H']+.5,.25,.9)
def creak(t,d,f0,f1,g):x=X(d);f=np.interp(x,[0,d*.4,d],[f0,f1,f0*.8]);ph=2*np.pi*np.cumsum(f)/SR;a=np.sign(np.sin(ph))*.3+np.sin(ph*2.01)*.3;a=bp(a*(.6+.4*np.sin(x*63)),260,2600)*np.sin(np.pi*np.clip(x/d,0,1))**.7;put(fx,a,t,g)
creak(S['I']+.3,1.5,70,105,.30);creak(S['J']+.05,1.0,82,58,.42);x=X(1.4);put(fx,np.sin(2*np.pi*58*x)*np.exp(-x*5)+.5*bp(nz(len(x)),100,1200)*np.exp(-x*9),S['J']+1.05,1.0);put(fx,sl,S['J']+1.08,.30)
# --- music: low strings, a pulse that speeds up, stops when the light finds him
def pad(f,t,d,g,br=.5):
    x=X(d);a=0
    for m,dt,h in((1,0,1),(1,.004,1),(1,-.004,1),(2,.002,.45*br),(3,-.002,.28*br),(4,.003,.16*br),(5,0,.09*br)):a=a+h*np.sin(2*np.pi*f*m*(1+dt)*x+m*1.7+2.2*dt*np.sin(5.1*x))
    put(mu,a*np.minimum(1,x/.25)*np.minimum(1,(d-x)/.35),t,g)
D2=73.42;prog=[('A',1,1.5),('B',1,1.5),('C',.8909,1.5),('D',.7937,1.5),('E',1,1.5),('F',1.0595,1.5),('G',.8909,1.3348),('H',.7937,1.5),('I',1,1.5),('J',1,1.5)]
for k,a,q in prog:
    i='ABCDEFGHIJ'.index(k);d=TL[i]+.35;hi=.6 if k in'CF' else 1;pad(D2*a,S[k],d,.052*hi);pad(D2*a*q,S[k],d,.032*hi);pad(D2*2*a*(1.1892 if k not in'GH' else 1.26),S[k],d,.022*hi,.8)
def drum(t,g):x=X(.35);put(mu,np.sin(2*np.pi*(62*x+3*(1-np.exp(-x*30))))*np.exp(-x*11)+.12*bp(nz(len(x)),200,2500)*np.exp(-x*50),t,g)
def tick(t,g):x=X(.05);put(mu,bp(nz(len(x)),3000,9000)*np.exp(-x*110),t,g)
for k,st in(('A',.60),('B',.60),('C',.60),('D',.45),('E',.225),('H',.45),('I',.25)):
    i='ABCDEFGHIJ'.index(k);n=0
    for t in np.arange(S[k],S[k]+TL[i]-.05,st):drum(t,(.42 if n%2==0 else .24)*(1.2 if k in'EI' else 1));tick(t+st/2,.10);n+=1
for t in np.arange(S['F']+.35,S['G'],.78):drum(t,.40);drum(t+.20,.24)
for t in(0,S['F'],S['H']+.05,S['J']+1.08):boom(t,.62)
boom(END-1.9,.55,41);pad(D2/2,END-1.9,1.9,.07);pad(D2*1.5,END-1.9,1.9,.03)
# --- mix: the voice sits well above everything
k=np.convolve(np.abs(V),np.ones(4800)/4800,'same');du=np.clip(k/.05,0,1);sm=int(.12*SR);du=np.convolve(du,np.ones(sm)/sm,'same');bed=fx*.62+mu*.72;bed=np.tanh(bed*1.1)/1.1;bed=bed*(1-.62*du)[:,None]
out=bed*.88+np.repeat(V[:,None],2,1)*.84;f=int(.5*SR);out[-f:]*=np.linspace(1,.0,f)[:,None];rms=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);sp=du>.95;print('voice over bed',round(rms(V[sp]*.84)-rms(bed[sp]*.88),1),'dB, gaps',round(rms(bed[du<.05]*.88),1),'len',END)
out/=max(1,np.abs(out).max()/.98);subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','loudnorm=I=-14:TP=-1.2:LRA=11','-ar','48000',D+'mix.wav'],input=out.astype(np.float32).tobytes(),check=True)
