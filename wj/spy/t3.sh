printf '%s\n' "$@" | xargs -P4 -I{} sh -c "THREADS=1 timeout 170 python3 shots2.py /tmp/t3 0 1 28 4 0 {} 2>&1 | grep -E 'Error|line ' | tail -3 | sed 's/^/{} /'"
