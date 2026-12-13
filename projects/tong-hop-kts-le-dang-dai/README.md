# Tổng hợp công trình KTS Lê Đăng Đại — "Căn biệt thự này… bắt đầu từ 1 nét bút" (~30s)

Công trình: Villa Thúy Đương (13 ảnh) + La Cerise Dalat Villas — phong cách Rustic Neo-Classic (40 ảnh, chọn 6 góc). Ảnh để trong `work/`, không commit.
Thư mục ảnh: ảnh Thúy Đương ở gốc (`1.jpg`–`3.jpg` mặt tiền, `z8`–`z17` sân vườn/nội thất), ảnh Rustic trong `R/`.

1. Chữ: `NODE_PATH=$(npm root -g) node texts.js .cache/fonts <txt>`
2. Hình: `python3 -I render.py <ảnh> <txt> silent.mp4 <chibi_tach_nen.png> <chibi_ngoi_ve.png> 0.5108`
   Chibi lấy từ Canva (project `kts-dai`): nhân vật `MAHdUHMBVM8` (tách nền → `MAHdl7tLFyM`), cảnh ngồi vẽ `MAHdUPvK-Yo`.
3. Âm thanh: `python3 -I sfx.py sfx.wav 29.63 0.85:0 2.70:1 5.0:2 15.6:3 16.6:2 26.2:2`
   (0 whoosh tua ngược · 1 ting · 2 shimmer · 3 whoosh lên)
4. Nhạc: Mixkit #837 (Stock Music Free License), cắt từ 3.04s để đoạn bùng nổ rơi lúc biệt thự mọc lên; loudnorm −16, sfx ×2.2, limiter.

## Bản 60s (chốt)
`python3 -I render_60s.py <ảnh> <txt> silent.mp4 <chibi_tach_nen.png> <chibi_ngoi_ve.png> 0.5108`
Âm thanh: `python3 -I sfx.py sfx.wav 59.77 0.85:0 2.70:1 5.0:2 23.75:3 24.8:2 48.3:3 55.8:2`; nhạc #837 từ 3.04s, fade out 2s cuối.
Cấu trúc: hook tua ngược + chibi (0–6,6s) · Villa Thúy Đương 11 cảnh · La Cerise Dalat Villas 15 cảnh · tổng kết lướt nhanh "TỔNG KẾT 2026" · cảnh kết chibi + tên KTS.
Cảnh kết có hotline 0971 111 315.
