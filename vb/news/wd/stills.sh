#!/bin/bash
# render one still per planned 3D shot + contact sheets in /tmp/wd/psheet*.jpg  (args: optional id filter regex)
cd /home/user/wtw/vb/news
python3 - "$1" <<'PY'
import json,sys,re
sys.path.insert(0,'.'); sys.path.insert(0,'wd')
from wdplan import P
f=sys.argv[1] if len(sys.argv)>1 and sys.argv[1] else '.'
out=[dict(p,id=f"{pid}_{k}",dur=4,still=2.5) for pid,items in P.items() for k,(si,kind,p) in enumerate(items) if kind=='3d' and re.search(f,f"{pid}_{k}")]
json.dump(out,open('/tmp/wd/pl.json','w')); print(len(out))
PY
rm -rf /tmp/wd/ps; (cd wd3d && node render3d.cjs stills /tmp/wd/pl.json /tmp/wd/ps 640 360 | grep -v "^still")
python3 - <<'PY'
import json
from PIL import Image, ImageDraw
ids=[s['id'] for s in json.load(open('/tmp/wd/pl.json'))]
import glob,os
for f in glob.glob('/tmp/wd/psheet*.jpg'): os.remove(f)
W,H=400,225
for p in range(0,len(ids),25):
    ch=ids[p:p+25]; sh=Image.new('RGB',(W*5,H*((len(ch)+4)//5)))
    for i,f in enumerate(ch):
        im=Image.open(f'/tmp/wd/ps/{f}.png').convert('RGB').resize((W,H)); ImageDraw.Draw(im).text((6,6),f,fill=(255,255,0)); sh.paste(im,((i%5)*W,(i//5)*H))
    sh.save(f'/tmp/wd/psheet{p//25}.jpg',quality=85)
PY
