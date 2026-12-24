#!/bin/bash
# install_reel.sh <render.mp4> <queue name>: puts a finished reel + its gate files in place (the .review.md must exist already), then runs the full gate
set -e
cd "$(dirname "$0")/.."; F=previews/reels3/$2.mp4; C=story4/post/check/$2
cp "$1" $F; python3 -I tools/reelcheck.py $F --sheet $C.jpg --no-review > /tmp/$2.gate || { cat /tmp/$2.gate; echo "NOT INSTALLED: gate failed, $C.txt still belongs to the old video"; exit 1; }
{ echo "blob $(git hash-object $F | cut -c1-10)-$(md5sum $F | cut -c1-8)-r $F"; grep -v "warn" /tmp/$2.gate; } > $C.txt
python3 -I tools/reelcheck.py $F | tail -4
