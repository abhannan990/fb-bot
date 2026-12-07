#!/bin/bash
# Sample build: 30 seconds of the SA v BAN 3rd ODI through the new voice and commentary, plus the thumbnail.
set -x
mkdir -p previews/sample
export LIVE_LANG=en LIVE_TTS=gemini ESPN_FIXTURE=previews/fixture
timeout 900 python tools/prep_photos.py 24484 1525666 || true
python tools/make_thumb.py 24484 1525666 previews/sample/thumbnail.jpg || true
python -m live.stream --replay --league 24484 --event 1525666 --from-ball -6 --gap 9 --seconds 32 --out sample.mp4 --quiet 3 --chat-every 10
ffmpeg -loglevel error -y -i sample.mp4 -vf scale=-2:720 -c:v libx264 -preset veryfast -crf 26 -c:a aac -b:a 128k previews/sample/sample-30s.mp4
for s in 5 15 25; do ffmpeg -loglevel error -y -ss $s -i sample.mp4 -frames:v 1 -q:v 3 previews/sample/frame-$s.jpg; done
ls -la previews/sample
