# From Vision to Reality – KTS Lê Đăng Đại (60s, cinematic documentary)
Concept: Từ nét vẽ đầu tiên đến chiếc chìa khoá phòng cuối cùng. Khách sạn 40 phòng tại Đà Lạt (nguồn: thư mục Drive chủ kênh gửi 31/12/2026).

## Nguồn
- 18 ảnh p01–p18 (p01–p08 thi công, p09–p18 hoàn thiện), 2 video điện thoại (đào móng, hố cọc), 3 video flycam DJI_0117/0118/0121.
- KTS trên mái (đội mũ, áo phản quang): DJI_0121 giây 19–23,6 và 27–30,6 (cắt dọc 1215×2160 tại x=900/850).
- Cảnh kết: clip KTS đeo vòng ngọc (đã làm mịn da) từ video Tổng kết 2026.
- Nhạc: Mixkit #543 "A New Life" (từ giây 15). Hiệu ứng âm thanh tự tạo: `sfx_cdt.py`.

## Mốc voice (giây): 0,3 · 4,9 · 7,4 · 13,2 · 19,0 · 25,2 · 28,6 · 37,2 · 42,4 · 48,3 · 55,5 (tổng 61s)
Bản final dùng giọng ElevenLabs "Minh Trí" của chủ kênh (51s), cắt theo câu tại chỗ lặng và đặt vào các mốc trên (câu 7 dời sang 29,2s). Câu 1, 9, 10 (40 phòng, câu kết mới) lấy từ file giọng thứ 2; câu 10 ở 47,4s, câu 11 ở 55,2s, kết 60,3s.

## Dựng
1. Cắt đoạn video nguồn ra `seg/*.rgb` (1080×1920, 30fps).
2. `python3 make_tl_cdt.py timeline.json dur.json` → `python3 render_cdt.py <dir> silent.mp4 <face.rgb>`.
3. Trộn: nhạc (tự hạ khi có lời) + sfx + voice.
