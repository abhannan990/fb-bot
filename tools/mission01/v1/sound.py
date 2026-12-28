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
# --- his own voice, already cut per shot by prep.py
V=np.zeros(N);q=np.load(D+'voice_cut.npy');V[:min(N,len(q))]=q[:N];q=bp(V,5000,14000)*.25;V=V+q;V/=np.abs(V).max();L=json.load(open(D+'lines.json'));BT=json.load(open(D+'beats.json'));caps=[]
for k,w in L.items():
    if k=='B':continue   # the intro words are big titles
    g=[]
    for j,x in enumerate(w):
        g.append(x)
        if len(g)>=3 and j!=len(w)-2 or x[0][-1] in'.,?!' or j==len(w)-1:caps.append([g[0][1]+S[k]-.04,g[-1][2]+S[k]+.12,[z[0].strip('.,').upper() for z in g],[z[1]+S[k] for z in g]]);g=[]
for a,b in zip(caps,caps[1:]):
    if b[0]-a[1]<.35:a[1]=b[0]
json.dump(caps,open(D+'caps.json','w'))
# --- weather
ins=np.interp(np.arange(N)/SR,[0,S['J']+.3,S['J']+.95,END],[1,1,.28,.28])
for c in(0,1):fx[:,c]+=(bp(nz(N),1200,9000)*.045+bp(nz(N),250,900)*.020)*ins
tt=np.arange(N)/SR
for c in(0,1):fx[:,c]+=bp(nz(N),90,700)*(.10+.09*np.sin(tt*1.25+c*.7)**2)*ins*np.interp(tt,[S['F']-.2,S['F'],S['H']-.2,S['H']],[.7,1.6,1.6,.6])
wd=bp(nz(N),140,520);wd=wd/np.abs(wd).max()*(1+.8*np.sin(tt*.9)+.5*np.sin(tt*2.3+1));fx+=np.repeat((wd*ins*.10)[:,None],2,1)
def thunder(t,g):x=X(3.);a=bp(nz(len(x)),28,240)*np.exp(-x*1.3)*(1+.6*np.sin(x*19))*2.4+bp(nz(len(x)),300,4500)*np.exp(-x*9)*.9;put(fx,a,t,g)
thunder(S['B']+BT[2]+.35,.45);thunder(S['E']+.2,.22);thunder(S['I'],.25)
# --- steps on wood, timed from the animation
from shots import act,SH,BI;import shots
wh=load(D+'../sfx/wood_hits.mp3')
def step(t,g,p=0):x=X(.22);f=r.uniform(85,120);a=np.sin(2*np.pi*f*x)*np.exp(-x*26)+.55*bp(nz(len(x)),250,1900)*np.exp(-x*42)+.25*np.sin(2*np.pi*f*2.7*x)*np.exp(-x*34);put(fx,a,t,g*r.uniform(.8,1.1),p)
for k,g in(('A',.34),('C',.30),('D',.66)):
    fr=act(k)[shots.PR:]
    for q in('l','r'):
        z=np.array([min(f['P'][BI['foot_'+q]][2],f['P'][BI['ball_'+q]][2]+.055) for f in fr]);lo=z.min()+.035
        for i in range(1,len(z)):
            if z[i]<lo<=z[i-1]:step(S[k]+i/24,g,-.15 if q=='l' else .15)
