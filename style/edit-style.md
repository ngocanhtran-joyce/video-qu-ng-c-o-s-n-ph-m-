# Style dựng video

> Mặc định: talking-head / b-roll + đồ hoạ scrapbook. Câu lệnh khởi tạo có thể đổi theo video mẫu của bạn.

## Yêu cầu của chủ kênh (ưu tiên cao nhất)
- **Tiêu đề hấp dẫn hiện đủ ngay từ 0s** (t0 âm, không hiệu ứng chạy chữ).
- **3 giây đầu phải có người** trong khung hình.
- **Cắt cảnh nhanh: đổi hành động / cảnh khoảng mỗi 3s** (2–4s), xen kẽ **zoom in** (`zoom 2`) và **zoom out** (`zoom 3`) trong `edl.txt`.
- **Không khung hình nào để đồ hoạ / phụ đề che mặt người**: chạy `python3 pipeline/faces.py work/<slug>/base.mp4 work/<slug>/faces.json`
  sau bước `seg`; trong `graphics.py` đặt danh sách cảnh có người thật (`PEOPLE`) và để code tự dời thẻ/phụ đề né vùng mặt
  (xem `projects/keo/graphics.py`). Kiểm tra lại bằng `pipeline/check_faces.py` trước khi giao.
- **Tham khảo kênh khác thì chỉ lấy ý**: tự đổi cấu trúc, câu chữ, hình minh hoạ và màu cho khác hẳn, đừng chỉ thay chữ vào khung của họ.
- **Trang điểm cho chủ kênh khi chủ kênh yêu cầu** (`pipeline/makeup.py`): mịn và sáng da, má hồng, son, viền mắt, giữ tự nhiên; không đổi hình dáng mặt/người.
- **Cảnh đếm tiền:** chỉ đặt ở đoạn giữa video, không để mở đầu hay kết.
- **Không dùng lại cảnh quay của video vừa đăng gần đây**: đổi sang source khác, không lấy đoạn có chữ chèn sẵn.
- Video quảng cáo sản phẩm: được sắp cảnh theo nội dung lời nói (không bắt buộc theo thứ tự quay); chèn ảnh sản phẩm
  tách nền từ chính cảnh quay (không dùng ảnh trên mạng có watermark/hotline của bên khác).

## Khung hình
- 1080×1920, 30fps, dài đúng bằng voice.
- **Cảnh theo thứ tự thời gian quay** (xem `creation_time` bằng ffprobe): chạy hết clip này rồi mới sang clip khác,
  **không cắt xen kẽ**, không quay lại clip cũ. Chỉ cắt ở ranh giới câu (lấy từ `transcript.json`); bỏ bớt phần đầu/cuối clip nếu dư.
- Mỗi clip zoom chậm 7% suốt đoạn cho đỡ tĩnh.
**Mặc định không làm đẹp mặt, không chỉnh dáng.** Chỉ trang điểm nhẹ khi chủ kênh yêu cầu (`pipeline/makeup.py`); vẫn không bóp mặt, không chỉnh dáng (đã thử, kết quả không đẹp).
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
- **Giọng đọc:** chủ kênh không ưng 4 giọng máy nữ miền Nam mình thử (29/12/2026). Ngày 30/12/2026 chủ kênh tự gửi file giọng "Diễm Vy" (ElevenLabs). Dùng file giọng chủ kênh gửi, không tự chọn giọng máy.
- **Hook:** chủ kênh thích kiểu tự tin, có hình ảnh cụ thể, nói chung cho chủ doanh nghiệp, không nhắc chữ "keo". Câu chủ kênh tự viết và chọn: "Một thùng hàng phải chạy bao xa mới thành tiền?" (30/12/2026). Cảnh mở đầu phải khớp hình với câu hook.
- **Cảnh mở đầu:** phải sáng, thấy rõ mặt chủ kênh nhìn máy hoặc cười ngay khung đầu tiên. Không dùng cảnh kho bừa bộn, mặt nhỏ hay quay nghiêng (chủ kênh chê, 30/12/2026).
- **Video kể chuyện cá nhân (31/12/2026):** chủ kênh muốn hướng điện ảnh, có chiều sâu, có khí chất riêng, không kể khổ, không dựa vào thành tựu của chồng (hạn chế cảnh chồng là nhân vật chính). Loại video này được dùng cảnh đời thường cùng ba con trai. Hợp đồng, màn hình laptop lộ chữ thì làm mờ.
- **Logo BNI:** chủ kênh dặn xoá khỏi hình khi dùng cảnh BNI (31/12/2026).
- **Câu kết:** ngắn, chốt gọn (vd "Cảm ơn 2026. Chào 2027!"), không thêm vế triết lý (góp ý 31/12/2026).
- **Hook video cá nhân:** nói thẳng, ngắn, như tiêu đề (chủ kênh chốt "Recap 2026 của Ngọc Anh"); không thích câu hỏi triết lý hay hỏi rồi tự trả lời.
