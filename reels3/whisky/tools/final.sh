#!/bin/bash
# Full render of the war-map Short (the whisky war over Hans Island): sync voice timing -> 3 parallel parts -> mix -> 1080x1920 + 720p
set -e
export DPR=${DPR:-1.5}   # real 1080x1920 canvas
cd "$(dirname "$0")/.."; O=${OUT:-/tmp/whfin}; rm -rf $O; mkdir -p $O
python3 ../../witness/hansisland/make.py; cp ../../witness/hansisland/shots.json src/; cp ../../previews/witness/hansisland/v31/timeline.json src/
END=$(python3 -c "import json;b=json.load(open('src/shots.json'))['beats'][-1];print(b['start']+b['dur'])"); P=2
NF=$(python3 -c "import math;print(math.ceil($END*24))")
for i in $(seq 0 $((P-1))); do
  F=$(python3 -c "print(round(($i*$NF//$P+0.01)/24,4))"); T=$(python3 -c "print(round((($i+1)*$NF//$P+0.01)/24,4))")
  node render.mjs video $O/p$i.mp4 24 $F $T > $O/log$i.txt 2>&1 &
done
wait
for i in $(seq 0 $((P-1))); do echo "file 'p$i.mp4'" ; done > $O/list.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $O/list.txt -c copy $O/base.mp4
ffmpeg -nostdin -v error -y -i $O/base.mp4 -i audio/mix.wav -filter_complex "[0:v]scale=1080:1920:flags=lanczos,split=3[m0][l0][r0];[l0]crop=120:1920:0:0,gblur=12,crop=18:1920:0:0[l1];[r0]crop=120:1920:960:0,gblur=12,crop=18:1920:102:0[r1];[m0][l1]overlay=0:0[m1];[m1][r1]overlay=1062:0,format=yuv420p[v]" -map "[v]" -map 1:a -c:v libx264 -crf 21 -maxrate 14M -bufsize 28M -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $O/whisky.mp4
ffmpeg -nostdin -v error -y -i $O/whisky.mp4 -vf scale=720:1280 -c:v libx264 -crf 23 -c:a copy $O/whisky-720.mp4
ls -la $O/*.mp4
