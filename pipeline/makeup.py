"""Trang điểm nhẹ theo điểm mốc khuôn mặt: mịn + sáng da, má hồng, son, viền mắt. KHÔNG đổi hình dáng khuôn mặt.
usage: python3 makeup.py <in.mp4> <out.mp4> <mặt x> <mặt y (hệ 1080x1920)> [độ mạnh 0..1] [non]
Cần: pip install mediapipe. Chỉ trang điểm khuôn mặt gần vị trí cho trước (chủ kênh), không đụng người khác."""
import os, subprocess, sys, cv2, numpy as np
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".cache", "models")
OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
LIPS = [61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185]
MOUTH = [78,95,88,178,87,14,317,402,318,324,308,415,310,311,312,13,82,81,80,191]
EYES = [[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246], [263,249,390,373,374,380,381,382,362,398,384,385,386,387,388,466]]
LIDS = [[33,246,161,160,159,158,157,173], [263,466,388,387,386,385,384,398]]
BROWS = [[70,63,105,66,107,55,65,52,53,46], [300,293,334,296,336,285,295,282,283,276]]
CHEEK = [(50, 205, 234), (280, 425, 454)]

def poly(sh, pts, blur):
    m = np.zeros(sh, np.float32); cv2.fillPoly(m, [np.round(pts).astype(np.int32)], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), max(blur, .4))

NON = len(sys.argv) > 6                    # đội nón: không vẽ mày/mi (dễ vương lên vành nón)

def paint(img, p, k):
    """img: BGR uint8 vùng quanh mặt, p: 478 điểm (px), k: độ mạnh"""
    sh = img.shape[:2]; w = max(np.linalg.norm(p[454] - p[234]), np.linalg.norm(p[10] - p[152]) * .75); f = img.astype(np.float32)
    lips = np.clip(poly(sh, p[LIPS], w * .008) - poly(sh, p[MOUTH], w * .006), 0, 1)
    eyes = sum(poly(sh, p[e], w * .012) for e in EYES); brows = sum(poly(sh, p[b], w * .012) for b in BROWS)
    skin = np.clip(poly(sh, p[OVAL], w * .035) - 1.3 * np.maximum(np.maximum(poly(sh, p[LIPS], w * .012), eyes), brows), 0, 1)
    ycc = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb).astype(np.float32)          # chỉ lấy điểm có màu da (né kính, tóc, tay áo)
    core = ycc[skin > .9]
    if len(core) < 50: return img
    med = np.median(core, 0); d = np.abs(ycc - med)
    skin *= cv2.GaussianBlur(np.clip(1.6 - d[..., 1] / 14, 0, 1) * np.clip(1.6 - d[..., 2] / 14, 0, 1) * np.clip(1.9 - d[..., 0] / 55, 0, 1), (0, 0), w * .008 + .4)
    # mịn da: tách lớp, giữ lại 45% chi tiết nhỏ
    base = cv2.bilateralFilter(img, 0, 26, max(2, w * .03)).astype(np.float32)
    g = base + .45 * (f - base); a = (skin * .85 * k)[..., None]; f = f * (1 - a) + g * a
    # sáng da: nâng vùng trung tính, hơi hồng
    n = f / 255; lift = np.power(np.clip(n, 0, 1), .82) * 255 * np.array([1.0, .997, 1.012], np.float32)
    a = (skin * .75 * k)[..., None]; f = f * (1 - a) + lift * a
    # má hồng
    yy, xx = np.mgrid[:sh[0], :sh[1]].astype(np.float32); bl = np.zeros(sh, np.float32)
    nose = p[1][0]; L = abs(p[234][0] - nose); Rr = abs(p[454][0] - nose)
    for (c, c2, e), vis in zip(CHEEK, (L, Rr)):
        o = p[c] * .7 + p[c2] * .3; s = w * .10
        bl += np.exp(-(((xx - o[0]) / s) ** 2 + ((yy - o[1]) / (s * .75)) ** 2)) * np.clip(vis / (w * .3), 0, 1)
    a = (np.clip(bl, 0, 1) * skin * .27 * k)[..., None]; f = f * (1 - a) + (f * .55 + np.array([118, 105, 235], np.float32) * .45) * a
    # son hồng đất: nhuộm màu, giữ sáng tối của môi
    lum = f.mean(2, keepdims=True); tint = np.clip(lum / max(60., float(np.median(lum[lips > .6])) if (lips > .6).any() else 110.), .45, 1.7) * np.array([82, 66, 178], np.float32) * (np.clip(float(med[0]) / 150, .55, 1.1))
    a = (lips * .55 * k)[..., None]; f = f * (1 - a) + tint * a
    # viền mi trên + chân mày, đậm rất nhẹ
    ln = np.zeros(sh, np.float32)
    for l in LIDS: cv2.polylines(ln, [np.round(p[l] * 8).astype(np.int32)], False, 1.0, max(1, round(w * .010)), cv2.LINE_AA, 3)
    ln = cv2.GaussianBlur(ln, (0, 0), max(.5, w * .005)); a = (np.clip(ln * .42 + brows * .12, 0, 1) * k * (not NON))[..., None]; f = f * (1 - a) + f * .35 * a
    return np.clip(f, 0, 255).astype(np.uint8)

