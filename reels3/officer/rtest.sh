#!/bin/bash
# render the 7.5 s test: passes look + normal, 225 frames @30fps, 3 workers
P=$1; K=$2   # pass, worker index 0..2
T=$(python3 -c "print(','.join(f'{i/30:.4f}' for i in range($K,225,3)))")
Q="&test=1&pass=$P&clip=scared&cf=0" DPR=1.5 ANIM_BROWSER=chrome GL=swiftshader node render.mjs stills $T /tmp/vt/f_$P >/tmp/vt/log_${P}_$K.txt 2>&1