def flap(t,g):x=X(.16);put(fx,bp(nz(len(x)),120,900)*np.sin(np.pi*x/.16)**2,t,g)
for t in np.arange(S['I'],S['J']-.1,np.pi/8.5):step(t,.62,r.uniform(-.2,.2))
for t in np.arange(S['D'],S['E'],.19):flap(t+r.uniform(-.03,.03),.5)
for t in np.arange(S['I'],S['J'],.21):flap(t+r.uniform(-.03,.03),.34)
def whoosh(t,d,g,lo=120,hi=1400):x=X(d);put(fx,bp(nz(len(x)),lo,hi)*np.sin(np.pi*x/d)**2.2,t,g)
def hum(t,d,g):x=X(d);put(fx,(np.sin(2*np.pi*100*x)+.5*np.sin(2*np.pi*200*x)+.25*np.sin(2*np.pi*300*x))*np.minimum(1,x*8)*np.minimum(1,(d-x)*8),t,g)
hum(S['C'],TL[2],.030);hum(S['D'],TL[3],.035);hum(S['G'],TL[6],.028);whoosh(S['C']+.5,1.6,.6);whoosh(S['D']+.3,1.3,.55);whoosh(S['G']+.1,1.0,.6)
for q in(0,BT[0],BT[1]):whoosh(S['B']+q-.09,.26,1.1,300,4200)          # cut swishes
whoosh(S['B']+BT[2]+.12,.55,1.5,200,3600);whoosh(S['G']+.45,.45,.7,300,3000);whoosh(S['F']-.12,.3,.8,250,3000)
x=X(.07);[put(fx,np.sin(2*np.pi*f_*x)*np.sin(np.pi*x/.07),t_,.10) for t_,f_ in((0,1900),(.09,2500))]   # camera starts
def boom(t,g,f=46):x=X(1.6);put(mu,np.sin(2*np.pi*(f*x+26*(1-np.exp(-x*22))/22))*np.exp(-x*2.9),t,g)
sl=load(D+'../sfx/metal_slam_01.ogg')
def splash(t,g,d=.7):x=X(d);put(fx,bp(nz(len(x)),350,2600)*np.exp(-x*6)*np.minimum(1,x*40),t,g)
splash(S['F']+.5,.45);splash(S['F']+1.5,.25,.9);splash(S['G']+.4,.22,.9)
def creak(t,d,f0,f1,g):x=X(d);f=np.interp(x,[0,d*.4,d],[f0,f1,f0*.8]);ph=2*np.pi*np.cumsum(f)/SR;a=np.sign(np.sin(ph))*.3+np.sin(ph*2.01)*.3;a=bp(a*(.6+.4*np.sin(x*63)),260,2600)*np.sin(np.pi*np.clip(x/d,0,1))**.7;put(fx,a,t,g)
creak(S['I']+.05,1.0,70,105,.30);creak(S['J'],.65,82,58,.42);x=X(1.4);SLAM=S['J']+.70;put(fx,np.sin(2*np.pi*58*x)*np.exp(-x*5)+.5*bp(nz(len(x)),100,1200)*np.exp(-x*9),SLAM,1.0);put(fx,sl,SLAM,.30)
# --- music: a driving vlog beat, 126 bpm, that drops on LET'S GO, stops for the joke and comes back for the trick
Q=60/126;D2=73.42
def pad(f,t,d,g,br=.5):
    x=X(d);a=0
    for m,dt,h in((1,0,1),(1,.004,1),(1,-.004,1),(2,.002,.45*br),(3,-.002,.28*br),(4,.003,.16*br)):a=a+h*np.sin(2*np.pi*f*m*(1+dt)*x+m*1.7+2.2*dt*np.sin(5.1*x))
    put(mu,a*np.minimum(1,x/.05)*np.minimum(1,(d-x)/.12),t,g)
def kick(t,g):x=X(.32);put(mu,np.sin(2*np.pi*(50*x+4.2*(1-np.exp(-x*34))))*np.exp(-x*10)+.10*bp(nz(len(x)),1500,6000)*np.exp(-x*160),t,g)
def clap(t,g):x=X(.22);put(mu,bp(nz(len(x)),900,5200)*(np.exp(-x*24)+.7*np.exp(-np.abs(x-.012)*300)),t,g)
def hat(t,g,p=0.):x=X(.05);put(mu,bp(nz(len(x)),6500,14000)*np.exp(-x*85),t,g,p)
def pluck(f,t,g,p=0.):
    x=X(.30);a=sum(np.sin(2*np.pi*f*m*x)*np.exp(-x*(9+5*m))/m**.8 for m in range(1,9));put(mu,a*np.minimum(1,x*400),t,g,p)