def main():
    src, dst, x0, y0 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]); K = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
    c = cv2.VideoCapture(src); W, H = int(c.get(3)), int(c.get(4)); q = W / 1080; pos = np.array([x0, y0]) * q
    det = cv2.FaceDetectorYN.create(f"{M}/yunet.onnx", "", (810, 1440), .55, .3, 20)
    lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=f"{M}/face_landmarker.task"), num_faces=1, min_face_detection_confidence=.4, min_face_presence_confidence=.4))
    fr, P = [], []
    while True:
        ok, im = c.read()
        if not ok: break
        fr.append(im); _, b = det.detect(cv2.resize(im, (810, 1440))); best = None
        for z in (b if b is not None else []):
            x, y, w, h = z[:4] * W / 810; ctr = np.array([x + w / 2, y + h / 2]); dd = np.linalg.norm(ctr - pos)
            if w > 45 and dd < max(2.2 * w, 170 * q) and (best is None or dd < best[0]): best = (dd, ctr, max(w, h), z[4:14].reshape(5, 2) * W / 810)
        pts = None
        if best:
            pos = best[1]; r = best[2] * .95; x1, y1 = np.maximum(0, pos - r).astype(int); x2, y2 = int(min(W, pos[0] + r)), int(min(H, pos[1] + r))
            cr = cv2.resize(im[y1:y2, x1:x2], (512, 512), interpolation=cv2.INTER_CUBIC)
            res = lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(cr, cv2.COLOR_BGR2RGB)))
            if res.face_landmarks: pts = np.array([[a.x * (x2 - x1) + x1, a.y * (y2 - y1) + y1] for a in res.face_landmarks[0]], np.float32)
            if pts is not None:                                                # đối chiếu 2 bộ nhận diện, lệch thì bỏ khung đó
                k5 = best[3]; m5 = np.array([pts[EYES[0]].mean(0), pts[EYES[1]].mean(0), pts[1], pts[61], pts[291]])
                if np.linalg.norm(m5 - k5, axis=1).max() > .17 * best[2]: pts = None
        P.append(pts)
    n = len(fr); S = [None] * n; on = np.array([p is not None for p in P], np.float32)
    for i in range(n):                                                         # làm mượt theo thời gian
        if P[i] is None: continue
        js = [j for j in range(max(0, i - 3), min(n, i + 4)) if P[j] is not None]; w = np.ptp(P[i], 0).max()
        ww = np.array([np.exp(-((j - i) / 1.3) ** 2 - (np.linalg.norm(P[j] - P[i], axis=1).mean() / (.015 * w)) ** 2) for j in js])
        S[i] = sum(P[j] * a for j, a in zip(js, ww)) / ww.sum()                # cử động nhanh thì không trộn khung bên cạnh
    ok = np.array([s is not None for s in S], np.float32); amp = np.minimum(ok, np.convolve(np.pad(ok, 6, mode="edge"), np.ones(13) / 13, "valid"))
    e = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12", "-pix_fmt", "yuv420p", dst], stdin=subprocess.PIPE)
    for im, p, a in zip(fr, S, amp):
        if p is not None and a > .02:
            m = np.ptp(p, 0).max() * .15; x1, y1 = np.maximum(0, p.min(0) - m).astype(int); x2, y2 = (p.max(0) + m).astype(int); x2, y2 = min(W, x2), min(H, y2)
            im = im.copy(); im[y1:y2, x1:x2] = paint(im[y1:y2, x1:x2], p - [x1, y1], K * float(a))
        e.stdin.write(im.tobytes())
    e.stdin.close(); e.wait(); print(f"{os.path.basename(src)}: {n} khung, có điểm mốc {int(on.sum())}, trang điểm {int((amp > .02).sum())}", flush=True)
main()
