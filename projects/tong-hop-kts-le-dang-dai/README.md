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

## Bản 60s, 5 công trình (theo cấu trúc chủ kênh)
0–10s hook 2026/2027 · 10–40s: Villa Thúy Đương, Ms.Trinh – La Cerise Dalat Villas, Amy House, Ốm Sữa, Nha khoa Tâm Saigon Đức Trọng · 40–52s chào đón 2027 + chibi Tết (Canva MAHdVaCxRD0) · 52–60s KTS Lê Đăng Đại – Công ty KTGroup – Hotline 0971.11.13.15 (chibi văn phòng MAHdVaWMqmg).
Ảnh: thư mục thuyduong/ rustic/ amy/ omsua/ nhakhoa/ (đã loại 3 ảnh Amy lẫn trong file Thúy Đương).
`python3 -I render_60s_5ct.py <ảnh> <txt> silent.mp4 cut.png scene.png 0.5108 tet.png office.png`
Âm thanh: `python3 -I sfx.py sfx.wav 59.77 0.85:0 2.70:1 5.0:2 9.97:3 16.61:3 22.74:3 28.35:3 33.97:3 40.4:2 51.2:2`

## Bản 90s · 6 công trình · có voice (29/12/2026)
- Tách công trình 02 cũ thành 2 công trình: 02 La Cerise Dalat Villas, 03 Nhà Ms.Trinh. Thứ tự sau đó: 04 Amy House, 05 Ốm Sữa, 06 Nha khoa.
- Dựng: `render_90s_6_cong_trinh.py`, chữ: `texts.js`.
- Giọng đọc: VieNeu-TTS v3 Turbo (Apache-2.0, được dùng thương mại), giọng có sẵn "Thái Sơn" (nam miền Nam, chủ kênh chọn 29/12; chạy: `voice_gen.py voice_lines.json <thư mục> "Thái Sơn"`). Lời đọc + mốc giây: `voice_lines.json`, tạo bằng `voice_gen.py`.
- Nhạc nền tự hạ khi có lời (sidechaincompress).

## Bản voice chủ kênh + ảnh/clip KTS (30/12/2026)
- Voice chủ kênh gửi (69,7s) được cắt theo câu tại chỗ lặng và đặt vào đầu từng phần (giây trong video):
  hook 0,2 · 01 Thúy Đương 7,15 · 02 La Cerise 20,43 · 03 Ms.Trinh 37,29 · 04 Amy 46,99 · 05 Ốm Sữa 56,19 · 06 Nha khoa 62,32 · Tết 2027 68,96 · KTS + hotline 79,68. Tổng 91,4s.
  Điểm cắt trong voice gốc: 4,895 · 15,035 · 25,54 · 32,635 · 39,195 · 44,44 · 48,635 · 59,165.
- Đầu video: ảnh KTS (cắt bỏ logo/khung BNI), chữ Tổng kết công trình 2026 + tên KTS, rồi cảnh chibi vẽ, villa mọc lên.
- Cuối video: clip KTS cầm micro (cắt bỏ giao diện ứng dụng, dùng 11s đầu, chạy chậm nhẹ cho đủ 11,75s) + KTS Lê Đăng Đại · KTGroup · Hotline.
- Dựng: `render_90s_voice_chu_kenh.py` (ảnh KTS và clip là tham số 8, 9: ảnh jpg, clip raw RGB 646×646 30fps).
- 30/12: xoá logo BNI Highland trong clip cuối (vá vùng góc phải trên x486–616, y78–160 của khung 646×646 bằng inpaint, từng khung hình). Dựng lại riêng cảnh cuối: `FROM=42 python3 render_90s_voice_chu_kenh.py ...` rồi nối từ khung 2391.
- 30/12: 5s đầu thay ảnh KTS bằng clip quay màn hình chủ kênh gửi: lấy từ giây 1,6 (bỏ khung giới thiệu BNI), cắt 980×930 tại (62,470) của khung 1320×2868 để bỏ logo, băng tên, bảng tên ngực và giao diện điện thoại. Biến môi trường `HOOK=<raw rgb>` `TO=0` để dựng riêng cảnh đầu (153 khung) rồi nối.
- 30/12 (bản chốt cảnh đầu): dùng đoạn KTS đeo vòng ngọc trong clip quay màn hình thứ 2, giây 19,8–25,1; cắt 900×1150 tại (420,380) để bỏ người ngồi bên cạnh, vá logo BNI (x612–900, y22–218 trong khung cắt). Dựng: `HOOK=hook.rgb HOOKH=1150 HOOKW=900 TO=0`.
- 30/12: cảnh đầu làm mịn da + nâng tông da nhẹ bằng `skin.py` (chỉ vùng da, tường giữ nguyên).
