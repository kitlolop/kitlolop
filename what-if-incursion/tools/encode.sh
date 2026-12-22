#!/bin/bash
# 1-second chunks + mastered audio -> master (CRF 16) and release (CRF 20), both encoded at the same time
set -e; cd "$(dirname "$0")/../build"
[ "$(ls frames/s??.mkv | wc -l)" = 60 ] || { echo "expected 60 chunks"; exit 1; }
for i in $(seq -w 0 59); do echo "file 's$i.mkv'"; done > frames/list.txt
enc(){ ffmpeg -v error -y -f concat -safe 0 -i frames/list.txt -i master_audio.wav -map 0:v -map 1:a \
    -c:v libx264 -preset slow -crf $2 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709:out_range=tv -r 60 -profile:v high -tune animation \
    -c:a aac -b:a $3 -ar 48000 -t 60 -movflags +faststart -metadata title="What if an incursion happened in real life" ../what-if-incursion_$1.mp4; }
enc master 16 320k & a=$!; enc release 20 192k & b=$!; wait $a; wait $b
ls -la ../*.mp4
