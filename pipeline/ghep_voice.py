"""Chọn lượt đọc rõ nhất mỗi câu, đặt đúng phách, ghép với nhạc (nhạc tự hạ khi có giọng).
usage: python3 ghep_voice.py <loi_doc.py> <BPM> <giây> <video vào> <nhạc> <video ra> <kq.json ...>
kq.json: [[câu, file, giây bắt đầu tiếng, độ dài, độ dài cảnh, điểm khớp chữ 0-1], ...]"""
import json, os, runpy, subprocess, sys
CAN = "" if os.environ.get("DA_CAN") else "loudnorm=I=-16:TP=-2,"  # DA_CAN=1: giọng đã cân âm lượng sẵn
L = runpy.run_path(sys.argv[1])["LOI"]; B = 60 / float(sys.argv[2]); D = sys.argv[3]; vin, nhac, ra = sys.argv[4:7]
R = [r for f in sys.argv[7:] for r in json.load(open(f))]
inp, fc = [], []
n = 0
for i, (b0, b1, s) in enumerate(L):
    if not any(x[0] == i for x in R): print(i, 'CHƯA CÓ GIỌNG:', s); continue
    # điểm chữ là chính, trừ điểm nếu phải đọc nhanh hơn
    r = max((x for x in R if x[0] == i), key=lambda x: x[5] - 1.2 * max(0, x[3] / (x[4] - .2) - 1))
    t = max(1, r[3] / (x4 - .2) if (x4 := r[4]) else 1); at = b0 * B + .1
    print(f"{i:2d} {at:5.2f}s x{t:.2f} khớp {r[5]:.2f} {r[1]}", s); assert t < 1.17, "câu quá dài"
    inp += ["-i", r[1]]
    fc.append(f"[{n+2}:a]atrim=start={max(0, r[2]-.03):.3f}:duration={r[3]+.12:.3f},asetpts=PTS-STARTPTS,atempo={t:.3f},{CAN}aresample=48000,aformat=channel_layouts=stereo,adelay={at*1000:.0f}:all=1[v{n}]"); n += 1
fc.append("".join(f"[v{i}]" for i in range(n)) + f"amix={n}:normalize=0:duration=longest,apad,atrim=0:{D},asplit[g][k]")
fc.append("[1:a]loudnorm=I=-21:TP=-3,aresample=48000[m];[m][k]sidechaincompress=threshold=0.02:ratio=5:attack=30:release=350[md]")
fc.append(f"[g][md]amix=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5,aresample=48000,alimiter=limit=0.85:level=0,afade=t=out:st={float(D)-1.2}:d=1.2[a]")
subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", vin, "-ss", "0.5", "-t", D, "-i", nhac, *inp, "-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", D, ra], check=True)
