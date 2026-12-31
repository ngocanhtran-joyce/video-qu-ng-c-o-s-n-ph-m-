"""Ảnh phát biểu: xoá logo BNI và biển trên tường, cắt bỏ bảng tên / nút bấm.  python3 phat_bieu.py <ảnh gốc> <ra.jpg>"""
import sys, cv2, numpy as np
a = cv2.imread(sys.argv[1]); m = np.zeros(a.shape[:2], np.uint8)
m[330:525, 893:1160] = 255; m[420:572, 10:462] = 255
def lap(im, m):                                   # tường trơn: nội suy theo chiều dọc rồi thêm hạt cho tự nhiên
    o = im.astype(np.float32); ys, xs = np.where(m); rng = np.random.default_rng(1)
    for x0, x1, y0, y1 in ((893, 1160, 330, 525), (10, 462, 420, 572)):
        t = cv2.blur(o[y0 - 14:y0 - 2, x0:x1], (31, 9)).mean(0); d = cv2.blur(o[y1 + 2:y1 + 14, x0:x1], (31, 9)).mean(0)
        k = np.linspace(0, 1, y1 - y0)[:, None, None]; o[y0:y1, x0:x1] = t * (1 - k) + d * k + rng.normal(0, 2.2, (y1 - y0, x1 - x0, 1))
    w = cv2.GaussianBlur(m, (0, 0), 4)[..., None] / 255.; w = np.maximum(w, 0)
    return np.uint8(np.clip(im * (1 - w) + o * w, 0, 255))
a = lap(a, m)[332:1500, 300:957]
a = cv2.resize(a, (1620, 2880), interpolation=cv2.INTER_LANCZOS4); a = cv2.addWeighted(a, 1.35, cv2.GaussianBlur(a, (0, 0), 3), -.35, 0)
cv2.imwrite(sys.argv[2], a, [1, 97])
