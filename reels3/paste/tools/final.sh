#!/bin/bash
# Full render of the paste reel: 4 parallel parts -> AI clips spliced (captions re-laid on top) -> mix -> 1080x1920
set -e
export DPR=${DPR:-1.5}   # clarity_patch: real 1080x1920 render, no upscale
export DPR=${DPR:-1.5}   # clarity_patch: real 1080x1920 render, no upscale
export DPR=${DPR:-1.5}   # clarity_patch: real 1080x1920 render, no upscale
export DPR=${DPR:-1.5}   # clarity_patch: real 1080x1920 render, no upscale
export DPR=${DPR:-1.5}   # clarity_patch: real 1080x1920 render, no upscale
cd "$(dirname "$0")/.."; REPO=../..; O=/tmp/pastefin; rm -rf $O; mkdir -p $O
END=$(python3 -c "import json;b=json.load(open('../../witness/paste/shots.json'))['beats'][-1];print(b['start']+b['dur'])"); P=4; S=$(python3 -c "print($END/$P)")
for i in $(seq 0 $((P-1))); do
  F=$(python3 -c "print(round($i*$S,4))"); T=$(python3 -c "print(round(($i+1)*$S,4))")
  GL=swiftshader node render.mjs video $O/p$i.mp4 24 $F $T > $O/log$i.txt 2>&1 &
done
# caption-only layers for the AI windows: [name start dur clipOffset]
AI="${AI_LIST:-}"
while read n st du off; do [ -z "$n" ] && continue
  LAYER=text GL=swiftshader node render.mjs frames $O/t_$n 24 $st $(python3 -c "print($st+$du)") > $O/logt_$n.txt 2>&1
done <<< "$AI"
wait
for i in $(seq 0 $((P-1))); do echo "file 'p$i.mp4'" ; done > $O/list.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $O/list.txt -c copy $O/base.mp4
cur=$O/base.mp4; k=0
while read n st du off; do [ -z "$n" ] && continue
  f0=$((10#$(ls $O/t_$n | sort | head -1 | sed "s/f_//; s/.png//")))
  ffmpeg -nostdin -v error -y -ss $off -t $du -i $REPO/previews/ai/hf/paste_$n.mp4 -framerate 24 -start_number $f0 -i $O/t_$n/f_%05d.png -filter_complex \
    "[0:v]fps=24,scale=1110:1920:flags=lanczos,crop=1080:1920,unsharp=5:5:0.6,setpts=PTS-STARTPTS[a];[a][1:v]overlay=0:0:shortest=1,format=yuv420p" -c:v libx264 -crf 16 $O/ai_$n.mp4
  ffmpeg -nostdin -v error -y -i $cur -itsoffset $st -i $O/ai_$n.mp4 -filter_complex "[0:v][1:v]overlay=0:0:eof_action=pass:enable='between(t,$st,$st+$du-0.02)'" -c:v libx264 -crf 16 $O/s$k.mp4
  cur=$O/s$k.mp4; k=$((k+1))
done <<< "$AI"
ffmpeg -nostdin -v error -y -i $cur -i audio/mix.wav -map 0:v -map 1:a -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $O/paste-v1.mp4
ffmpeg -nostdin -v error -y -i $O/paste-v1.mp4 -vf scale=720:1280 -c:v libx264 -crf 23 -c:a copy $O/paste-v1-720.mp4
ls -la $O/*.mp4
