"""Làm mịn da + nâng tông da nhẹ cho khung hình raw RGB. usage: skin.py in.rgb out.rgb H W"""
import sys, numpy as np, cv2
H, W = int(sys.argv[3]), int(sys.argv[4])
f = np.fromfile(sys.argv[1], np.uint8).reshape(-1, H, W, 3)
out = np.empty_like(f)
for i, im in enumerate(f):
    ycc = cv2.cvtColor(im, cv2.COLOR_RGB2YCrCb)
    m = ((ycc[..., 1] > 135) & (ycc[..., 1] < 175) & (ycc[..., 2] > 99) & (ycc[..., 2] < 128) & (ycc[..., 0] > 60)).astype(np.float32)
    hh = cv2.cvtColor(im, cv2.COLOR_RGB2HSV)[..., 0]; m = m * ((hh < 13) | (hh > 170))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), 6)[..., None]
    x = im.astype(np.float32)
    sm = cv2.bilateralFilter(im, 0, 22, 9).astype(np.float32)
    sm = cv2.GaussianBlur(sm, (0, 0), 1.2) * 0.5 + sm * 0.5
    hi = x - cv2.GaussianBlur(x, (0, 0), 1.0)          # giữ lại chút chi tiết nhỏ (mắt kính, tóc ở mép)
    s = sm + hi * 0.25
    # nâng tông: sáng hơn một chút, bớt vàng sạm
    s = s * 1.07 + 6; s[..., 2] = s[..., 2] * 1.02; s[..., 0] = s[..., 0] * 1.01
    r = x * (1 - m * 0.85) + s * (m * 0.85)
    out[i] = np.clip(r, 0, 255).astype(np.uint8)
out.tofile(sys.argv[2])
cv2.imwrite(sys.argv[2] + ".jpg", cv2.cvtColor(np.hstack([f[60], out[60]]), cv2.COLOR_RGB2BGR))
