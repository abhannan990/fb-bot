# shots.py WORK a b OUT : first and last frame of the source of every shot, with number, clip, second and the words said
import sys,os,json,subprocess,glob
from concurrent.futures import ThreadPoolExecutor
sys.argv,ARG=[ 'cut.py',sys.argv[1],os.environ.get('STORY','usa')],sys.argv[1:]
sys.path.insert(0,'/home/user/fb-bot/longday'); import cut
R=[r for r in cut.rows() if float(ARG[1])<=r['f0']/30<float(ARG[2])]; J=[]
for r in R:
    n=r['f1']-r['f0']; T=cut.srcframes(r,n)
    L=[(q[0],q[1],(r['f1']-r['f0'])/30-(cut.at(q[6])-r['f0']/30 if isinstance(q[6],str) else q[6])) for q in r['pip']] if r.get('pip') else [(r['s'],r['t'],T[-1])] if r['s'] not in('black',) else []
    w=' '.join(x['w'] for l in cut.M['lines'] for x in l['words'] if r['f0']/30-.05<=x['s']<r['f1']/30-.05).replace("'",'').replace(':','').replace('%','')[:46]
    if not L: continue
    for c,t,d in L:
        p,o=cut.find(c,t,d) if '.' not in c else (f'{cut.WORK}/clips/{c}',0)
        for k,x in enumerate((t+.03,t+max(.05,d-.05))): J.append((p,max(0,x-o),f"{r['i']} {c} {x:.1f}",w if k==0 else ''))
os.makedirs('/tmp/ld/sx',exist_ok=True); [os.remove(f) for f in glob.glob('/tmp/ld/sx/*')]
def go(a):
    i,(p,x,l,w)=a; o=f'/tmp/ld/sx/{i:04d}.jpg'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{x:.3f}','-i',p,'-frames:v','1','-vf',f"scale=300:169:force_original_aspect_ratio=decrease,pad=300:190:(ow-iw)/2:0,setsar=1,drawtext=text='{l}':fontsize=19:fontcolor=yellow:box=1:boxcolor=black@0.7,drawtext=text='{w}':fontsize=13:fontcolor=white:x=2:y=172",o],stdin=subprocess.DEVNULL)
    if not os.path.exists(o): subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','color=red:s=300x190','-frames:v','1',o])
with ThreadPoolExecutor(3) as e: list(e.map(go,enumerate(J)))
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/ld/sx/%04d.jpg','-vf','tile=8x12','-q:v','3',ARG[3]+'_%d.jpg']); print(len(J))
