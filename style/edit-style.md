# Style dựng video

> Mặc định: talking-head / b-roll + đồ hoạ scrapbook. Câu lệnh khởi tạo có thể đổi theo video mẫu của bạn.

## Yêu cầu của chủ kênh (ưu tiên cao nhất)
- **Tiêu đề hấp dẫn hiện đủ ngay từ 0s** (t0 âm, không hiệu ứng chạy chữ).
- **Hook kiểu viral Facebook** (chủ kênh chê chữ viết tay/thanh lịch là "chưa đúng kiểu viral"): chữ Be Vietnam Pro 900 IN HOA,
  trắng viền đen dày, từ khoá trong ô vàng `#ffd400` viền đen hơi nghiêng; công thức câu kiểu "POV: bạn là … — hôm nay …",
  câu hỏi đảo định kiến, hoặc **bỏ lửng gây tò mò** (chủ kênh thích nhất: "Công trình xong rồi, nhưng chưa ký tờ này thì… CHƯA XONG").
  Hình 3s đầu: **speed ramp** (tua nhanh ~x2 rồi về tốc độ thường) + punch zoom lúc chậm lại; ô vàng nảy đúng nhịp đó.
  Mỗi dòng chữ hook phải nằm gọn 1 dòng trong khung (kiểm tra ảnh trước khi render).
  Caption kèm câu hỏi kéo bình luận (vd "bạn đoán mất bao lâu?"). Mẫu: `projects/cafe/graphics.py` (biến `VIRAL`).
- **3 giây đầu phải có người** trong khung hình. Cảnh mở bằng chủ kênh di chuyển: giữ đoạn đi tới đều, gọn, cắt **trước** lúc
  ngồi xuống / cúi sát máy (chủ kênh chê "thô").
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
**Không chỉnh dáng.** Make up chỉ làm **khi chủ kênh yêu cầu** và phải **nhẹ, tự nhiên** (bản làm đẹp mạnh trước đây bị chê):
`python3 pipeline/beauty.py work/<slug>/base.mp4 work/<slug>/base_beauty.mp4` (mịn da giữ chi tiết, sáng da, son hồng đất,
má hồng nhẹ, che quầng mắt, làm mịn nếp nhăn quần áo) rồi ghép final từ `base_beauty.mp4`. Gửi ảnh trước/sau trước:
`python3 pipeline/beauty.py work/<slug>/base.mp4 <ảnh.jpg> 18.2,21.2`. Độ mạnh chỉnh ở `STRENGTH`.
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
