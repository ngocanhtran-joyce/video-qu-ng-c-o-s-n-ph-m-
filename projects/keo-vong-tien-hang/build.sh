#!/bin/bash
# Dựng lại video chữ + nhạc (không voice). Tự tải cảnh quay theo sources.tsv.
set -e
cd "$(dirname "$0")/../.."; P=projects/keo-vong-tien-hang; W=work/keo-cuoi-nam; mkdir -p $W/frames6 $W/src
while IFS=$'\t' read -r n id; do [ -s $W/src/$n ] || bash pipeline/drive_fetch.sh $id $W/src/$n; done < $P/sources.tsv
[ -s $W/m.mp3 ] || curl -sSL --fail -o $W/m.mp3 https://assets.mixkit.co/music/850/850.mp3
python3 $P/graphics.py $W/overlay5.html
# trang điểm: pip install mediapipe pillow-heif; apt-get install libegl1 libgles2
mkdir -p $W/cut2_mk .cache/models; [ -s .cache/models/face_landmarker.task ] || curl -sSL --fail -o .cache/models/face_landmarker.task https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
python3 $P/scenes.py $W/src $W/cut2 list | xargs -P 4 -L1 bash -c 'python3 pipeline/makeup.py $0 '$W'/cut2_mk/$(basename $0) "$@"'
python3 $P/scenes.py $W/src $W/cut2 $W/base6.mp4 &
for k in 0 1 2; do node pipeline/gfx/render.js $W/overlay5.html $W/frames6 30 $((k*1183/3)) $(((k+1)*1183/3)) & done; wait
ffmpeg -v error -y -i $W/base6.mp4 -framerate 30 -i $W/frames6/f_%05d.png -ss 0.5 -t 39.433 -i $W/m.mp3 -filter_complex "[0:v]eq=brightness=0.015:saturation=1.06:contrast=1.03[b];[b][1:v]overlay=0:0:format=auto[v];[2:a]loudnorm=I=-14:TP=-2,alimiter=limit=0.8:level=0,afade=t=out:st=37.4:d=2[a]" -map "[v]" -map "[a]" -c:v libx264 -preset fast -crf 20 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -ar 48000 -b:a 192k -movflags +faststart -t 39.4333 $W/final12v.mp4

# Bản có giọng (final12): $W/voice.mp3 = file giọng chủ kênh gửi 30/12/2026 (không commit)
if [ -s $W/voice.mp3 ]; then
  ffmpeg -nostdin -v error -y -i $W/voice.mp3 -af "highpass=f=70,volume=17.7dB,aresample=192000,alimiter=limit=0.8:level=0,aresample=48000" -ac 1 $W/voice_n.wav
  DA_CAN=1 python3 pipeline/ghep_voice.py $P/loi_doc.py 108 39.4333 $W/final12v.mp4 $W/m.mp3 $W/final12.mp4 $P/cat_giong.json
fi
