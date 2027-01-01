import numpy as np, soundfile as sf, json
v,sr=sf.read('/tmp/spy/full_voice.wav'); v=v if v.ndim==1 else v.mean(1)
a,b=int(36.30*sr),int(60.35*sr); x=v[a:b]; h=sr//100
r=np.array([np.sqrt((x[i:i+h]**2).mean()) for i in range(0,len(x)-h,h)]); q=r<np.abs(x).max()*.012
runs=[];i=0
while i<len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]: j+=1
        runs.append((i,j)); i=j
    else:i+=1
cuts=[(i,j) for i,j in runs if (j-i)>30 and i>0 and j<len(q)]
print([(round(36.3+i/100,2),round((j-i)/100,2)) for i,j in cuts])
out=[];mp=[];p=0;t=0
for i,j in cuts+[(len(q),None)]:
    keep=.28
    e=i*h+int(.14*sr) if j else len(x); out.append(x[p:e]); mp.append((36.3+p/sr,36.3+e/sr,t)); t+=(e-p)/sr
    if j: p=j*h-int((keep-.14)*sr)
y=np.concatenate(out); print(len(y)/sr, mp); sf.write('/tmp/t_voice.wav',y,sr); json.dump(mp,open('/tmp/t_map.json','w'))
L=json.load(open('/home/user/fb-bot/previews/witness/spy02/v31/timeline.json'))['lines']
st=[36.42,41.28,44.81,50.21+.5,55.4,59.33]
def m(t):
    for a,b,o in mp:
        if t<a: return o
        if t<=b: return o+t-a
    return mp[-1][2]+mp[-1][1]-mp[-1][0]
W=[(w['w'],round(m(s+w['s']-l['start']),2)) for l,s in zip(L,st) for w in l['words']]
print(W); json.dump(W,open('/tmp/t_words.json','w'))
