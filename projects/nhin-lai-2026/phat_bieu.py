"""Video phát biểu: xoá logo BNI và biển trên tường theo từng khung, cắt bỏ viền đỏ / bảng tên.  python3 phat_bieu.py <video gốc> <ra.mov>"""
import subprocess, sys, cv2, numpy as np
X, Y, CAO = 236, 318, 1080; RONG = CAO * 9 // 16
c = cv2.VideoCapture(sys.argv[1]); hat = np.random.default_rng(1).normal(0, 2.0, (400, 1080, 1)).astype(np.float32)
e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
def lap(im, x0, x1, y0, y1):                       # tường trơn: nội suy dọc giữa mép trên và mép dưới, thêm hạt
    o = im.astype(np.float32); t = cv2.blur(o[y0 - 14:y0 - 2, x0:x1], (31, 9)).mean(0); d = cv2.blur(o[y1 + 2:y1 + 14, x0:x1], (31, 9)).mean(0)
    k = np.linspace(0, 1, y1 - y0)[:, None, None]; v = t * (1 - k) + d * k + hat[:y1 - y0, x0:x1]
    m = np.zeros(im.shape[:2], np.float32); m[y0 + 3:y1 - 3, x0 + 3 if x0 else 0:x1 - 3] = 1; m = cv2.GaussianBlur(m, (0, 0), 2.5)[y0:y1, x0:x1, None]
    o[y0:y1, x0:x1] = o[y0:y1, x0:x1] * (1 - m) + v * m; return np.uint8(np.clip(o, 0, 255))
for k in range(84):                                # 2,8 giây đầu, trước khi bảng tên hiện lên
    ok, a = c.read(); b = a.astype(int); v = a[320:500, :520].astype(int)
    m = np.uint8((v[..., 0] - v[..., 2] > 4) & (v.sum(2) > 420)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7))); ys, xs = np.where(m)
    if len(xs) > 2000: a = lap(a, max(0, xs.min() - 14), min(xs.max() + 26, 520), 320 + ys.min() - 14, 320 + ys.max() + 14)
    a = lap(a, 790, 1012, 278, 432)[Y:Y + CAO, X:X + RONG]
    a = cv2.resize(a, (1080, 1920), interpolation=cv2.INTER_LANCZOS4); a = cv2.addWeighted(a, 1.3, cv2.GaussianBlur(a, (0, 0), 2.2), -.3, 0)
    e.stdin.write(a.tobytes())
e.stdin.close(); e.wait()
