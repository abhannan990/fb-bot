#!/bin/bash
# render the 2-min movie: look pass (1920x1080) + normal pass (1280x720, for ink lines) at 24 fps, 4 workers each
FPS=24; NF=$(python3 -c "import json;print(int(json.load(open('/tmp/tc/mt.json'))['dur']*$FPS))")
mkdir -p /tmp/tc/f_look /tmp/tc/f_normal
for P in look normal; do D=1.5; [ $P = normal ] && D=1
for K in 0 1 2; do
  T=$(python3 -c "import os;print(','.join(f'{i/$FPS:.4f}' for i in range($K,$NF,3) if not os.path.exists(f'/tmp/tc/f_$P/t_{i/$FPS:.2f}.png')))")
  [ -n "$T" ] && Q="&pass=$P" WIDE=1 DPR=$D ANIM_BROWSER=chrome GL=swiftshader node render.mjs stills $T /tmp/tc/f_$P >/tmp/tc/log_${P}_$K.txt 2>&1 &
done; wait; done
echo DONE $NF
