# scenes.py OUT clip... : middle frame of every scene with its true start-end
import sys,subprocess,os,re,glob
from concurrent.futures import ThreadPoolExecutor
D=os.environ.get('CL','/tmp/ld/A/clips/'); J=[]
def sc(c):
    r=subprocess.run(['ffmpeg','-hide_banner','-i',D+c+'.mp4','-vf',"scale=320:-2,select='gt(scene,0.16)',metadata=print",'-an','-f','null','-'],capture_output=True,text=True).stderr
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',D+c+'.mp4'],capture_output=True,text=True).stdout); t=[0]+[float(x) for x in re.findall(r'pts_time:([0-9.]+)',r)]+[d]
    return [(c,a,b) for a,b in zip(t,t[1:]) if b-a>.45]
with ThreadPoolExecutor(3) as e:
    for r in e.map(sc,sys.argv[2:]): J+=r
os.makedirs('/tmp/ld/sy',exist_ok=True); [os.remove(f) for f in glob.glob('/tmp/ld/sy/*')]
def go(q):
    i,(c,a,b)=q; o=float(c.split('_')[1]) if '_' in c else 0
    subprocess.run(['ffmpeg','-v','quiet','-y','-ss',str((a+b)/2),'-i',D+c+'.mp4','-frames:v','1','-vf',f"scale=240:134:force_original_aspect_ratio=decrease,pad=240:135:(ow-iw)/2:0,setsar=1,drawtext=text='{c[:6]} {a+o:.1f}-{b+o:.1f}':fontsize=17:fontcolor=yellow:box=1:boxcolor=black@0.7",f'/tmp/ld/sy/{i:04d}.jpg'],stdin=subprocess.DEVNULL)
with ThreadPoolExecutor(3) as e: list(e.map(go,enumerate(J)))
subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/ld/sy/%04d.jpg','-vf','tile=10x16','-q:v','3',sys.argv[1]]); print(len(J))
