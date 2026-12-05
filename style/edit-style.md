# Style dựng video

> Mặc định: talking-head / b-roll + đồ hoạ scrapbook. Câu lệnh khởi tạo có thể đổi theo video mẫu của bạn.

## Yêu cầu của chủ kênh (ưu tiên cao nhất)
- **Tiêu đề hấp dẫn hiện đủ ngay từ 0s** (t0 âm, không hiệu ứng chạy chữ).
- **3 giây đầu phải có người** trong khung hình.
- **Cắt cảnh nhanh: đổi hành động / cảnh khoảng mỗi 3s** (2–4s), xen kẽ **zoom in** (`zoom 2`) và **zoom out** (`zoom 3`) trong `edl.txt`.
- **Không khung hình nào để đồ hoạ / phụ đề che mặt người**: chạy `python3 pipeline/faces.py work/<slug>/base.mp4 work/<slug>/faces.json`
  sau bước `seg`; trong `graphics.py` đặt danh sách cảnh có người thật (`PEOPLE`) và để code tự dời thẻ/phụ đề né vùng mặt
  (xem `projects/keo/graphics.py`). Kiểm tra lại bằng `pipeline/check_faces.py` trước khi giao.
- Video quảng cáo sản phẩm: được sắp cảnh theo nội dung lời nói (không bắt buộc theo thứ tự quay); chèn ảnh sản phẩm
  tách nền từ chính cảnh quay (không dùng ảnh trên mạng có watermark/hotline của bên khác).

## Khung hình
- 1080×1920, 30fps, dài đúng bằng voice.
- **Cảnh theo thứ tự thời gian quay** (xem `creation_time` bằng ffprobe): chạy hết clip này rồi mới sang clip khác,
  **không cắt xen kẽ**, không quay lại clip cũ. Chỉ cắt ở ranh giới câu (lấy từ `transcript.json`); bỏ bớt phần đầu/cuối clip nếu dư.
- Mỗi clip zoom chậm 7% suốt đoạn cho đỡ tĩnh.

## Màu
**Không làm đẹp mặt / chỉnh dáng tự động** (đã thử, kết quả không đẹp). Chủ kênh tự chỉnh source trước khi up nếu cần.
Toàn khung chỉ chỉnh nhẹ: brightness +0.015, saturation 1.06, contrast 1.03.

## Đồ hoạ (`pipeline/gfx/lib.py`)
- **Hook**: chữ viết tay (Dancing Script) + tiêu đề lớn Fraunces 800 màu kem `#f8eda0`. **Hiện đủ cả câu ngay từ 0s** (dùng `t0` âm, không reveal từng chữ) để người xem biết ngay nội dung.
- **Giấy ghi chú** dán băng keo, giấy xé (`paper(..., cls="paper torn")`), chữ tay Patrick Hand, chữ đánh máy IBM Plex Mono.
- **Nhãn highlight vàng** + **ngôi sao đánh số** cho từng ý (`star(n)` + `label lg`).
- **Gạch ngang** `S(t, text)` khi nói điều sai / kém hiệu quả; **highlight** `H(t, text)` cho từ khoá đúng.
- Số liệu to: `num red` / `num grey`.
- Giấy nhớ vàng có dòng kẻ cho danh sách N ý.
- Đặt đồ hoạ ở vùng **y 90–650** (trên đầu người), không che mặt. Xuất hiện đúng từ khoá (lấy mốc từ word timestamps).
- **Phụ đề**: Fraunces italic 58px, 1–3 chữ/cụm, góc trái y≈1240, ẩn trong lúc hook.

## Âm thanh
Voice: highpass 80Hz → khử ồn → compressor → loudnorm −15 LUFS.
**Nhạc nền**: chủ kênh để Claude tự chọn theo xu hướng. Chỉ dùng nhạc miễn phí bản quyền được phép dùng quảng cáo
(Mixkit Stock Music Free License); không dùng nhạc trend có bản quyền (dễ bị tắt tiếng / gỡ video quảng cáo).
Chủ kênh muốn nhạc **vui, sôi động, tươi sáng** — KHÔNG dùng beat trap/hip-hop tối, giọng thứ (Daylight Robbery bị chê "rùng rợn").
Ưu tiên pop / funk / dance-pop **giọng trưởng** (kiểm tra bằng chroma key), 110–145 BPM, không lời. Bỏ intro nhẹ để beat chính vào từ 0s.
Nhạc −24 LUFS, sidechain theo voice (threshold 0.03, ratio 5), fade out cuối; tổng −13/−14 LUFS.
Kiểm tra lại bằng Whisper trên bản mix: lời nói phải nhận ra được đầy đủ.

## Kênh "Chuyện Nhỏ Ý Lớn" (@chuyennhoylon) (bộ 200 kịch bản) — `pipeline/faceless/build.py`
- Màu thương hiệu **vàng `#FFD23F` + gold `#E8A400`**, chữ nâu đậm `#2A1A00`; font Be Vietnam Pro 800–900; style gần gũi.
- Nhân vật AI tự tạo cho từng kịch bản (Canva generate-image, ảnh sau tham chiếu ảnh đầu để giữ đồng nhất), ánh sáng vàng ấm.
  **Nhân vật phải xinh / điển trai, trẻ (~25–28), da sáng, trang phục gọn gàng, cười thân thiện** — chủ kênh chê bản đầu "hơi xấu".
- **4 phong cách hình ảnh** (`style` trong video.json), luân phiên để kênh không nhàm; chủ kênh thích nhất 3D và tí hon:
  - `3d` Hoạt hình ẩn dụ 3D: nhân vật hoạt hình kiểu phim 3D, ẩn dụ (hộp việc, dây rối, mảnh ghép).
  - `mini` Thế giới tí hon: mô hình người tí hon trên đồ vật thật (đồng xu, máy tính, cân) — hợp chủ đề tiền, kinh doanh, quy trình.
  - `photo` Chuyện đời thường: ảnh thật, nhân vật đẹp — học tập, công việc, áp lực.
  - `line` Hoạt hình nét vẽ: mực đen trên giấy kem + điểm vàng — tư duy, tâm lý.
  Với `3d`/`mini`/`line` khai báo `people` (vùng mặt/người, khung 1080×1920) cho mỗi cảnh vì máy nhận diện mặt không đọc được mặt hoạt hình.
- Kịch bản viết cho mọi lứa tuổi (học sinh, sinh viên, nhân viên, chủ tiệm đều thấy mình trong đó), lõi kiến thức vẫn là quản lý dự án.
- Canva có giới hạn lượt AI: khi `create-design` báo quota cooldown, dán ảnh vào trang 1080×1920 của một thiết kế nháp bằng `edit-design` (insert_fill) rồi export — không tốn lượt AI.
- Tiêu đề trong thẻ vàng-gold hiện đủ từ 0s; 3s đầu luôn có người; cảnh ≤3,4s, xen kẽ zoom in/out; phụ đề 1–3 chữ, từ đang đọc tô vàng.
- Chữ tự né mặt (YuNet); nếu không đủ chỗ thì thu nhỏ khối chữ. QA trong `work/<slug>/qa.json` phải `overlay_on_face = 0`.
- Voice: edge-tts `vi-VN-HoaiMyNeural` (nữ) / `vi-VN-NamMinhNeural` (nam), tốc độ +5%. Nhạc Happy Home (Mixkit) nhỏ dưới voice.
