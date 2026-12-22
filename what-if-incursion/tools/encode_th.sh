#!/bin/bash
# Thai film: tools/encode_th.sh phone|release|master. All three stay within normal phone decoder limits (few reference frames, level <= 4.2).
set -e; cd "$(dirname "$0")/.."; F=build_th/frames
[ "$(ls $F/s??.mkv | wc -l)" = 60 ] || { echo "expected 60 chunks"; exit 1; }
for i in $(seq -w 0 59); do echo "file 's$i.mkv'"; done > $F/list_$1.txt
case $1 in
 phone)   S="1280:720:flags=lanczos:"; V="-crf 20 -maxrate 5000k -bufsize 5000k -profile:v main -level 3.2 -refs 3 -bf 2"; A=128k; N=phone_720p60;;
 release) S=""; V="-crf 21 -maxrate 12000k -bufsize 12000k -profile:v high -level 4.2 -refs 3 -bf 2"; A=192k; N=release;;
 master)  S=""; V="-crf 16 -profile:v high -level 4.2 -refs 4 -bf 3"; A=320k; N=master;;
esac
ffmpeg -v warning -y -f concat -safe 0 -i $F/list_$1.txt -i build_th/master_audio.wav -map 0:v -map 1:a -vf "scale=${S}out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset medium $V -g 120 -keyint_min 60 -r 60 -color_range tv -color_primaries bt709 -color_trc bt709 -colorspace bt709 -tag:v avc1 \
  -c:a aac -profile:a aac_low -b:a $A -ar 48000 -ac 2 -t 60 -movflags +faststart -brand mp42 -metadata title="ถ้าอินเคอร์ชันเกิดขึ้นจริง" what-if-incursion-th_$N.mp4
ls -l what-if-incursion-th_$N.mp4
