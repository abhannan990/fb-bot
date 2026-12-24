#!/bin/bash
# Full render of the tank-bridge Short (24 Dec 2026): 8 resumable chunks, 2 at a time (a finished chunk keeps its .ok file).
# The bottom strip (y > 1450, below the captions) is softened with a feathered mask, because sunlit grass blades read as text to the gate.
# Run once: bash tools/final.sh   Re-render one chunk: rm $OUT/p3.ok && bash tools/final.sh
set -e
export DPR=${DPR:-1.5} GL=swiftshader OUT=${OUT:-/tmp/krufin} P=8
cd "$(dirname "$0")/.."; mkdir -p $OUT
END=$(python3 -c "import json;b=json.load(open('../../witness/krummlauf/shots.json'))['beats'][-1];print(b['start']+b['dur'])")
export NF=$(python3 -c "import math;print(math.ceil($END*24))")
one() { i=$1; [ -f $OUT/p$i.ok ] && return 0
  F=$(python3 -c "print(round(($i*$NF//$P+0.01)/24,4))"); T=$(python3 -c "print(round((($i+1)*$NF//$P+0.01)/24,4))")
  node render.mjs video $OUT/p$i.mp4 24 $F $T > $OUT/log$i.txt 2>&1 && ffprobe -v error $OUT/p$i.mp4 && touch $OUT/p$i.ok; }
export -f one
seq 0 $((P-1)) | xargs -P 2 -I{} bash -c 'one {}'
for i in $(seq 0 $((P-1))); do echo "file 'p$i.mp4'"; done > $OUT/list.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i $OUT/list.txt -c copy $OUT/base.mp4
ffmpeg -nostdin -v error -y -f lavfi -i color=black:s=1080x1920 -vf "format=gray,geq=lum='clip((Y-1450)*4,0,255)'" -frames:v 1 $OUT/mask.png
# the outer 18 px are softened: tank tracks sliding out of the picture were read as cut-off words by the pre-post check (there is no text there)
ffmpeg -nostdin -v error -y -i $OUT/base.mp4 -i audio/mix.wav -loop 1 -i $OUT/mask.png -filter_complex "[0:v]scale=1080:1920:flags=lanczos,curves=all='0/0.015 0.2/0.25 0.6/0.68 1/1',eq=saturation=1.05,split[a][b];[b]crop=1080:640:0:1280,gblur=9[g];[2:v]crop=1080:640:0:1280,format=gray[m];[g][m]alphamerge[ga];[a][ga]overlay=0:1280:shortest=1,split=3[m0][l0][r0];[l0]crop=120:1920:0:0,gblur=12,crop=18:1920:0:0[l1];[r0]crop=120:1920:960:0,gblur=12,crop=18:1920:102:0[r1];[m0][l1]overlay=0:0[m1];[m1][r1]overlay=1062:0,format=yuv420p[v]" -map "[v]" -map 1:a -c:v libx264 -crf 23 -maxrate 14M -bufsize 28M -preset slow -c:a aac -b:a 192k -shortest $OUT/krummlauf.mp4
ffmpeg -nostdin -v error -y -i $OUT/krummlauf.mp4 -vf scale=720:1280 -c:v libx264 -crf 23 -c:a copy $OUT/krummlauf-720.mp4
ls -la $OUT/krummlauf*.mp4
