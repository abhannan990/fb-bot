#!/bin/bash
# render the 30 s reel: passes look + normal at 30 fps, 3 workers each
NF=$(python3 -c "import json;print(int(json.load(open('/tmp/rl/timing.json'))['dur']*30))")
for P in look normal; do for K in 0 1 2; do
  T=$(python3 -c "print(','.join(f'{i/30:.4f}' for i in range($K,$NF,3)))")
  Q="&reel=1&pass=$P" DPR=1.5 ANIM_BROWSER=chrome GL=swiftshader node render.mjs stills $T /tmp/rl/f_$P >/tmp/rl/log_${P}_$K.txt 2>&1 &
done; wait; done
echo DONE $NF
