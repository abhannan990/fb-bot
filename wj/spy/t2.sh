# t2.sh STEP shots... : small test pictures into /tmp/t2, 4 at a time (STEP 0 = three pictures, -1 = one)
S=$1; shift; printf '%s\n' "$@" | xargs -P4 -I{} sh -c "THREADS=1 timeout 170 python3 shots2.py /tmp/t2 0 1 34 5 $S {} 2>&1 | grep -E 'Error|line ' | tail -3 | sed 's/^/{} /'"
