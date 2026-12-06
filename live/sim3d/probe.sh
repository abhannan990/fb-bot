#!/bin/bash
mkdir -p /tmp/a && cd /tmp/a
curl -sL -o ual.zip https://opengameart.org/sites/default/files/universal_animation_librarystandard.zip && unzip -q -o ual.zip
cd "$GITHUB_WORKSPACE"
MODE=${SIM_MODE:-still}
time blender -b -P live/sim3d/scene.py -- /tmp/out $MODE 2>&1 | grep -vE "^Fra:|Sample|Denois|Synchron|Updating|Loading|Rendering" | tail -40
mkdir -p previews/sim3d
cp /tmp/out/still_*.jpg previews/sim3d/ 2>/dev/null
if ls /tmp/out/f_*.jpg >/dev/null 2>&1; then
  ffmpeg -y -loglevel error -framerate 25 -i /tmp/out/f_%04d.jpg -i live/sim3d/overlay.png -filter_complex "[0][1]overlay=0:0" \
    -c:v libx264 -crf 22 -pix_fmt yuv420p /tmp/v.mp4
  ffmpeg -y -loglevel error -i /tmp/v.mp4 -f lavfi -i "anoisesrc=color=pink:amplitude=0.08:duration=8" \
    -filter_complex "[1]lowpass=f=1500,highpass=f=120,volume='if(between(t,4.1,7),2.6,1)':eval=frame[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -shortest previews/sim3d/proof-four.mp4
fi
