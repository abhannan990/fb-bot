# real voices where recorded, guessed timings elsewhere -> WORK/master.json + voice.wav
import json,subprocess,sys,os,numpy as np,soundfile as sf
R='/home/user/fb-bot'; W=sys.argv[1]; os.makedirs(W,exist_ok=True); SR=48000
CH=['jungle02']+[f'jf0{i}' for i in range(1,9)]; GAP=dict(jungle02=1.1,jf01=.9,jf02=.9,jf03=.8,jf04=.9,jf05=1.3,jf06=1.2,jf07=1.1,jf08=0)
PAUSE={'jf01.l1':.3,'jf01.l3':.3,'jf02.l6':.6,'jf04.l4':.3,'jf04.l5':.5,'jf04.l6':.6,'jf04.l7':.7,'jf05.l3':.5,'jf05.l6':.5,'jf06.l1':.4,'jf06.l3':.4,'jf06.l4':.7,'jf06.l5':.6,'jf06.l7':.5,'jf06.l8':1.0,'jf07.l3':.6,'jf07.l4':.5,'jf07.l6':.4,'jf07.l7':.7,'jf08.l1':.4,'jf08.l3':.6,'jf08.l6':.6,'jf08.l7':.5}
git=lambda p: subprocess.run(['git','-C',R,'show','FETCH_HEAD:'+p],capture_output=True).stdout
t=.35; L=[]; A=[np.zeros(int(.35*SR),np.float32)]; fake=[]
for c in CH:
    j=git(f'previews/witness/{c}/v31/timeline.json')
    if j:
        tl=json.loads(j)['lines']; open('/tmp/v.flac','wb').write(git(f'previews/witness/{c}/v31/voice.flac')); a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','/tmp/v.flac','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    else:
        fake.append(c); d=json.loads(git(f'witness/{c}/script31.json')); d=d.get('lines',d) if isinstance(d,dict) else d; tl=[]; u=0
        for i,l in enumerate(d):
            tx=l if isinstance(l,str) else l['text']; ws=[]; s0=u
            for w in tx.split(): e=u+.11+.042*len(w); ws.append(dict(w=w,s=u,e=e)); u=e+(.38 if w[-1] in '.?' else .15 if w[-1]==',' else 0)
            tl.append(dict(id=f'l{i+1}',text=tx,start=s0,end=ws[-1]['e'],words=ws))
        a=np.zeros(int((u+.1)*SR),np.float32)
    sh=0; B=[]; i0=0
    for k,l in enumerate(tl):
        l['start']+=sh; l['end']+=sh
        for w in l['words']: w['s']+=sh; w['e']+=sh
        x=PAUSE.get(f"{c}.{l['id']}",0)
        if x and k+1<len(tl):
            cut=int((l['end']-sh+tl[k+1]['start'])/2*SR); B+=[a[i0:cut],np.zeros(int(x*SR),np.float32)]; i0=cut; sh+=x
    a=np.concatenate(B+[a[i0:]])
    for l in tl: L.append(dict(id=f"{c}.{l['id']}",ch=c,text=l['text'],start=round(t+l['start'],3),end=round(t+l['end'],3),words=[dict(w=w['w'],s=round(t+w['s'],3),e=round(t+w['e'],3)) for w in l['words']]))
    g=GAP[c]; A+= [a,np.zeros(int(g*SR),np.float32)]; t+=len(a)/SR+g
v=np.concatenate(A); sf.write(W+'/voice.wav',v,SR); json.dump(dict(lines=L,end=round(t+2.6,3)),open(W+'/master.json','w'),indent=1); print('fake',fake,'end',round(t+2.6,1))
