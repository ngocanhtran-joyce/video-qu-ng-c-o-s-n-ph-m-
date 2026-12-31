"""Chuẩn bị ảnh kết nối (zip chủ kênh gửi 31/12): xoá thẻ / huy hiệu BNI, cắt bỏ phần logo trên phông. Ra work/2026/img/k1..k3.jpg"""
import glob, cv2, dung as D
f = sorted(glob.glob(f"{D.W}/img/zip/*.jpg")); I = [cv2.imread(x) for x in f]
def xoa(im, x, y, w, h, dy): im[y:y+h, x:x+w] = D.va(im, x, y, w, h, 0, dy)
xoa(I[1], 610, 376, 108, 104, 104); xoa(I[1], 744, 418, 42, 40, 42); xoa(I[1], 562, 278, 32, 32, 34)
xoa(I[0], 679, 345, 34, 28, 28)
for n, im in (("k1", I[1]), ("k2", I[2][470:, 960:1722]), ("k3", I[0])): cv2.imwrite(f"{D.W}/img/{n}.jpg", im, [1, 95])
