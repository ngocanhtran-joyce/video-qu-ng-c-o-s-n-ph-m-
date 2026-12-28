#!/bin/bash
# Dựng lại video chữ + nhạc (không voice). Cần cảnh quay của projects/keo trong work/keo/src
#   (bash pipeline/drive_fetch.sh <id> work/keo/src/<tên>, id trong projects/keo/project.json).
set -e
cd "$(dirname "$0")/../.."; P=projects/keo-cuoi-nam; W=work/keo-cuoi-nam; mkdir -p $W/frames
[ -s $W/m.mp3 ] || curl -sSL --fail -o $W/m.mp3 https://assets.mixkit.co/music/850/850.mp3
python3 $P/graphics.py $W/overlay.html
python3 $P/scenes.py work/keo/src $W/base.mp4 &
for k in 0 1 2; do node pipeline/gfx/render.js $W/overlay.html $W/frames 30 $((k*1183/3)) $(((k+1)*1183/3)) & done; wait
ffmpeg -v error -y -i $W/base.mp4 -framerate 30 -i $W/frames/f_%05d.png -ss 0.5 -t 39.433 -i $W/m.mp3 -filter_complex "[0:v]eq=brightness=0.015:saturation=1.06:contrast=1.03[b];[b][1:v]overlay=0:0:format=auto[v];[2:a]loudnorm=I=-14:TP=-2,alimiter=limit=0.8:level=0,afade=t=out:st=37.4:d=2[a]" -map "[v]" -map "[a]" -c:v libx264 -preset fast -crf 20 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -ar 48000 -b:a 192k -movflags +faststart -t 39.4333 $W/final.mp4
