# tl.sh OUT STEP file:start:dur ... : timeline sheet(s) with source seconds
o=$1; st=$2; shift 2; a=(); f=""; n=0
for q in "$@"; do IFS=: read c s d <<<"$q"; b=${c#*_}; [ "$b" = "$c" ] && b=0; a+=(-ss $s -t $d -i /tmp/ld/A/clips/$c.mp4); f+="[$n:v]fps=1/$st,scale=320:180:force_original_aspect_ratio=decrease,pad=320:180,setsar=1,drawtext=text='$c %{eif\:t+$s+$b\:d}':fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6[v$n];"; n=$((n+1)); done
for((k=0;k<n;k++)); do f+="[v$k]"; done
ffmpeg -v error -y "${a[@]}" -filter_complex "${f}concat=n=$n,tile=6x10" -frames:v 1 -q:v 4 $o
