#!/bin/bash
# Full render of Rich or Broke reel 24 (paperclip for a house, sticker album): sync voice timing -> 3 parallel parts -> mix -> 1080x1920 + 720p
set -e
export DPR=${DPR:-1.5}   # real 1080x1920 canvas
cd "$(dirname "$0")/.."; O=${OUT:-/tmp/swfin}; rm -rf $O; mkdir -p $O
cp ../../witness/clipswap/shots.json src/shots.json
# captions read from the timeline: put the apostrophe back that the voice script left out
cp ../../previews/witness/clipswap/v31/timeline.json src/timeline.json
END=$(python3 -c "import json;b=json.load(open('src/shots.json'))['beats'][-1];print(b['start']+b['dur'])"); P=3
NF=$(python3 -c "import math;print(math.ceil($END*24))")
for i in $(seq 0 $((P-1))); do
  F=$(python3 -c "print(round(($i*$NF//$P+0.01)/24,4))"); T=$(python3 -c "print(round((($i+1)*$NF//$P+0.01)/24,4))")
  node render.mjs video $O/p$i.mp4 24 $F $T > $O/log$i.txt 2>&1 &
done
wait
for i in $(seq 0 $((P-1))); do echo "file 'p$i.mp4'" ; done > $O/list.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $O/list.txt -c copy $O/base.mp4
ffmpeg -nostdin -v error -y -i $O/base.mp4 -i audio/mix.wav -map 0:v -map 1:a -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -crf 21 -maxrate 14M -bufsize 28M -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $O/clipswap.mp4
ffmpeg -nostdin -v error -y -i $O/clipswap.mp4 -vf scale=720:1280 -c:v libx264 -crf 23 -c:a copy $O/clipswap-720.mp4
ls -la $O/*.mp4
