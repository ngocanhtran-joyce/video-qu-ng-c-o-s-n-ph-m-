"""Cảnh nền: người ở nửa trên, đáy để trống cho bảng ô.  python3 scenes.py <src_dir> <base.mp4>"""
import subprocess, sys, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
BEAT = 60 / 108
A, B, D = "d1109_162220.mp4", "d1109_162602.mp4", "d1109_161956.mp4"
# (số phách, file, giây bắt đầu, tốc độ, zoom đầu, zoom cuối, mặt x, mặt y (hệ 1080x1920), y đích của mặt)
S = [(5, A, 10.0, 1, 1.45, 1.30, 330, 520, 560),
     (5, B, 20.0, 1, 1.20, 1.32, 800, 800, 350), (5, A, 2.0, 1, 1.35, 1.22, 400, 510, 360),
     (4, B, 23.0, 1, 1.32, 1.20, 800, 800, 350), (5, A, 5.0, 1, 1.22, 1.35, 400, 510, 360),
     (4, B, 25.5, 1, 1.20, 1.28, 800, 800, 300), (4, A, 7.7, 1, 1.35, 1.22, 400, 510, 360),
     (5, B, 28.0, 1, 1.32, 1.20, 800, 800, 350), (4, A, 12.8, 1, 1.22, 1.35, 400, 510, 360),
     (5, B, 31.0, 1, 1.20, 1.32, 800, 800, 350), (4, A, 14.8, 1, 1.35, 1.22, 340, 510, 360),
     (5, B, 34.0, 1, 1.32, 1.20, 800, 800, 350), (4, B, 1.0, 1, 1.15, 1.25, 860, 790, 350),
     (5, B, 37.0, 1, 1.20, 1.32, 800, 800, 350), (7, D, 9.9, .345, 1.25, 1.12, 520, 840, 600)]
BG = (32, 20, 11)  # BGR nền tối
cuts = [0]
for s in S: cuts.append(cuts[-1] + s[0])
F = [round(c * BEAT * 30) for c in cuts]
TOTAL = F[-1]

def render(i):
    _, f, ss, sp, z0, z1, fx, fy, ty = S[i]; n = F[i + 1] - F[i]
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-i", f"{sys.argv[1]}/{f}", "-map", "0:v:0", "-vf",
        f"setpts=(PTS-STARTPTS)/{sp},fps=30,scale=1296:2304", "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True)
    fr = np.frombuffer(p.stdout, np.uint8).reshape(-1, 2304, 1296, 3); out = []
    for k in range(n):
        z = z0 + (z1 - z0) * (1 - (1 - k / n) ** 2)
        ox = min(0, max(1080 - 1080 * z, 540 - fx * z)); oy = min(0, ty - fy * z); q = z / 1.2
        out.append(cv2.warpAffine(fr[min(k, len(fr) - 1)], np.float32([[q, 0, ox], [0, q, oy]]), (1080, 1920), flags=cv2.INTER_LINEAR, borderValue=BG).tobytes())
    return b"".join(out)

if __name__ == "__main__":
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
    for a in range(0, len(S), 2):
        with ThreadPoolExecutor(2) as ex:
            for b in ex.map(render, range(a, min(a + 2, len(S)))): e.stdin.write(b)
    e.stdin.close(); e.wait(); print("base", TOTAL, "khung", TOTAL / 30, "s")