def bass(f,t,d,g):x=X(d);a=np.tanh(2.2*(np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)));put(mu,a*np.minimum(1,x*120)*np.minimum(1,(d-x)*60),t,g)
SC=[0,3,7,10,12,15,12,10];RT=[0,0,-4,-2]   # minor riff over four roots
def groove(t0,t1,lv):
    """lv 1 = pulse only, 2 = beat, 3 = full. The bar starts on t0"""
    i=0
    while t0+i*Q/2<t1-.06:
        t=t0+i*Q/2;rt=RT[(i//8)%4];f=D2*2**(rt/12)
        if i%2==0 and lv>=2:kick(t,.62)
        if i%4==2 and lv>=2:clap(t,.26 if lv==2 else .34)
        if lv>=2:hat(t+(0 if i%2 else 0),.10 if i%2==0 else .17,.25*(-1)**i)
        if lv==3:hat(t+Q/4,.07,-.3)
        if lv>=2:bass(f/1. if i%8 not in(3,6) else f*1.4983,t+(Q/4 if i%2==0 else 0),Q*.22 if i%2==0 else Q*.4,.15)
        else:bass(f,t,Q*.2,.10);hat(t,.07)
        pluck(f*4*2**(SC[(i*3)%8]/12),t,(.05,.075,.085)[lv-1],.35*np.sin(i*1.7));i+=1
def riser(t,d,g):x=X(d);put(mu,bp(nz(len(x)),800,9000)*(x/d)**2.4+.25*np.sin(2*np.pi*(180*x+260*x*x/d))*(x/d)**2,t,g)
def stab(t,g):boom(t,.62*g,50);clap(t,.30*g);[pluck(D2*m,t,.16*g) for m in(2,3,4,4.757)];pad(D2*2,t,.45,.05*g)
DROP=S['B']+BT[2]
groove(0,S['B']-.05,1);riser(S['B']-1.2,1.15,.30)
for q in(0,BT[0],BT[1]):stab(S['B']+q,1.)
boom(DROP,.75);groove(DROP,S['C'],3)
groove(S['C'],S['D'],1);pad(D2,S['C'],TL[2],.05);riser(S['D']-.9,.9,.28)
groove(S['D'],S['E']-.02,3)
i_=L['E'][-1][1]+S['E'];boom(i_-.02,.35,60)                                   # the joke lands in silence
groove(S['F'],S['G'],1);riser(S['G']-.6,.6,.2)
boom(S['G'],.5);groove(S['G'],S['H'],2);groove(S['H'],S['H']+L['H'][-1][1]-.12,2);stab(S['H']+L['H'][-1][1],.8)
riser(S['I']-.5,.5,.25);boom(S['I'],.6);groove(S['I'],S['J'],3);groove(S['J'],SLAM-.03,3);boom(SLAM,.8)
j_=S['J']+L['J'][2][1];groove(j_,S['J']+L['J'][8][1]-.1,1);groove(S['J']+L['J'][14][1],END-.45,2);stab(END-.42,1.)
# --- mix: the voice sits well above everything
k=np.convolve(np.abs(V),np.ones(4800)/4800,'same');du=np.clip(k/.05,0,1);sm=int(.12*SR);du=np.convolve(du,np.ones(sm)/sm,'same');bed=fx*.60+mu*.62;bed=np.tanh(bed*1.1)/1.1;bed=bed*(1-.70*du)[:,None]
out=bed*.88+np.repeat(V[:,None],2,1)*.84;f=int(.12*SR);out[-f:]*=np.linspace(1,.0,f)[:,None];rms=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9);sp=du>.95;print('voice over bed',round(rms(V[sp]*.84)-rms(bed[sp]*.88),1),'dB, gaps',round(rms(bed[du<.05]*.88),1),'len',END)
out/=max(1,np.abs(out).max()/.98);subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','loudnorm=I=-14:TP=-1.2:LRA=11','-ar','48000',D+'mix.wav'],input=out.astype(np.float32).tobytes(),check=True)
