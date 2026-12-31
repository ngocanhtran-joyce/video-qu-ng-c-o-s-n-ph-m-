#!/bin/bash
# Dựng video "Nhìn lại 2026" (chữ + nhạc). Cảnh quay tải theo sources.tsv.
set -e
cd "$(dirname "$0")/../.."; P=projects/nhin-lai-2026; W=work/nhin-lai-2026; mkdir -p $W/frames $W/cut_mk
[ -e $W/src ] || mkdir -p $W/src
while IFS=$'\t' read -r n id; do [ -s $W/src/$n ] || bash pipeline/drive_fetch.sh $id $W/src/$n; done < $P/sources.tsv
[ -s $W/src/phatbieu.jpg ] || python3 $P/phat_bieu.py $W/src/phatbieu_goc.jpg $W/src/phatbieu.jpg  # thư mục Drive riêng tư: tải ảnh gốc bằng kết nối Drive
[ -s $W/m.mp3 ] || curl -sSL --fail -o $W/m.mp3 https://assets.mixkit.co/music/837/837.mp3
if [ -z "$BO_QUA_HINH" ]; then
  python3 $P/graphics.py $W/o.html
  for k in 0 1 2 3; do node pipeline/gfx/render.js $W/o.html $W/frames 30 $((k*450)) $(((k+1)*450)) & done; wait
  # trang điểm: cần mediapipe, xem projects/keo-vong-tien-hang/build.sh
  python3 $P/scenes.py $W/src $W/cut list | xargs -P 2 -L1 bash -c '${PY:-python3} pipeline/makeup.py $0 '$W'/cut_mk/$(basename $0) "$@"'
fi
python3 $P/scenes.py $W/src $W/cut $W/base.mp4
# nhạc 80 BPM: 36 s đầu, rồi nhảy 11 ô nhịp (33 s) tới đoạn kết lắng xuống
ffmpeg -nostdin -v error -y -i $W/base.mp4 -framerate 30 -i $W/frames/f_%05d.png -i $W/m.mp3 -filter_complex "[0:v]curves=r='0/0.02 0.5/0.52 1/1':b='0/0.05 0.5/0.49 1/0.94',eq=contrast=1.05:saturation=0.94:brightness=0.035,vignette=angle=0.28[b];[b][1:v]overlay=0:0:format=auto,fade=t=out:st=59.2:d=0.8[v];[2:a]asplit[x][y];[x]atrim=0.32:36.37,asetpts=PTS-STARTPTS[x1];[y]atrim=69.27:93.4,asetpts=PTS-STARTPTS[y1];[x1][y1]acrossfade=d=0.1,volume=-2.6dB,alimiter=limit=0.66:level=0:attack=2,afade=t=in:d=0.3,afade=t=out:st=57:d=3[a]" -map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 19 -maxrate 7M -bufsize 14M -pix_fmt yuv420p -c:a aac -ar 48000 -b:a 192k -movflags +faststart -t 60 $W/final.mp4
