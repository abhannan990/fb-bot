"""his voice take -> one line per shot (long pauses shortened), cut.json, beats.json, talk.npy, line_<K>.  python prep.py"""
import json,os,subprocess,numpy as np
D=os.path.dirname(os.path.abspath(__file__))+'/';SR=48000
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',D+'voice.wav','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy();a/=np.abs(a).max()
W=json.load(open(D+'voice.json'));NW=dict(A=13,B=8,C=9,D=9,E=11,F=9,G=6,H=7,J=19);assert sum(NW.values())==len(W),(sum(NW.values()),len(W))
for i,x in enumerate(W[:-1]):
    if x[2]-x[1]<.12:x[1]=W[i-1][2]+.25;x[2]=W[i+1][1]-.12   # the recogniser gave this word no length
env=np.convolve(np.abs(a),np.ones(960)/960,'same')
def tight(t0,t1):   # pull to the sound itself
    i,j=int(max(0,t0-.12)*SR),int(min(len(a)/SR,t1+.18)*SR);q=np.nonzero(env[i:j]>.018)[0];return (i+q[0])/SR-.03,(i+q[-1])/SR+.05
LEAD=dict(A=.03,B=.05,C=.12,D=.06,E=.22,F=.15,G=.10,H=.10,J=.86);TAIL=dict(A=.10,B=.22,C=.18,D=.12,E=.45,F=.35,G=.35,H=.20,J=1.0);GAP=dict(J=.28,E=.32)
p=0;cut=[];L={};V=[]
for k in 'ABCDEFGHIJ':
    if k=='I':cut.append(1.4);V.append(np.zeros(int(round(1.4*24)*SR/24)));continue
    w=W[p:p+NW[k]];p+=NW[k];out=[];ws=[];t=LEAD[k];buf=np.zeros(int(14*SR));g=[[w[0]]]
    for x,y in zip(w,w[1:]):
        if y[1]-x[2]>.34:g.append([])
        g[-1].append(y)
    for n,q in enumerate(g):
        s,e=tight(q[0][1],q[-1][2])
        if n and s<pe:s=pe
        pe=e;z=a[int(s*SR):int(e*SR)].copy();f=int(.010*SR);z[:f]*=np.linspace(0,1,f);z[-f:]*=np.linspace(1,0,f);i=int(t*SR);buf[i:i+len(z)]+=z
        ws+=[[x[0],round(x[1]-s+t,3),round(x[2]-s+t,3)] for x in q];t+=len(z)/SR+GAP.get(k,.22)
    t=t-GAP.get(k,.22)+TAIL[k];n=int(np.ceil(t*24));cut.append(n/24);L[k]=ws;V.append(buf[:int(n*SR/24)])
v=np.concatenate(V);rms=np.sqrt((v**2).mean()/max(1e-9,(np.abs(v)>.01).mean()));json.dump([round(c,6) for c in cut],open(D+'cut.json','w'));L={k:[[a,float(b),float(c)] for a,b,c in w] for k,w in L.items()};json.dump(L,open(D+'lines.json','w'));np.save(D+'voice_cut.npy',v.astype(np.float32))
b=L['B'];json.dump([b[2][1]-.04,b[4][1]-.04,b[6][1]-.04],open(D+'beats.json','w'))
N=int(sum(round(c*24) for c in cut));e=np.array([np.sqrt((v[int(i*SR/24):int((i+1)*SR/24)]**2).mean()) for i in range(N)]);e=np.clip(e/np.percentile(e[e>.01],85),0,1);np.save(D+'talk.npy',np.maximum(e,np.r_[0,e[:-1]]*.45))
print('total',round(sum(cut),2),dict(zip('ABCDEFGHIJ',[round(c,2) for c in cut])),'beats',json.load(open(D+'beats.json')));[print(k,x) for k,x in L.items()]
