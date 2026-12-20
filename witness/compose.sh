#!/usr/bin/env bash
# witness/compose.sh STORY FRAMES_DIR [ONLY a-z]  -> previews/witness/STORY/film.mp4 (or film-cut.mp4 when ONLY is set)
# Keeps every file under ~90 MB so it can be committed (GitHub rejects files over 100 MB).
set -e
STORY=$1; FR=$2; ONLY=$3
D=previews/witness/$STORY; mkdir -p $D
python -m witness.sfx witness/$STORY/shots.json $D/voice.flac /tmp/mix.wav
python -m witness.post compose witness/$STORY/shots.json $FR $D/timeline.json /tmp/mix.wav $D/film.mp4
cp $FR/render_log_p*.json $D/ 2>/dev/null || true
fit() {   # fit IN OUT [ffmpeg input/filter args...]: re-encode to a bitrate that lands under ~88 MB
  IN=$1; OUT=$2; shift 2
  DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
  [ -n "$T_LEN" ] && DUR=$T_LEN
  BR=$(python3 -c "print(min(24000, int(86*8*1024/$DUR) - 200))")
  ffmpeg -y -loglevel error "$@" -c:v libx264 -preset slow -b:v ${BR}k -maxrate ${BR}k -bufsize $((BR*2))k -pix_fmt yuv420p \
    -c:a aac -b:a 192k -movflags +faststart "$OUT"
}
if [ -n "$ONLY" ]; then       # cut: just the rendered beats, with fades
  read T0 T1 <<< "$(python3 -c "
import json; b=json.load(open('witness/$STORY/shots.json'))['beats']; a,z='$ONLY'.split('-'); a,z=int(a),int(z)
print(b[a]['start'], b[z]['start']+b[z]['dur'])")"
  L=$(python3 -c "print(round($T1-$T0,2))"); F=$(python3 -c "print(round($T1-$T0-1.2,2))")
  T_LEN=$L fit $D/film.mp4 $D/film-cut.mp4 -ss $T0 -i $D/film.mp4 -t $L \
    -vf "fade=in:st=0:d=0.5,fade=out:st=$F:d=1.2" -af "afade=in:st=0:d=0.4,afade=out:st=$F:d=1.2"
  rm $D/film.mp4
elif [ $(stat -c %s $D/film.mp4) -gt 92000000 ]; then
  mv $D/film.mp4 /tmp/film_big.mp4; fit /tmp/film_big.mp4 $D/film.mp4 -i /tmp/film_big.mp4
fi
ls -la $D
