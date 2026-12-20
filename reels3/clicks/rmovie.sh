#!/bin/bash
# render the movie: look (1920x1080) + normal (1280x720) at 24 fps. 3 workers; each browser renders at most 100 frames
# then restarts (long runs leak memory and got OOM-killed).
FPS=24; NF=$(python3 -c "import json;print(int(json.load(open('/tmp/tc/mt.json'))['dur']*$FPS))")
mkdir -p /tmp/tc/f_look /tmp/tc/f_normal
work() { P=$1; K=$2; D=1.5; [ $P = normal ] && D=1
  while true; do
    T=$(python3 -c "import os;from decimal import Decimal as D,ROUND_HALF_UP as U;l=[f'{i/$FPS:.4f}' for i in range($K,$NF,3) if not os.path.exists(f'/tmp/tc/f_$P/t_{D(i/$FPS).quantize(D(\"0.01\"),U)}.png')];print(','.join(l[:100]))")
    [ -z "$T" ] && break
    Q="&pass=$P" WIDE=1 DPR=$D ANIM_BROWSER=chrome GL=swiftshader timeout 1500 node render.mjs stills $T /tmp/tc/f_$P >>/tmp/tc/log_${P}_$K.txt 2>&1
  done; }
for P in look normal; do for K in 0 1 2; do work $P $K & done; wait; done
echo DONE $NF
