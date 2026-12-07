#!/bin/bash
# Sample build: 30 seconds of the SA v BAN 3rd ODI with template 2, the energetic voice and the new thumbnail.
set -x
mkdir -p previews/sample
export LIVE_LANG=en LIVE_TTS=gemini LIVE_STYLE=t2 ESPN_FIXTURE=previews/fixture LLM_WAIT=70
PHOTO_REBUILD=1 timeout 1200 python tools/prep_photos.py 24484 1525666 || true
python tools/photo_sheet.py 24484 1525666 previews/sample/photos.jpg || true
python tools/make_thumb.py 24484 1525666 previews/sample/thumbnail.jpg || true
python -m live.stream --replay --league 24484 --event 1525666 --from-ball -23 --gap 6 --seconds 34 --out sample.mp4 --quiet 3 --chat-every 10
ffmpeg -loglevel error -y -i sample.mp4 -vf scale=-2:720 -c:v libx264 -preset veryfast -crf 24 -c:a aac -b:a 160k previews/sample/sample-30s.mp4
for s in 4 9 20 30; do ffmpeg -loglevel error -y -ss $s -i sample.mp4 -frames:v 1 -q:v 3 previews/sample/frame-$s.jpg; done
rm -f previews/sample/frame-5.jpg previews/sample/frame-15.jpg previews/sample/frame-25.jpg
ls -la previews/sample
