#!/bin/bash
# Full render of the clicker reel: 4 parallel parts (frame-aligned) -> mix -> 1080x1920 + 720p
set -e
export DPR=${DPR:-1.5}   # clarity_patch: real 1080x1920 render, no upscale
export DPR=${DPR:-1.5}   # clarity_patch: real 1080x1920 render, no upscale
cd "$(dirname "$0")/.."; O=${OUT:-/tmp/jumbofin}; rm -rf $O; mkdir -p $O
END=$(python3 -c "import json;b=json.load(open('../../witness/jumbo/shots.json'))['beats'][-1];print(b['start']+b['dur'])"); P=4
NF=$(python3 -c "import math;print(math.ceil($END*24))")
for i in $(seq 0 $((P-1))); do
  F=$(python3 -c "print(round(($i*$NF//$P+0.01)/24,4))"); T=$(python3 -c "print(round((($i+1)*$NF//$P+0.01)/24,4))")
  GL=swiftshader node render.mjs video $O/p$i.mp4 24 $F $T > $O/log$i.txt 2>&1 &
done
wait
for i in $(seq 0 $((P-1))); do echo "file 'p$i.mp4'" ; done > $O/list.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $O/list.txt -c copy $O/base.mp4
ffmpeg -nostdin -v error -y -i $O/base.mp4 -i audio/mix.wav -map 0:v -map 1:a -vf "scale=1080:1920:flags=lanczos,curves=all='0/0.03 0.12/0.27 0.35/0.55 0.7/0.84 1/1',eq=saturation=1.08" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $O/jumbo.mp4
ffmpeg -nostdin -v error -y -i $O/jumbo.mp4 -vf scale=720:1280 -c:v libx264 -crf 23 -c:a copy $O/jumbo-720.mp4
ls -la $O/*.mp4
