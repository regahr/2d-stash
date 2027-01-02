#!/bin/sh
# ./make.sh <frames-dir>   draws 120 pictures (2 at a time), still, 4 steps, mp4 and sheet
set -e
cd "$(dirname "$0")"; F="$1"; mkdir -p "$F"
python3 draw.py --all "$F" --from ${FROM:-0} --to ${TO:-120}
[ "${TO:-120}" = 120 ] || exit 0
ffmpeg -v error -y -framerate 30 -i "$F/%03d.png" -c:v libx264 -preset slow -crf ${CRF:-24} -maxrate 7M -bufsize 7M -pix_fmt yuv420p -movflags +faststart -an sample.mp4
ffmpeg -v error -y -framerate 30 -i "$F/%03d.png" -vf "select='not(mod(n\,10))',scale=360:640,tile=6x2:padding=8:margin=4:color=white" -frames:v 1 -q:v 3 sheet.jpg
python3 draw.py --t 2.3 --out still.png
for i in 1 2 3 4; do python3 draw.py --t 2.3 --step $i --out step-$i.png; done
