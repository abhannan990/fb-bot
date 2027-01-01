r(){ THREADS=1 timeout 110 python3 shots.py /tmp/t 0 1 34 6 0 $1 2>&1 | grep -E "Error|line " | sed "s/^/$1 /"; }
for s in $@; do r $s & done; wait
