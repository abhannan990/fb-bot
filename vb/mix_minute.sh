#!/bin/bash
# bed.wav (48k stereo) + narration (vb/audio/voice.wav) with ducking -> -14 LUFS
set -e; BED=$1; OUT=$2; V=$(dirname $0)/audio/voice.wav
ffmpeg -y -loglevel error -i "$BED" -i "$V" -filter_complex "[1:a]aresample=48000,apad=whole_dur=60,pan=stereo|c0=c0|c1=c0,volume=1.6,asplit=2[v][sc];[0:a][sc]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=350[bd];[bd][v]amix=inputs=2:duration=shortest:normalize=0,acompressor=threshold=-16dB:ratio=2.5,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 "$OUT"
